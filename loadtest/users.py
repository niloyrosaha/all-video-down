"""Act like many people using the site at once. Needs: pip install aiohttp

Run it only against your own test copy with the stand-in worker, never the live
site: it would send real requests to the video sites.

    python loadtest/users.py http://localhost:8080 1000
"""
import asyncio
import random
import re
import sys
import time
from collections import Counter

import aiohttp

SITE, USERS = sys.argv[1], int(sys.argv[2])
ARRIVE = 30  # seconds over which everyone shows up
times: dict[str, list[float]] = {}
results, problems = Counter(), Counter()


async def ask(session, who, kind, method, path, **kwargs):
    started = time.perf_counter()
    try:
        async with session.request(method, SITE + path, headers={"X-Namao": "1", "X-Forwarded-For": who}, **kwargs) as r:
            body = await r.read()
            times.setdefault(kind, []).append(time.perf_counter() - started)
            data = await r.json(content_type=None) if "json" in r.headers.get("content-type", "") else body
            return r.status, data
    except (aiohttp.ClientError, asyncio.TimeoutError) as error:
        problems[f"{kind}: {type(error).__name__}"] += 1
        return 0, {}


async def until(session, who, path):
    while True:
        status, data = await ask(session, who, "status", "GET", path)
        if status != 200 or data["status"] == "ready":
            return status, data
        await asyncio.sleep(1.5)


async def person(session, number):
    who = f"11.{number >> 16 & 255}.{number >> 8 & 255}.{number & 255}"
    await asyncio.sleep(random.random() * ARRIVE)
    status, page = await ask(session, who, "page", "GET", "/")
    if status == 200:
        for asset in re.findall(rb'(?:src|href)="(/_next/[^"]+)"', page)[:12]:
            await ask(session, who, "asset", "GET", asset.decode())
    # Half the people paste one of 40 popular videos, the rest their own.
    video = random.randrange(40) if random.random() < 0.5 else 1000 + number
    begun = time.perf_counter()
    for path, body in (("lookups", {"url": f"https://www.tiktok.com/@a/video/{video}"}), ("downloads", None)):
        body = body or {"lookup": item, "quality": "720"}
        while True:
            status, data = await ask(session, who, "submit", "POST", f"/api/{path}", json=body)
            if status != 503:
                break
            results["asked to wait"] += 1
            await asyncio.sleep(10)
        if status != 202:
            results[f"{path} {status} {data.get('error') if isinstance(data, dict) else ''}"] += 1
            return
        item = data["id"]
        status, data = await until(session, who, f"/api/{path}/{item}")
        if status != 200:
            results[f"{path} result {status}"] += 1
            return
    status, data = await ask(session, who, "file", "GET", f"/api/files/{item}")
    results["saved the file" if status == 200 and len(data) > 1000 else f"file {status}"] += 1
    times.setdefault("link to file", []).append(time.perf_counter() - begun)


async def main():
    connector = aiohttp.TCPConnector(limit=0)
    started = time.perf_counter()
    async with aiohttp.ClientSession(connector=connector, timeout=aiohttp.ClientTimeout(total=60)) as session:
        await asyncio.gather(*(person(session, n) for n in range(USERS)))
    total = sum(len(v) for k, v in times.items() if k != "link to file")
    print(f"{USERS} people, {total} requests, {time.perf_counter() - started:.0f} s")
    for kind, values in times.items():
        values.sort()
        print(f"{kind:13} {len(values):6}  middle {values[len(values) // 2]:7.3f} s   95% under {values[int(len(values) * .95)]:7.3f} s   slowest {values[-1]:7.3f} s")
    print("results: ", dict(results))
    print("problems:", dict(problems) or "none")


asyncio.run(main())
