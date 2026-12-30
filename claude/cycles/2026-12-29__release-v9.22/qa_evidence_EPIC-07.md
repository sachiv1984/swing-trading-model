Owner: Director of Quality
Class: Planning Document (Class 4)
Status: Active
Last Updated: 2026-12-30

# QA Evidence — EPIC-07: Test Coverage and Quality Records

**EPIC:** EPIC-07 — Test Coverage and Quality Records · **Cycle:** 2026-12-29__release-v9.22 · **Sprint goal:** `sprint_goal.md`
**Test scenarios used:** `tests/e2e/tax-year-csv-export.spec.js`, `tests/e2e/gate-progress.spec.js`, `tests/e2e/epic01-v34-lifecycle.spec.js`, `tests/e2e/monthly-pnl-realized-unrealized.spec.js`, `tests/e2e/theme-persistence.spec.js`, `tests/test_check_e2e_scenario_id_uniqueness.py`, `tests/test_playwright_spec_index.py`, `tests/e2e/modal-theming-token-conversion.spec.js`, `tests/test_fees_paid_not_null_invariant.py`, `tests/e2e/plan-this.spec.js`, `tests/test_sizing_concentration.py`, `tests/e2e/dashboard-today-list.spec.js`, `tests/e2e/journal.spec.js`, `src/lib/pageColourTokens.test.js`, `tests/test_check_execution_state_consistency.py`
**Rules:** `claude/system/templates/qa_evidence_template.md` Part 2 (result values, AC coverage, gates, sign-off formats).

| ST Item | Spec Reference | What was built | Acceptance criteria | Result | Deviations |
|---------|----------------|----------------|---------------------|--------|------------|
| ST-83 | N/A: test IDs only | Five scenario families renamed (SC-TYC, SC-GTP, SC-LSB, SC-RUP, SC-THP). `61b8404e3`, `54c465729` | AC 1: `KNOWN_DUPLICATES` is empty and the uniqueness script exits 0 (1,658 IDs). AC 2: citations name the new IDs, except in sealed files and three closed records (see the notes) | Pass | None |
| ST-84 | `docs/qa/playwright_coverage_matrix.md` v1.6 §2 | `scripts/playwright_spec_index.py` checks and writes the index; 102 missing files added. `47be07d2d`, `518ed3bc2` | AC 1: `--check` passes, all 206 files indexed. AC 2: `tests/test_playwright_spec_index.py` runs the check in CI | Pass | None |
| ST-85 | `docs/specs/frontend/design_system.md` | Border and background token checks on the watchlist and export dialogs. `3451d3efa`, `97aee8d3c` | AC 1: SC-MTC-07, both dialogs, light and dark | Pass with notes | None |
| ST-86 | `docs/specs/data_model.md` (positions) | The seed and insert check also covers `portfolio_id` and `total_cost`. `811686395` | AC 1: fails on an insert that omits either column, passes on the current seeds. AC 2: `tests/test_fees_paid_not_null_invariant.py` passes in CI | Pass | None |
| ST-87 | `docs/specs/frontend/pages/trade_plan.md` v1.46 §2 | UK cases for "Plan this", with the ticker form ruled by the user (`BP.L`, market UK). `004251f3c` | AC 1: SC-PT-08 to SC-PT-09b: a UK signal and a UK screener row open a pre-filled plan with that form and the right Signal Context | Pass | None |
| ST-88 | `docs/specs/frontend/pages/signals.md`; `screener_results.md` | Phone-width cases for both action areas. `004251f3c` | AC 1: SC-PT-10 and SC-PT-11 at 375 px: every action visible and inside its card or cell, no sideways page scroll. On the Screener, the test scrolls the table sideways to reach each action | Pass | None |
| ST-89 | N/A: test isolation only | The sizing test no longer depends on state left by earlier tests. `db8ba6b25` | AC 1: passes alone, in the reported subset (1,515 passed) and in the full suite (CI) | Pass with notes | None |
| ST-90 | `docs/specs/frontend/pages/positions.md` | Staging check, 2026-12-30, by the engine for the QA & Testing Owner (DEL-20261230-06) | AC 1: see "Staging check of US positions" below: up shows `PROFITABLE` with View Trail, down shows `LOSING` without it, both agree with the Risk page | Pass | None |
| ST-91 | `docs/qa/arc2_e2e_qa_protocol.md` v1.2 §5.1 | First staging run of M-01 to M-06, 2026-12-30, by the engine for the QA Lead (DEL-20261230-07). `ff5b93057` | AC 1: six results recorded below. AC 2: the one unexpected result (staging fee rates) is filed as BLG-QA-303 | Pass | None |
| ST-92 | `docs/specs/frontend/pages/dashboard.md` §1B | "Stops moved" tested on Tuesday, Saturday and Sunday clocks and near UTC midnight. `6a692bfb4` | AC 1: SC-TL-09d and SC-TL-09e state which dated moves show and which do not. AC 2: both run in CI | Pass | None |
| ST-93 | `docs/specs/frontend/pages/journal.md` | The red-flag test types one key at a time. `71447ec14` | AC 1: SC-JNL-17: no request for `A`, `AA` or `AAP`, one for `AAPL`, 300 ms after the last key | Pass | None |
| ST-94 | `docs/specs/frontend/design_system.md` v1.44 | The colour token check reads class names with a JS parser. `6152e956b`, `dd874a9e4` | AC 1: the multi-line and template-literal fixtures fail the check. AC 2: it passes on today's pages with the same allowances (`src/lib/pageColourTokens.test.js`) | Pass | None |
| ST-95 | `claude/cycles/velocity_metrics.md` v1.5 | Accepted P2 and `DEV-*` counts per release, v9.13 to v9.21, and a rule to add a row at each closure. `ea08ace49`, `f5214243d` | AC 1: v9.13 to v9.17 filled in from each verification report. The next shipped release (v9.22) is post-merge (BLG-QA-273) | Pass | None |
| ST-96 | `docs/specs/frontend/performance_budget.md` v2.4 §5 | Each Performance baseline row names its commit. `57abf16a4` | AC 1: `31008092` was measured without the Strategy Benchmark section, `f9f4a4e4` and `d6d2db42` with it (git ancestry) | Pass | None |
| ST-97 | `claude/system/templates/qa_evidence_template.md` | The state check fails a merged EPIC's log that neither names its scenario files nor gives a full CI run of their suite. `46483a0c4`, `21b5b1c5d` | AC 1 and 2: failing and passing cases in `tests/test_check_execution_state_consistency.py` (73 passed) | Pass | None |

**Staging check of US positions (ST-90, 2026-12-30, live rate 1.2712)**

| Position | Entry → price | P&L | Badge | View Trail | `display_status` | Risk page |
|----------|---------------|-----|-------|------------|------------------|-----------|
| VZ, 29 days | $46.50 → $51.41 | +10.6% | `PROFITABLE` | Shown | `PROFITABLE` | `PROFITABLE` |
| PEP, 29 days | $155.00 → $140.15 | −9.6% | `LOSING` | Not shown | `LOSING` | `LOSING` |

**Staging run of the write-through checks (ST-91, 2026-12-30, tester: Sprint Execution Engine)**

| # | Result on staging | As expected |
|---|-------------------|-------------|
| M-01 | KO plan, Start Trade, Create Position: plan `active` with `position_id` set; "Linked to trade plan for KO." | Yes |
| M-02 | VZ entered without Start Trade: its one plan linked. PEP, with no plan: "No matching plan found — logged unlinked." | Yes |
| M-03 | CSCO with two unlinked plans: the newer linked, the older stayed `draft` and unlinked | Yes |
| M-04 | KO full exit: trade row written, plan `closed` with its "Closed" badge, Plan vs Reality 200 | Yes |
| M-05 | KO partial exit (2 of 5): its own trade row and Plan vs Reality; position open, plan `active` | Yes |
| M-06 | R achieved 0.46 and 1.15 (planned stop $88.00), R target 2, stop discipline `minor_deviation` ($87 against $88), entry delta +0.53% ($94.50 against $94.00). All match a hand calculation | Yes |

Plan, position and trade rows were read back from the staging database with read-only queries. The stored `planned_entry_price` is 94.00, the plan's own figure, so ST-54 is confirmed on staging.

**Notes for the reviewer**

- **Staging data left in place, as ruled:** 4 trade plans, 4 positions (3 still open) and 2 trades. Plans, positions and exits carry "QA ST-91" in their text. VZ and PEP served both stories and also carry "QA ST-90". Production was not touched.
- **Staging's fee rates are wrong (BLG-QA-303, P3):** both rates are stored as 0.5 (50%), from the seed files. The KO exits were above entry but stored as losses of £146.30 and £214.14. This does not affect the results above, which do not use fees. Production's rates are correct: 0.0015 and 0.005, by a read-only query on 2026-12-30.
- **M-06 wording:** the protocol said R is measured from the initial stop. Since v9.20 (BLG-BE-245) it is measured from the plan's stop, so the protocol now says so.
- **ST-85:** the AC names the `--popover` token. Both dialogs use `--background`, which holds the same value in both themes, so the test checks that value.
- **ST-89:** the original failure no longer appears in the subset, because the test order has changed since. The leak was proved by setting the leaked state by hand: the old test fails and the new one passes.
- **Running part of the backend suite can fail (BLG-QA-304, P3):** the last third of the files, run alone, gave 53 failures. The cause is `tests/test_replay_router.py`, which this EPIC does not change, when it is the first file to import the app. The four affected files pass when run together without it, and the full suite passes in CI.
- **ST-97, older logs:** 21 logs in 18 closed cycles would fail the new rule, the newest being v9.21 EPIC-01 and EPIC-04. Closed-cycle logs are not corrected retrospectively. An earlier version of this note said three.
- **ST-83, records that keep the old IDs:** the v3.4 EPIC-01 log and the v6.1 lessons learnt are Class 3, and the v6.1 EPIC-03 log carries a Director of Quality counter-sign. They were edited at first and have been restored. The old-to-new list is in `scripts/check_e2e_scenario_id_uniqueness.py`.
- **ST-94, a failing colour check no longer blocks a merge (BLG-QA-305, P3):** the check moved from pytest, which is required on `main`, to Jest, which is not.
- **Reviews on #2645 (`0b384a094`):** Director of Quality and Product Owner agents, both Approved with Comments (comment 8228426045), no must-fix. Fixed: DoQ 1 to 7 and PO 2, 4, 5 and 7. Filed: PO 1 (BLG-QA-305), and PO 3, PO 8 and DoQ 8 (BLG-GOV-453). DoQ 9 and PO 6 are answered: production's fee rates were checked and are correct.

**Checks:** AC coverage: all 15 stories, every AC named in its row · Frontend testing gate: N/A — no app code changed; the only `src/` change is a Jest test · Testing-gap consistency: BLG-QA-303, 304 and 305 filed · Governance self-consistency: no governance prompt changed

**QA test coverage:** Scenarios run: full backend suite, CI run 52799054965; full Playwright suite, CI run 52799055034 (8 shards); Jest, CI run 52799055144; all passed at `cb6ba50a4`. Later commits change documents and the state file only · Regression areas: Trade Plan, Signals, Screener, Dashboard, Journal, Positions, Risk, position sizing, seed data · Known deviations: none found

## DoQ Sign-Off

- [x] All acceptance criteria verified against canonical spec
- [x] No unresolved P0 or P1 deviations
- [x] Regression areas checked
- [x] Direct URL construction (not via api.*) exposes its URL-base variable: N/A — no app code changed
- [x] Strategy values checked: N/A — no stop, grace, ATR, exit or sizing logic touched
- Signed off by: Sprint Execution Engine (agent-mediated, Director of Quality role — §5.3)
- Date: 2026-12-30
- Comments: Signed at `6152e956b` and re-checked at `cb6ba50a4` after the review fixes: CI Pytest 52799054965, Playwright 52799055034 and Frontend Unit Tests 52799055144 passed. Rulings by the user, in session, 2026-12-30: ST-87 ticker form (DEL-20261230-05), ST-90 go-ahead (DEL-20261230-06), ST-91 go-ahead (DEL-20261230-07). Post-merge: BLG-QA-273 (ST-95, v9.22 row).

## Merge Gate Confirmations

- **QA sign-off:** Director of Quality (the user, human), given in session 2026-12-30 for PR #2645 at head `10c1d848c`; recorded in PR comment 8228868587
- **Product Owner acceptance:** Product Owner (the user, human), given in the same answer and recorded in the same comment
- **Merge:** PR #2645 at head `10c1d848c`, merged by Claude Code at the user's request in the same answer, under the account sachiv1984, 2026-12-30T17:31:16Z, merge commit `1bdbf6a8b`. CI on that head: 64 checks passed, 6 skipped
- **P1/P2 found defects filed during this EPIC:** none. Four P3 items were filed: BLG-QA-303, BLG-QA-304, BLG-QA-305 and BLG-GOV-453
