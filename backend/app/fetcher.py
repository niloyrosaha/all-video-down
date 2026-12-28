"""The only module that talks to the platforms, through yt-dlp.

It never sends cookies or logins, so private videos stay private.
"""
import re
import urllib.request
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import yt_dlp
from yt_dlp.utils import DownloadError

from . import config
from .errors import AppError

# No generic extractor: yt-dlp must not fetch arbitrary addresses.
EXTRACTORS = ["TikTok", r"vm\.tiktok", "facebook", "facebook:reel", "Instagram"]
# Instagram says this for private posts and when it limits visitors who are not signed in.
LOGIN_WALL = re.compile(r"empty media response|rate-limit|redirected to the login", re.I)
PRIVATE = re.compile(r"private|log ?in|registered users|cookies|age-restricted|authentication", re.I)
MISSING = re.compile(r"not available|unavailable|no video|removed|404|not found", re.I)
HEIGHTS = (2160, 1440, 1080, 720, 480, 360)
PICTURE_HOSTS = ("tiktokcdn.com", "tiktokcdn-us.com", "tiktokcdn-eu.com", "fbcdn.net", "cdninstagram.com")
MAX_PICTURE = 400_000
SAFE_PROTOCOLS = {"http", "https", "m3u8_native", "http_dash_segments"}
# How each allowed file type starts, so nothing else can be handed to a visitor.
FILE_TYPES = {".mp4": (4, b"ftyp"), ".m4v": (4, b"ftyp"), ".mov": (4, b"ftyp"),
              ".webm": (0, b"\x1aE\xdf\xa3"), ".mkv": (0, b"\x1aE\xdf\xa3")}


def _options(**extra) -> dict:
    return {
        "quiet": True,
        "noprogress": True,
        "no_warnings": True,
        "noplaylist": True,
        "socket_timeout": 20,
        "retries": 2,
        "allowed_extractors": EXTRACTORS,
        "cachedir": False,
        "hls_prefer_native": True,
        "enable_file_urls": False,
        "ignoreconfig": True,
        "writethumbnail": False,
        **extra,
    }


def _translate(error: Exception) -> AppError:
    text = str(error)
    if "no video in this post" in text:
        return AppError("not_a_video")
    if LOGIN_WALL.search(text):
        return AppError("login_wall", 403)
    if PRIVATE.search(text):
        return AppError("private_video", 403)
    if MISSING.search(text):
        return AppError("video_missing", 404)
    return AppError("platform_changed", 502)


def _video_formats(info: dict) -> list[dict]:
    return [f for f in info.get("formats") or []
            if f.get("vcodec") != "none" and not f.get("has_drm")
            and str(f.get("protocol") or "https") in SAFE_PROTOCOLS]


def qualities(info: dict) -> list[dict]:
    """Choices for the visitor. TikTok gives one: its own download copy, watermark kept."""
    if platform(info) == "tiktok":
        return [{"id": "best", "height": None}]
    sides = [min(f["height"], f["width"]) if f.get("width") else f["height"]
             for f in _video_formats(info) if f.get("height")]
    if not sides:
        return [{"id": "best", "height": None}]
    picks: list[int] = []
    for limit in HEIGHTS:  # the real size each choice gives, without repeats
        fits = [side for side in sides if side <= limit]
        if fits and max(fits) not in picks:
            picks.append(max(fits))
    return [{"id": str(h), "height": h} for h in picks] or [{"id": "best", "height": min(sides)}]


def format_selector(info: dict, quality: str) -> str:
    safe = "[protocol!=m3u8][protocol!*=rtmp][protocol!*=mms][protocol!*=rtsp]"
    if platform(info) == "tiktok":
        ids = {f.get("format_id") for f in info.get("formats") or []}
        return "download" if "download" in ids else f"best[ext=mp4]{safe}/best{safe}"
    if quality.isdigit():
        # `res` in yt-dlp is the smaller side, which is right for vertical video.
        return f"bv*{safe}+ba{safe}/b{safe}"
    return f"bv*[ext=mp4]{safe}+ba[ext=m4a]{safe}/b[ext=mp4]{safe}/bv*{safe}+ba{safe}/b{safe}"


def platform(info: dict) -> str:
    name = (info.get("extractor") or "").lower()
    return next((p for p in ("tiktok", "instagram") if p in name), "facebook")


def _pick_from_album(url: str, album: dict) -> dict:
    """An Instagram post can mix photos and videos. Take the one the link points at, else the first video."""
    entries = list(album.get("entries") or [])
    videos = [n for n, entry in enumerate(entries, 1) if entry and _video_formats(entry)]
    if not videos:
        raise AppError("not_a_video")
    asked = parse_qs(urlsplit(url).query).get("img_index", [""])[0]
    number = int(asked) if asked.isdigit() and int(asked) in videos else videos[0]
    video = entries[number - 1]
    # Keep the post's own id, so blocking a post blocks everything in it.
    return {**video, "id": album["id"], "extractor": album["extractor"], "album_item": number,
            "title": video.get("title") or album.get("title")}


def lookup(url: str) -> dict:
    try:
        with yt_dlp.YoutubeDL(_options(skip_download=True, ignore_no_formats_error=True)) as ydl:
            info = ydl.extract_info(url, download=False)
    except DownloadError as error:
        raise _translate(error)
    if info and info.get("_type") == "playlist" and platform(info) == "instagram":
        info = _pick_from_album(url, info)
    if not info or info.get("_type") in ("playlist", "multi_video"):
        raise AppError("not_a_video")
    if info.get("is_live"):
        raise AppError("live_video")
    if (info.get("duration") or 0) > config.MAX_DURATION:
        raise AppError("too_long")
    if not _video_formats(info):
        raise AppError("not_a_video")
    return info


def video_key(info: dict) -> str:
    """Same key for every link to the same video, so blocks cannot be dodged."""
    return f"{platform(info)}:{info['id']}"


def download(url: str, info: dict, quality: str, folder: Path, on_progress) -> Path:
    limit = config.MAX_FILE_MB * 1024 * 1024

    def hook(update: dict) -> None:
        done = update.get("downloaded_bytes") or 0
        if done > limit:
            raise AppError("too_large")
        total = update.get("total_bytes") or update.get("total_bytes_estimate")
        if total:
            on_progress(min(99, int(done * 100 / total)))

    options = _options(
        format=format_selector(info, quality),
        outtmpl=str(folder / "video.%(ext)s"),
        merge_output_format="mp4",
        max_filesize=limit,
        progress_hooks=[hook],
        **({"playlist_items": str(info["album_item"])} if info.get("album_item") else {}),
        **({"format_sort": [f"res:{quality}", "ext:mp4:m4a"]} if quality.isdigit() else {}),
    )
    try:
        with yt_dlp.YoutubeDL(options) as ydl:
            ydl.extract_info(url, download=True)
    except DownloadError as error:
        raise _translate(error)
    files = [p for p in folder.iterdir() if p.is_file() and p.suffix in FILE_TYPES]
    if not files:
        raise AppError("too_large")  # yt-dlp skips files over max_filesize without an error
    best = max(files, key=lambda p: p.stat().st_size)
    if best.stat().st_size > limit:
        raise AppError("too_large")
    offset, magic = FILE_TYPES[best.suffix]
    with best.open("rb") as start:
        if start.read(offset + len(magic))[offset:] != magic:
            raise AppError("platform_changed", 502)
    return best


def picture_type(data: bytes) -> str | None:
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if data.startswith(b"\x89PNG\r\n"):
        return "image/png"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    return None


class _NoRedirects(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *_):
        return None


def picture(info: dict) -> bytes | None:
    """The preview picture. Fetched here so visitors' browsers never contact the platforms."""
    url = info.get("thumbnail") or ""
    parts = urlsplit(url)
    host = (parts.hostname or "").lower()
    if parts.scheme != "https" or not any(host == h or host.endswith("." + h) for h in PICTURE_HOSTS):
        return None
    try:
        request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.build_opener(_NoRedirects).open(request, timeout=6) as response:
            data = response.read(MAX_PICTURE + 1)
    except (OSError, ValueError):
        return None  # a missing picture should not stop anyone
    return data if len(data) <= MAX_PICTURE and picture_type(data) else None
