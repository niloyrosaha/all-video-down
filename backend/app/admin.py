"""Run the service from the server's command line.

python -m app.admin status              queues, worker, disk and pauses
python -m app.admin pause all           stop new work (or: tiktok, facebook, instagram)
python -m app.admin resume all
python -m app.admin reports             list open reports
python -m app.admin accept 3            block that report's video and close it
python -m app.admin reject 3            close it without blocking
python -m app.admin block tiktok:7000000000000000000
python -m app.admin unblock tiktok:7000000000000000000
"""
import re
import shutil
import sys

from . import broker, config, fetcher, links
from .errors import AppError
from .store import Store

PARTS = ("all", "tiktok", "facebook", "instagram")


def _plain(value) -> str:
    """Reports are written by strangers. Drop characters that could control the terminal."""
    return re.sub(r"[\x00-\x1f\x7f-\x9f]", " ", str(value))


def main(args: list[str]) -> int:
    store = Store(config.DB_PATH)
    match args:
        case ["status"]:
            db = broker.connect()
            free = shutil.disk_usage(config.DATA_DIR).free // 1024**2
            print("worker:   ", "running" if db.exists(broker.WORKER_BEAT) else "NOT RUNNING")
            print("lookups waiting:  ", db.llen(broker.LOOKUPS))
            print("downloads waiting:", db.llen(broker.DOWNLOADS))
            print("files kept:", db.zcard(broker.FILES), "| free disk:", free, "MB")
            print("paused:   ", ", ".join(sorted(m.decode() for m in db.smembers(broker.PAUSED))) or "nothing")
            print("open reports:", len(store.reports()))
        case ["pause", part] if part in PARTS:
            broker.connect().sadd(broker.PAUSED, part)
        case ["resume", part] if part in PARTS:
            broker.connect().srem(broker.PAUSED, part)
        case ["reports"]:
            for row in store.reports():
                print(" | ".join(_plain(part) for part in row))
        case ["accept", number] if number.isdigit():
            url = next((r[1] for r in store.reports() if r[0] == int(number)), None)
            if not url:
                print("No open report with a link and that number.")
                return 1
            try:
                key = fetcher.video_key(fetcher.lookup(links.resolve(url)))
            except AppError as error:
                print(f"Could not read the video ({error}). Use: block tiktok:<id>, facebook:<id> or instagram:<id>")
                return 1
            store.block(key)
            store.close_report(int(number))
            print(f"Blocked {key}")
        case ["reject", number] if number.isdigit():
            store.close_report(int(number))
        case ["block", key] if re.fullmatch(r"(tiktok|facebook|instagram):[\w-]+", key):
            store.block(key)
        case ["unblock", key]:
            store.unblock(key)
        case _:
            print(__doc__)
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
