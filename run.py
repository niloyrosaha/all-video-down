"""Set up and start Namao on this computer.

    py run.py          Windows
    python3 run.py     Mac or Linux

The first run installs everything and takes a few minutes. Stop with Ctrl+C.
Add a word to do something else:
    py run.py live     while changing the site: edits show up by themselves
    py run.py test     run the server tests
"""
import os
import shutil
import socket
import subprocess
import sys
import time
import urllib.request
import venv
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BACKEND, WEB = ROOT / "backend", ROOT / "web"
WINDOWS = os.name == "nt"
# Files of the first version that nothing uses any more.
OLD = ["Caddyfile", "backend/app/jobs.py", "backend/app/limits.py", "web/Dockerfile", "web/.dockerignore",
       "web/app/Shell.tsx", "web/app/api.ts", "web/app/text.ts", "web/app/stores.ts"]
PYTHON = BACKEND / ".venv" / ("Scripts/python.exe" if WINDOWS else "bin/python")
SITE = "http://localhost:3000"


def check_tools() -> None:
    problems = []
    if sys.version_info < (3, 11):
        problems.append("Python 3.11 or newer: https://www.python.org/downloads/")
    if not shutil.which("node") or not shutil.which("npm"):
        problems.append("Node.js 22: https://nodejs.org")
    if not shutil.which("ffmpeg"):
        problems.append("ffmpeg: on Windows run  winget install Gyan.FFmpeg  and open a new terminal")
    if problems:
        sys.exit("Please install these first:\n  - " + "\n  - ".join(problems))


def check_port(port: int) -> None:
    with socket.socket() as probe:
        if probe.connect_ex(("127.0.0.1", port)) == 0:
            sys.exit(f"Port {port} is in use. Is Namao already running? Close it and try again.")


def install() -> None:
    if not PYTHON.exists():
        print("Setting up the server...")
        venv.create(BACKEND / ".venv", with_pip=True)
    # Runs every time so yt-dlp stays current; it is quick when nothing changed.
    update = subprocess.run([PYTHON, "-m", "pip", "install", "-q", "--disable-pip-version-check", "--upgrade",
                             "-r", "requirements-dev.txt"], cwd=BACKEND)
    if update.returncode:
        ready = subprocess.run([PYTHON, "-c", "import fastapi, uvicorn, redis, fakeredis, httpx, yt_dlp"],
                               capture_output=True)
        if ready.returncode:
            sys.exit("Could not install what the server needs. Check your internet and try again.")
        print("Could not check for updates, so Namao starts with what is already installed.")


def install_site() -> None:
    installed = WEB / "node_modules" / ".package-lock.json"
    if not installed.exists() or installed.stat().st_mtime < (WEB / "package-lock.json").stat().st_mtime:
        print("Setting up the website...")
        subprocess.run([shutil.which("npm"), "ci", "--ignore-scripts", "--no-fund", "--no-audit"], cwd=WEB, check=True)


def build_site() -> None:
    """Build the website when it has never been built or its files changed."""
    page = WEB / "out" / "index.html"
    parts = [WEB / name for name in ("app", "components", "lib", "public", "scripts")]
    sources = [f for part in parts for f in part.rglob("*") if f.is_file()]
    sources += [WEB / "extension-site.txt", WEB / "package-lock.json", WEB / "next.config.mjs"]
    if page.exists() and page.stat().st_mtime > max(f.stat().st_mtime for f in sources if f.exists()):
        return
    install_site()
    print("Building the website...")
    subprocess.run([shutil.which("npm"), "run", "build"], cwd=WEB, check=True)


def wait_for(url: str, process: subprocess.Popen) -> None:
    for _ in range(120):
        if process.poll() is not None:
            sys.exit("It stopped while starting. The reason is in the messages above.")
        try:
            urllib.request.urlopen(url, timeout=5).close()
            return
        except OSError:
            time.sleep(0.5)
    sys.exit(f"{url} did not start in time.")


def main() -> None:
    check_tools()
    for name in OLD:
        (ROOT / name).unlink(missing_ok=True)
    if sys.argv[1:] == ["test"]:
        install()
        sys.exit(subprocess.run([PYTHON, "-m", "pytest", "-q"], cwd=BACKEND).returncode)
    live = sys.argv[1:] == ["live"]
    check_port(3000)
    if live:
        check_port(8000)
    install()
    install_site() if live else build_site()
    settings = {**os.environ, "REDIS_URL": "memory", "NETWORK_GUARD": "0",
                "LOOKUP_WORKERS": "2", "DOWNLOAD_WORKERS": "2"}
    server = [PYTHON, "-m", "uvicorn", "app.main:app", "--no-access-log"]
    if live:  # two programs that each watch their own files
        commands = [([*server, "--port", "8000", "--reload", "--reload-dir", "app"], BACKEND, "http://127.0.0.1:8000/api/health"),
                    ([shutil.which("node"), str(WEB / "node_modules/next/dist/bin/next"), "dev", "-p", "3000"], WEB, SITE)]
    else:
        settings["SITE_DIR"] = str(WEB / "out")
        commands = [([*server, "--port", "3000"], BACKEND, SITE + "/api/health")]
    running = []
    try:
        for command, folder, address in commands:
            running.append(subprocess.Popen(command, cwd=folder, env=settings))
            wait_for(address, running[-1])
        print(f"\nNamao is running at {SITE}  (Ctrl+C to stop)")
        print("Live mode: save a file and the page updates by itself.\n" if live else "")
        webbrowser.open(SITE)
        while all(process.poll() is None for process in running):
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nStopping...")
    finally:
        for process in running:
            process.terminate()


if __name__ == "__main__":
    main()
