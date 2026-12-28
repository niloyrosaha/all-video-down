"""Names and connections for the queue, results and limits kept in Redis."""
import ipaddress
import json
import secrets
import time

import redis
import redis.asyncio

from . import config
from .errors import AppError

LOOKUPS, DOWNLOADS = "queue:lookups", "queue:downloads"
PAUSED, WORKER_BEAT, FILES = "paused", "worker:beat", "files"
_memory_server = None


def _memory():
    global _memory_server
    import fakeredis
    _memory_server = _memory_server or fakeredis.FakeServer()
    return fakeredis, _memory_server


def connect() -> redis.Redis:
    if config.REDIS_URL == "memory":
        fakeredis, server = _memory()
        return fakeredis.FakeRedis(server=server)
    return redis.Redis.from_url(config.REDIS_URL, socket_timeout=15, socket_connect_timeout=3,
                                health_check_interval=30)


def connect_async() -> redis.asyncio.Redis:
    if config.REDIS_URL == "memory":
        fakeredis, server = _memory()
        return fakeredis.FakeAsyncRedis(server=server)
    # In a rush, requests wait a moment for a free connection instead of failing.
    pool = redis.asyncio.BlockingConnectionPool.from_url(
        config.REDIS_URL, max_connections=64, timeout=10, socket_timeout=10, socket_connect_timeout=3)
    return redis.asyncio.Redis.from_pool(pool)


def new_id() -> str:
    return secrets.token_urlsafe(24)


def visitor_key(address: str) -> str:
    """One IPv6 customer holds a whole /64, so count the block, not the address."""
    try:
        ip = ipaddress.ip_address(address)
    except ValueError:
        return "unknown"
    ip = getattr(ip, "ipv4_mapped", None) or ip
    return str(ipaddress.ip_network(f"{ip}/64", strict=False)) if ip.version == 6 else str(ip)


async def limit(db, kind: str, who: str, per_minute: int | None, per_hour: int) -> None:
    now = int(time.time())
    windows = [(60, per_minute)] if per_minute else []
    windows.append((3600, per_hour))
    async with db.pipeline(transaction=False) as pipe:
        for size, _ in windows:
            key = f"limit:{kind}:{size}:{now // size}:{who}"
            pipe.incr(key)
            pipe.expire(key, size)
        counts = (await pipe.execute())[::2]
    if any(count > most for count, (_, most) in zip(counts, windows)):
        raise AppError("too_many")


async def refuse_if_paused(db, platform: str) -> None:
    if any(await db.smismember(PAUSED, ["all", platform])):
        raise AppError("paused")


async def enqueue(db, queue: str, most: int, kind: str, same_key: str, fields: dict, ttl: int) -> str:
    """Add work once: a second request for the same thing gets the first one's id."""
    for _ in range(3):
        known = await db.get(same_key)
        if known and await db.exists(f"{kind}:{known.decode()}"):
            return known.decode()
        if not await db.exists(WORKER_BEAT):
            raise AppError("unavailable")  # nobody would pick it up
        if await db.llen(queue) >= most:
            raise AppError("busy")
        new = new_id()
        if known:
            await db.delete(same_key)
        # Write the record first, so whoever finds the key always finds the record.
        record = f"{kind}:{new}"
        async with db.pipeline(transaction=True) as pipe:
            pipe.hset(record, mapping={"status": "queued", "same": same_key, "since": time.time(), **fields})
            pipe.expire(record, ttl)
            await pipe.execute()
        if await db.set(same_key, new, nx=True, ex=ttl):
            await db.rpush(queue, new)
            return new
        await db.delete(record)
    raise AppError("busy")


async def read(db, kind: str, item: str, queue: str, longest: int) -> dict:
    raw = await db.hgetall(f"{kind}:{item}")
    if not raw:
        raise AppError("expired")
    record = {k.decode(): v.decode() for k, v in raw.items()}
    if record["status"] == "queued":
        place = await db.lpos(queue, item)
        record["place"] = 1 if place is None else place + 1
    elif record["status"] == "working" and time.time() - float(record["since"]) > longest + 30:
        # The worker died while doing this. Let the visitor try again.
        await db.delete(f"{kind}:{item}", record["same"])
        raise AppError("platform_changed")
    return record


async def too_many_active(db, who: str) -> bool:
    key = f"active:{who}"
    members = [m.decode() for m in await db.smembers(key)]
    busy = 0
    for item in members:
        status = await db.hget(f"job:{item}", "status")
        if status in (b"queued", b"working"):
            busy += 1
        else:
            await db.srem(key, item)
    return busy >= config.ACTIVE_PER_VISITOR


def finish(db: redis.Redis, kind: str, item: str, ttl: int, same_ttl: int, **fields) -> None:
    record = f"{kind}:{item}"
    same = db.hget(record, "same")
    with db.pipeline(transaction=True) as pipe:
        pipe.hset(record, mapping=fields)
        pipe.expire(record, ttl)
        if same:
            pipe.expire(same, max(1, same_ttl))
        pipe.execute()


def pack(value) -> str:
    return json.dumps(value, ensure_ascii=False)
