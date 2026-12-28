# The website turns each code into a sentence. This is the status sent with it.
STATUS = {
    "bad_input": 422, "bad_link": 400, "unsupported_site": 400,
    "not_a_video": 422, "live_video": 422, "too_long": 422, "too_large": 422,
    "private_video": 403, "login_wall": 403, "forbidden": 403,
    "video_missing": 404, "expired": 404,
    "blocked": 451, "too_many": 429, "busy": 503, "paused": 503, "unavailable": 503,
    "platform_unreachable": 502, "platform_changed": 502, "too_slow": 504,
}


class AppError(Exception):
    """A failure the visitor should see."""

    def __init__(self, code: str, status: int | None = None):
        super().__init__(code)
        self.code = code
        self.status = status or STATUS.get(code, 400)
