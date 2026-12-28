# Namao

Saves public TikTok, Facebook and Instagram videos that the visitor owns or may keep. "Namao" is a placeholder name.

## Run it on your computer

1. Install [Python 3.11+](https://www.python.org/downloads/), [Node.js 22](https://nodejs.org) and ffmpeg (`winget install Gyan.FFmpeg` on Windows). Open a new terminal afterwards.
2. Open a terminal in this folder, the one with `run.py` in it.
3. Run `py run.py` (on Mac or Linux: `python3 run.py`).

The first run takes a few minutes. The site opens at http://localhost:3000. Stop it with Ctrl+C. `py run.py test` runs the server tests.

While you are changing the site, use `py run.py live` instead. Saved edits show up in the browser by themselves.

## Where things are

| Folder | What |
|---|---|
| `web` | The website. Text and pages in `app`, parts in `components`, store links in `lib/site.ts` |
| `backend` | The download service: `main.py` (requests), `worker.py` (work), `fetcher.py` (the video sites), `config.py` (limits) |
| `edge` | The live web server: HTTPS and security headers |
| `docs` | Requirements, architecture, design system, plan, test results |
| `loadtest` | The 1,000-person test |

- To put it online, follow [LAUNCH.md](LAUNCH.md).
- The browser extension is in the separate `extension` folder next to this one.
- What was tested and what is still open: [docs/acceptance-report.md](docs/acceptance-report.md).
