Owner: Director of Quality
Class: Planning Document (Class 4)
Status: Active
Last Updated: 2026-12-29

# QA Evidence — EPIC-03: Backend Speed and Data Correctness

**EPIC:** EPIC-03 — Backend Speed and Data Correctness · **Cycle:** 2026-12-29__release-v9.22 · **Sprint goal:** `sprint_goal.md`
**Test scenarios used:** `tests/e2e/position-sizing-widget-behaviours.spec.js`, `tests/e2e/system-status.spec.js`, `tests/e2e/trade-plan-lifecycle.spec.js`, `tests/test_ai_audit_uuid_and_cost_postgres.py`, `tests/test_alerts_service.py`, `tests/test_api_call_attribution.py`, `tests/test_api_contracts.py`, `tests/test_behavioural_drift_service.py`, `tests/test_chat_answer_rating.py`, `tests/test_compliance_recheck.py`, `tests/test_cost_monitoring.py`, `tests/test_db_pool.py`, `tests/test_display_status_native_basis.py`, `tests/test_endpoint_checker.py`, `tests/test_ensure_ddl_once_and_report_connections.py`, `tests/test_exit_idempotency_key.py`, `tests/test_exit_position_errors.py`, `tests/test_exit_position_values.py`, `tests/test_exit_reason_values.py`, `tests/test_fx_market_matrix.py`, `tests/test_gap_risk.py`, `tests/test_health_extensions.py`, `tests/test_lifecycle_transitions.py`, `tests/test_momentum_evaluated_postgres.py`, `tests/test_momentum_signal_run_marker.py`, `tests/test_month_end_late_start.py`, `tests/test_monthly_pnl_narrative.py`, `tests/test_monthly_pnl_snapshot_failure_endpoint.py`, `tests/test_nightly_computations.py`, `tests/test_nightly_stored_pnl.py`, `tests/test_null_fee_trade_audit.py`, `tests/test_position_trade_plan_link.py`, `tests/test_positions_month_end_ranking.py`, `tests/test_reflection_reminder.py`, `tests/test_reflection_reminder_postgres.py`, `tests/test_router_error_envelope_conformance.py`, `tests/test_settings_change_log.py`, `tests/test_settings_fixed_strategy_fields_rejected.py`, `tests/test_sizing_fx_and_cash.py`, `tests/test_split_to_confirm_notice.py`, `tests/test_split_to_confirm_notice_postgres.py`, `tests/test_stock_split_adjustment.py`, `tests/test_stop_trail_value.py`, `tests/test_strategy_version_registry.py`, `tests/test_trade_plan_close_on_exit.py`, `tests/test_trade_plan_setup_type_default.py`, `tests/e2e/what-if-sizing-preview.spec.js`
**Rules:** `claude/system/templates/qa_evidence_template.md` Part 2 (result values, AC coverage, gates, sign-off formats).

Commits: ST-38 `8a0245932` and `c035f8aa0` (findings); ST-50 `a01b787ef`; ST-56 `6bf019e02`; ST-46 `ced570427`; every other story `c035f8aa0`; sign-off review fixes `0642b830b`.

| ST Item | Spec Reference | What was built | Acceptance criteria | Result | Deviations |
|---------|----------------|----------------|---------------------|--------|------------|
| ST-38 | `docs/ops/api_performance_baseline.md` §56 | Reused connections, endpoints off the event loop, shared price lookups, `Server-Timing` | AC 1: cause and timings in §56; partly met: production's connection cost is an estimate, and its round trip and live prices are not timed, because production has no `Server-Timing` until the merge (§56.2). AC 2: staging p50 of 7: `/health` 0.48 s, `/positions` 1.06 s, `/portfolio` 1.08 s. AC 3: Dashboard, Positions and Performance under 5 s in 3 of 3 loads, second round; 3 of 9 loads straight after the deploy were 5.5 to 6.4 s Both were due post-merge (BLG-BE-257) and are met early | Pass_with_deviation | BLG-BE-257 (production step timings, read after the merge) |
| ST-39 | `position_endpoints.md` 2.31.5 | The nightly job stores P&L with its price | AC 1: `test_stored_pnl_matches_the_stored_price_and_the_positions_page` (UK and US, in and after grace). AC 2, AC 3: post-merge, after a nightly run (BLG-BE-255) | Pass | None |
| ST-40 | `health_endpoints.md` 1.14, `digest_endpoints.md` 0.10, `conventions.md` §3, `docs/specs/frontend/pages/system_status.md` | The endpoint test skips changing checks on the live app and removes its own rows; a malformed ID gets 404 | AC 1: `test_the_live_app_gets_no_call_that_changes_data`. AC 2: `test_two_real_runs_leave_every_list_as_it_was` (real Postgres); the digest check is a dry run. AC 3: `DELETE /watchlist/test-entry-id` expects 404, the general body has no database text. AC 4: two runs in a row from the System Status page on staging at `c035f8aa0`, 2026-12-29 23:43 UTC, each 133 of 133 passed. Staging may change data, so none were skipped there; skipped checks shown separately: SC-SS-11a to 11d | Pass | None |
| ST-41 | `signal_endpoints.md`, `data_model.md` DS-39 | A run records the markets it measured; each market's month-end is evaluated alone | AC 1, AC 2: `test_an_unmeasured_market_gets_no_exits_alerts_and_is_tried_again` (each market in turn), `test_a_run_counts_only_for_the_markets_it_measured`. AC 3: `test_a_measured_market_with_an_empty_ranking_exits_every_holding` | Pass | None |
| ST-42 | `ops_endpoints.md` | Provider calls are logged after the response and on shutdown | AC 1: `test_the_response_does_not_wait_for_the_insert`. AC 2: `test_shutdown_writes_buffered_rows_before_the_connections_close`. AC 3: existing tests in `tests/test_api_call_attribution.py` pass | Pass | None |
| ST-43 | `ops_endpoints.md`, `docs/ops/ai_audit_log_retention_policy.md` | One row per Alpaca request | AC 1, AC 2: `test_one_bar_call_writes_exactly_one_row` and the report tests in `tests/test_cost_monitoring.py` | Pass | None |
| ST-44 | `docs/specs/metrics/si02_drift_score.md` v1.5 §3.4 | An unknown regime counts as a violation (ruling 2026-12-29) | AC 1: §3.4. AC 2: `test_regime_context_unknown_as_violation` | Pass | None |
| ST-45 | `alerts_endpoints.md` | Each market's regime baseline is kept on its own | AC 1: `test_measured_market_fires_while_the_other_is_unknown`. AC 2: `test_unknown_reading_keeps_that_markets_baseline` | Pass | None |
| ST-46 | `strategy_rules.md` v1.33 §4.1.4; `portfolio_endpoints.md` 2.17.0 | `INVALID_FX_RATE` and its message | AC 1: `test_non_positive_us_override_is_invalid`; forms: SC-PSW-09, V-WHATIF-07. AC 2: `test_uk_ignores_a_non_positive_override` | Pass | None |
| ST-47 | `docs/ops/ensure_ddl_insert_call_sites.md` | The last three sites run once per process | AC 1, AC 2: `test_ddl_runs_once_and_a_rolled_back_run_is_tried_again`. AC 3: every site is listed as once per process; the listing has 35 sites, not the 34 the AC names | Pass with notes | None |
| ST-48 | `ai_endpoints.md` monthly narrative fallback | Typographic minus in the fallback summary | AC 1: asserted in `tests/test_monthly_pnl_narrative.py`. AC 2: `test_fallback_itself_passes_the_value_and_direction_checks` | Pass | None |
| ST-49 | `reports_endpoints.md` | One connection for the report's reads | AC 1: `test_the_monthly_report_opens_at_most_two_connections`. AC 2: both queries use `_monthly_pnl_window` (code review); the breakdown tests pass | Pass | None |
| ST-50 | `strategy_rules.md` v1.31 Change Log | v1.17 and v1.20 dated to their deploys | AC 1: `test_v1_17_and_v1_20_windows_agree_with_the_stamps`; named-file write confirmed 2026-12-29. AC 2: production read, 2026-12-29: no position, open or closed, was entered on 9, 10, 11, 16, 17, 29 or 30 October 2026, so no trade disagrees | Pass | None |
| ST-51 | `ai_endpoints.md` 1.51 | `trade_ids` is a list | AC 1, AC 2: `tests/test_ai_audit_uuid_and_cost_postgres.py` (real Postgres) | Pass | None |
| ST-52 | `trade_endpoints.md` 2.14.1 | Net R uses the exit rate, or is empty, when a US entry rate is missing | AC 1: `test_us_with_no_rate_is_unknown_not_computed_at_1`, `test_us_with_no_entry_rate_uses_the_exit_rate`. AC 2: `test_a_stored_entry_rate_wins_over_the_exit_rate` and existing tests | Pass | None |
| ST-53 | `data_model.md` v2.91 | The window is documented as a known issue | AC 1: ruling 2026-12-29; production read found no US transition in the window in either store, so nothing to correct | Pass | None |
| ST-54 | `trade_endpoints.md` 2.14.2; `data_model.md` | The exit stores the linked plan's planned entry, in post-split units | AC 1, AC 3: `test_the_planned_entry_is_the_linked_plans`, `test_the_planned_entry_is_in_the_entry_prices_units_after_a_split`, SC-TPL-01 to 05. AC 2: field text in `data_model.md` | Pass | BLG-BE-262 (older, same mismatch in the debrief; and a plan re-priced after a split) |
| ST-55 | `data_model.md` v2.92 DS-52 | SQL for the documented defaults | AC 1: the owner ran DS-52 on staging and production on 2026-12-30, and both returned 10, 5.0 and 2.0. Compared with the drift script's own functions: no mismatch in these three columns. The script itself was not re-run live (BLG-SPEC-247, `DEL-20261229-03`) | Pass | None |
| ST-56 | `strategy_rules.md` v1.32 §8.3 | §8.3 names the split exception | AC 1: wording matches §9.1 and the 409 the live system returns; ruling 2026-12-29 in the Change Log | Pass | None |

**Notes for the reviewer**

- **Rulings by the user, 2026-12-29:** ST-44, ST-53, ST-54 and ST-55, recorded in `execution_state.json`. The three `strategy_rules.md` writes were confirmed by the Strategy Rules & System Intent Owner on 2026-12-29 (`sprint_backlog.md`, Named-file writes).
- **One commit holds 16 stories** (`c035f8aa0`) because they share `database.py`, `position_service.py` and the shared contracts. The strategy stories have one commit each, as planned.
- **Found by the code review and fixed:** the planned entry was stored in pre-split units after a confirmed split (ST-54). The same older mismatch in the trade debrief and in R achieved is filed as BLG-BE-262 (P3).
- **Found by the full suite and fixed before the push:** the new ID check answered 404 where the chat rating contract said 422. The contract now says 404, as `conventions.md` §3 does for every endpoint.
- **Reviews on #2640 (`42eb72ffe`):** Director of Quality and Product Owner agents, both Approved with Comments. Fixed after them: idle connections are closed after 10 minutes, the risk-off alert names its market, a market with nothing held no longer causes a month-end failure report, a timed-out create says its test row may remain, and the v1.33 rationale in `strategy_rules.md` is accurate.
- **Pooler check, 2026-12-30:** the owner read `DATABASE_URL` for staging and production in Render. Both use the Supabase shared pooler in transaction mode (port 6543). Its limit is 200 clients on the smallest compute size, against about 30 idle connections from the app during a deploy (BLG-BE-257).

**Checks:** AC coverage: all 19 stories, every AC named in its row · Frontend testing gate: ST-40 SC-SS-11a to 11d; ST-46 SC-PSW-09 and V-WHATIF-07; ST-54 SC-TPL-01 to 05 · Testing-gap consistency: none filed · Governance self-consistency: N/A, `OPERATIONAL_GUIDE.md` not changed · AI evidence: N/A, no prompt or model call changed

**QA test coverage:** Scenarios run: full suite, CI Pytest run 52636824900 at `c035f8aa0` (6,368 passed across its three parts, with the real-Postgres tests), Playwright runs 52636825029 and 52636824968, and the files above · Regression areas: portfolio and positions reads, the nightly and month-end jobs, exits, sizing, alerts, reports, provider call logging, the endpoint test · Known deviations: ST-38 AC 1, production step timings (BLG-BE-257)

## DoQ Sign-Off

- [x] All acceptance criteria verified against canonical spec
- [x] No unresolved P0 or P1 deviations
- [x] Regression areas checked
- [x] Direct URL construction (not via api.*) exposes its URL-base variable: N/A, none added
- [x] Strategy values checked: ST-46 §4.1.4, ST-50 Change Log dates, ST-56 §8.3 and §9.1
- Signed off by: Sprint Execution Engine (agent-mediated, Director of Quality role — §5.3)
- Date: 2026-12-29
- Comments: Approved at `509afa5be` on condition that ST-38 is regraded, which is done. Its other findings are fixed in `0642b830b` (ID check, two tests); the idle connection count is noted in §56.5 for the pooler check. Story-level rulings and strategy confirmations are cleared (notes above). Post-merge: BLG-BE-257 (ST-38 production timings and pooler check), BLG-BE-255 (ST-39), BLG-SPEC-247 and `DEL-20261229-03` (ST-55). CI Pytest 52636824900 passed at `c035f8aa0`; the run on the final head is on the pull request.

## Post-Merge Checks

Checked on staging on 2026-12-31, after the nightly run of 03:44 UTC. The Sprint Execution Engine read the stored rows with one read-only query; the user ran the briefing and the chat and pasted both answers in session.

- **Stored figures:** for all 5 open positions (BARC.L, LGEN.L, VZ, CSCO in grace, PEP), `pnl` and `pnl_pct` match the stored price by the Positions page's formula. The rate the job used is not stored; the three US figures agree with one rate of about 1.27.
- **ST-39 AC 2: met.** The briefing gave +95.3%, +24.9%, +10.1%, -1.2% and -10.5%, against 95.31, 24.86, 10.11, -1.19 and -10.46 stored.
- **ST-39 AC 3: met.** The chat named BARC.L as the biggest position by P&L, at £2,402, against £2,401.80 stored.
- **Limit:** the match to the Positions page is by its formula at the stored price. The page itself was not opened, because it uses live prices.

**Settings defaults (ST-55, `BLG-SPEC-247`), 2026-12-31, go-ahead given by the user in session**

- **Staging: met.** `check_data_model_drift.py`, read-only session, 08:22 UTC: no default mismatch in any table. It lists 5 missing indexes and 1 missing CHECK constraint; four of the indexes and the constraint are explained in `2026-12-22_triage.md`, and `uq_momentum_signal_runs_month_end` was replaced by a later migration.
- **Production: met.** The `settings` column definitions were read through the read-only Supabase MCP (query shown to the user) and compared with the script's own functions: 15 documented defaults, no mismatch. `min_hold_days`, `atr_multiplier_initial` and `atr_multiplier_trailing` are 10, 5.0 and 2.0. Only this table was read.

**Production step timings (ST-38 AC 1, `BLG-BE-257`), 2026-12-31: met**

The user read `Server-Timing` on the production Positions page three times and pasted the lines. Opening a connection took 139 and 494 ms, a database round trip about 24 to 69 ms, and live prices 1.37 s for 3 calls. The figures are in `api_performance_baseline.md` §56.2. The user also confirmed that staging uses the transaction pooler (port 6543). This closes the shortfall accepted on 2026-12-30; the grade is left as signed.

## Merge Gate Confirmations

- **QA sign-off and PO acceptance:** confirmed by merge — sachiv1984 (the user, who holds both roles), 2026-12-30T08:04:44Z, merge commit `b09ba7590`
- **ST-38 AC 1 shortfall (production step timings):** accepted by the user in session, 2026-12-30
- **Merge:** PR #2640 at head `2ddfef815`, sachiv1984 (the user), 2026-12-30T08:04:44Z, merge commit `b09ba7590`. CI on that head: 66 checks passed, 5 skipped, none failed
- **P1/P2 found defects filed during this EPIC:** none
