# Namao: UX foundations

Source mode: extract from images (two references the owner supplied: dark SaaS and crypto landing pages). Taken: near-black navy ground, one lime accent, glowing wave, bordered cards with small product scenes. Not taken: their names, logos, customer claims and numbers. Values live in `design.md` and `tokens.json`.

**Personas** come from SRS 2.3. **Accessibility bar:** NFR-ACC-001, NFR-ACC-002.

```mermaid
flowchart TD
  H[Home: the tool, how it works, extension, safety, questions] --> X[Extension] & O[Your own videos] & R[Report] & T[Terms] & P[Privacy]
```

| Screen | Job | Realizes |
|---|---|---|
| SCR-WEB-001 Home | Save a video; understand it | UC-001, UC-002 |
| SCR-WEB-002 Extension | Get it for my browser | UC-003 |
| SCR-WEB-003 Your own videos | Save my private posts safely | UC-001 (2a) |
| SCR-WEB-004 Report | Ask for a block | UC-004 |
| SCR-WEB-005 Terms | Rules | |
| SCR-WEB-006 Privacy | What is kept | |
| SCR-WEB-007 Not found | Get back | |
| SCR-EXT-001 Extension help | Open a video first | UC-002 (2a) |

**Rules:** the tool is the hero, usable before any scrolling on a phone. Every claim on the site is true today: no invented users, ratings or logos.
