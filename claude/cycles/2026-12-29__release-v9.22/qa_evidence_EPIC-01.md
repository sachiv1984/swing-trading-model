Owner: Director of Quality
Class: Planning Document (Class 4)
Status: Active
Last Updated: 2026-12-30

# QA Evidence — EPIC-01: Positions Page and Trading Screen Fixes

**EPIC:** EPIC-01 — Positions Page and Trading Screen Fixes (build-and-ship) · **Cycle:** 2026-12-29__release-v9.22 · **Sprint goal:** `sprint_goal.md`
**Test scenarios used:** the `test_scenarios` paths listed under QA test coverage
**Rules:** `claude/system/templates/qa_evidence_template.md` Part 2 (result values, AC coverage, gates, sign-off formats).

| ST Item | Spec Reference | What was built | Acceptance criteria | Result | Deviations |
|---------|----------------|----------------|---------------------|--------|------------|
| ST-01 | risk_dashboard.md §7; research_view.md; portfolio_endpoints.md | The heat calculator reads the documented fields, sends the market, and shows errors; `281b7aad3` | AC1 projected heat, level and change: risk-dashboard.spec.js, prospectiveHeat.test.js. AC2 `market=US` on a US request: risk-dashboard.spec.js, research-view-signal-type.spec.js. AC3 `valid: false` shows its reason: risk-dashboard.spec.js. AC4 mismatch entries removed: mock schema check in CI | Pass | None |
| ST-02 | reports_endpoints.md; page spec | The tax-year page, PDF and CSV say share matching is not applied; `d7ece91f5` | AC1 page: SC-TYSM-01; PDF and CSV: test_tax_year_share_matching_note.py. AC2 same wording: the same test compares them | Pass | None |
| ST-03 | N/A (tooling) | An ESLint-9-compatible react-hooks plugin; `83a20953c` | AC1 `npx eslint src/pages/TradePlan.js` runs without a crash. AC2 Frontend Production Build green in CI | Pass | None |
| ST-04 | positions.md (no change) | `Positions.js` 1,672 to 480 lines, four new modules; `6fee0b31f`, `6c7f36e35` | AC1 480 lines (under 600). AC2 CI Playwright at `6fee0b31f`: no spec changed; the only failure was the Performance page baseline, 68px taller because of ST-02's note | Pass with notes | None |
| ST-05 | positions.md §Urgency Order; dashboard.md §1B | One breach test and one component per pill; `5d4b6424b` | AC1 badge and tier call `isPostGraceStopBreach`: positionUrgency.test.js, SC-POSDF-14. AC2 `ExitConditionPills.js` used by the table, card and Today list. AC3 SC-POSDF-15. AC4 the SC-POSDF, SC-TSC and SC-TL specs pass | Pass | None |
| ST-06 | positions.md §Stop Distance; risk_dashboard.md §6; position_endpoints.md 2.32.0 | `GET /positions` returns `stop_distance_pct` on the native basis and the page shows it; `5d4b6424b` | AC1 one basis in both specs (v2.45). AC2 SC-POSDF-16 shows 8.0% on both pages; test_positions_open_r.py covers the calculation | Pass | None |
| ST-07 | positions.md §Urgency Order | In-grace positions at or below their stop lead tier 4; `5d4b6424b` | AC1 decision recorded: Head of UX & Design, 2026-12-29. AC2 built in this story, so no follow-up item: SC-POSDF-01, SC-POSDF-13, SC-POSDC-01 | Pass | None |
| ST-08 | positions.md §Grace Period View; risk_dashboard.md §5.2 | One day convention and a row ID per position; `5d4b6424b` | AC1 §5.2 states the wording. AC2 graceView.test.js, SC-POSGV-01. AC3 `grace-row-{id}`: SC-POSGV-12 | Pass | None |
| ST-09 | positions.md §Grace Period View, §Last Reviewed Column | The grace view lists only positions in grace; an overdue review shows again once grace ends; `5d4b6424b` | AC1 stated in v2.45. AC2 counts agree: SC-POSGV-06, SC-POSGV-11, SC-POSWS-08, SC-POSWS-10, SC-RCN-09 | Pass | None |
| ST-10 | positions.md §Warning Strip | The data-age line shows only at 4 hours or more; `5d4b6424b` | AC1 stated in v2.45: SC-POSWS-09, SC-STALE-04. AC2 no strip on fresh data: SC-POSWS-06 | Pass | None |
| ST-11 | positions.md §Warning Strip | A failed check says so, with Retry; `5d4b6424b` | AC1 stated in v2.45. AC2 built in this story, so no follow-up item: SC-POSWS-11 (500, no data object, Retry by keyboard), contrast SC-POSWS-12 | Pass | None |
| ST-12 | dashboard.md §1B, §4A | Recent Activity empty copy; `5d4b6424b` | AC1 §1B and TL-09 match (v4.23). AC2 DEV-EPIC04-ST10-01 resolved there. AC3 copy pinned by SC-ESN-00 | Pass | None |
| ST-13 | dashboard.md §4B | Test only: the counting rule shipped earlier; `5d4b6424b` | AC1 and AC2: SC-POSGV-11 (Card 3 shows 1, the grace view has 1 row) | Pass | None |
| ST-14 | positions.md §Trail Stop Action | Footnote covers profit and loss; `5d4b6424b` | AC1 to AC3: SC-TS-02 asserts the spec's wording, which has no multiplier number | Pass | None |
| ST-15 | dashboard.md §1B | An answer of the wrong shape is a failed source; `5d4b6424b` | AC1 SC-TL-39, both themes; SC-TL-40 covers signals and market status | Pass | None |
| ST-16 | position_lifecycle_states_registry.md 1.3; positions.md | `EXIT_ZONE_R_MULTIPLE = 2`, with the reason; `5d4b6424b` | AC1 decided by the user, in session, 2026-12-29. AC2 both specs name the source and the constant. AC3 check_strategy_copy.py --strict clean | Pass | None |
| ST-17 | N/A (tooling) | A non-blocking page-size warning in CI and an ESLint rule for direct reads of `grace_period`; `c73364d35`, widened and run in CI from `77a547cd3` | AC1 test_check_page_size.py: names each file over 1,000 lines and exits 0; the CI job runs it on the PR. AC2 `check_grace_predicate_lint.mjs` probes six forms of read and two allowed forms; `src/` has none | Pass | None |

**Checks:** AC coverage: every AC of ST-01 to ST-17 is named in its row · Frontend testing gate: Playwright IDs above for every observable AC; no staging run needed · Testing-gap consistency: none filed · Governance self-consistency: N/A · AI evidence: N/A

**QA test coverage:** Scenarios run: full suite, CI run 52728695738 (head `77a547cd3`), which includes every `test_scenarios` path for this EPIC · Regression areas: Positions, Dashboard Today list and Card 3, Daily Position Monitor, Risk Dashboard, Performance reports · Known deviations: None found — all stories' deviation checks completed with nothing to file

## DoQ Sign-Off

- [x] All acceptance criteria verified against canonical spec
- [x] No unresolved P0 or P1 deviations
- [x] Regression areas checked
- [x] Direct URL construction (not via api.*) exposes its URL-base variable: confirmed — `usePortfolioLimitStatus.js` uses `REACT_APP_API_URL`, as the code it replaces did
- [x] Strategy values checked: ST-05, ST-07, ST-08, ST-09 — §6; ST-14 — §7.2; ST-16 — §9 (the 2R threshold is a display rule, not in `strategy_rules.md`)
- Signed off by: Sprint Execution Engine (agent-mediated, Director of Quality role — §5.3)
- Date: 2026-12-30
- Comments: Decisions relied on: Head of UX & Design (ST-07) and Product Owner (ST-10, ST-11), 2026-12-29; the user in session (ST-16), 2026-12-29. The Product Owner approved the protected `eslint.config.mjs` change (ST-17) in session, 2026-12-30. Three code-review findings were fixed before `5d4b6424b`. CI at `5d4b6424b` then failed on mocks that did not match the contract and on the Performance baseline; fixed in `5c948f3d3`, `898dcad44`, `7c2a21621` and `45554eb5e`. The PR #2641 review (Director of Quality and Product Owner agents, both approved with comments) raised seven findings, all fixed in `77a547cd3`: grace badge wording "Day N of 10" (the user, in session, 2026-12-30); in-grace grid card text; `grace_period` lint rule widened and run in CI (Product Owner approved in session, 2026-12-30); Card 3 status filter; grace check failure line; `#C2410C` orange pills (Head of UX & Design, agent-mediated at the user's request); Calculate button spec text. Final CI at `77a547cd3`: Playwright run 52728695738 and CI Pytest run 52728695774, both green. No post-merge ACs.

## Merge Gate Confirmations

- **QA sign-off:** Director of Quality (the user, human), given in session 2026-12-30 for PR #2641 at head `47b4b899b`; recorded in PR comment 8217812625
- **Product Owner acceptance:** Product Owner (the user, human), given in the same message for ST-01 to ST-17 and recorded in the same comment
- **Head of UX & Design:** the user, human, approved the `#C2410C` pill colour in session 2026-12-30; recorded in PR comment 8217977217. This confirms the agent-mediated decision
- **Merge:** PR #2641 at head `47b4b899b`, sachiv1984 (the user), 2026-12-30T10:30:53Z, merge commit `c92f0561e`. CI on that head: 62 checks passed, 6 skipped, none failed
- **P1/P2 found defects filed during this EPIC:** none
