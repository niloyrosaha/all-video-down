"""Takes work from the queues. Run with: python -m app.worker"""
import logging
import shutil
import signal
import threading
import time

import redis

from . import broker, config, isolate
from .errors import AppError
from .store import Store

log = logging.getLogger("namao.worker")


class Worker:
    def __init__(self, tasks: str = "app.tasks"):
        self.tasks = tasks
        self.stopping = threading.Event()
        self.threads: list[threading.Thread] = []
        config.FILES_DIR.mkdir(parents=True, exist_ok=True)
        isolate.prepare(tasks)

    def start(self) -> None:
        broker.connect().set(broker.WORKER_BEAT, int(time.time()), ex=30)
        plan = [(self._serve, (broker.LOOKUPS, self._lookup))] * config.LOOKUP_WORKERS
        plan += [(self._serve, (broker.DOWNLOADS, self._download))] * config.DOWNLOAD_WORKERS
        plan.append((self._housekeeping, ()))
        for target, args in plan:
            thread = threading.Thread(target=target, args=args, daemon=True)
            thread.start()
            self.threads.append(thread)

    def stop(self) -> None:
        self.stopping.set()
        for thread in self.threads:
            thread.join(3)

    def _serve(self, queue: str, handle) -> None:
        db = broker.connect()
        while not self.stopping.is_set():
            try:
                taken = db.blpop([queue], timeout=1)
                if taken:
                    handle(db, taken[1].decode())
            except redis.RedisError:
                log.warning("queue not reachable, trying again")
                self.stopping.wait(2)
            except Exception:
                log.exception("unexpected error")

    @staticmethod
    def _begin(db, record: str) -> dict | None:
        raw = db.hgetall(record)
        if not raw:
            return None  # it expired while waiting
        db.hset(record, mapping={"status": "working", "since": time.time()})
        return {k.decode(): v.decode() for k, v in raw.items()}

    def _lookup(self, db, item: str) -> None:
        record = self._begin(db, f"lookup:{item}")
        if not record:
            return
        try:
            found = isolate.run(self.tasks, "lookup", (record["url"],), config.LOOKUP_TIMEOUT)
            picture = found.pop("picture", None)
            if picture:
                db.set(f"picture:{item}", picture, ex=config.LOOKUP_TTL)
            found["has_picture"] = bool(picture)
            broker.finish(db, "lookup", item, config.LOOKUP_TTL, config.LOOKUP_TTL - 60,
                          status="ready", found=broker.pack(found))
        except AppError as error:
            # Remember a failure briefly: long enough to calm a rush, short enough to retry.
            broker.finish(db, "lookup", item, 120, 20, status="failed", error=error.code)

    def _download(self, db, item: str) -> None:
        record = self._begin(db, f"job:{item}")
        if not record:
            return
        folder = config.FILES_DIR / item
        try:
            if shutil.disk_usage(config.FILES_DIR).free < config.MIN_FREE_DISK_MB * 1024 * 1024:
                log.error("disk nearly full")
                raise AppError("busy")
            folder.mkdir(parents=True, exist_ok=True)
            path = isolate.run(self.tasks, "download", (record["url"], record["quality"], str(folder)),
                               config.DOWNLOAD_TIMEOUT,
                               lambda percent: db.hset(f"job:{item}", "progress", percent))
            db.zadd(broker.FILES, {item: time.time() + config.FILE_TTL})
            broker.finish(db, "job", item, config.FILE_TTL, config.FILE_TTL - 300,
                          status="ready", progress=100, file=path)
        except AppError as error:
            shutil.rmtree(folder, ignore_errors=True)
            broker.finish(db, "job", item, 300, 5, status="failed", error=error.code)

    def sweep(self, db, now: float | None = None) -> None:
        """Delete files past their hour, and leftovers from a crash."""
        now = now or time.time()
        for item in db.zrangebyscore(broker.FILES, 0, now):
            shutil.rmtree(config.FILES_DIR / item.decode(), ignore_errors=True)
            db.zrem(broker.FILES, item)
        for folder in config.FILES_DIR.iterdir():
            try:
                age = now - folder.stat().st_mtime
            except FileNotFoundError:
                continue
            if age > config.FILE_TTL + config.DOWNLOAD_TIMEOUT:
                shutil.rmtree(folder, ignore_errors=True)

    def _housekeeping(self) -> None:
        db, store, beats = broker.connect(), Store(config.DB_PATH), 0
        while not self.stopping.is_set():
            try:
                db.set(broker.WORKER_BEAT, int(time.time()), ex=30)
                if beats % 6 == 0:
                    self.sweep(db)
                    store.forget_old_reports(config.REPORT_KEEP_DAYS)
            except Exception:
                log.warning("housekeeping failed, trying again")
            beats += 1
            self.stopping.wait(10)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    worker = Worker()
    done = threading.Event()
    for name in (signal.SIGTERM, signal.SIGINT):
        signal.signal(name, lambda *_: done.set())
    worker.start()
    log.info("worker ready: %s lookups and %s downloads at once",
             config.LOOKUP_WORKERS, config.DOWNLOAD_WORKERS)
    done.wait()
    worker.stop()


if __name__ == "__main__":
    main()
