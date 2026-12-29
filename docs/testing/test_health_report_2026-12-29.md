**Owner:** QA & Testing Owner; Director of Quality
**Class:** Operational Record (Class 3)
**Status:** Complete
**Last Updated:** 2026-12-29 (ST-56, EPIC-06, v9.21, BLG-QA-291 — first report)
**Sprint Item:** ST-56, covering ST-54 and ST-55 (BLG-QA-291)

---

# Test-Health Report, 29 December 2026

## Summary

The suite is stable and quick enough, but some of it was testing the wrong thing.

- **264 kinds of mocked response do not match the documented API.** One hid a broken page: the Prospective Heat Calculator has never shown a result (BLG-FE-378, P2). CI now stops new mismatches.
- **The fast tests let many errors in money calculations through.** After 73 new cases, the P&L, FX and exit code catches 96%, 95% and 96% of the errors we plant, up from 59%, 76% and 50%.
- **One test in 14 CI runs was flaky** (BLG-QA-299).
- **11 pytest tests never run in CI** (BLG-QA-298).
- **Opening a position from the watchlist never removed the watchlist entry in production.** Found while listing state-changing calls, and fixed in this EPIC.

## Mocks Against the Real API

Run 52533333202 recorded 4,234 mocked responses: 1,721 were compared with `openapi.yaml`, 2,299 were empty placeholders and 214 have no documented schema. There are 264 distinct mismatches, each listed with its backlog item in `tests/e2e/fixtures/mock-schema-known-mismatches.json`:

| Likely cause | Mismatches | Tracked by |
|---|---|---|
| The mock is wrong | 212 | BLG-QA-297 |
| `openapi.yaml` is behind the API | 50 | BLG-SPEC-252 |
| The page and its mock both use wrong field names | 2 | BLG-FE-378 |

The split was made by pattern and by reading the backend for the main groups, not entry by entry. Each item says to move an entry that turns out to be in the wrong group.

## Mutation Scores on Money Paths

A mutation run plants small errors in the code and counts how many the tests catch.

| Area | Mutants | Caught before | Caught now |
|---|---|---|---|
| P&L and exit fees (`calculations.py`, `_compute_net_r`) | 175 | 103 (59%) | 168 (96%) |
| FX (`fx_split.py`, the FX functions in `pricing.py`) | 405 | 308 (76%) | 384 (95%) |
| `exit_position` | 216 | 108 (50%) | 207 (96%) |

The "before" figures come from the fast tests only, without the Postgres tests, so they understate the full suite. Every survivor is accounted for in `mutation_testing_pilot_sizing_and_stop_ratchet.md`.

## Fixed Waits

`waitForTimeout` calls fell from 108 to 71. Each one kept has a comment:

| Reason kept | Calls |
|---|---|
| Proves that nothing happens in a time window | 23 |
| Colours or layout settling, or a chart redrawing, with no event to wait for | 25 |
| Lets the page's own requests finish before counting extra ones | 3 |
| Other: the reason is in the test's own comment (an animation, a toast's lifetime, late data) | 20 |

## Playwright Shard Times

Time spent running tests on each of the 8 shards, in seconds:

| Run | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | Mean | Slowest over mean |
|---|---|---|---|---|---|---|---|---|---|---|
| 52493666985 (`main`, old split) | 264 | 186 | 168 | 132 | 132 | 138 | 150 | 222 | 174 | +52% |
| 52528111441 (new split) | 162 | 204 | 186 | 168 | 174 | 192 | 132 | 192 | 176 | +16% |
| 52533333202 (new split) | 138 | 204 | 132 | 150 | 168 | 198 | 150 | 174 | 164 | +24% |

The second run on the new split missed the 20% target, so the file times were refreshed from both runs. The target is judged on three `main` runs after merge (BLG-QA-241).

## Flaky Tests

Fourteen finished runs from 24 to 29 December 2026 ran about 27,100 tests. One test needed a retry, in 2 of the 14 runs: `wcag22-journeys.spec.js` "Daily review: Positions (table) (dark)" (BLG-QA-299). No test is in quarantine. To repeat the count: `python3 scripts/playwright_shards.py measure <run ids>`.

## Skipped Tests

| Group | Tests skipped in CI | Reason | Tracked by |
|---|---|---|---|
| Postgres tests (`*_postgres.py`, `*_db.py`, `test_schema*.py` and similar) | 0 | Skip only where there is no database; all run in Phase B | BLG-QA-298 (guard against an unexpected skip) |
| `test_gitleaks_uuid_allowlist.py` | 6 | gitleaks is not on the Phase B runner; they run in the Secret Scan workflow | BLG-QA-298 |
| `test_secrets_scanning_hook.py` | 3 | gitleaks missing | BLG-QA-298 |
| `test_workflow_private_data.py` | 4 | `age` and a scratch database missing | BLG-QA-298 |
| `test_strategy_engine_consolidation.py`, `test_check_backlog_item_integrity.py`, `test_staging_smoke_test.py` | 4 | CI checks out one commit, not the full history | BLG-QA-298 |
| Skips on data or time (weekly digest near Monday 00:00 UTC, API key set, no execution state yet, no gated item left, live cost check) | 0 | The condition did not apply | BLG-QA-298 |
| Expected failures (`xfail`) | 6 | Known defects; each turns red when the fix lands | BLG-BE-209 (1), BLG-BE-214 (5) |

Playwright has no `skip` or `fixme` left. Three tests that had skipped in every run read are resolved: SC-KBD-06 and SC-KBD-11 now always run, and VS-09 is marked as an expected failure until BLG-FE-377 is fixed.

## Open QA Backlog Items

These are recommendations. `groom backlog` makes the changes, because Sprint Execution may not change an item's status.

| Item | Title | Recommended outcome | Why |
|---|---|---|---|
| BLG-QA-42 | SI-02 E2E Playwright test strategy and scaffold (consolidated) | Keep | Gate not met: SI-02 has no page yet |
| BLG-QA-44 | SI-04 test planning requirements definition | Keep | Gate not met: SI-04 not started |
| BLG-QA-63 | Automated accessibility testing (axe-core) in Playwright CI | Close as met | `accessibility-axe-scan.spec.js` runs axe in both themes on every PR |
| BLG-QA-71 | Playwright fixture isolation tooling | Close as obsolete | Every spec mocks the API and gets a fresh browser context, so no state is shared |
| BLG-QA-75 | Playwright flake-rate tracking (consolidated) | Close as met | Folded into ST-56: `playwright_shards.py measure` lists flaky tests per run; first figures above |
| BLG-QA-76 | QA evidence cross-link audit | Keep | Not covered by this audit |
| BLG-QA-77 | Playwright suite runtime trend | Close as met | `playwright_shards.py measure` gives each run's shard times; baseline in `docs/ops/ci_pipeline_baseline.md` §12 |
| BLG-QA-78 | Test data fixture staleness check | Merge into BLG-QA-297 | The mock check finds stale fixtures against the API |
| BLG-QA-122 | Broker statement reconciliation (blocked — no broker import mechanism) | Keep | Blocked: no broker import |
| BLG-QA-229 | Repeat the Stop Freshness manual check with stamped positions | Keep | Needs a staging check |
| BLG-QA-233 | Assert the Post-Trade Debrief button text colour directly | Close as met | ST-59 |
| BLG-QA-234 | Stop the frontend route check passing a literal path through a parameter route | Close as met | ST-60 |
| BLG-QA-236 | Keep the state-changing action inventory in step with the code | Close as met | ST-58 |
| BLG-QA-239 | Test that live signal generation gives no entry signals for an unknown market | Close as met | ST-61 |
| BLG-QA-241 | Rebalance the Playwright shards: shard 1 sets the E2E critical path | Keep until three `main` runs | ST-62; its last criterion can only be read after merge |
| BLG-QA-242 | Stub the backoff sleep in the retry tests instead of sleeping for real | Close as met | ST-63: 4.35 s on run 52528111757 |
| BLG-QA-243 | Add pytest --durations output to the CI Pytest Suite | Keep until one `main` run | ST-64; same reason |
| BLG-QA-244 | Suppress the ⌘K tip toast in Playwright by default | Close as met | ST-65 |
| BLG-QA-245 | Cover the Strategy Benchmark unmapped exit-reason fallback in the Trade Log contrast scan | Close as met | ST-66 |
| BLG-QA-246 | Retarget the removed popover and border token tests to a live dialog | Keep | Two token tests still check nothing live |
| BLG-QA-247 | Stop check_data_model_drift.py reporting a prose "CREATE INDEX IF NOT EXISTS" as an index named IF | Keep | Small script fix; do with 265 |
| BLG-QA-248 | Check nested example keys under declared objects in check_contract_example_freshness.py | Keep | Still valid |
| BLG-QA-249 | Guard positions.portfolio_id and total_cost NOT NULL in the seed/insert invariant test | Keep | Still valid |
| BLG-QA-250 | Make the remaining duplicated Playwright scenario IDs unique (SC-CSV, SC-GP, SC-LS, SC-MRU, SC-TP) | Keep | 19 duplicate scenario IDs are still allowed |
| BLG-QA-252 | Unit-test the detect-code-changes action's fail-safe paths | Keep | Still valid |
| BLG-QA-253 | Select tests that reach runtime readers of docs/ in the docs-coupled subset | Keep | Still valid |
| BLG-QA-254 | Cover UK (.L) tickers in the "Plan this" flow and settle the ticker form | Keep | Still valid |
| BLG-QA-255 | Mobile coverage for the Signals card action row and the Screener action cell | Keep | Still valid |
| BLG-QA-256 | Fix order-dependent log capture in the sizing fail-open test | Keep | Still valid |
| BLG-QA-257 | Confirm on staging that US lifecycle badges and View Trail show correctly after ST-17 | Keep | Needs a staging check; do with 229 and 258 |
| BLG-QA-258 | Run the Arc 2 protocol's backend write-through checks on staging once | Keep | Needs a staging check |
| BLG-QA-259 | Re-derive the Playwright coverage matrix spec index (55 of 159 specs missing) | Keep | Still valid |
| BLG-QA-261 | Fail CI when a deploy workflow or .env file passes a third-party secret into a REACT_APP_ variable | Keep | Security control |
| BLG-QA-263 | Test the Today list Stops moved window on weekend and mid-week clocks | Keep | Still valid |
| BLG-QA-264 | Confirm the momentum_signal_runs index on staging and update the drift detector triage record | Keep | Needs a staging check; do with 265 |
| BLG-QA-265 | Have check_data_model_drift.py say when a missing index's table is absent | Keep | Do with 247 |
| BLG-QA-266 | Make SC-JNL-17 prove the red-flag debounce restarts on each keystroke | Keep | Still valid |
| BLG-QA-267 | Make the page colour token check read JSX class names, not single-line strings | Keep | Still valid |
| BLG-QA-273 | Track escaped defects per release as a quality trend | Keep | Still valid |
| BLG-QA-274 | Record whether the Performance CWV baseline includes the Strategy Benchmark section | Keep | Still valid |
| BLG-QA-275 | Test the post-trade debrief against recorded real trades and model sentences | Keep | Still valid |
| BLG-QA-277 | Replace the source-text checks for split suppression with behavioural tests | Keep | Still valid |
| BLG-QA-278 | Make the ESLint feedback hook's findings reach the agent | Keep | Still valid |
| BLG-QA-280 | Give src unit tests a Jest override in eslint.config.mjs | Keep | Still valid |
| BLG-QA-282 | Fix the stale mutmut pilot sizing test so the pilot can run | Keep; raise | The sizing mutation run cannot start until it is fixed |
| BLG-QA-283 | Give the chart test-data seeds UK prices in pounds | Keep | Still valid |
| BLG-QA-284 | Make Phase B tests refuse a database that is not the CI or a local throwaway one | Keep | Protects against writing to a shared database |
| BLG-QA-286 | Turn on the JavaScript bundle budget check now that the route split has landed | Keep | Already targeted at v9.20, which has shipped |
| BLG-QA-288 | Add dark-theme axe scans of the populated Positions card and table views | Keep | Still valid |
| BLG-QA-289 | Regenerate the state-changing action inventory from a full-suite call log | Close as met | ST-57 |
| BLG-QA-290 | Remove create=True from the daily-summary portfolio_service patches | Keep | Still valid |
| BLG-QA-291 | Audit the test suite's health: mocks against the real API, mutation scores on money paths, flakiness and dead tests | Close as met | ST-54, ST-55 and ST-56, once this EPIC merges |
| BLG-QA-292 | Move the ST-35 QA evidence sample fixture out of the cycle folder | Keep | Still valid |
| BLG-QA-293 | Plan production-only acceptance checks at Sprint Planning and run them at Delivery Verification | Keep | Still valid |
| BLG-QA-294 | Check the tax-year report against current data before the 5 April 2027 year end | Keep | Must land before 5 April 2027 |
| BLG-QA-295 | Share one set of position-state fixtures across the Positions and Dashboard tests | Keep | Still valid |
| BLG-QA-296 | Regenerate the out-of-date visual baselines and decide whether they block a merge | Keep | Still valid |
| BLG-QA-297 | Correct the Playwright mocks that do not match the API | New | ST-54 |
| BLG-QA-298 | Run the 11 pytest tests that skip in every CI run, and fail CI when a test skips unexpectedly | New | ST-56 |
| BLG-QA-299 | Stop the dark Positions table accessibility test failing on its first try | New | ST-56 |
