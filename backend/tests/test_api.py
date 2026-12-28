"""The service as the website sees it, with a stand-in for the platforms."""
import time

import pytest
from fastapi.testclient import TestClient

from app import admin, broker, config, isolate, netguard
from app.errors import AppError
from app.main import app, file_name

LINK = "https://www.tiktok.com/@me/video/7000000000000000000"
OK = {"X-Namao": "1"}


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DATA_DIR", tmp_path)
    monkeypatch.setattr(config, "FILES_DIR", tmp_path / "files")
    monkeypatch.setattr(config, "DB_PATH", tmp_path / "namao.db")
    monkeypatch.setattr(config, "MIN_FREE_DISK_MB", 1)
    monkeypatch.setattr(config, "LOOKUP_WORKERS", 2)
    monkeypatch.setattr(config, "DOWNLOAD_WORKERS", 2)
    monkeypatch.setattr(broker, "_memory_server", None)
    app.state.tasks = "tests.standin"
    with TestClient(app, headers=OK) as c:
        yield c


def wait(client, path):
    for _ in range(300):
        response = client.get(path)
        if response.status_code != 200 or response.json()["status"] == "ready":
            return response
        time.sleep(0.03)
    raise AssertionError("never finished")


def look(client, link=LINK):
    response = client.post("/api/lookups", json={"url": link})
    assert response.status_code == 202, response.text
    item = response.json()["id"]
    return item, wait(client, f"/api/lookups/{item}")


def begin(client, lookup, **extra):
    return client.post("/api/downloads", json={
        "lookup": lookup, "quality": "720", **extra})


# FR-LINK-004, FR-DL-002, FR-DL-003
def test_link_to_file(client):
    lookup, result = look(client)
    video = result.json()["video"]
    assert video["platform"] == "tiktok" and [q["id"] for q in video["qualities"]] == ["720", "360"]
    assert client.get(video["picture"]).headers["content-type"] == "image/jpeg"
    job = begin(client, lookup).json()["id"]
    assert wait(client, f"/api/downloads/{job}").json()["progress"] == 100
    response = client.get(f"/api/files/{job}")
    assert response.content.startswith(b"\0\0\0\x18ftyp")
    assert response.headers["content-disposition"].startswith("attachment")
    assert response.headers["x-content-type-options"] == "nosniff"


# FR-LINK-006, FR-DL-004
def test_same_work_is_done_once(client):
    first, _ = look(client)
    again = client.post("/api/lookups", json={"url": LINK + "?share=abc"}).json()["id"]
    assert again == first
    assert begin(client, first).json()["id"] == begin(client, first).json()["id"]
    assert begin(client, first, quality="360").json()["id"] != begin(client, first).json()["id"]


# FR-LINK-005, FR-DL-006
def test_reasons_reach_the_visitor(client):
    _, result = look(client, "https://www.tiktok.com/@me/video/private1")
    assert (result.status_code, result.json()["error"]) == (403, "private_video")
    lookup, _ = look(client, "https://www.tiktok.com/@me/video/toolarge2")
    job = begin(client, lookup).json()["id"]
    assert wait(client, f"/api/downloads/{job}").json()["error"] == "too_large"
    assert not (config.FILES_DIR / job).exists()


# FR-DL-002
def test_quality_is_checked(client):
    lookup, _ = look(client)
    assert begin(client, lookup, quality="1080").json()["error"] == "bad_input"
    assert begin(client, "A" * 32).json()["error"] == "expired"


# FR-DL-005
def test_files_leave_after_an_hour(client):
    lookup, _ = look(client)
    job = begin(client, lookup).json()["id"]
    wait(client, f"/api/downloads/{job}")
    from app.worker import Worker
    keeper, db = Worker("tests.standin"), broker.connect()
    keeper.sweep(db)
    assert (config.FILES_DIR / job).exists()
    keeper.sweep(db, time.time() + config.FILE_TTL + 1)
    assert not (config.FILES_DIR / job).exists()
    assert client.get(f"/api/files/{job}").json()["error"] == "expired"


# FR-REP-001, FR-REP-002, FR-OPS-001
def test_report_and_block(client, capsys, monkeypatch):
    lookup, _ = look(client)
    job = begin(client, lookup).json()["id"]
    wait(client, f"/api/downloads/{job}")
    body = {"url": LINK, "name": "Owner", "email": "me@example.com", "reason": "This is my \x1b[2J video."}
    number = client.post("/api/reports", json=body).json()["id"]
    admin.main(["reports"])
    assert "\x1b" not in capsys.readouterr().out
    monkeypatch.setattr(admin.links, "resolve", lambda url: url)
    monkeypatch.setattr(admin.fetcher, "lookup", lambda url: {"extractor": "TikTok", "id": "7000000000000000000"})
    assert admin.main(["accept", str(number)]) == 0
    assert client.get(f"/api/files/{job}").status_code == 451
    assert client.get(f"/api/lookups/{lookup}").status_code == 451
    assert begin(client, lookup).status_code == 451
    assert client.app.state.store.reports() == []


# NFR-PRIV-002
def test_old_reports_are_forgotten(client):
    store = client.app.state.store
    store.close_report(store.add_report(LINK, "Owner", "a@b.co", "This is mine"))
    assert store.forget_old_reports(1) == 0
    assert store.forget_old_reports(-1) == 1


# FR-OPS-002, FR-OPS-003
def test_pause_and_status(client, capsys):
    admin.main(["pause", "tiktok"])
    assert client.post("/api/lookups", json={"url": LINK}).json()["error"] == "paused"
    admin.main(["status"])
    assert "tiktok" in capsys.readouterr().out
    admin.main(["resume", "tiktok"])
    assert client.post("/api/lookups", json={"url": LINK}).status_code == 202


# NFR-SEC-002
def test_limits(client, monkeypatch):
    monkeypatch.setattr(config, "LOOKUPS_PER_MINUTE", 3)
    codes = [client.post("/api/lookups", json={"url": LINK}).status_code for _ in range(5)]
    assert codes.count(202) >= 3 and 429 in codes


def test_active_work_per_visitor(client, monkeypatch):
    monkeypatch.setattr(config, "ACTIVE_PER_VISITOR", 1)
    slow, _ = look(client, "https://www.tiktok.com/@me/video/slow1")
    other, _ = look(client, "https://www.tiktok.com/@me/video/5")
    assert begin(client, slow).status_code == 202
    assert begin(client, other).status_code == 429


def test_visitor_address(client, monkeypatch):
    assert broker.visitor_key("2001:db8:1:2::1") == broker.visitor_key("2001:db8:1:2:ffff::9")
    assert broker.visitor_key("::ffff:1.2.3.4") == "1.2.3.4"
    monkeypatch.setattr(config, "LOOKUPS_PER_MINUTE", 1)
    # Without our edge in front, a made-up header must not give a fresh allowance.
    codes = [client.post("/api/lookups", json={"url": LINK}, headers={
        "X-Real-IP": f"9.9.9.{n}", "X-Forwarded-For": f"9.9.9.{n}"}).status_code for n in range(3)]
    assert 429 in codes


# NFR-SCAL-001
def test_full_queue_answers_busy(client, monkeypatch):
    monkeypatch.setattr(config, "MAX_LOOKUP_QUEUE", 0)
    response = client.post("/api/lookups", json={"url": LINK})
    assert response.status_code == 503 and response.headers["retry-after"]


# NFR-REL-002
def test_no_worker_is_said_at_once(client):
    db = broker.connect()
    time.sleep(1)  # the worker signals once at the start, then every 10 seconds
    db.delete(broker.WORKER_BEAT)
    assert client.post("/api/lookups", json={"url": LINK}).json()["error"] == "unavailable"


# NFR-SEC-004
def test_other_sites_are_refused(client, monkeypatch):
    post = lambda headers: client.post("/api/lookups", json={"url": LINK}, headers=headers).status_code
    assert post({"X-Namao": "0"}) == 403
    assert post({"Sec-Fetch-Site": "cross-site"}) == 403
    monkeypatch.setattr(config, "SITE_ORIGIN", "https://namao.example")
    assert post({"Origin": "https://evil.example"}) == 403
    assert post({"Origin": "https://namao.example"}) == 202
    assert client.options("/api/lookups").status_code == 405


def test_odd_requests(client):
    big = client.post("/api/reports", content=b"{" + b" " * 20000, headers={"Content-Type": "application/json"})
    assert big.status_code == 413
    assert client.post("/api/lookups", content=b"url=x", headers={"Content-Type": "text/plain"}).status_code == 403
    assert client.post("/api/lookups", json={"url": LINK, "admin": True}).status_code == 422
    chunked = client.post("/api/lookups", content=iter([b"{}"]), headers={"Content-Type": "application/json"})
    assert chunked.status_code == 411


# NFR-SEC-008
def test_addresses_cannot_be_guessed_or_bent(client):
    assert len(broker.new_id()) == 32
    for bad in ("..%2f..%2fnamao.db", "A" * 31, "*" * 32, "A" * 32):
        assert client.get(f"/api/files/{bad}").status_code == 404


def test_file_names():
    assert file_name("আমার শাড়ি / নতুন?", ".mp4") == "আমার শাড়ি   নতুন.mp4"
    assert file_name("../../etc/passwd", ".mp4") == "etc passwd.mp4"
    assert file_name("a\u202egpj.exe\r\nX: 1", ".mp4") == "a gpj.exe X  1.mp4"
    assert file_name("...", ".mp4") == "video.mp4"


# NFR-REL-001
def test_hung_and_crashed_tasks_are_stopped():
    started = time.monotonic()
    with pytest.raises(AppError) as error:
        isolate.run("tests.standin", "lookup", ("hang",), 1.5)
    assert error.value.code == "too_slow" and time.monotonic() - started < 8
    with pytest.raises(AppError) as error:
        isolate.run("tests.standin", "lookup", ("crash",), 10)
    assert error.value.code == "platform_changed"


# NFR-REL-002
def test_work_lost_by_a_dead_worker_is_released(client):
    db = broker.connect()
    db.hset("job:" + "B" * 32, mapping={"status": "working", "same": "same:x", "progress": 5, "video": "tiktok:1",
                                        "since": time.time() - config.DOWNLOAD_TIMEOUT - 60})
    assert client.get("/api/downloads/" + "B" * 32).json()["error"] == "platform_changed"
    assert not db.exists("job:" + "B" * 32)


# NFR-SEC-001
def test_connections_inside_our_network_are_refused():
    for address in ("127.0.0.1", "10.0.0.5", "172.17.0.1", "192.168.1.1", "169.254.169.254", "0.0.0.0",
                    "::1", "fe80::1%eth0", "fd00::1", "::ffff:10.0.0.1", "100.64.0.1", "224.0.0.1"):
        assert not netguard.is_public(address), address
    assert netguard.is_public("157.240.1.1") and netguard.is_public("2a03:2880::1")
    assert "not public" in isolate.run("tests.standin", "reach_inside", (), 20)
