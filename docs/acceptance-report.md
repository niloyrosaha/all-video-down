# Namao: Acceptance report

27 Dec 2026. The same assistant built and checked this, so it is not an independent audit.

**Verdict: accepted for a trial launch, with the open items below.** Do not advertise it until real links have been tested.

## What was measured
All runs used a stand-in for TikTok, Facebook and Instagram, because the test machine cannot reach them.

- **Load run** (Caddy, 2 api processes, worker, Redis and the 1,000 simulated people all on one 2-core machine; lookups made to take 1.5 s and downloads 3 s): 1,000 people arrived within 30 s and sent 53,029 requests. **All 1,000 saved their file; no errors.** 95% of page requests finished under 0.33 s and status checks under 0.62 s; submitting under 0.84 s. The wait from link to file was 40 s in the middle and 192 s at worst, because downloads queue. The first run failed for about 250 people; the Redis connection pool was the cause and was fixed.
- **Attack run:** internal and look-alike addresses, other sites' requests, faked visitor addresses, oversized and chunked bodies, path escapes, unusual methods, SQL and script text in reports: all refused or stored harmlessly. 600 slow connections did not slow the site and were dropped within 12 s.
- **Stop run:** with the worker, Redis or api killed, pages stayed up and requests got a clear error; all worked again after restart.
- **Browser run** (Chromium): full path on phone and desktop, keyboard only, injected script blocked, extension opens the site with the video found. Axe found no accessibility problems.
- **Tests:** 46 pass. pip-audit and npm audit: no known vulnerabilities. Home page: 165 KB compressed.

## Open items
1. **Real links are untested.** This decides whether the product works.
2. The containers were checked but not run; there was no Docker here. First launch is their first run.
3. The video sites may limit the server's address when many people use it. No code can promise against that.
4. Large network floods need a DDoS protection service in front of the server.
5. Not tried in Firefox or Safari.
6. No one has reviewed the legal side.
