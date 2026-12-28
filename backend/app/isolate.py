"""Run one task in its own process, with a time limit and a memory limit."""
import importlib
import multiprocessing
import os
import sys
import time

from . import config
from .errors import AppError

# A fork server starts processes in milliseconds. Windows has only "spawn".
_context = multiprocessing.get_context("spawn" if os.name == "nt" else "forkserver")


def prepare(module: str) -> None:
    if os.name != "nt":
        _context.set_forkserver_preload(["yt_dlp.extractor", module])


def _child(pipe, module: str, name: str, args: tuple, wants_progress: bool) -> None:
    if sys.platform == "linux":
        import resource
        limit = config.TASK_MEMORY_MB * 1024 * 1024
        resource.setrlimit(resource.RLIMIT_AS, (limit * 2, limit * 2))
        size = (config.MAX_FILE_MB + 50) * 1024 * 1024
        resource.setrlimit(resource.RLIMIT_FSIZE, (size, size))
        os.setpgid(0, 0)  # so ffmpeg is stopped together with this process
    try:
        task = getattr(importlib.import_module(module), name)
        extra = (lambda percent: pipe.send(("progress", percent)),) if wants_progress else ()
        pipe.send(("done", task(*args, *extra)))
    except AppError as error:
        pipe.send(("failed", error.code))
    except BaseException as error:  # noqa: BLE001 - reported, then the process ends
        print(f"task {name} crashed: {type(error).__name__}", file=sys.stderr, flush=True)
        pipe.send(("failed", "platform_changed"))


def _stop(process) -> None:
    if sys.platform == "linux":
        try:
            os.killpg(process.pid, 9)
        except (ProcessLookupError, PermissionError):
            pass
    if process.is_alive():
        process.kill()
    process.join(5)


def run(module: str, name: str, args: tuple, timeout: float, on_progress=None):
    ours, theirs = _context.Pipe(duplex=False)
    process = _context.Process(target=_child, args=(theirs, module, name, args, on_progress is not None),
                               daemon=True)
    process.start()
    theirs.close()
    deadline = time.monotonic() + timeout
    try:
        while True:
            left = deadline - time.monotonic()
            if left <= 0 or not ours.poll(left):
                raise AppError("too_slow", 504)
            try:
                kind, value = ours.recv()
            except EOFError:  # killed, for example by the memory limit
                raise AppError("platform_changed", 502)
            if kind == "progress":
                on_progress(value)
            elif kind == "done":
                return value
            else:
                raise AppError(value)
    finally:
        _stop(process)
        ours.close()
