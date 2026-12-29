Owner: Director of Quality
Class: Planning Document (Class 4)
Status: Active
Last Updated: 2026-12-29

# QA Evidence — EPIC-06: Test Suite Health

**EPIC:** EPIC-06 — Test Suite Health · **Cycle:** 2026-12-22__release-v9.21 · **Sprint goal:** `sprint_goal.md`
**Test scenarios used:** `tests/test_playwright_shards.py`, `tests/test_check_e2e_mock_schemas.py`, `tests/test_pnl_fx_mutation_gaps.py`, `tests/test_exit_position_values.py`, `tests/e2e/system-status.spec.js`, `tests/e2e/signal-card.spec.js`, `tests/e2e/reports-performance-tab.spec.js`, `tests/e2e/state-changing-actions.spec.js`, `tests/test_state_changing_action_inventory.py`, `tests/test_check_frontend_api_calls.py`, `tests/e2e/trade-debrief.spec.js`, `tests/test_momentum_signal_run_marker.py`, `tests/test_upstream_call_helper.py`, `tests/e2e/strategy-benchmark.spec.js`
**Rules:** `claude/system/templates/qa_evidence_template.md` Part 2 (result values, AC coverage, gates, sign-off formats).

| ST Item | Spec Reference | What was built | Acceptance criteria | Result | Deviations |
|---------|----------------|----------------|---------------------|--------|------------|
| ST-54 | `openapi.yaml` 3.71.3 | CI compares every response the Playwright tests mock with `openapi.yaml`. `a411973b6`, `84f2a8c42` | AC 1: a job in `playwright.yml`, which runs on PRs touching either path; run 52533333202 passes. AC 2: a wrong mock added to a real CI log fails, in a local run; `test_check_e2e_mock_schemas.py` covers each kind. AC 3: 264 known mismatches, each with a backlog item | Pass | BLG-QA-297, BLG-SPEC-252, BLG-FE-378 filed |
| ST-55 | `strategy_rules.md`; `docs/testing/mutation_testing_pilot_sizing_and_stop_ratchet.md` | 73 test cases on money calculations; traceability rows for rules changed since 17 October. `84f2a8c42`, `440df7002` | AC 1: caught errors rise from 59% to 96% (P&L), 76% to 95% (FX) and 50% to 96% (exit). AC 2: every survivor triaged. AC 3: 16 traceability rows | Pass | None |
| ST-56 | `docs/testing/test_health_report_2026-12-29.md` | The test-health report, linked here, and steadier tests. `a411973b6`, `84f2a8c42`, `440df7002` | AC 1: fixed waits 108 to 71, each with a comment; shard times in the report. AC 2: each skip has a reason and an item; 60 open QA items triaged. AC 3: report filed and linked | Pass | BLG-QA-298, BLG-QA-299, BLG-FE-377 filed |
| ST-57 | `docs/testing/state_changing_action_coverage.md` v1.3; `watchlist.md` §Add to Position | The list of state-changing actions is regenerated from a full CI run. `84f2a8c42`, `440df7002` | AC 1: run line names run 52533333202, 1,935 tests. AC 2: 55 rows, one per action. AC 3: no uncovered action | Pass | BLG-FE-379 filed. Defect fixed: see Comments |
| ST-58 | `docs/testing/state_changing_action_coverage.md` | CI fails when the code and that list disagree. `84f2a8c42` | AC 1: `test_state_changing_action_inventory.py`; an unlisted call fails. AC 2: passes on the current tree | Pass | None |
| ST-59 | `design_system.md` §Buttons | The debrief button colours are asserted directly. `a411973b6` | AC: SC-DBF-06b, both buttons, both themes | Pass | None |
| ST-60 | `scripts/check_frontend_api_calls.py` | A mistyped fixed path no longer passes as a parameter. `494138155` | AC 1: both named paths fail in `test_check_frontend_api_calls.py`. AC 2: the real `src/` passes | Pass | None |
| ST-61 | `strategy_rules.md` §4.2.1 | An unknown market gives no entry signals. `ba18ebf79` | AC: with the unknown market changed to risk-on, the new test in `test_momentum_signal_run_marker.py` fails | Pass | None |
| ST-62 | `docs/ops/ci_pipeline_baseline.md` §12 | Test files are shared out between shards by measured time. `d95c2f72d`, `440df7002` | AC 1: post-merge (three `main` runs). On this branch the slowest shard was 16% and 24% over the mean, then 19% after the file times were refreshed (run 52535975084). AC 2: the shards run 1,944 tests on `main` and 1,947 here. The PR review found that 12 pixel-baseline tests had been left out of the shards; they are back, and `test_no_spec_file_is_left_out` guards it | Pass | AC 1 open: BLG-QA-241 |
| ST-63 | `backend/utils/retry.py` | Retry tests no longer wait for real. `ba18ebf79` | AC 1: 4.35 s on run 52528111757, which also counts a seventh file (about 35 s before). AC 2: attempt counts and delays still asserted | Pass | None |
| ST-64 | `docs/ops/ci_pipeline_baseline.md` §12 | CI prints the 25 slowest pytest tests. `d95c2f72d` | AC 1: printed on run 52528111757; the `main` run is post-merge. AC 2: the baseline says where to read them | Pass | AC 1 open on `main`: BLG-QA-243 |
| ST-65 | `tests/e2e/fixtures/api-status-guard.js` | The ⌘K tip is off in tests unless a test asks for it. `a411973b6` | AC 1: only the shared fixture sets the key; `legacy-storage-cleanup.spec.js` reads it. AC 2: Playwright run 52533333202 is green | Pass | None |
| ST-66 | `strategy-benchmark.spec.js` | The contrast scan covers an unmapped exit reason. `a411973b6` | AC: SC-SB-08a/b scan five reasons in both themes, no violation | Pass | None |

**Checks:** AC coverage: all 13 stories, every AC named in its row · Frontend testing gate: one `src/` change (`TradeEntry.js`), covered by SC-SCA-15 · Testing-gap consistency: BLG-QA-297, BLG-QA-298, BLG-QA-299 · Governance self-consistency: N/A (no `claude/system/` file changed)

**QA test coverage:** Scenarios run: every path under "Test scenarios used", and the full suites in CI Pytest run 52533333334 and Playwright run 52533333202 · Regression areas: trade entry from the watchlist, exits, P&L and fees, FX rates, retries, CI workflows · Known deviations: none found — all deviation checks completed

## DoQ Sign-Off

- [x] All acceptance criteria verified against canonical spec, except the two post-merge ones (ST-62 AC 1, ST-64 AC 1)
- [x] No unresolved P0 or P1 deviations
- [x] Regression areas checked
- [x] Direct URL construction (not via api.*) exposes its URL-base variable: confirmed — `TradeEntry.js` uses `API_BASE_URL`
- [x] Strategy values checked: ST-61 — §4.2.1 (unknown market); ST-55 — tests only, no rule or calculation changed
- Signed off by: Sprint Execution Engine (agent-mediated, Director of Quality role — §5.3)
- Date: 2026-12-29
- Comments: Signed by the engine that built the work; no separate review agent was used for the sign-off. Two high code reviews ran. The first had 5 findings, all in the mock check: 3 defects fixed, 2 steps that were still to come and are now done. The second had 4, all fixed. The tests added in `440df7002` were not separately reviewed. Defect fixed in ST-57: after a position is opened from the watchlist, Trade Entry deleted the watchlist entry with a request that carried no API key. The server refuses that when a key is set, as in production, so the entry stayed; `watchlist.md` says it must go. SC-SCA-15 checks that the request is sent but cannot see the missing key, because the test build has none; the plain-`fetch()` rule in `check_frontend_api_calls.py` guards that. The mutation work used the fast tests only, not the Postgres tests. The 264 mismatches were sorted by pattern, not one by one. CI: every workflow run on `84f2a8c42` succeeded; `440df7002` adds tests, shard times and documents (its shards ran without the 12 baseline tests, which passed in the advisory job): all its workflow runs succeeded too, including Pytest 52535974913 and Playwright 52535975084.

## Merge Gate Confirmations

- **QA sign-off and Product Owner acceptance:** given by the user, holding both roles, in session 2026-12-29, for PR #2516 at `5f982f02c`, with the instruction to merge. The agent-mediated reviews are PR comments 8188192008 and 8188644664 (both Approved with Comments after fixes)
- **Merge:** PR #2516, 2026-12-29T14:36:45Z, merge commit `c5b373d6b`, run by the engine under the user's GitHub account (sachiv1984) at the user's request. Every check had passed on the merged head `b596fb0bb`
- **P1/P2 found defects filed during this EPIC:** BLG-FE-378 (P2) — the Prospective Heat Calculator never shows a result; it has been so since March 2026. The user was told before the merge that it stays open and is not fixed here, and then gave acceptance

## Post-Merge Checks

- **ST-64 AC 1: met, 2026-12-29.** CI Pytest run 52557319575 on `main` (`4871236a2`) prints the slowest 25 tests in both Phase A and Phase B (BLG-QA-243).
- **ST-62 AC 1: still open.** One of the three `main` runs exists: Playwright 52542996597 (`c5b373d6b`), slowest shard 27% over the mean against the 20% target (BLG-QA-241).
