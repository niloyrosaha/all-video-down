import hashlib
import json
import re
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal

import redis
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse, Response
from pydantic import BaseModel, ConfigDict, Field

from . import broker, config, fetcher, links
from .errors import AppError
from .guard import Guard
from .store import Store


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.store = Store(config.DB_PATH)
    app.state.db = broker.connect_async()
    worker = None
    if config.REDIS_URL == "memory":  # one process does everything on your own computer
        from .worker import Worker
        worker = Worker(getattr(app.state, "tasks", "app.tasks"))
        worker.start()
    yield
    if worker:
        worker.stop()
    await app.state.db.aclose()


app = FastAPI(title="Namao", lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)
app.add_middleware(Guard)

Id = Field(pattern=r"^[A-Za-z0-9_-]{32}$")
ID = re.compile(r"[A-Za-z0-9_-]{32}")


class Body(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class LookupIn(Body):
    url: str = Field(min_length=8, max_length=2000)


class DownloadIn(Body):
    lookup: str = Id
    quality: str = Field(pattern=r"^(best|\d{2,4})$")


class ReportIn(Body):
    kind: Literal["block", "security", "other"] = "block"
    url: str = Field(default="", max_length=2000)
    name: str = Field(min_length=2, max_length=120)
    email: str = Field(max_length=200, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    reason: str = Field(min_length=10, max_length=3000)


def _error(code: str, status: int) -> JSONResponse:
    headers = {"Retry-After": "30"} if status in (429, 503) else None
    return JSONResponse({"error": code}, status_code=status, headers=headers)


@app.exception_handler(AppError)
async def app_error(_: Request, error: AppError):
    return _error(error.code, error.status)


@app.exception_handler(RequestValidationError)
async def invalid(_: Request, __: RequestValidationError):
    return _error("bad_input", 422)


@app.exception_handler(redis.RedisError)
async def queue_down(_: Request, __: redis.RedisError):
    return _error("unavailable", 503)


def visitor(request: Request) -> str:
    address = request.client.host if request.client else ""
    if config.TRUST_PROXY:
        address = request.headers.get("x-real-ip", address)
    return broker.visitor_key(address)


async def check_id(value: str, request: Request) -> str:
    if not ID.fullmatch(value):
        raise AppError("expired")
    await broker.limit(request.app.state.db, "read", visitor(request), config.READS_PER_MINUTE, 100_000)
    return value


async def found_video(request: Request, lookup: str) -> dict:
    record = await broker.read(request.app.state.db, "lookup", lookup, broker.LOOKUPS, config.LOOKUP_TIMEOUT)
    if record["status"] != "ready":
        raise AppError("expired")
    found = json.loads(record["found"])
    if request.app.state.store.is_blocked(found["video"]):
        raise AppError("blocked")
    return found


@app.get("/api/health")
async def health():
    return {"ok": True}


@app.get("/api/ready")
async def ready(request: Request):
    if not await request.app.state.db.exists(broker.WORKER_BEAT):
        raise AppError("unavailable")
    return {"ok": True}


@app.post("/api/lookups", status_code=202)
async def start_lookup(body: LookupIn, request: Request):
    db = request.app.state.db
    platform = links.platform_of(body.url)
    await broker.limit(db, "lookup", visitor(request), config.LOOKUPS_PER_MINUTE, config.LOOKUPS_PER_HOUR)
    await broker.refuse_if_paused(db, platform)
    same = "same:lookup:" + hashlib.sha256(links.tidy(body.url).encode()).hexdigest()
    return {"id": await broker.enqueue(db, broker.LOOKUPS, config.MAX_LOOKUP_QUEUE, "lookup", same,
                                       {"url": body.url}, config.LOOKUP_TTL)}


@app.get("/api/lookups/{item}")
async def lookup_result(item: str, request: Request):
    record = await broker.read(request.app.state.db, "lookup", await check_id(item, request), broker.LOOKUPS, config.LOOKUP_TIMEOUT)
    if record["status"] == "failed":
        raise AppError(record["error"])
    if record["status"] != "ready":
        return {"status": record["status"], "place": record.get("place")}
    found = await found_video(request, item)
    return {"status": "ready", "video": {
        **{k: found[k] for k in ("platform", "title", "author", "duration", "qualities")},
        "picture": f"/api/pictures/{item}" if found["has_picture"] else None}}


@app.get("/api/pictures/{item}")
async def picture(item: str, request: Request):
    data = await request.app.state.db.get(f"picture:{await check_id(item, request)}")
    kind = fetcher.picture_type(data) if data else None
    if not kind:
        raise AppError("expired")
    return Response(data, media_type=kind, headers={"Cache-Control": "private, max-age=600"})


@app.post("/api/downloads", status_code=202)
async def start_download(body: DownloadIn, request: Request):
    db, who = request.app.state.db, visitor(request)
    await broker.limit(db, "download", who, config.DOWNLOADS_PER_MINUTE, config.DOWNLOADS_PER_HOUR)
    found = await found_video(request, body.lookup)
    if body.quality not in {q["id"] for q in found["qualities"]}:
        raise AppError("bad_input")
    await broker.refuse_if_paused(db, found["platform"])
    if await broker.too_many_active(db, who):
        raise AppError("too_many")
    same = f"same:job:{found['video']}:{found.get('album_item') or 0}:{body.quality}"
    item = await broker.enqueue(db, broker.DOWNLOADS, config.MAX_DOWNLOAD_QUEUE, "job", same, {
        "url": found["url"], "quality": body.quality, "video": found["video"],
        "title": found["title"], "progress": 0}, config.FILE_TTL)
    async with db.pipeline(transaction=False) as pipe:
        pipe.sadd(f"active:{who}", item)
        pipe.expire(f"active:{who}", 3600)
        await pipe.execute()
    return {"id": item}


@app.get("/api/downloads/{item}")
async def progress(item: str, request: Request):
    record = await broker.read(request.app.state.db, "job", await check_id(item, request), broker.DOWNLOADS, config.DOWNLOAD_TIMEOUT)
    if record["status"] == "failed":
        raise AppError(record["error"])
    return {"status": record["status"], "progress": int(record["progress"]), "place": record.get("place")}


def file_name(title: str, suffix: str) -> str:
    clean = re.sub(r'[\\/:*?"<>|\x00-\x1f\x7f\u200e\u200f\u202a-\u202e\u2066-\u2069]+', " ", title)
    return (clean[:60].strip(" .") or "video") + suffix


@app.get("/api/files/{item}")
async def file(item: str, request: Request):
    record = await broker.read(request.app.state.db, "job", await check_id(item, request), broker.DOWNLOADS, config.DOWNLOAD_TIMEOUT)
    if request.app.state.store.is_blocked(record["video"]):
        raise AppError("blocked")
    path = Path(record.get("file") or "")
    if record["status"] != "ready" or path.parent != config.FILES_DIR / item or not path.is_file():
        raise AppError("expired")
    return FileResponse(path, filename=file_name(record["title"], path.suffix),
                        media_type="application/octet-stream")


@app.post("/api/reports", status_code=201)
async def report(body: ReportIn, request: Request):
    await broker.limit(request.app.state.db, "report", visitor(request), None, config.REPORTS_PER_HOUR)
    if body.kind == "block" or body.url:
        links.platform_of(body.url)
    return {"id": request.app.state.store.add_report(body.url, body.name, body.email, body.reason, body.kind)}


if config.SITE_DIR:
    from fastapi.staticfiles import StaticFiles
    app.mount("/", StaticFiles(directory=config.SITE_DIR, html=True))
