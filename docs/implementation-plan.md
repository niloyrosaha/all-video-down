# Namao: Implementation plan

Walking skeleton: already running (site → api → download → file). This plan hardens and redesigns it.

| ID | Slice | FRs / NFRs | Screens | Depends on |
|---|---|---|---|---|
| FEAT-001 | Queued lookups and downloads on Redis, one process per task | FR-LINK-003..006, FR-DL-002..006, NFR-REL-*, NFR-SCAL-001 | SCR-WEB-001 | |
| FEAT-002 | Limits, origin check, connection guard | FR-LINK-001, NFR-SEC-001, 002, 004, 008, NFR-PRIV-001 | | FEAT-001 |
| FEAT-003 | Design system and home page | FR-LINK-002, FR-DL-001, NFR-ACC-*, NFR-PERF-002, NFR-COMP-001 | SCR-WEB-001, 007 | FEAT-001 |
| FEAT-004 | Extension page, stores, manual install, extension 0.3 | FR-EXT-001..004 | SCR-WEB-002, SCR-EXT-001 | FEAT-003 |
| FEAT-005 | Reports, blocks and operator commands | FR-REP-*, FR-OPS-*, NFR-SEC-006, NFR-PRIV-002 | SCR-WEB-004 | FEAT-001 |
| FEAT-006 | Terms, privacy, own videos | FR-INFO-001 | SCR-WEB-003, 005, 006 | FEAT-003 |
| FEAT-007 | Production packaging: edge, containers, headers, checks | NFR-SEC-003, 005, 007, NFR-PERF-001 | | all |

```mermaid
flowchart LR
  F1[FEAT-001] --> F2[FEAT-002] & F3[FEAT-003] & F5[FEAT-005]
  F3 --> F4[FEAT-004] & F6[FEAT-006]
  F2 & F4 & F5 & F6 --> F7[FEAT-007]
```

Order: 001, 002, 005, 003, 004, 006, 007. Risk first: load and isolation before looks.
