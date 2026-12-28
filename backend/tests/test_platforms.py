"""Links, platform answers and what yt-dlp is allowed to do."""
import httpx
import pytest
from yt_dlp.utils import DownloadError

from app import fetcher, links
from app.errors import AppError

FACEBOOK = "https://www.facebook.com/reel/1195289147628387"
INFO = {"id": "7", "extractor": "TikTok", "formats": [
    {"format_id": "download", "vcodec": "h264", "height": 1024, "width": 576}]}


@pytest.mark.parametrize("url,code", [
    ("https://youtube.com/watch?v=1", "unsupported_site"),
    ("https://nottiktok.com/x", "unsupported_site"),
    ("https://tiktok.com.evil.com/x", "unsupported_site"),
    ("http://127.0.0.1/x", "unsupported_site"),
    ("https://user@tiktok.com/x", "bad_link"),
    ("https://tiktok.com:8080/x", "bad_link"),
    ("https://tiktok.com:bad/x", "bad_link"),
    ("file:///etc/passwd", "bad_link"),
])
def test_bad_links(url, code):
    with pytest.raises(AppError) as error:
        links.platform_of(url)
    assert error.value.code == code


def redirecting(target):
    return httpx.Client(transport=httpx.MockTransport(
        lambda request: httpx.Response(302, headers={"location": target})))


def test_short_links():
    assert links.resolve("https://fb.watch/abc/", redirecting(FACEBOOK)) == FACEBOOK
    for target, code in [("http://169.254.169.254/latest", "unsupported_site"),
                         ("https://www.facebook.com/login/?next=x", "private_video"),
                         ("https://www.tiktok.com/@a/photo/7", "not_a_video")]:
        with pytest.raises(AppError) as error:
            links.resolve("https://fb.watch/abc/", redirecting(target))
        assert error.value.code == code


@pytest.mark.parametrize("message,code", [
    ("This post is private. Log into an account that has access", "private_video"),
    ("This video is only available for registered users. Use --cookies", "private_video"),
    ("Video not available, status code 10204", "video_missing"),
    ("Instagram sent an empty media response. If you are not logged-in use --cookies", "login_wall"),
    ("redirected to the login page. You have exceeded the rate-limit", "login_wall"),
    ("only available for registered users who follow this account", "private_video"),
    ("There is no video in this post", "not_a_video"),
    ("Unable to extract universal data", "platform_changed"),
])
def test_platform_errors(message, code):
    assert fetcher._translate(DownloadError(message)).code == code


def test_ytdlp_options_are_valid_and_restricted():
    import yt_dlp
    with yt_dlp.YoutubeDL(fetcher._options()) as ydl:
        assert set(ydl._ies) == {"TikTok", "TikTokVM", "Facebook", "FacebookReel", "Instagram"}


def test_tiktok_uses_the_platforms_own_download_copy():
    assert fetcher.format_selector(INFO, "best") == "download"


def test_facebook_qualities_use_the_short_side():
    formats = [{"vcodec": "h264", "width": w, "height": h} for w, h in [(360, 640), (720, 1280)]]
    picks = fetcher.qualities({"extractor": "facebook", "formats": formats})
    assert [q["height"] for q in picks] == [720, 360]




def test_instagram_links():
    for good in ("reel/Abc_1/?igsh=x", "reels/Abc/", "p/Abc/?img_index=2", "me/reel/Abc/"):
        url = f"https://www.instagram.com/{good}"
        assert links.resolve(url) == url
    for bad in ("me/", "stories/me/1/", "reels/audio/1/"):
        with pytest.raises(AppError) as error:
            links.resolve(f"https://www.instagram.com/{bad}")
        assert error.value.code == "not_a_video"
    reel = "https://www.instagram.com/reel/Abc/"
    assert links.resolve("https://www.instagram.com/share/reel/BAx/", redirecting(reel)) == reel
    with pytest.raises(AppError) as error:
        links.resolve("https://www.instagram.com/share/reel/BAx/",
                      redirecting("https://www.instagram.com/accounts/login/"))
    assert error.value.code == "login_wall"


def test_instagram_album(monkeypatch):
    import yt_dlp
    video = {"title": "clip", "formats": [{"vcodec": "h264", "width": 720, "height": 1280}]}
    album = {"_type": "playlist", "id": "Abc", "extractor": "Instagram",
             "entries": [{"id": "photo", "formats": []}, {**video, "id": "a"}, {**video, "id": "b"}]}
    monkeypatch.setattr(yt_dlp.YoutubeDL, "extract_info", lambda *_, **__: album)
    first = fetcher.lookup("https://www.instagram.com/p/Abc/")
    assert first["album_item"] == 2 and fetcher.video_key(first) == "instagram:Abc"
    assert fetcher.lookup("https://www.instagram.com/p/Abc/?img_index=3")["album_item"] == 3
    album["entries"] = album["entries"][:1]
    with pytest.raises(AppError) as error:
        fetcher.lookup("https://www.instagram.com/p/Abc/")
    assert error.value.code == "not_a_video"


def test_sizes_above_1080p():
    formats = [{"vcodec": "vp9", "width": w, "height": h} for w, h in [(3840, 2160), (2560, 1440), (1920, 1080), (640, 360)]]
    picks = fetcher.qualities({"extractor": "facebook", "formats": formats})
    assert [q["height"] for q in picks] == [2160, 1440, 1080, 360]


def test_addresses_handed_to_ffmpeg_are_never_offered():
    formats = [{"vcodec": "h264", "height": 720, "protocol": p} for p in ("m3u8", "rtmp", "file")]
    assert fetcher._video_formats({"formats": formats}) == []


def test_selectors_are_valid():
    import yt_dlp
    with yt_dlp.YoutubeDL(fetcher._options()) as ydl:
        for name, quality in [("facebook", "720"), ("facebook", "best"), ("TikTok", "best")]:
            ydl.build_format_selector(fetcher.format_selector({"extractor": name}, quality))


def test_tidy_drops_tracking_only():
    a = "https://www.instagram.com/reel/Abc/?igsh=1"
    assert links.tidy(a) == links.tidy("https://www.instagram.com/reel/Abc")
    assert links.tidy("https://www.facebook.com/watch/?v=1") != links.tidy("https://www.facebook.com/watch/?v=2")


def test_pictures_only_from_platform_hosts(monkeypatch):
    def never(*_):
        raise AssertionError("must not connect")
    monkeypatch.setattr(fetcher.urllib.request, "build_opener", never)
    for bad in ("http://p16.tiktokcdn.com/a", "https://evil.com/a", "https://tiktokcdn.com.evil.com/a",
                "https://127.0.0.1/a", "file:///etc/passwd", ""):
        assert fetcher.picture({"thumbnail": bad}) is None
