"""Takedown reports and the block list, in SQLite."""
import sqlite3
import time
from contextlib import contextmanager
from pathlib import Path


class Store:
    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.path = path
        with self._open() as db:
            db.execute("PRAGMA journal_mode=WAL")
            db.execute("CREATE TABLE IF NOT EXISTS blocked (video TEXT PRIMARY KEY, added REAL)")
            db.execute("""CREATE TABLE IF NOT EXISTS reports (
                id INTEGER PRIMARY KEY, url TEXT, name TEXT, email TEXT,
                reason TEXT, kind TEXT, status TEXT DEFAULT 'open', added REAL)""")
            if "kind" not in {row[1] for row in db.execute("PRAGMA table_info(reports)")}:
                db.execute("ALTER TABLE reports ADD COLUMN kind TEXT")

    @contextmanager
    def _open(self):
        db = sqlite3.connect(self.path, timeout=10)
        try:
            with db:
                yield db
        finally:
            db.close()

    def is_blocked(self, video: str) -> bool:
        with self._open() as db:
            return db.execute("SELECT 1 FROM blocked WHERE video=?", (video,)).fetchone() is not None

    def block(self, video: str) -> None:
        with self._open() as db:
            db.execute("INSERT OR IGNORE INTO blocked VALUES (?,?)", (video, time.time()))

    def unblock(self, video: str) -> None:
        with self._open() as db:
            db.execute("DELETE FROM blocked WHERE video=?", (video,))

    def add_report(self, url: str, name: str, email: str, reason: str, kind: str = "block") -> int:
        with self._open() as db:
            return db.execute(
                "INSERT INTO reports (url,name,email,reason,kind,added) VALUES (?,?,?,?,?,?)",
                (url, name, email, reason, kind, time.time())).lastrowid

    def reports(self, status: str = "open") -> list[tuple]:
        with self._open() as db:
            return db.execute(
                "SELECT id,url,name,email,kind,reason FROM reports WHERE status=?", (status,)).fetchall()

    def close_report(self, report_id: int) -> str | None:
        with self._open() as db:
            row = db.execute("SELECT url FROM reports WHERE id=?", (report_id,)).fetchone()
            db.execute("UPDATE reports SET status='closed' WHERE id=?", (report_id,))
            return row[0] if row else None

    def forget_old_reports(self, days: int) -> int:
        with self._open() as db:
            return db.execute("DELETE FROM reports WHERE status='closed' AND added < ?",
                              (time.time() - days * 86400,)).rowcount
