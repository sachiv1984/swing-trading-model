Owner: PMO Lead
Class: Operational Record (Class 3)
Status: Active
Last Updated: 2026-12-29
Cycle: 2026-12-22__release-v9.21

---

# Sprint Close Record — 2026-12-22__release-v9.21

## Sprint Goal

Restore earnings dates, sectors and gap-risk warnings on production, and show before month end which holdings fall outside the momentum ranking and each open position's R. Close the DL-089 access-control row with recorded live checks, and settle which AI output checks the planned rebuild replaces while fixing the debrief focus sentence. Clear the rest of the 90-story backlog slice: dependency upgrades, test-suite health, spec corrections, and engine prompts and state file back under the single-read limit.

## Items Done

86 of 90 in-scope stories are merged to `main` across 8 EPICs; 4 were returned to the backlog. The total matches the sealed `sprint_backlog.md` ("Scope confirmed: 90 stories across 8 EPICs") and the 90 stories in `stage4_backlog_slice.md`. Every merged story has `acceptance_verified: true` and `deviations_filed: true`. EPICs are listed in merge order.

### EPIC-02 — Production Data and Operations (PR #2502, merged 2026-12-23T10:41:49Z, merge commit `4b56029ac`)

| ST | Title | Classification | Commit SHA | Spec reference(s) |
|----|-------|----------------|------------|--------------------|
| ST-12 | Restore earnings dates, sectors and gap-risk warnings on production while Yahoo refuses its session token | delegated_backend | `5965fd25d` | `docs/specs/api_contracts/earnings_endpoints.md`; `docs/specs/data_model.md#DS-50`; `docs/operations/data_provider_risk_assessment.md` |
| ST-13 | Keep the nightly-stop staleness check meaningful when the free instance restarts | autonomous | `9a139a2d2` | `docs/specs/api_contracts/health_endpoints.md`; `docs/specs/data_model.md#DS-48` |
| ST-14 | Review api_call_log retention: 24 MB, 57% of the production database | delegated_decision | `5e5b56530` | `docs/ops/ai_audit_log_retention_policy.md`; `docs/operations/application_log_retention_policy.md` |
| ST-15 | Alert within one trading day when a data provider feature has no successful call | autonomous | `a2fbeeafc` | `docs/ops/data_pipeline_cost_baseline.md#5` |
| ST-16 | Run the nightly position jobs against staging, or say on staging that they do not run | autonomous | `a2fbeeafc` | `docs/infrastructure/staging_setup.md#6` |
| ST-17 | Repeat the Stop Freshness manual check with stamped positions | delegated_qa | `80e461383` | `docs/specs/metrics_definitions.md` |
| ST-18 | Check the tax-year report against current data before the 5 April 2027 year end | autonomous | `80e461383` | `docs/specs/api_contracts/reports_endpoints.md` |
| ST-19 | Log the nightly screener run's server-side duration | autonomous | `1608b3704` | `docs/specs/data_model.md#DS-49` |
| ST-20 | Choose an automated path for the monthly CI usage report's pull request | delegated_decision | `22fd65054` | `docs/ops/scheduled_workflows_inventory.md` |
| ST-21 | Confirm on main that governance-only PRs skip the five code-test suites | autonomous | `95f03fcf0` | `docs/ops/ci_pipeline_baseline.md` |
| ST-22 | Record DS-39 momentum_signal_runs Live Confirmation on staging and production | autonomous | `5965fd25d` | `docs/specs/data_model.md#DS-39` |
| ST-23 | Give the visual snapshot workflow permission to push regenerated baselines | autonomous | `95f03fcf0` | `.github/workflows/update-visual-snapshots.yml` |
| ST-24 | Update the Anthropic key's Scope and key type in the credential inventory and security register | delegated_backend | `7df4d2d05` | `docs/security/api_key_security_register.md`; `docs/ops/external_api_credential_inventory.md`; `docs/security/anthropic_api_key_scope_review.md#3.4` |
| ST-25 | Poll the GitHub Pages front end as well as the API's /health | autonomous | `e9a920fce` | `docs/ops/scheduled_workflows_inventory.md` |

### EPIC-03 — Access Control and Security (PR #2505, merged 2026-12-23T13:52:48Z, merge commit `fde067762`)

| ST | Title | Classification | Commit SHA | Spec reference(s) |
|----|-------|----------------|------------|--------------------|
| ST-26 | Put access control in front of the front end and the API | autonomous | `48ec8756b` | `docs/ops/access_control_runbook.md`; `docs/operations/credential_policy.md`; `docs/security/threat_model.md` |
| ST-27 | Check the Worker's edge secret before deploying it, and turn off Worker preview URLs | autonomous | `69662df99` | `docs/ops/access_control_runbook.md`; `edge/deploy.sh` |
| ST-28 | Turn on row-level security for every table the backend creates, and check it in CI | autonomous | `d0f54f1fb` | `docs/specs/data_model.md` |
| ST-29 | Drop the unused allow_credentials flag from the API's CORS middleware | autonomous | `4fd9f7394` | `docs/infrastructure/cors_allow_list.md` |
| ST-30 | Send `Cache-Control: no-store` on every API response that carries portfolio data | autonomous | `4ad2eb63c` | `docs/specs/api_contracts/conventions.md`; `docs/reference/openapi.yaml` |

### EPIC-01 — Month-End Visibility and Frontend Fixes (build-and-ship) (PR #2506, merged 2026-12-23T17:13:49Z, merge commit `61fd80b15`)

| ST | Title | Classification | Commit SHA | Spec reference(s) |
|----|-------|----------------|------------|--------------------|
| ST-01 | Show which holdings are outside the momentum ranking on Positions and the Dashboard, before month end | autonomous | `3f416bb17` | `docs/specs/frontend/pages/positions.md`; `docs/specs/frontend/pages/dashboard.md`; `docs/specs/api_contracts/position_endpoints.md`; `docs/reference/openapi.yaml`; `docs/specs/metrics_definitions.md` |
| ST-02 | Show each open position's open R on Positions | autonomous | `403cd4fc0` | `docs/specs/metrics_definitions.md`; `docs/specs/frontend/pages/positions.md`; `docs/specs/api_contracts/position_endpoints.md`; `docs/reference/openapi.yaml` |
| ST-03 | Positions page exit failures still use a browser alert; adopt ExitModal's inline error | autonomous | `403cd4fc0` | `docs/specs/frontend/pages/positions.md` |
| ST-04 | Stop Freshness panel: fix the 48 h and negative-age formats, follow page refresh, and explain its states | autonomous | `9d7d9abc1` | `docs/specs/frontend/pages/system_status.md` |
| ST-05 | Decide whether Stop Freshness needs a staleness threshold | autonomous | `403cd4fc0` | `docs/specs/metrics_definitions.md` |
| ST-06 | Mark a position's price as stale when the live price fetch fails | autonomous | `841f87543` | `docs/specs/frontend/pages/positions.md` |
| ST-07 | Plain-language guidance when Trade Entry has no valid stop, and no internal references in stop-rule errors | delegated_decision | `841f87543` | `docs/specs/frontend/components/position_form.md`; `docs/specs/api_contracts/portfolio_endpoints.md` |
| ST-08 | Mark code-written notes in AI briefing and chat answers as system-added | autonomous | `e7a792489` | `docs/specs/api_contracts/ai_endpoints.md`; `docs/reference/openapi.yaml`; `docs/specs/frontend/pages/dashboard.md`; `docs/specs/frontend/pages/positions.md` |
| ST-09 | Remove five uncalled state-changing client methods | autonomous | `d8f6485e2` | Not applicable: Removes uncalled client methods; no spec describes them |
| ST-10 | Daily Position Monitor footer says "All positions healthy" while an in-grace position is below its stop | autonomous | `0a29ea2e1` | `docs/specs/frontend/pages/positions.md` |
| ST-11 | Add `aria-expanded` and `aria-controls` to the SI-02 Gate Status toggle | autonomous | `9a4938805` | `docs/specs/frontend/patterns/gate_status_indicator.md` |

### EPIC-04 — AI Output Correctness (PR #2507, merged 2026-12-24T08:01:13Z, merge commit `4d5adbd00`)

| ST | Title | Classification | Commit SHA | Spec reference(s) |
|----|-------|----------------|------------|--------------------|
| ST-31 | Rule which open §13.2 output-check items the BLG-AI-43 rebuild subsumes | delegated_decision | `cf589d62d` | `claude/strategy/strategy_rules.md#13.2`; `claude/backlog/backlog.md` |
| ST-32 | Stop the debrief focus sentence repeating note dates and rewording note numbers | autonomous | `174026a7f` | `docs/specs/api_contracts/trade_endpoints.md` |
| ST-33 | Label what each number in the debrief prompt is, so the focus sentence states it correctly | autonomous | `174026a7f` | `docs/specs/api_contracts/trade_endpoints.md` |
| ST-34 | Check the debrief focus sentence's day counts and stop-history claims, which the number check cannot see | autonomous | `174026a7f` | `docs/specs/api_contracts/trade_endpoints.md` |
| ST-35 | Debrief focus sentence on a gap through the stop implies the unmoved stop caused the loss | autonomous | `174026a7f` | `docs/specs/api_contracts/trade_endpoints.md`; `claude/strategy/strategy_rules.md#13.2` |
| ST-39 | One shared set of advice and non-advice sentences for every §13.2 output check | autonomous | `492ea6984` | `docs/specs/qa/ai_s13_boundary_test_suite.md`; `claude/strategy/strategy_rules.md#13.2` |
| ST-40 | Withheld briefing and chat copy hints at the advice it hides and invites rephrasing | autonomous | `492ea6984` | `docs/specs/api_contracts/ai_endpoints.md`; `docs/specs/frontend/pages/dashboard.md` |
| ST-41 | Rule-cited trailing-stop and sizing wording is withheld by the briefing and chat check | autonomous | `492ea6984` | `docs/specs/qa/ai_s13_boundary_test_suite.md`; `docs/specs/api_contracts/ai_endpoints.md` |
| ST-43 | Review the first live quarterly AI output sample from production | autonomous | `99268d06a` | `claude/strategy/strategy_rules.md#13.2`; `claude/strategy/strategy_rules.md#13.5` |

### EPIC-05 — Backend Correctness and Dependency Upgrades (PR #2512, merged 2026-12-24T12:05:24Z, merge commit `af8972068`)

| ST | Title | Classification | Commit SHA | Spec reference(s) |
|----|-------|----------------|------------|--------------------|
| ST-44 | Link override events to their position, and bound the AI debrief's flags to the trade's window | autonomous | `4f8622607` | `docs/specs/data_model.md#DS-51`; `docs/specs/api_contracts/red_flag_journal.md`; `docs/specs/api_contracts/trade_endpoints.md` |
| ST-45 | Detect the live month-end on the exchange calendar, not weekdays only | autonomous | `4f8622607` | `claude/strategy/strategy_rules.md#8.4`; `docs/specs/api_contracts/signal_endpoints.md`; `docs/specs/api_contracts/position_endpoints.md` |
| ST-46 | Decide whether checklist_skipped should count plans rather than saves | autonomous | `4f8622607` | `docs/specs/api_contracts/red_flag_journal.md` |
| ST-47 | Monthly P&L narrative treats missing restatement fields as "not restated" | autonomous | `4f8622607` | `docs/specs/api_contracts/reports_endpoints.md` |
| ST-48 | Upgrade the anthropic Python SDK from 0.105 to 2.x | autonomous | `6a6cae8c5` | Not applicable: Dependency version change only; no spec describes it. |
| ST-49 | Remove the unused SQLAlchemy dependency | autonomous | `ea40a20c0` | Not applicable: Dependency version change only; no spec describes it. |
| ST-50 | Upgrade reportlab from 4.2 to 5.x and test the tax-year PDF build | autonomous | `df9cf97a6` | Not applicable: Dependency version change only; no spec describes it. |
| ST-51 | Upgrade uvicorn from 0.24 to 0.54 | autonomous | `8e942b7f6` | Not applicable: Dependency version change only; no spec describes it. |
| ST-52 | Upgrade framer-motion from 12 to 14 with a design check | delegated_qa | `7c7a4751b` | Not applicable: Dependency version change only; no spec describes it. |
| ST-53 | Upgrade lucide-react from 0.563 to 1.x with a design check | delegated_qa | `5178bf37b` | Not applicable: Dependency version change only; no spec describes it. |

### EPIC-07 — Specifications and Data Definitions (PR #2515, merged 2026-12-29T12:17:32Z, merge commit `15906c5aa`)

| ST | Title | Classification | Commit SHA | Spec reference(s) |
|----|-------|----------------|------------|--------------------|
| ST-67 | Correct the SI-02 linked-trade-plan definition: join trade_history.position_id, not trade_history.id | autonomous | `864158a2e` | `docs/specs/metrics/si02_drift_score.md`; `docs/specs/data_model.md` |
| ST-68 | check_data_model_drift.py: strip SQL comments only outside quotes, and fix two default-normalisation false positives | autonomous | `42f0cbe5f` | `docs/specs/data_model.md`; `scripts/check_data_model_drift.py`; `tests/test_check_data_model_drift.py` |
| ST-69 | Correct the external API dependency register and credential inventory for Alpaca news and the inactive Stooq and Twelve Data fetchers | autonomous | `77b4820c4` | `docs/ops/external_api_dependency_register.md`; `docs/ops/external_api_credential_inventory.md`; `tests/test_upstream_call_helper.py` |
| ST-70 | Document the unknown-regime response shapes on three endpoints, and drop the unruled branches from two page specs | autonomous | `32609b3df` | `docs/specs/api_contracts/position_endpoints.md`; `docs/specs/api_contracts/signal_endpoints.md`; `docs/reference/openapi.yaml`; `docs/specs/frontend/pages/dashboard.md`; `docs/specs/frontend/pages/signals.md` |
| ST-71 | Remove the retired generate-thesis endpoint from live documents | delegated_decision | `85efbf90c` | `docs/specs/metrics_definitions.md`; `docs/specs/api_contracts/ai_endpoints.md`; `docs/governance/ai_feature_touchpoint_register.md` |
| ST-72 | Strategy version comparison contract defines `win_rate` by R, the code by P&L | autonomous | `32609b3df` | `docs/specs/api_contracts/strategy_version_comparison_contract.md`; `docs/specs/metrics_definitions.md` |
| ST-73 | Effort-weighted PVR weighs every hour-scale estimate at 0.15 days, including `M (~10 hrs)` | autonomous | `42f0cbe5f` | `docs/specs/metrics_definitions.md`; `tests/test_compute_effort_weighted_pvr.py` |
| ST-74 | Open-position unrealised pnl uses a different basis from realised pnl | delegated_decision | `924c2990f` | `docs/specs/data_model_positions_dictionary.md`; `docs/specs/metrics_definitions.md` |
| ST-75 | positions.pnl_pct is the native price change, not pnl / total_cost as the dictionary says | delegated_decision | `924c2990f` | `docs/specs/data_model_positions_dictionary.md`; `docs/specs/data_model.md`; `docs/specs/api_contracts/position_endpoints.md` |
| ST-76 | List "Daily Monitor" as a secondary button in design_system.md | autonomous | `32609b3df` | `docs/specs/frontend/design_system.md` |

### EPIC-06 — Test Suite Health (PR #2516, merged 2026-12-29T14:36:45Z, merge commit `c5b373d6b`)

| ST | Title | Classification | Commit SHA | Spec reference(s) |
|----|-------|----------------|------------|--------------------|
| ST-54 | Validate the shared Playwright mocks against the OpenAPI response schemas in CI | autonomous | `84f2a8c42` | `scripts/check_e2e_mock_schemas.py`; `docs/reference/openapi.yaml`; `tests/test_check_e2e_mock_schemas.py`; `tests/e2e/fixtures/mock-schema-known-mismatches.json`; `.github/workflows/playwright.yml` |
| ST-55 | Mutation-test the P&L, FX and exit paths and refresh the strategy-rule traceability matrix | autonomous | `440df7002` | `tests/test_pnl_fx_mutation_gaps.py`; `tests/test_exit_position_values.py`; `docs/testing/mutation_testing_pilot_sizing_and_stop_ratchet.md`; `docs/testing/strategy_rule_test_traceability_matrix.md` |
| ST-56 | Cut fixed waits, record shard durations, triage skips and open QA items, and file the test-health report | autonomous | `440df7002` | `docs/testing/test_health_report_2026-12-29.md`; `tests/e2e/system-status.spec.js`; `tests/e2e/signal-card.spec.js`; `tests/e2e/reports-performance-tab.spec.js` |
| ST-57 | Regenerate the state-changing action inventory from a full-suite call log | autonomous | `440df7002` | `docs/testing/state_changing_action_coverage.md`; `tests/e2e/state-changing-actions.spec.js`; `src/pages/TradeEntry.js` |
| ST-58 | Keep the state-changing action inventory in step with the code | autonomous | `84f2a8c42` | `tests/test_state_changing_action_inventory.py`; `docs/testing/state_changing_action_coverage.md`; `scripts/check_frontend_api_calls.py`; `tests/test_check_frontend_api_calls.py` |
| ST-59 | Assert the Post-Trade Debrief button text colour directly | autonomous | `a411973b6` | `tests/e2e/trade-debrief.spec.js` |
| ST-60 | Stop the frontend route check passing a literal path through a parameter route | autonomous | `494138155` | `scripts/check_frontend_api_calls.py`; `tests/test_check_frontend_api_calls.py` |
| ST-61 | Test that live signal generation gives no entry signals for an unknown market | autonomous | `ba18ebf79` | `claude/strategy/strategy_rules.md`; `tests/test_momentum_signal_run_marker.py`; `tests/test_upstream_call_helper.py` |
| ST-62 | Rebalance the Playwright shards: shard 1 sets the E2E critical path | autonomous | `440df7002` | `scripts/playwright_shards.py`; `tests/e2e/shard-durations.json`; `docs/ops/ci_pipeline_baseline.md`; `.github/workflows/playwright.yml`; `tests/test_playwright_shards.py` |
| ST-63 | Stub the backoff sleep in the retry tests instead of sleeping for real | autonomous | `ba18ebf79` | `backend/utils/retry.py`; `tests/test_momentum_signal_run_marker.py`; `tests/test_upstream_call_helper.py` |
| ST-64 | Add pytest --durations output to the CI Pytest Suite | autonomous | `d95c2f72d` | `.github/workflows/ci-tests.yml`; `docs/ops/ci_pipeline_baseline.md` |
| ST-65 | Suppress the ⌘K tip toast in Playwright by default | autonomous | `a411973b6` | `tests/e2e/fixtures/api-status-guard.js` |
| ST-66 | Cover the Strategy Benchmark unmapped exit-reason fallback in the Trade Log contrast scan | autonomous | `a411973b6` | `tests/e2e/strategy-benchmark.spec.js` |

### EPIC-08 — Governance Process and Record Fixes (PR #2517, merged 2026-12-29T15:53:33Z, merge commit `4871236a2`)

| ST | Title | Classification | Commit SHA | Spec reference(s) |
|----|-------|----------------|------------|--------------------|
| ST-77 | Archive Resolved escalation records out of .claude_current_state.json | autonomous | `32bf76079` | `claude/system/state_schema.json`; `claude/system/execution_prompt.md`; `claude/system/post_ship_closure.md`; `scripts/archive_resolved_escalations.py` |
| ST-78 | Fail a new P1/P2 backlog item for the active cycle that has no Merge Gate acceptance row | autonomous | `d313f2198` | `scripts/check_p1p2_acceptance.py`; `claude/system/execution_prompt.md` |
| ST-79 | Split P3 into P3-next and P3-parked so the ready pool counts only what a release could take | autonomous | `47c1651e9` | `claude/system/release_planning_prompt.md`; `claude/system/backlog_management_prompt.md`; `claude/roadmap/ready_pool_history.md` |
| ST-80 | Plan production-only acceptance checks at Sprint Planning and run them at Delivery Verification | autonomous | `a2946ae80` | `claude/system/sprint_planning_prompt.md`; `claude/system/delivery_verification_prompt.md` |
| ST-81 | Run the first §13.5 semi-annual re-attestation and decide the weekend-gap deviation by 2027-02-06 | delegated_decision | `454443c45` | `claude/strategy/strategy_rules.md`; `docs/product/decisions/section13_reattestation_log.md` |
| ST-82 | Roadmap §7.2: compute the role-share rows read-only, and append them only in the STEP 9 write | autonomous | `5c4a9818b` | `claude/system/roadmap_prompt.md`; `claude/system/roadmap_prompt_appendix.md` |
| ST-83 | Split `execution_prompt.md` into a core plus an appendix so it fits a single read | autonomous | `c419e9d41` | `claude/system/execution_prompt.md`; `claude/system/execution_prompt_appendix.md` |
| ST-84 | Split `shared_standards.md` into a core plus an appendix so it fits a single read | autonomous | `da0b6dd1e` | `claude/system/shared_standards.md`; `claude/system/shared_standards_appendix.md` |
| ST-85 | Trim or split `post_ship_closure.md` so it fits a single read | autonomous | `5f86fb1dc` | `claude/system/post_ship_closure.md`; `claude/system/post_ship_closure_appendix.md` |
| ST-86 | Split `release_planning_prompt.md` so it fits a single read | autonomous | `373da739c` | `claude/system/release_planning_prompt.md`; `claude/system/release_planning_prompt_appendix.md` |
| ST-87 | Let compute_effort_weighted_pvr.py take the window as an argument | autonomous | `5c4a9818b` | `scripts/compute_effort_weighted_pvr.py`; `claude/system/roadmap_prompt.md`; `claude/system/roadmap_prompt_appendix.md` |
| ST-88 | Append the role-share history row at post-ship closure | autonomous | `ad7d93a39` | `claude/system/post_ship_closure.md` |
| ST-89 | Release Planning §1.3a: read the gate scan's "explicitly ungated" and "known non-gate dates" sections | autonomous | `47c1651e9` | `claude/system/release_planning_prompt.md` |
| ST-90 | Footnote the corrected v9.1–v9.5 and v9.3–v9.7 effort-weighted readings in `product_value_ratio_history.md` | autonomous | `77e5207b5` | `claude/roadmap/product_value_ratio_history.md` |

## Items Returned to Backlog

All four were returned on 2026-12-23. The AI Compliance & Governance Officer ruled that the BLG-AI-43 rebuild replaces them (`DEL-20261223-06`, ST-31). This is the scope reduction planned under RISK-05, not a deviation.

| Story | Title | Backlog item |
|-------|-------|--------------|
| ST-36 | Journal summary check: advisory phrasings outside the ruled forms, and attribution after the clause | `BLG-AI-32` |
| ST-37 | Make the reported-speech check linear and close its test gaps | `BLG-AI-33` |
| ST-38 | Daily briefing and chat check: catch "too loose/tight", halve/double/trail and "don't hesitate to" | `BLG-AI-34` |
| ST-42 | Briefing and chat check: two-verb negations withheld, and pronoun or "just" advice missed | `BLG-AI-40` |

## Items Delegated and Outstanding

All 19 delegation records are `Unblocked`; none is outstanding. The owner actions planned at the seal were done: the Alpha Vantage key (`DEL-20261223-01`), the Anthropic console read (`DEL-20261223-04`), the production debrief runs (ST-32, ST-33) and the staging design checks (ST-52, ST-53). The design checks were planned for before the merge and were done after it, on 2026-12-29.

Post-merge criteria still open (planned at the seal; stories are graded on their in-sprint criteria):

| Story | What is left | Tracker | Due |
|-------|--------------|---------|-----|
| ST-14 | AC 2: storage snapshot | `BLG-OPS-240` | On or after 2027-01-01 |
| ST-22 | Staging half of the live confirmation | `BLG-OPS-212` | When a staging momentum run creates the table |
| ST-62 | AC 1: two more `main` Playwright runs. The first was 27% over the mean, against 20% | `BLG-QA-241` | Next two `main` runs |
| ST-79 | AC 1, second part | `BLG-GOV-439` | Next Release Planning |
| ST-80 | AC 1, second part | `BLG-QA-293` | Next cycle's planning and verification |
| ST-82 | AC 2 | `BLG-GOV-429` | Next rebalance |
| ST-88 | AC 1 | `BLG-GOV-394` | This cycle's post-ship closure |
| ST-89 | AC 2 | `BLG-GOV-396` | Next Release Planning |
| ST-01, ST-08 | Live look at the month-end row and an "Added by the app:" line (not a sealed criterion) | `BLG-OPS-246` | 29 to 31 December 2026, or the last three trading days of a later month |

Sealed carry-forward rows (v9.20 closure): #1 open P1/P2s, all seated and shipped except `BLG-OPS-235`, which was already met; #2 post-merge criteria, met by ST-26, ST-28 and ST-33; #3 `BLG-QA-229` with `BLG-OPS-232`, both done (ST-17, ST-16); #4 rebalance before planning, done.

Marked complete at this close, each with its criteria met in the QA evidence: `BLG-OPS-238`, `BLG-OPS-239`, `BLG-OPS-232`, `BLG-OPS-210`, `BLG-OPS-211`, `BLG-OPS-222`, `BLG-SEC-48`, `BLG-BE-247`, `BLG-QA-243`. The other merged stories' source items without a banner are left to post-ship closure STEP 3.1.

## QA Evidence Logs Produced

| EPIC | File | Sign-off | Date |
|------|------|----------|------|
| EPIC-01 | `qa_evidence_EPIC-01.md` | Sprint Execution Engine (agent-mediated, Director of Quality role — §5.3); human QA sign-off and PO acceptance in session 2026-12-23T17:02:48Z | 2026-12-23 |
| EPIC-02 | `qa_evidence_EPIC-02.md` | Sprint Execution Engine (agent-mediated, Director of Quality role — §5.3); human confirmation by merge 2026-12-23T10:41:49Z | 2026-12-23 |
| EPIC-03 | `qa_evidence_EPIC-03.md` | Sprint Execution Engine (agent-mediated, Director of Quality role — §5.3); human confirmation by merge 2026-12-23T13:52:48Z | 2026-12-23 |
| EPIC-04 | `qa_evidence_EPIC-04.md` | Sprint Execution Engine (agent-mediated, Director of Quality role — §5.3); human confirmation by merge 2026-12-24T08:01:13Z | 2026-12-23 |
| EPIC-05 | `qa_evidence_EPIC-05.md` | Sprint Execution Engine (agent-mediated, Director of Quality role — §5.3); human QA sign-off and PO acceptance in session 2026-12-24 | 2026-12-24 |
| EPIC-06 | `qa_evidence_EPIC-06.md` | Sprint Execution Engine (agent-mediated, Director of Quality role — §5.3); human QA sign-off and PO acceptance in session 2026-12-29 | 2026-12-29 |
| EPIC-07 | `qa_evidence_EPIC-07.md` | Sprint Execution Engine (agent-mediated, Director of Quality role — §5.3); human QA sign-off and PO acceptance in session 2026-12-29 | 2026-12-29 |
| EPIC-08 | `qa_evidence_EPIC-08.md` | Sprint Execution Engine (agent-mediated, Director of Quality role — §5.3); human QA sign-off and PO acceptance in session 2026-12-29 | 2026-12-29 |

Every file has a `## Merge Gate Confirmations` section and a non-blank sign-off date.

## Process Notes

From `execution_state.json` `process_notes`:

- 2026-12-22T22:22:57Z: STEP 0 initialised for all 8 EPICs from the slice and its addendum; this invocation is scoped to EPIC-02 (--epic). spec_references for other EPICs are populated when each EPIC starts.
- 2026-12-23T12:38:23Z: EPIC-03 stories built together and committed one by one; one high code review covered the whole code diff. DoQ review Blocked once on record lines, Approved on retry 1.
- 2026-12-23T12:54:51Z: The owner made the repository private during PR #2505's review, because database backup artifacts and a workflow log held portfolio data. Filed BLG-SEC-52 and BLG-OPS-245 (both P1).
- 2026-12-23T13:57:27Z: EPIC-03 orphaned post-merge commit check: none on the branch.
- 2026-12-23T17:14:23Z: EPIC-01 orphaned post-merge commit check: none on the branch. No other EPIC branch exists yet, so no sibling sync was needed.
- 2026-12-24T08:02:24Z: EPIC-04 orphaned post-merge commit check: none on the branch. No other EPIC branch exists yet, so no sibling sync was needed.
- 2026-12-29T15:27:02Z: EPIC-06 ST-62 follow-up: first post-merge main Pytest run 52542996597 passed all 1,947 tests. Shard test phases 186/168/138/144/138/162/204/144 s, mean 160, slowest 27% over the mean, against the 20% target in BLG-QA-241, which needs three main runs.
- 2026-12-29T15:27:02Z: EPIC-08 code review: 5 findings, all fixed in e0d6e17c9. Scans of backend/ now skip the leftover backend/mutants/ folder (00e932654), raised by the user in session.
- 2026-12-29T15:39:00Z: PR #2517 agent-mediated review: 2 gaps (ST-78 document versions, ST-80 missing job rows), both fixed in 8140cce99 at the user's request.
- 2026-12-29T15:53:50Z: EPIC-08 merged (PR #2517, 4871236a2). Orphaned post-merge commit check: none on the branch. No EPIC is pending, so no sibling sync was needed.
- 2026-12-29T15:57:51Z: BLG-BE-251 (P1) accepted by the user as Product Owner and Director of Quality. Carry to sprint close as outstanding: its production check of the 2026-12-31 month-end, from 2027-01-01. The ranking comes from daily-snapshot.yml, which failed on 2026-12-18, 2026-12-23 (GitHub billing or spending limit) and 2026-12-25 (HTTP 429). A ranking completed by the end of 2027-01-04 UTC counts, and the exit check retries until 2027-01-07.
- 2026-12-29T16:15:16Z: Sprint close. All 8 PRs confirmed MERGED; no orphaned or unpushed commits on any EPIC branch; all 166 spec_references resolve; 90 stories recorded, slice and backlog agree. merge_commit and merged_utc added from gh. Three delegation outcomes (DEL-20261223-01, DEL-20261223-04, DEL-20261224-04) reworded to the terminal status Unblocked. BLG-OPS-245 (P1), BLG-SEC-53 and BLG-FE-366 (P2) had no complete PO and DoQ acceptance; the user gave both.

Also at this close:

- EPIC-02 shipped from a rebuilt branch, `EPIC-02-r2`, at the owner's request, plus a follow-up PR (#2503) for the earnings calendar job.
- Work outside the sprint plan merged during the cycle: hotfix PRs #2501, #2504, #2510, #2511, #2513 and #2514, and governance PRs #2508 and #2509.
- No `execution_escalations.md` was created: no `ESC-EXEC` record was filed.

## Deviations Filed This Sprint

No canonical-spec `DEV-*` record was filed. No P0.

| Story | Grade | Gap | Deviation severity | Tracking item | Tracking item priority |
|-------|-------|-----|--------------------|---------------|------------------------|
| ST-22 | Pass_with_deviation | The staging half of the DS-39 confirmation is open | P3 | `BLG-OPS-212` | P3 |
| ST-87 | Pass_with_deviation | Two figures in AC 2 were out of date when written; nothing remains to do | P3 | `BLG-GOV-402` | P3 |

ST-34 AC 3, a post-merge criterion, was not met: one debrief sentence described how the stop moved. The user accepted it as AI Compliance & Governance Officer on 2026-12-24 and closed `BLG-AI-45`.

Found defects at P1 or P2, 18 in all: 5 fixed or closed, 13 open. Each has an acceptance record.

| Found in | Defect | Severity | Tracking item | Item priority | Acceptance | Status |
|----------|--------|----------|---------------|---------------|------------|--------|
| ST-22, EPIC-02 | The month-end exit check ran for the wrong day when its job started late | P1 | `BLG-BE-251` | P1 | PO and DoQ, 2026-12-29 (`qa_evidence_EPIC-02.md`) | **Open.** Fix shipped (hotfix PR #2501); the last criterion is the production evaluation of the 2026-12-31 month-end, read from 2027-01-01 |
| BLG-BE-251 check, EPIC-02 | A failed index download counts as a valid momentum ranking | P2 | `BLG-BE-261` | P2 | PO and DoQ, 2026-12-29 (`qa_evidence_EPIC-02.md`) | **Open**, v9.22 |
| ST-18, EPIC-02 | The tax-year report does not say HMRC share-matching rules are left out | P2 | `BLG-FE-366` | P2 | PO and DoQ, 2026-12-29 (`qa_evidence_EPIC-02.md`) | **Open**, v9.22 |
| User report (recorded under EPIC-02) | Settings rebuilt its cards on every change | P2 | `BLG-FE-371` | P2 | PO and DoQ, 2026-12-29 (`qa_evidence_EPIC-02.md`) | Fixed by hotfix PR #2504 |
| PR #2505 review, EPIC-03 | Unencrypted production backups and portfolio data in public workflow logs | P1 | `BLG-SEC-52` | P1 | Owner closure in session, 2026-12-29 (`qa_evidence_EPIC-03.md`) | Closed 2026-12-29 by the owner (PR #2508) |
| EPIC-03 | Scheduled trading jobs depend on CI minutes while the repository is private | P1 | `BLG-OPS-245` | P1 | PO and DoQ, 2026-12-29 (`qa_evidence_EPIC-03.md`) | **Open**, v9.22; re-scope first, the repository is public again |
| PR #2505 review, EPIC-03 | The pull-request secret scan covers only the first 30 commits | P2 | `BLG-SEC-53` | P2 | PO and DoQ, 2026-12-29 (`qa_evidence_EPIC-03.md`) | **Open**, v9.22 |
| ST-40, EPIC-04 | The briefing counted the entry day as grace | P2 | `BLG-BE-252` | P2 | Confirmed by merge, 2026-12-24 (`qa_evidence_EPIC-04.md`) | Fixed in EPIC-04 (PR #2507) |
| ST-43 post-merge, EPIC-04 | The §13.2 check passed direct advice | P2 | `BLG-AI-50` | P2 | PO and DoQ in session before the merge, 2026-12-24 (`qa_evidence_EPIC-04.md`) | Fixed by hotfix PR #2510 |
| ST-48 staging check, EPIC-05 | Stored P&L falls out of step with the price | P2 | `BLG-BE-255` | P2 | PO and DoQ, 2026-12-29 (`qa_evidence_EPIC-05.md`) | **Open**, v9.22 |
| ST-48 staging check, EPIC-05 | "Improve with AI" could fail to return a plan | P2 | `BLG-BE-256` | P2 | PO and DoQ in session before the merge, 2026-12-29 (`qa_evidence_EPIC-05.md`) | Fixed by hotfix PR #2514 |
| ST-52 staging check, EPIC-05 | Slow data loading on staging and production | P2 | `BLG-BE-257` | P2 | PO and DoQ, 2026-12-29 (`qa_evidence_EPIC-05.md`) | **Open**, v9.22 |
| EPIC-05 staging check | The System Status endpoint test is unsafe to run and hard to read | P2 | `BLG-BE-258` | P2 | PO and DoQ, 2026-12-29 (`qa_evidence_EPIC-05.md`) | **Open**, v9.22 |
| ST-54, EPIC-06 | The Prospective Heat Calculator shows no result | P2 | `BLG-FE-378` | P2 | PO and DoQ, 2026-12-29 (`qa_evidence_EPIC-06.md`) | **Open**, v9.22 |
| ST-67, EPIC-07 | The roadmap SI-02 gate query uses the wrong join | P2 | `BLG-SPEC-251` | P2 | PO and DoQ, 2026-12-29 (`qa_evidence_EPIC-07.md`) | **Open**, v9.22 |
| ST-69, EPIC-07 | Alpaca key names are wrong in the rotation steps | P2 | `BLG-SEC-55` | P2 | PO and DoQ, 2026-12-29 (`qa_evidence_EPIC-07.md`) | **Open**, v9.22 |
| User question, EPIC-07 | No review of CI check speed and value | P2 | `BLG-GOV-447` | P2 | PO and DoQ, 2026-12-29 (`qa_evidence_EPIC-07.md`) | **Open**, v9.22 |
| User question, EPIC-07 | The full backend suite runs serially and more than once per push | P2 | `BLG-OPS-250` | P2 | PO and DoQ, 2026-12-29 (`qa_evidence_EPIC-07.md`) | **Open**, v9.22 |

## Open Escalations

None.

## Net Outcome vs Sprint Goal

**Met, with one live check pending.**

- **Production data:** earnings dates and sectors are back on production. Sectors show on the Research page, by Product Owner ruling. Not separately recorded: a gap-risk warning seen on production.
- **Month-end visibility and R:** both shipped. Nobody has yet recorded seeing the month-end row on live data (`BLG-OPS-246`).
- **Access control:** every live check is recorded, the last being the weekly digest run of 2026-12-27. The DL-089 access-control row can be closed at post-ship closure.
- **AI output:** the ruling is recorded, and the debrief sentence shows in 11 of 12 production runs, against 8 of 12 before.
- **Rest of the slice:** shipped, except the four stories the planned rebuild replaces.

The main open risk is `BLG-BE-251` (P1): the 2026-12-31 month-end is the first live test of its fix.

## System Status Report corrections

`docs/System_status_report.md` has no scenario count cells and no `execution_prompt.md` version reference, so STEP 5.1.B needed no correction. The section for this cycle was added.

## Verification Readiness Statement
| Field | Status |
|-------|--------|
| All spec references populated in execution_state.json | Yes |
| All P1–P3 deviations filed and backlog references updated | Yes |
| QA evidence logs complete and DoQ sign-off non-blank for all EPICs | Yes |
