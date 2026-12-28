"""What runs inside a task process. Each returns plain data for the worker."""
from pathlib import Path

from . import config, fetcher, links, netguard


def lookup(url: str) -> dict:
    if config.NETWORK_GUARD:
        netguard.install()
    real = links.resolve(url)
    info = fetcher.lookup(real)
    return {
        "url": real,
        "video": fetcher.video_key(info),
        "platform": fetcher.platform(info),
        "title": (info.get("title") or "Video")[:200],
        "author": (info.get("uploader") or info.get("channel") or "")[:100],
        "duration": info.get("duration"),
        "qualities": fetcher.qualities(info),
        "album_item": info.get("album_item"),
        "picture": fetcher.picture(info),
    }


def download(url: str, quality: str, folder: str, on_progress) -> str:
    if config.NETWORK_GUARD:
        netguard.install()
    info = fetcher.lookup(url)
    return str(fetcher.download(url, info, quality, Path(folder), on_progress))
