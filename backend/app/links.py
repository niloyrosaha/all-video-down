"""Accept only TikTok, Facebook and Instagram links, checking every redirect hop."""
import re
from urllib.parse import parse_qsl, urlencode, urljoin, urlsplit

import httpx

from .errors import AppError

DOMAINS = {"tiktok.com": "tiktok", "facebook.com": "facebook", "fb.watch": "facebook",
           "instagram.com": "instagram"}
MAX_HOPS = 5
INSTAGRAM_POST = re.compile(r"^/(?:[^/]+/)?(?:p|tv|reels?)/(?!audio/)[^/]+")


def platform_of(url: str) -> str:
    try:
        parts = urlsplit(url)
        port = parts.port
    except ValueError:
        raise AppError("bad_link")
    host = (parts.hostname or "").lower()
    if parts.scheme not in ("http", "https") or not host:
        raise AppError("bad_link")
    if parts.username or parts.password or port not in (None, 80, 443):
        raise AppError("bad_link")
    for domain, platform in DOMAINS.items():
        if host == domain or host.endswith("." + domain):
            return platform
    raise AppError("unsupported_site")


def tidy(url: str) -> str:
    """The same post shared twice differs only in tracking parts. Drop them."""
    parts = urlsplit(url)
    keep = [(k, v) for k, v in parse_qsl(parts.query) if k in ("v", "img_index", "story_fbid", "id")]
    return f"{(parts.hostname or '').lower()}{parts.path.rstrip('/')}?{urlencode(sorted(keep))}"


def _needs_resolving(url: str) -> bool:
    parts = urlsplit(url)
    host, path = (parts.hostname or "").lower(), parts.path
    return (
        host == "fb.watch"
        or host in ("vm.tiktok.com", "vt.tiktok.com")
        or (host.endswith("facebook.com") and path.startswith("/share/"))
        or (host.endswith("instagram.com") and path.startswith("/share/"))
        or (host.endswith("tiktok.com") and path.startswith("/t/"))
    )


def resolve(url: str, client: httpx.Client | None = None) -> str:
    """Turn a short share link into the real post link."""
    url = url.strip()
    platform_of(url)
    own = client is None
    client = client or httpx.Client(timeout=10, headers={"User-Agent": "Mozilla/5.0"})
    try:
        for _ in range(MAX_HOPS):
            if not _needs_resolving(url):
                break
            with client.stream("GET", url, follow_redirects=False) as response:
                target = response.headers.get("location")
            if not target:
                break
            url = urljoin(url, target)
            platform_of(url)
    except httpx.HTTPError:
        raise AppError("platform_unreachable", 502)
    finally:
        if own:
            client.close()
    path = urlsplit(url).path
    if path.startswith("/login") or path.startswith("/checkpoint"):
        raise AppError("private_video", 403)
    platform = platform_of(url)
    if path.startswith("/accounts/login") and platform == "instagram":
        raise AppError("login_wall", 403)
    if "/photo/" in path and platform == "tiktok":
        raise AppError("not_a_video")
    if platform == "instagram" and not INSTAGRAM_POST.match(path):
        raise AppError("not_a_video")
    return url
