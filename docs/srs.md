# Namao: Software Requirements Specification

Version 1.1 · 28 Dec 2026 · Status: finalized · Requirement syntax: EARS

The owner asked for no questions, so every decision they did not state is listed in 2.4 as an assumption they can change.

## 1. Introduction

**1.1 Purpose.** Namao saves public TikTok, Facebook and Instagram videos that the visitor owns or may keep. It is meant to earn money: a free downloader brings visitors, and paid creator tools follow.

**1.2 Scope.** In: the website, the download service, the browser extension that opens the site, and running it on one server. Out of version 1: accounts, payments, captions, resizing, YouTube, Threads, WhatsApp, private videos.

**1.3 Goals.** Launchable on one server; 1,000 people using it at once without breaking; no attack surface that is not needed.

## 2. Overall description

**2.1 Surfaces.** Public website (WEB), browser extension (EXT), command line for the operator (OPS).

**2.2 Product decisions**
- Plain downloader (rejected as the whole product: hard to earn from, and AdSense does not allow it) against a downloader plus paid creator tools (chosen).
- Own domain, hosting and accounts, separate from trivoradev.com.

**2.3 User classes**
- **Creator**: saves their own posts, mostly on a phone, often on slow or shared mobile internet.
- **Rights owner**: wants a video of theirs blocked.
- **Operator**: Trivora Dev; watches the service and handles reports.
- **Attacker**: tries to overload it, reach internal systems, or misuse it as a free proxy.

**2.4 Assumptions (change these if wrong)**
- A-1 The name stays "Namao" and the site is English only.
- A-2 Launch is on one Linux server with 4 CPU cores and 8 GB memory.
- A-3 "1,000 users" means 1,000 people on the site in the same minutes, not 1,000 downloads running at the same instant. Downloads queue.
- A-4 Store pages do not exist yet, so store buttons say "coming soon" until the owner adds the links.
- A-5 No analytics or ads in version 1.

**2.5 Constraints.** Platform terms generally ban automated downloading, and platforms limit requests from one address. No logins, cookies, copy-protection bypass or watermark removal. Get legal advice before taking payments.

## 3. Functional requirements

| ID | Requirement | Priority |
|---|---|---|
| FR-LINK-001 | When a visitor submits a link, the system shall accept only TikTok, Facebook and Instagram addresses. | Must |
| FR-LINK-002 | When the submitted text contains a sentence around a link, the site shall use the link. | Should |
| FR-LINK-003 | When a link is a short share link, the system shall follow it only through accepted addresses. | Must |
| FR-LINK-004 | When a link is accepted, the system shall show the title, author, length, picture and quality choices. | Must |
| FR-LINK-005 | If the video is private, needs a login, is live, is missing or is over 30 minutes, then the system shall say so and stop. | Must |
| FR-LINK-006 | When the same link was looked up in the last 10 minutes, the system shall reuse that result. | Must |
| FR-DL-001 | The site shall state next to the Download button that only videos the visitor owns or may save are allowed. (Changed 28 Dec 2026: was a required tick box; the owner removed it.) | Must |
| FR-DL-002 | When a download is accepted, the system shall queue it and show the place in line and the progress. | Must |
| FR-DL-003 | When a file is ready, the system shall offer it as a download with a readable name. | Must |
| FR-DL-004 | When the same video and quality is already prepared, the system shall reuse that file. | Must |
| FR-DL-005 | When a file is 1 hour old, the system shall delete it. | Must |
| FR-DL-006 | If a download fails, then the system shall give the reason in plain words. | Must |
| FR-REP-001 | When someone sends a report, the system shall save it and give a number. | Must |
| FR-REP-002 | Where a video is blocked, the system shall refuse lookup, download and saved files for it. | Must |
| FR-EXT-001 | When the extension button is clicked on a video page, it shall open Namao with that link and send nothing else. | Must |
| FR-EXT-002 | If the page is not a single supported video, then the extension shall explain what to do. | Must |
| FR-EXT-003 | The site shall show the extension with a button for each browser store. | Must |
| FR-EXT-004 | While a store link is not set, the site shall mark that store "coming soon" and offer manual installation. | Must |
| FR-INFO-001 | The site shall have pages for terms, privacy, reporting and saving your own private videos. | Must |
| FR-OPS-001 | The operator shall be able to list, accept and reject reports from the command line. | Must |
| FR-OPS-002 | When the operator pauses the service or one platform, the system shall refuse new work for it and say so. | Must |
| FR-OPS-003 | When the operator asks for status, the system shall show queues, workers, disk and paused platforms. | Should |

## 4. Non-functional requirements

| ID | Requirement |
|---|---|
| NFR-PERF-001 | With 1,000 simulated users active together, at least 99% of page and status requests shall succeed, with the 95th percentile under 1 second on the server itself. |
| NFR-PERF-002 | The home page shall load under 250 KB of compressed code, style and fonts. |
| NFR-SCAL-001 | When queues are full, the system shall answer "busy" at once and stay responsive. |
| NFR-REL-001 | If a download process hangs or crashes, then the system shall stop it within its time limit and keep serving others. |
| NFR-REL-002 | If the cache or a worker stops, then the system shall answer with a clear error and recover without manual repair. |
| NFR-SEC-001 | Every address the downloader connects to shall be a public internet address. |
| NFR-SEC-002 | Each visitor address shall have limits per minute, per hour and on work in progress. |
| NFR-SEC-003 | The site shall run only its own scripts, enforced by the browser (content security policy), and cannot be framed. |
| NFR-SEC-004 | Requests sent by other websites shall be refused. |
| NFR-SEC-005 | Containers shall run without root, with a read-only disk and no extra privileges. Only the worker may reach the internet. |
| NFR-SEC-006 | No admin page shall exist on the public site. |
| NFR-SEC-007 | Dependencies shall have no known high-severity vulnerability at release, checked by a tool. |
| NFR-SEC-008 | File and job addresses shall be unguessable (at least 128 bits). |
| NFR-PRIV-001 | Visitor addresses shall be kept in memory for at most 1 hour and never logged with links. |
| NFR-PRIV-002 | Closed reports shall be deleted after 90 days. |
| NFR-ACC-001 | Text shall meet WCAG 2.2 AA contrast; every control shall work by keyboard and be at least 44 px tall on phones. |
| NFR-ACC-002 | While the visitor prefers reduced motion, the site shall not animate. |
| NFR-COMP-001 | The site shall work from 360 px wide, in current Chrome, Edge, Firefox and Safari. |

## 5. External interfaces
TikTok, Facebook and Instagram public pages through yt-dlp; browser stores (links only); HTTPS and DNS for the owner's domain.
