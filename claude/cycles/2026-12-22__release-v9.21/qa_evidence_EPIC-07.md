Owner: Director of Quality
Class: Planning Document (Class 4)
Status: Active
Last Updated: 2026-12-29

# QA Evidence — EPIC-07: Specifications and Data Definitions

**EPIC:** EPIC-07 — Specifications and Data Definitions · **Cycle:** 2026-12-22__release-v9.21 · **Sprint goal:** `sprint_goal.md`
**Test scenarios used:** `tests/test_check_data_model_drift.py`, `tests/test_compute_effort_weighted_pvr.py`, `tests/test_upstream_call_helper.py`
**Rules:** `claude/system/templates/qa_evidence_template.md` Part 2 (result values, AC coverage, gates, sign-off formats).

| ST Item | Spec Reference | What was built | Acceptance criteria | Result | Deviations |
|---------|----------------|----------------|---------------------|--------|------------|
| ST-67 | `si02_drift_score.md` §2.4 v1.4; `data_model.md` v2.90 | The linked-trade-plan query joins `trade_history.position_id`. `864158a2e`, `0000bfe8e` | AC 1: §2.4 and its changelog row. Production run 2026-12-29, about 11:11 UTC, read-only, query shown to the user first: corrected join 5, old join 0, of 26 closed trade rows; the gate needs 20 and is not met. AC 2: `si02_drift_score.md`, `data_model.md`, `staging_setup.md` fixed; `current_roadmap.md` §5 filed; the backend, `metrics_definitions.md` and BLG-FEAT-30 do not use it | Pass | None. BLG-SPEC-251 tracks the roadmap query |
| ST-68 | `data_model.md`; `check_data_model_drift.py` | The drift check reads `--` inside a quoted default correctly and compares NaN, Infinity and empty arrays by value. `2104ced16`, `42f0cbe5f` | AC 1, AC 2: `test_check_data_model_drift.py`. AC 3: the drift, orphan and dashboard tests pass in CI | Pass | None |
| ST-69 | `external_api_dependency_register.md` v1.5; `external_api_credential_inventory.md` v1.8 | News comes from Alpaca, not newsapi.org. The unused Stooq and Twelve Data fetchers are deleted. `77b4820c4` | AC 1: both documents read against `news_service.py` and `screener_data_service.py`. AC 2: fetchers removed; CI Pytest passes | Pass | None. BLG-SEC-55 filed: other Alpaca key documents name the wrong variables |
| ST-70 | `position_endpoints.md` v2.31.2; `signal_endpoints.md` v1.17; `openapi.yaml` 3.71.2; `dashboard.md` v4.22; `signals.md` v0.13 | The unknown market regime is documented on three endpoints; two page specs state only the ruling in force. `32609b3df` | AC 1: each contract read against `check_market_regime()`, the risk-off job and the signal service; `openapi.yaml` matches. AC 2: grep finds no regime "last known" or "risk-on with a warning". Dashboard Card 4 was removed in v9.15 and is now marked so | Pass | None |
| ST-71 | `metrics_definitions.md` v1.50.0; `ai_endpoints.md` v1.50; `ai_feature_touchpoint_register.md` v1.1 | The retired `generate-thesis` endpoint is out of live documents; Thesis Adoption Rate is retired. `85efbf90c` | AC 1: the grep finds only historical references, dated records and a note that the endpoint is retired. AC 2: marked retired, ruling DEL-20261229-01. The story counted five live AI endpoints; there are six, and the monthly P&L summary is added | Pass | None. BLG-BE-260 filed: that summary's sampling call is unguarded |
| ST-72 | `strategy_version_comparison_contract.md` v0.2.2; `metrics_definitions.md` v1.50.1 | `win_rate` is defined by `pnl > 0`, on a 0.0–1.0 scale. `32609b3df` | AC 1: matches `get_version_trade_metrics()` and §Win Rate. AC 2: §Win Rate names the endpoint and its scale | Pass | None |
| ST-73 | `metrics_definitions.md` Appendix F | Estimates in hours or minutes convert to days. `9e6a3e161`, `42f0cbe5f` | AC 1 (1.25 and 0.15) and AC 2 (parity): `test_compute_effort_weighted_pvr.py`. AC 3: script output identical before and after; readings 0.457, 0.115, 0.109, 0.024, 0.104 | Pass | None |
| ST-74 | `data_model_positions_dictionary.md` §5.2; `metrics_definitions.md` | The dictionary says why open and closed P&L use different bases. `924c2990f` | AC 1: ruling DEL-20261229-02, keep both. AC 2: reasons in §5.2 | Pass | None |
| ST-75 | `data_model_positions_dictionary.md` §5.3; `position_endpoints.md`; `portfolio_endpoints.md` | `pnl_pct` is documented as the native price change, as the code computes it. `924c2990f` | AC 1: §5.3 and the `pnl_pct` row match the code. AC 2: ruling DEL-20261229-03, the code is canonical | Pass | None |
| ST-76 | `design_system.md` §Buttons v1.40 | "Daily Monitor" is listed as a secondary button. `32609b3df` | AC: in the secondary list, not the primary; `DailyMonitor.js` uses `variant="outline"` | Pass | None |

**Checks:** AC coverage: all 10 stories, every AC named in its row · Frontend testing gate: N/A — no `src/` file changed · Testing-gap consistency: BLG-BE-260 is the only one and no other story shares its shape · Governance self-consistency: N/A (no `claude/system/` file changed) · AI evidence: prompt templates unchanged; no AI output changes

**QA test coverage:** Scenarios run: every path under "Test scenarios used", and the full suite in CI Pytest run 52512491410 · Regression areas: screener price fetching, upstream call timeouts, data model drift check, effort-weighted PVR · Known deviations: none found — all deviation checks completed

## DoQ Sign-Off

- [x] All acceptance criteria verified against canonical spec
- [x] No unresolved P0 or P1 deviations
- [x] Regression areas checked
- [x] Direct URL construction (not via api.*) exposes its URL-base variable: N/A — no `src/` file changed
- [x] Strategy values checked: ST-70 — §4.2.1 and §8.2 (unknown regime), §9.1 (unconfirmed split); documentation only
- Signed off by: Sprint Execution Engine (agent-mediated, Director of Quality role — §5.3)
- Date: 2026-12-29
- Comments: Signed by the engine that built the work; no separate review agent was used for the sign-off. Two medium code reviews ran: the first covered ST-68, ST-69 and ST-73 (4 findings: 2 fixed, 2 filed together as BLG-SEC-55), the second ST-71 (3 findings, all fixed). ST-71, ST-74 and ST-75 rest on the user's rulings of 2026-12-29, given as metrics owner and data model owner. The ST-72 metric note is agent-mediated. CI: every workflow run on `32609b3df` succeeded, including Pytest 52512491410 and Playwright 52512491551; ST-69's own commit `77b4820c4` passed Pytest 52511458867. Later commits change only the backlog, `data_model.md`, this file and `execution_state.json`. A local full run had 4 failures, all of which pass in CI: one also fails on `main` locally; two come from a leftover local `backend/mutants/` folder; one (`test_sizing_concentration.py`) failed only in the full run and passed when its file was run with two others, cause not found. Render keys: the user reports on 2026-12-29 that the unused `TWELVE_DATA_API_KEY` is removed from production and was not listed on staging.

## Merge Gate Confirmations

- **QA sign-off and Product Owner acceptance:** given by the user, holding both roles, in session 2026-12-29, before the merge and at the merged head `c55288cb2`; recorded in PR comment 8185002416. The agent-mediated reviews are PR comment 8184981513 (both Approved with Comments).
- **Merge:** PR #2515, 2026-12-29T12:17:32Z, merge commit `15906c5aa`, run by the engine under the user's GitHub account (sachiv1984) at the user's request. Every required check had passed, and so had Pytest Phase B. The advisory Backend Test Coverage Report was still running.
- **P1/P2 found defects filed during this EPIC:** BLG-SPEC-251 (P2) and BLG-SEC-55 (P2), both documentation, filed with the user's approval on 2026-12-29. Filed after the merge from a user question: BLG-GOV-447 and BLG-OPS-250 (both P2). Accepted by the user as Product Owner and Director of Quality, in session 2026-12-29 (PR #2517 comment 8190855443), as known issues to fix in v9.22
