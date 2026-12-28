"""Stands in for the platforms in tests. The link's text chooses what happens."""
import os
import time
from pathlib import Path

from app.errors import AppError

JPEG = b"\xff\xd8\xff" + b"0" * 100


def lookup(url: str) -> dict:
    if "private" in url:
        raise AppError("private_video")
    if "crash" in url:
        os._exit(1)
    if "hang" in url:
        time.sleep(60)
    time.sleep(float(os.environ.get("STANDIN_LOOKUP_SECONDS", "0")))
    number = "".join(c for c in url if c.isdigit()) or "1"
    return {"url": url, "video": f"tiktok:{number}", "platform": "tiktok", "title": "My / clip: দেখো",
            "author": "me", "duration": 12, "qualities": [{"id": "720", "height": 720}, {"id": "360", "height": 360}],
            "picture": JPEG}


def download(url: str, quality: str, folder: str, on_progress) -> str:
    on_progress(50)
    if "toolarge" in url:
        raise AppError("too_large")
    if "slow" in url:
        time.sleep(60)
    time.sleep(float(os.environ.get("STANDIN_DOWNLOAD_SECONDS", "0")))
    path = Path(folder) / "video.mp4"
    path.write_bytes(b"\0\0\0\x18ftypmp42" + b"x" * int(os.environ.get("STANDIN_BYTES", "1000")))
    return str(path)


def reach_inside() -> str:
    """Try to open a local address with the guard on."""
    import urllib.request

    from app import netguard
    netguard.install()
    try:
        urllib.request.urlopen("http://127.0.0.1:1/", timeout=2)
    except OSError as error:
        return str(error)
    return "connected"
