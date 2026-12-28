"""Checks made before a request reaches any code of ours."""
import json

from . import config

MAX_BODY = 16 * 1024
HEADERS = [
    (b"x-content-type-options", b"nosniff"),
    (b"content-security-policy", b"default-src 'none'; frame-ancestors 'none'; sandbox"),
    (b"cross-origin-resource-policy", b"same-origin"),
    (b"referrer-policy", b"no-referrer"),
]


class Guard:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            if scope["type"] == "lifespan":
                await self.app(scope, receive, send)
            return
        if not scope["path"].startswith("/api/"):
            await self.app(scope, receive, send)  # the website's own files, in local use
            return
        headers = {k: v for k, v in scope["headers"]}

        async def send_safe(message):
            if message["type"] == "http.response.start":
                sent = {k.lower() for k, _ in message["headers"]}
                extra = HEADERS + ([] if b"cache-control" in sent else [(b"cache-control", b"no-store")])
                message = {**message, "headers": [*message["headers"], *extra]}
            await send(message)

        refusal = self._refuse(scope["method"], headers)
        if refusal:
            status, code = refusal
            body = json.dumps({"error": code}).encode()
            await send_safe({"type": "http.response.start", "status": status, "headers": [
                (b"content-type", b"application/json"), (b"content-length", str(len(body)).encode()),
                (b"connection", b"close")]})
            await send({"type": "http.response.body", "body": body})
            return
        await self.app(scope, receive, send_safe)

    @staticmethod
    def _refuse(method: str, headers: dict) -> tuple[int, str] | None:
        if headers.get(b"sec-fetch-site") in (b"cross-site", b"same-site"):
            return 403, "forbidden"
        origin = headers.get(b"origin", b"").decode("latin-1")
        if config.SITE_ORIGIN and origin and origin != config.SITE_ORIGIN:
            return 403, "forbidden"
        if method == "POST":
            # Browsers cannot send this header to another site without permission, which we never give.
            if headers.get(b"x-namao") != b"1" or not headers.get(b"content-type", b"").startswith(b"application/json"):
                return 403, "forbidden"
            length = headers.get(b"content-length", b"")
            if not length.isdigit():
                return 411, "bad_input"
            if int(length) > MAX_BODY:
                return 413, "bad_input"
        elif method not in ("GET", "HEAD"):
            return 405, "forbidden"
        return None
