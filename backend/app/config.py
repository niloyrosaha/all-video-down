import os
from pathlib import Path


def _int(name: str, default: int) -> int:
    return int(os.environ.get(name, default))


DATA_DIR = Path(os.environ.get("DATA_DIR", "./data")).resolve()
FILES_DIR = DATA_DIR / "files"
DB_PATH = DATA_DIR / "namao.db"
# "memory" keeps the queue inside this process, for running on your own computer.
REDIS_URL = os.environ.get("REDIS_URL", "memory")

FILE_TTL = _int("FILE_TTL_SECONDS", 3600)
LOOKUP_TTL = _int("LOOKUP_TTL_SECONDS", 600)
MAX_FILE_MB = _int("MAX_FILE_MB", 300)
MAX_DURATION = _int("MAX_DURATION_SECONDS", 1800)
MIN_FREE_DISK_MB = _int("MIN_FREE_DISK_MB", 2048)
REPORT_KEEP_DAYS = _int("REPORT_KEEP_DAYS", 90)

LOOKUP_WORKERS = _int("LOOKUP_WORKERS", 12)
DOWNLOAD_WORKERS = _int("DOWNLOAD_WORKERS", 8)
LOOKUP_TIMEOUT = _int("LOOKUP_TIMEOUT_SECONDS", 45)
DOWNLOAD_TIMEOUT = _int("DOWNLOAD_TIMEOUT_SECONDS", 600)
TASK_MEMORY_MB = _int("TASK_MEMORY_MB", 1024)
MAX_LOOKUP_QUEUE = _int("MAX_LOOKUP_QUEUE", 1000)
MAX_DOWNLOAD_QUEUE = _int("MAX_DOWNLOAD_QUEUE", 600)

# Many phones share one address on mobile networks, so these are generous.
LOOKUPS_PER_MINUTE = _int("LOOKUPS_PER_MINUTE", 20)
LOOKUPS_PER_HOUR = _int("LOOKUPS_PER_HOUR", 200)
DOWNLOADS_PER_MINUTE = _int("DOWNLOADS_PER_MINUTE", 10)
DOWNLOADS_PER_HOUR = _int("DOWNLOADS_PER_HOUR", 60)
READS_PER_MINUTE = _int("READS_PER_MINUTE", 3000)
REPORTS_PER_HOUR = _int("REPORTS_PER_HOUR", 5)
ACTIVE_PER_VISITOR = _int("ACTIVE_PER_VISITOR", 6)

# Refuse non-public addresses. Off only on your own computer, where a VPN or proxy may use them.
NETWORK_GUARD = os.environ.get("NETWORK_GUARD", "1") != "0"
# Turn on only behind the bundled edge server, which sets X-Real-IP itself.
TRUST_PROXY = os.environ.get("TRUST_PROXY", "0") == "1"
# The site's own address, such as https://example.com. Empty accepts any, for local use.
SITE_ORIGIN = os.environ.get("SITE_ORIGIN", "").rstrip("/")
# Set to the built website to serve it from here too, for local use. The live site uses the edge server.
SITE_DIR = os.environ.get("SITE_DIR", "")
