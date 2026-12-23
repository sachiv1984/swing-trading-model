Owner: Director of Quality
Class: Planning Document (Class 4)
Status: Active
Last Updated: 2026-12-23

# QA Evidence — EPIC-01: Month-End Visibility and Frontend Fixes

**EPIC:** EPIC-01 — Month-End Visibility and Frontend Fixes · **Cycle:** 2026-12-22__release-v9.21 · **Sprint goal:** `sprint_goal.md`
**Test scenarios used:** the EPIC's `test_scenarios` list in `execution_state.json`
**Rules:** `claude/system/templates/qa_evidence_template.md` Part 2 (result values, AC coverage, gates, sign-off formats). ACs are read with `stage4_backlog_slice_addendum.md`.

| ST Item | Spec Reference | What was built | Acceptance criteria | Result | Deviations |
|---------|----------------|----------------|---------------------|--------|------------|
| ST-01 | `positions.md` §Month-End Ranking; `dashboard.md` §1B; `position_endpoints.md` v2.28.0 | Five month-end fields on `GET /positions`; "Outside ranking" marker, next rebalance date, one Today-list row in the last three trading days. `3f416bb17` | AC 1: `tests/test_positions_month_end_ranking.py` (ranked, outside, UK suffix, empty and missing ranking, failed read, a month-end whose job runs late) and `tests/test_momentum_evaluated_postgres.py` (real Postgres). AC 2: SC-POR-01–05. AC 3: SC-TL-35–38 with `trading_days_to_rebalance` mocked (addendum item 6), and SC-TL-02/15b/26/31 | Pass | None |
| ST-02 | `metrics_definitions.md` v1.46.0 §Open R; `positions.md` v2.41 §Open R, §Stop Distance; `position_endpoints.md` v2.30.0 | `open_r` and `stop_distance_r` on `GET /positions`; Open R column, narrow card and Grid tile. `403cd4fc0`, `4206e2de2`, `c8acd3347`, `e74e6e301`, `934efed2e` | AC 1: §Open R; the same four priced cases run in `tests/test_positions_open_r.py` and on Trade History's `calcTradeR` in `src/lib/openR.test.js`. AC 2 (addendum): UK, US and US with NULL `entry_fx_rate` shown; "—" with each of the four reasons (unit tests; SC-POSDF-02/12, SC-POSDC-03) | Pass | None |
| ST-03 | `positions.md` §Exit Submit | Three guard alerts replaced by the dialog's inline error. `403cd4fc0` | AC 1: SC-PEM-02 shows `exit-error` with the backend detail and asserts both entered values are kept. The guards themselves are unreachable from the dialog, which validates first: code review | Pass | None |
| ST-05 | `metrics_definitions.md` v1.46.0 §Stop Freshness | Decision text only. `403cd4fc0` | AC 1 and AC 2: rejected by the Product Owner on 2026-12-22; date and reason on the "Threshold: none" line | Pass | None |
| ST-04 | `system_status.md` v1.5 §Stop Freshness Panel | Age format, refresh, Retry, hint. `9d7d9abc1` | AC 1: `src/lib/statusTime.test.js`, SC-SS-09b. AC 2: SC-SS-09g (Refresh Health), SC-SS-09h (Auto-refresh). AC 3: SC-SS-09f (Retry), SC-SS-09a/09b (hint present and absent) | Pass | None |
| ST-06 | `positions.md` §Stale Price Marker | None; shipped at v9.14. `841f87543` | AC 1: `tests/test_positions_price_is_stale.py` (`GET /positions`); the two tests the addendum names cover the same flag on `GET /portfolio`. AC 2: SC-SPM-01a/01b | Pass | None |
| ST-07 | `position_form.md` v1.18; `portfolio_endpoints.md` §400 | Copy shipped at v9.19 and v9.20; three stale spec lines corrected. `841f87543` | AC 1: `test_period_comes_from_the_constant`. AC 2: the 400 and the caption match `portfolio_endpoints.md` and SC-TAP-06/08. AC 3: `delegation_log.md` DEL-20261223-05 (agent-mediated) | Pass | None |
| ST-08 | `ai_endpoints.md` v1.45; `openapi.yaml` v3.69.0; `dashboard.md` §App-Written Notes | `*_notes` fields and "Added by the app:" lines. `e7a792489`, `60da8062c` | AC 1: `sprint_planning_notes.md` (0 misses in 5 calls, P3). AC 2: SC-AAN-01–04, axe in both themes. AC 3: `tests/test_ai_stop_time_check.py` and related; `tests/test_chat_answer_rating.py` checks the fields reach the client | Pass | None |
| ST-09 | N/A — uncalled code | Five client methods removed. `d8f6485e2` | AC 1: grep of `src` and `tests/e2e` finds none. AC 2: Frontend Unit Tests 51365744178 and Playwright E2E 51365743876, both green on `c8acd3347` | Pass | None |
| ST-10 | `positions.md` v2.40 §Monitor Suggestions | Footer names in-grace breaches. `0a29ea2e1` | AC 1: SC-MGS-01, SC-MGS-04. AC 2: SC-MGS-04 "no breach" | Pass | None |
| ST-11 | `gate_status_indicator.md` v1.1 | `aria-expanded`, `aria-controls`. `9a4938805` | AC 1: SC-SI02-01. AC 2: the note is removed from §Accessibility item 2 | Pass | None |

## Notes for the reviewer

- **Open R comes from the server, not the browser as the design record says.** `GET /positions` rounds its prices to 2 dp, so a share near 55p showed +1.25R instead of +1.00R. The formula and the Product Owner's native-price decision are unchanged.
- **Found and fixed by the code reviews before commit:** the Today-list row vanished at midnight UTC before a late month-end job (ST-01); the AI routes dropped the new notes, so a withheld answer would have shown nothing (ST-08); the Open R rounding (ST-02); the Monitor footer counted a position with a split to confirm (ST-10).
- **Positions table** uses narrower cells, so its nine columns fit a 1280 px page. Asserted in SC-POSDF-12 on rows with no urgency badge; a wider badge can still make the table scroll sideways. The first CI run (51361206283, `8bcfc6917`) failed this check by 23 px on a wider fallback font; fixed in `c8acd3347`.
- **First-time-right pass A** was recorded at commit time, after the build, for ST-02, ST-03, ST-04, ST-08, ST-09, ST-10 and ST-11.
- **CI:** all 11 workflows are green on `c8acd3347`, including CI Pytest Suite 51365743926 (which runs the real-Postgres tests) and Playwright E2E 51365743876.
- **Local test run (`60da8062c`):** 5,003 passed, 2 failed. Both failures (`tests/test_backend_import_path_isolation.py`) come from a leftover, git-ignored `backend/mutants/` folder on this machine, which CI does not have.
- **Added after the sign-off below, from the PR #2506 review (`e74e6e301`):** "To stop" R comes from the server like Open R (`tests/test_positions_open_r.py`, SC-POSDF-03); only a momentum run with the strategy settings sets the month-end ranking (BLG-BE-207; `tests/test_momentum_signal_run_marker.py`, `tests/test_momentum_evaluated_postgres.py`); a null trailing stop no longer fails `GET /positions`; Help gains a step and four terms (BLG-FE-365; SC-HW-02, SC-HW-07). A high code review found two defects, both fixed before the commit. Local run: 5,020 backend tests passed with the same 2 `backend/mutants` failures; 41 Playwright and 681 Jest tests passed. The sign-off at `c8acd3347` does not cover this commit: the human Director of Quality sign-off under Merge Gate Confirmations does.
- **Second agent review (`e74e6e301`, `691e6c42f`):** separate Director of Quality and Product Owner agents both approved with comments, with no P1 or P2. Their findings are fixed in `934efed2e`, except that stop alerts were left as they were; neither agent has reviewed that commit. CI on `691e6c42f` passed (its one red check is a cancelled duplicate Lighthouse run). In `934efed2e`: a missing trailing stop falls back to the initial stop in Positions, both stop jobs, portfolio figures, AI summaries and the month-end check (`tests/test_live_exit_decision.py`, `tests/test_nightly_computations.py` RX-04, `tests/test_portfolio_price_integrity.py`), and `GET /positions` says so in `stop_is_stored`, which the post-deploy stop health check now reads (`tests/test_post_grace_stop_health.py`). Left as it was: stop alerts skip a position with no stored stop, because they read rows that are not split-adjusted; the health check covers it, three Help definitions are corrected, and these records.
- **Live check still to do:** the month-end row and an "Added by the app:" line on live data (BLG-OPS-246).
- **After deployment, for a minute or so,** a browser holding the old front end shows AI answers without the app's notes, until it reloads.

## Checks and coverage

**Checks:** AC coverage: all 11 stories, every AC named in its row · Frontend testing gate: every visible AC has a Playwright test; run locally against a production build on 2026-12-23 and in CI on the branch head · Testing-gap consistency: none filed · Governance self-consistency: N/A (no `claude/system/` file changed) · AI evidence: no prompt or model changed; AI text is never edited

**QA test coverage:** Scenarios run: every path in `test_scenarios` · Regression areas: Positions (table, cards, grid, exit), Dashboard Today list and briefing, chat widget, Trade History R, System Status, Monitor · Known deviations: none found

## DoQ Sign-Off

- [x] All acceptance criteria verified against canonical spec
- [x] No unresolved P0 or P1 deviations
- [x] Regression areas checked
- [x] Direct URL construction (not via api.*) exposes its URL-base variable: `SystemStatus.js` uses `API_URL`, as before
- [x] Strategy values checked: no stop, grace, ATR or sizing value changed; month-end dates follow `strategy_rules.md` §8.4
- Signed off by: Sprint Execution Engine (agent-mediated, Director of Quality role — §5.3)
- Date: 2026-12-23
- Comments: Approved on the second pass, at `c8acd3347`. The first pass was Blocked on two record errors (ST-06 cited `GET /portfolio` tests; CI was cited before it finished) and found no code defect. Its two small Open R points are fixed in `4206e2de2`. Non-blocking: a row with a wide urgency badge can still scroll sideways at 1280 px

## Merge Gate Confirmations

- **QA sign-off:** Director of Quality (the user, human), given in session 2026-12-23T17:02:48Z ("give PO and DOQ acceptance") for PR #2506 at head `4fa22616a`, after the agent-mediated reviews (PR comments 7998708824 and 8000924343, both Approved with Comments). It includes `934efed2e`, which the user was told no review agent had seen; it had a separate code review. CI on that head: 73 checks passed; the one red check is a cancelled duplicate Lighthouse run.
- **Product Owner acceptance:** Product Owner (the user, human), given in session 2026-12-23T17:02:48Z for PR #2506: ST-01 to ST-11, with BLG-BE-207 and BLG-FE-365. The live check is post-merge under BLG-OPS-246.
- **Merge:** PR #2506, sachiv1984 (the user, holding both roles), 2026-12-23T17:13:49Z, merge commit `61fd80b15`, after the QA sign-off and Product Owner acceptance above; 55 checks passed and 5 were skipped on the head, `dce4fd0ce`.
- **P1/P2 found defects filed during this EPIC:** none
