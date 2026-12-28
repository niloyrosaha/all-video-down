# Namao: Architecture

Drivers: NFR-PERF-001 (1,000 users), NFR-SEC-001..008, NFR-REL-001..002, assumption A-2 (one server).

```mermaid
flowchart LR
  V[Visitor] -- HTTPS --> E[edge: Caddy + static site]
  X[Extension] -- opens page --> E
  subgraph front network
    E -- /api --> A[api: FastAPI x2]
  end
  subgraph data network, no internet
    A --> R[(Redis: queue, cache, limits)]
    W[worker] --> R
  end
  A -- reads --> F[(files + reports)]
  W -- writes --> F
  W -- only path to the internet --> P[TikTok, Facebook, Instagram]
```

**Building blocks**
- **edge**: serves the built website as plain files, sets HTTPS and security headers, caps request sizes and times, passes `/api` on.
- **api**: checks input, limits, blocks and pauses; puts work in the queue; hands out finished files. Holds no state, so it runs several processes. Has no internet access.
- **worker**: takes work from two queues (lookups, downloads). Each task runs in its own process with a hard time limit and a guard that refuses non-public addresses.
- **redis**: queue, results, limits, pause switches. Memory only; losing it loses nothing lasting.
- **SQLite**: reports and the block list, the only lasting data.

**Main path:** link → cached result, or queued lookup → page asks for the result → Download → existing file, or queued download → page asks for progress → file.

## Decisions

**ADR-001 The live site is static files, not a Next.js server.** Next.js had eight security fixes in December 2026 alone, mostly in its server. The site has no server-made pages, so it is exported to files. Cost: no server rendering later without changing this.

**ADR-002 Lookups are queued too.** A lookup waits seconds on a platform. Doing it inside the request would tie up the api with 1,000 users. Cost: the page must ask for the result.

**ADR-003 One process per task.** yt-dlp cannot be stopped safely inside a thread, and it reads untrusted data. A process can be killed and dies alone. Cost: slightly slower start.

**ADR-004 Redis over the earlier in-memory queue.** Allows several api processes and survives an api restart. For running on a PC, an in-process stand-in is used, so nothing extra is installed.

**ADR-005 The worker fetches the preview picture.** The visitor's browser never contacts the platforms, the page policy allows only our own images, and the api needs no internet.

**ADR-006 Reports are handled by command line.** No admin page means nothing to break into.

**ADR-007 Caddy at the edge.** Automatic HTTPS and few settings. It has no built-in rate limiter, so limits live in the api. Large network floods must be absorbed in front of the server by a DDoS protection service.

## Threats and answers

| Threat | Answer |
|---|---|
| Tricking the server into reaching internal systems (SSRF) | Address allow-list on every hop, only three extractors, connection guard, network split |
| Flooding | Limits per address, queue caps, size and time caps, static pages, outside DDoS protection |
| Malicious video data | Separate process, no root, read-only disk, only merges known formats, file type checked, always sent as a download |
| Script injection | No HTML from data, strict page policy, no third-party scripts |
| Other sites using our service through visitors | Origin check, custom header, no cross-site permission |
| Guessing other people's files | 192-bit random addresses, 1 hour life |
| Vulnerable dependencies | Weekly automated checks, two small locked lists |
| Limits dodged with IPv6 | Limits apply to the whole /64 block |

## Risks
- **Platforms limiting the server's address is the real ceiling**, not our capacity. Caching reduces it; it cannot be removed.
- Many phones share one address in Bangladesh, so limits are generous per address and strict per queue.
- One server is a single point of failure.
