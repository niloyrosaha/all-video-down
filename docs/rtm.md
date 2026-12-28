# Namao: Requirements traceability

Tests are in `backend/tests` unless named. "Browser run" and "attack run" are described in `acceptance-report.md`.

| Requirement | Use case | Design | Plan | Test |
|---|---|---|---|---|
| FR-LINK-001 | UC-001 | links | FEAT-002 | test_bad_links, attack run |
| FR-LINK-002 | UC-001 | SCR-WEB-001 | FEAT-003 | browser run |
| FR-LINK-003 | UC-001 | links | FEAT-001 | test_short_links, test_instagram_links |
| FR-LINK-004 | UC-001 | SCR-WEB-001 | FEAT-001 | test_link_to_file |
| FR-LINK-005 | UC-001 | fetcher | FEAT-001 | test_reasons_reach_the_visitor, test_platform_errors |
| FR-LINK-006 | UC-001 | ADR-002 | FEAT-001 | test_same_work_is_done_once |
| FR-DL-001 | UC-001 | SCR-WEB-001 | FEAT-003 | browser run |
| FR-DL-002, 003 | UC-001 | ADR-002 | FEAT-001 | test_link_to_file, browser run |
| FR-DL-004 | UC-001 | broker | FEAT-001 | test_same_work_is_done_once |
| FR-DL-005 | UC-001 | worker | FEAT-001 | test_files_leave_after_an_hour |
| FR-DL-006 | UC-001 | errors | FEAT-001 | test_reasons_reach_the_visitor |
| FR-REP-001, 002 | UC-004, 005 | ADR-006 | FEAT-005 | test_report_and_block |
| FR-EXT-001, 002 | UC-002 | SCR-EXT-001 | FEAT-004 | extension/test_links.mjs, browser run |
| FR-EXT-003, 004 | UC-003 | SCR-WEB-002 | FEAT-004 | browser run |
| FR-INFO-001 | | SCR-WEB-003..006 | FEAT-006 | browser run |
| FR-OPS-001 | UC-005 | ADR-006 | FEAT-005 | test_report_and_block |
| FR-OPS-002, 003 | UC-006 | admin | FEAT-005 | test_pause_and_status |
| NFR-PERF-001 | | ADR-001, 002 | FEAT-007 | load run |
| NFR-PERF-002 | | ADR-001 | FEAT-003 | page weight |
| NFR-SCAL-001 | | broker | FEAT-001 | test_full_queue_answers_busy |
| NFR-REL-001 | | ADR-003 | FEAT-001 | test_hung_and_crashed_tasks_are_stopped |
| NFR-REL-002 | | broker | FEAT-001 | test_work_lost_by_a_dead_worker_is_released, test_no_worker_is_said_at_once, stop run |
| NFR-SEC-001 | | netguard | FEAT-002 | test_connections_inside_our_network_are_refused |
| NFR-SEC-002 | | broker | FEAT-002 | test_limits, test_active_work_per_visitor, test_visitor_address |
| NFR-SEC-003 | | lock-pages | FEAT-007 | browser run |
| NFR-SEC-004 | | guard | FEAT-002 | test_other_sites_are_refused, test_odd_requests |
| NFR-SEC-005 | | docker-compose | FEAT-007 | settings checked; containers not run |
| NFR-SEC-006 | | ADR-006 | FEAT-005 | attack run |
| NFR-SEC-007 | | check.yml | FEAT-007 | pip-audit, npm audit |
| NFR-SEC-008 | | broker | FEAT-002 | test_addresses_cannot_be_guessed_or_bent |
| NFR-PRIV-001 | | broker | FEAT-002 | 1-hour expiry in code; access logs off |
| NFR-PRIV-002 | | store | FEAT-005 | test_old_reports_are_forgotten |
| NFR-ACC-001, 002 | | design.md | FEAT-003 | axe on 6 pages at 2 widths, keyboard run |
| NFR-COMP-001 | | design.md | FEAT-003 | Chromium at 360, 390, 1280, 1360 px |
