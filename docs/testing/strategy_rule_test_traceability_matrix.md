**Owner:** Director of Quality; QA & Testing Owner
**Class:** Operational Record (Class 3)
**Status:** Active
**Last Updated:** 2026-12-29 (ST-55, BLG-QA-291, EPIC-06, v9.21 — new section: every rule changed since 17 October 2026, §8.4 and grace-day numbering included); prior — 2026-10-17 (ST-13, BLG-QA-208, EPIC-02, v9.13 — C4-01 and C4.2.6 moved to Asserted by `tests/test_entry_required_fields.py` and `tests/e2e/trade-plan.spec.js` SC-TP-31); prior — 2026-10-13 (ST-19, BLG-QA-206, EPIC-03, v9.12 — C4.1.7-01/02/03/05/06/07/08 moved to Asserted by `tests/e2e/position-sizing-widget-behaviours.spec.js`); prior history retained — see prior entries in version control
**Source:** ST-11 (BLG-QA-185, EPIC-03, cycle `2026-09-30__release-v9.9`)

---

# Strategy-Rule → Test Traceability Matrix (§4–§8)

## Purpose

`BLG-BE-119` found that `strategy_rules.md`'s entry-price-floor clause was exercised by no golden test. Until now nothing mapped each normative clause of the strategy rules to a test that asserts it. This matrix does that for §4 (position entry), §4.1 (sizing calculator), §4.2 (pre-entry advisory checks), §5 (initial stop), §6 (grace period), §7 (trailing stop framework) and §8 (exit conditions). It reports the share of clauses that have an asserting test.

`docs/testing/spec_to_test_traceability_matrix.md` (v2.2) maps API/frontend specs to tests. This document is its strategy-rules counterpart and does not replace it.

## Method

- **Clauses:** each sentence or bullet in §4–§8 that states a checkable behaviour (a formula, threshold, condition, output or prohibition) is one clause. Purely descriptive or rationale text ("Purpose", "Rationale", "the calculator proposes a share quantity only", the RISK-01 background narrative) is excluded. Each of §4.1.4's five invalid conditions is not counted separately, because one test exercises them as a set.
- **Asserting test:** a test in `tests/` or `tests/e2e/` that runs in CI and **fails if the clause is broken**. Running the code path without checking the clause's outcome does not count. `backend/mutmut_pilot_tests/` is excluded: it is a one-off mutation-testing pilot that no CI workflow runs.
- **Status:**
  - **Asserted:** at least one such test asserts the clause against the implementation it governs.
  - **Partial:** the clause is asserted only for part of its behaviour, only against a mocked API (frontend test with no backend computation behind it), or only on a non-live code path (e.g. the replay engine rather than the live exit check).
  - **None:** no asserting test found.
- Mapped by reading the clause and the implementing function, then searching `tests/` for tests of that function. Snapshot as of `main` + EPIC-03 at 2026-10-05.

## Summary

| | Clauses | Share |
|---|---:|---:|
| Asserted | 48 | **98.0%** |
| Partial | 1 | 2.0% |
| None | 0 | 0.0% |
| **Total normative clauses** | **49** | |
| Asserted or partial | 49 | 100.0% |

**% of clauses with an asserting test: 98.0% (48/49)** — 100% counting partial coverage. (Was 93.9% before ST-13, v9.13, which asserted C4-01 and C4.2.6 (BLG-QA-208); 51.0% before ST-04, v9.10, 67.3% before ST-16, v9.11, which moved C6.3-02 to Asserted once §6.3's in-grace behaviour was ruled, and 69.4% before ST-09, v9.12, which asserted the five §4.1.5/§4.1.6 clauses.)

Where coverage is strong: the backend sizing arithmetic (§4.1.1–§4.1.4), the pre-entry advisory checks (§4.2.1–§4.2.5), and the stop formulas and ratchet (§5, §7.2, §7.3). The last two are covered by golden tests, reconciliation tests and, since ST-12, property-based tests.

Where it is weak:
- §4.1.7's sizing-widget UI behaviours: debounce, loading state, no-overwrite / "use this", no auto-fill on invalid or insufficient-cash results, and non-blocking submission.
- The on-load half of §7.1-02: the on-load path reuses the stored ATR rather than refetching it. (The live exit decision behind §6.3 and §8 was a gap until ST-04, v9.10, added `tests/test_live_exit_decision.py`.)

Follow-ups for every Partial/None clause are filed, grouped by area, as `BLG-QA-205`–`BLG-QA-208` (see the last column).

## Matrix

### §4 Position entry rules

| ID | Clause | Status | Asserting test(s) | Follow-up |
|----|--------|--------|-------------------|-----------|
| C4-01 | Required at entry: ticker, entry date, entry price, shares, ATR | Asserted | `tests/test_entry_required_fields.py` (each of `ticker`, `market`, `entry_date`, `entry_price`, `shares` omitted → 422 before `add_position()`; the required set pinned to `AddPositionRequest`; an omitted `atr_value` is derived by the server); `tests/test_atr_provenance.py::TestEntryProvenance` (the stored position always has an ATR: user, fetched or fallback) | BLG-QA-208 (done, ST-13 v9.13) |
| C4-02 | Fees applied automatically by market (UK / US) | Asserted | `tests/test_money_arithmetic_golden.py::TestFeeCalculationsAgreeElsewhere`; `tests/test_trade_service.py` | — |
| C4-03 | Fractional shares supported | Asserted | `tests/test_golden_outputs.py::TestPositionSizingSpecFormulas` (fractional `suggested_shares`, e.g. PS02) | — |

### §4.1 Position sizing calculator

| ID | Clause | Status | Asserting test(s) | Follow-up |
|----|--------|--------|-------------------|-----------|
| C4.1.1-01 | `StopDistance = EntryPrice − StopPrice` | Asserted | `tests/test_golden_outputs.py::TestPositionSizingSpecFormulas` (PS01–PS05) | — |
| C4.1.1-02 | Portfolio value = latest `portfolio_history.total_value` snapshot | Asserted | `tests/test_strategy_invariants_property.py::test_valid_inputs_produce_valid_conservative_size`, `::test_missing_or_nonpositive_portfolio_value_is_invalid` | — |
| C4.1.2-01 | `RiskAmount = PortfolioValue × RiskPercent` | Asserted | `tests/test_golden_outputs.py::TestPositionSizingSpecFormulas` | — |
| C4.1.2-02 | Available cash must not be the risk basis | Asserted | `tests/test_strategy_invariants_property.py::test_valid_inputs_produce_valid_conservative_size` (cash ≠ portfolio value; risk bounded by portfolio value) | — |
| C4.1.3-01 | `RawShares = RiskAmount / StopDistance` | Asserted | `tests/test_golden_outputs.py::TestPositionSizingSpecFormulas` | — |
| C4.1.3-02 | `SuggestedShares = floor(RawShares, 4dp)`, conservative | Asserted | `tests/test_money_arithmetic_golden.py::TestSuggestedSharesFloorBoundaries`; `tests/test_golden_outputs.py::TestPositionSizingImplementation`; ST-12 property test | — |
| C4.1.4-01 | Invalid if RiskPercent ≤ 0, PortfolioValue ≤ 0, EntryPrice ≤ 0, StopPrice ≤ 0, StopDistance ≤ 0, or a user-supplied US FxRate ≤ 0 | Asserted | `tests/test_sizing_fx_and_cash.py::TestFxHandling::test_non_positive_us_override_is_invalid`, `tests/test_strategy_invariants_property.py::test_invalid_inputs_always_rejected_with_deterministic_reason`, `::test_missing_or_nonpositive_portfolio_value_is_invalid` | — |
| C4.1.4-02 | If invalid: shares not applied; deterministic reason code returned | Asserted | `tests/test_strategy_invariants_property.py::test_invalid_inputs_always_rejected_with_deterministic_reason` | — |
| C4.1.4-03 | Missing snapshot → `NO_PORTFOLIO_VALUE_SNAPSHOT` | Asserted | `tests/test_strategy_invariants_property.py::test_missing_or_nonpositive_portfolio_value_is_invalid` | — |
| C4.1.5-01 | A user-provided FX rate overrides the live rate | Asserted | `tests/test_sizing_fx_and_cash.py`::TestFxHandling::test_us_override_replaces_live_rate_and_is_echoed (live rate not read; override drives shares and is echoed); also `tests/e2e/what-if-sizing-preview.spec.js` V-WHATIF-05 (request side, mocked API) | — |
| C4.1.5-02 | Default FX is the system-provided live rate | Asserted | `tests/test_sizing_fx_and_cash.py`::TestFxHandling::test_us_without_override_uses_live_rate | — |
| C4.1.5-03 | The FX rate used is returned in the sizing response | Asserted | `tests/test_sizing_fx_and_cash.py`::TestFxHandling (live, override and UK 1.0 echoes) | — |
| C4.1.6-01 | `EstimatedCost > AvailableCash` → insufficient-cash result (`cash_sufficient: false`) | Asserted | `tests/test_sizing_fx_and_cash.py`::TestCashConstraint (UK and US insufficient; sufficient negative case) | — |
| C4.1.6-02 | Insufficient-cash result may include `MaxAffordableShares` | Asserted | `tests/test_sizing_fx_and_cash.py`::TestCashConstraint::test_insufficient_result_includes_affordable_max_shares, `::test_us_insufficient_result_includes_affordable_max_shares` (present, and affordable including fees) | — |
| C4.1.7-01 | Calculator always visible in the Position Entry form (no toggle) | Asserted | `tests/e2e/position-sizing-widget-behaviours.spec.js` SC-PSW-01 (visible on load; no switch, checkbox or activation button) | — |
| C4.1.7-02 | Auto-recalculates on entry/stop/risk change, debounced 300ms | Asserted | `tests/e2e/position-sizing-widget-behaviours.spec.js` SC-PSW-02 (controlled clock: no call 240 ms after the last keystroke, one call at 300 ms; entry, stop and risk % changes each recalculate) | — |
| C4.1.7-03 | Loading state shown between debounce firing and response | Asserted | `tests/e2e/position-sizing-widget-behaviours.spec.js` SC-PSW-03 (spinner while a delayed mocked response is pending) | — |
| C4.1.7-04 | Valid result + empty shares field → auto-filled with SuggestedShares | Asserted | `tests/e2e/smoke-critical-paths.spec.js` PATH-1 (waits on the auto-fill; mocked API) | — |
| C4.1.7-05 | Valid result + manually entered shares → not overwritten; "use this" affordance shown | Asserted | `tests/e2e/position-sizing-widget-behaviours.spec.js` SC-PSW-05 (manual 7 kept; "Use suggested shares" applies 10 and hides) | — |
| C4.1.7-06 | INSUFFICIENT_CASH → no auto-fill; MaxAffordableShares informational only | Asserted | `tests/e2e/position-sizing-widget-behaviours.spec.js` SC-PSW-06 (shares stay empty; muted "Max affordable" line; no use button) | — |
| C4.1.7-07 | Invalid result → no auto-fill; inline plain-language message | Asserted | `tests/e2e/position-sizing-widget-behaviours.spec.js` SC-PSW-07 (`INVALID_RISK_PERCENT` message; shares stay empty) | — |
| C4.1.7-08 | Invalid or cash-constrained result does not block form submission | Asserted | `tests/e2e/position-sizing-widget-behaviours.spec.js` SC-PSW-08 (invalid and cash-constrained cases both submit) | — |

### §4.2 Pre-entry advisory checks

| ID | Clause | Status | Asserting test(s) | Follow-up |
|----|--------|--------|-------------------|-----------|
| C4.2.1 | Regime gate: FAIL if target market risk-off (US SPY / UK FTSE 200-day MA) | Asserted | `tests/test_pre_entry_validation.py::TestRegimeGate` | — |
| C4.2.2 | Sector concentration: WARN if projected sector allocation ≥ 30% | Asserted | `tests/test_pre_entry_validation.py::TestSectorConcentration` | — |
| C4.2.3 | Earnings proximity: WARN within 0–5 calendar days; US tickers only | Asserted | `tests/test_pre_entry_validation.py::TestEarningsProximity` | — |
| C4.2.4 | Cash constraint: FAIL if estimated cost > available cash | Asserted | `tests/test_pre_entry_validation.py::TestCashConstraint` | — |
| C4.2.5 | Sizing validity: FAIL if stop distance ≤ 0 or either price ≤ 0; only when both supplied | Asserted | `tests/test_pre_entry_validation.py::TestSizingValidity` | — |
| C4.2.6 | Advisory checks never prevent, gate or auto-reject plan submission | Asserted | `tests/test_pre_entry_validation.py::TestAggregateStatus::test_response_always_200_on_fail` (API); `tests/e2e/trade-plan.spec.js` SC-TP-31 (fail, warn): with the panel showing Fail or Warn, Save stays enabled and the plan is saved | BLG-QA-208 (done, ST-13 v9.13) |

### §5 Initial stop calculation

| ID | Clause | Status | Asserting test(s) | Follow-up |
|----|--------|--------|-------------------|-----------|
| C5-01 | `InitialStop = EntryPrice − (InitialATRMultiplier × ATR)` | Asserted | `tests/test_golden_outputs.py::TestStopLossSpecFormulas::test_SL01_initial_stop`; `tests/test_stop_reconciliation.py::test_SL01_initial_stop_reconciles` | — |
| C5-02 | The stop exists immediately and is stored/tracked from day one | Asserted | `tests/test_live_exit_decision.py::TestEntryPersistsInitialStop` (`add_position` writes `initial_stop` and `current_stop`) | — |

### §6 Grace period

| ID | Clause | Status | Asserting test(s) | Follow-up |
|----|--------|--------|-------------------|-----------|
| C6.2 | Grace period is 10 calendar days (days 0–9) | Asserted | `tests/test_portfolio_integration.py::test_grace_period_when_holding_days_lt_10`; `tests/test_stop_reconciliation.py::test_grace_period_days` | — |
| C6.3-01 | During grace: stop-loss enforcement disabled; no stop-based exit recommendation | Asserted | `tests/test_live_exit_decision.py::TestGraceBoundary` (live `should_exit_position`, day 9 vs day 10), `::TestGracePeriodStillStoresStop`; `tests/test_service_layer_direct_coverage.py::test_grace_period_returns_none` | — |
| C6.3-02 | During grace: the stop price is calculated (at entry, §5) and stored, and is not recalculated or ratcheted until day 10 | Asserted | `tests/test_live_exit_decision.py::TestEntryPersistsInitialStop` (calculated and stored at entry); `::TestInGraceStopParity` (on-load and nightly paths both leave the stored stop untouched on days 0/5/9, including an already-raised stop; both recalculate from day 10). Wording follows `strategy_rules.md` §6.3 v1.15 (ST-16, v9.11, ruling ESC-EXEC-20261008-01) | — |
| C6.3-03 | During grace: manual exit is always permitted | Asserted | `tests/test_live_exit_decision.py::TestManualExitInsideGrace` (days 0, 3, 9) | — |

### §7 Trailing stop-loss framework

| ID | Clause | Status | Asserting test(s) | Follow-up |
|----|--------|--------|-------------------|-----------|
| C7.1-01 | ATR period: 14 days (rolling) | Asserted | `tests/test_stop_reconciliation.py::test_atr_period_days`; `tests/test_replay_service.py::test_atr_warm_up_boundary_14_rows_is_the_minimum` | — |
| C7.1-02 | ATR recalculated daily, via on-load recompute and a nightly job | Partial | `tests/test_live_exit_decision.py::TestNightlyRecomputesAtr` (nightly job fetches a fresh ATR); `tests/test_live_exit_decision.py::TestOnLoadRecompute` (on-load recomputes the stop); `tests/test_nightly_computations.py`. The on-load path reuses the stored ATR and only fetches one when it is missing, so the on-load half of the clause is a behaviour gap, not a test gap | ST-06 (BLG-FE-193, tooltip claim) |
| C7.1-03 | RISK-01: backtest/signal ATR copies delegate to the one canonical close-approximation | Asserted | `tests/test_atr_consolidation.py` | — |
| C7.2-01 | Losing/breakeven: `Stop = CurrentPrice − (InitialATRMultiplier × ATR)` | Asserted | `tests/test_golden_outputs.py::test_SL02_losing_trailing_stop`; `tests/test_nightly_computations.py::test_TS04_losing_wide_stop_applied`; `tests/test_trailing_stop_breakeven_floor.py::test_losing_position_not_floored_at_entry` | — |
| C7.2-02 | Profitable: `Stop = max(CurrentPrice − (ProfitATRMultiplier × ATR), EntryPrice)` | Asserted | `tests/test_golden_outputs.py::test_SL03_profitable_trailing_stop`, `::test_SL08_profitable_floor_binds`; `tests/test_trailing_stop_breakeven_floor.py`; ST-12 property test | — |
| C7.2-03 | `position_manager.py` is deliberately not on the live stop path (floor exception) | Asserted | `tests/test_trailing_stop_breakeven_floor.py::TestPositionManagerNotOnLiveStopPath` | — |
| C7.3 | `UpdatedStop = max(CurrentStop, NewlyCalculatedStop)` — stops never move down | Asserted | `tests/test_golden_outputs.py` SL04–SL07; `tests/test_nightly_computations.py` TS02/TS05; `tests/test_stop_reconciliation.py::test_stop_decrease_would_be_detected`; `tests/test_strategy_invariants_property.py` (single-step + path properties) | — |

### §8 Exit conditions

| ID | Clause | Status | Asserting test(s) | Follow-up |
|----|--------|--------|-------------------|-----------|
| C8-00 | A position may exit under exactly three conditions | Asserted | `tests/test_live_exit_decision.py::TestClosedSetOfExitReasons` (automated decision returns only Stop Loss Hit / Risk-Off Signal); `::TestManualExitInsideGrace` (manual exit) | — |
| C8.1-01 | Stop-loss trigger active only after grace; fires when price breaches the trailing stop | Asserted | `tests/test_live_exit_decision.py::TestGraceBoundary`, `::TestPriceVersusStop` (at/below/above stop); `tests/test_replay_service.py::test_stop_exit_on_a_sharp_crash` | — |
| C8.1-02 | Stop exit is recommended and requires manual confirmation | Asserted | `tests/test_live_exit_decision.py::TestStopExitNeedsManualConfirmation` (`analyze_positions` returns EXIT without writing a trade or closing the position) | — |
| C8.2 | Risk-off (200-day MA of the relevant index) → exit regardless of stop | Asserted | `tests/test_live_exit_decision.py::TestRiskOffOverrides` (overrides grace and stop), `::TestStopExitNeedsManualConfirmation::test_risk_off_recommends_exit_inside_grace`; `tests/test_replay_service.py::test_risk_off_exit_on_a_regime_dip`; `tests/test_screener_batch_service.py::test_fetch_regime_returns_risk_off_when_price_below_ma` | — |
| C8.3 | Manual exit is user-initiated and available at any time | Asserted | `tests/test_live_exit_decision.py::TestManualExitInsideGrace` | — |

## Follow-up items

| Item | Area | Clauses |
|------|------|---------|
| BLG-QA-205 | Backend sizing: FX default/override/echo and §4.1.6 cash-constraint result. **Done** in ST-09, v9.12 | C4.1.5-01, C4.1.5-02, C4.1.5-03, C4.1.6-01, C4.1.6-02 |
| BLG-QA-206 | Playwright coverage of §4.1.7 sizing-widget behaviours. **Done** in ST-19, v9.12 | C4.1.7-01, C4.1.7-02, C4.1.7-03, C4.1.7-05, C4.1.7-06, C4.1.7-07, C4.1.7-08 |
| BLG-QA-207 | Live exit decision and grace-period behaviour (`should_exit_position`, stop persistence at entry). **Done** in ST-04, v9.10; C7.1-02 stays Partial for a behaviour reason, see its row | C5-02, C6.3-01, C6.3-02, C6.3-03, C7.1-02, C8-00, C8.1-01, C8.1-02, C8.2, C8.3 |
| BLG-QA-208 | Entry required-field set and advisory panel non-blocking at the UI. **Done** in ST-13, v9.13 | C4-01, C4.2.6 |

## Rules changed since 17 October 2026

**Checked:** 2026-12-29 (EPIC-06, v9.21; ST-55, BLG-QA-291), against every `strategy_rules.md` Change Log entry dated 2026-10-17 to 2026-12-24 (v1.18–v1.30), plus §8.4 (v1.17, 2026-10-16), which the snapshot above did not yet hold. These clauses are listed here and are **not** in the Summary counts, which stay as the 49-clause snapshot.

| Rule (version, date) | Clause | Status | Asserting test(s) |
|---|---|---|---|
| §8.4 (v1.17, 2026-10-16) | Evaluated once, on the last trading day of the month | Asserted | `tests/test_nightly_computations.py` RX01, `test_RX_last_trading_day_*`; `tests/test_month_end_late_start.py::test_second_run_does_nothing`, `::test_exits_join_the_newest_momentum_run_not_the_job_date` |
| §8.4 (v1.30, 2026-12-24) | The last trading day comes from each market's exchange calendar, holidays included | Asserted | `tests/test_month_end_late_start.py::test_last_session_of_a_month_per_market`, `::test_a_month_ending_on_a_holiday_is_evaluated_on_its_last_session`, `::test_each_market_is_evaluated_on_its_own_month_end` |
| §8.4 (v1.17) | Exit recommended when the position is not in that day's top-5 ranking | Asserted | `tests/test_nightly_computations.py` RX02, RX03, RX05, RX06, RX11 |
| §8.4, §6.3 (v1.17) | Not stop-based; applies during the grace period | Asserted | `tests/test_nightly_computations.py` RX10 |
| §8.4 (v1.17) | §8.1 or §8.2 on the same day takes precedence | Asserted | `tests/test_nightly_computations.py` RX04 (stop), RX07 (risk-off) |
| §8.4 (v1.17) | No completed momentum run that day: no recommendation, and the failure is alerted | Asserted | `tests/test_nightly_computations.py` RX08, RX09; `tests/test_month_end_late_start.py::test_runs_outside_the_window_do_not_count_and_keep_alerting` |
| §4.2.1 (v1.20, 2026-10-29) | Unknown regime: the pre-entry regime gate fails for that market | Asserted | `tests/test_regime_unknown.py::test_pre_entry_regime_gate_fails_when_unknown` |
| §4.2.1 (v1.20) | Unknown regime: live signal generation gives no entry signals for that market | Asserted | `tests/test_momentum_signal_run_marker.py::test_unknown_us_market_gives_no_us_signals_and_leaves_uk_alone` (added by ST-61, v9.21; a gap until then) |
| §8.2 (v1.20) | An unknown regime never triggers the risk-off exit; stops still apply | Asserted | `tests/test_regime_unknown.py::test_unknown_regime_never_triggers_the_risk_off_exit`, `::test_unknown_regime_leaves_the_stop_in_force`, `::test_nightly_risk_off_job_leaves_unknown_market_flags_unchanged` |
| §4.1.3 (v1.21, 2026-10-30) | US shares: `RiskAmount × FX / StopDistance` | Asserted | `tests/test_sizing_fx_and_cash.py::TestUsShareCalculation::test_worked_example_divides_stop_distance_by_fx` |
| §4.2.1, §4.2.6 (v1.23, 2026-11-04; v1.27, 2026-11-09) | WARN/FAIL keeps Save disabled until acknowledged; an acknowledged entry writes one `pre_entry_override` event | Asserted | `tests/test_trade_entry_pre_entry_override.py`; `tests/e2e/trade-entry-pre-entry-checks.spec.js` |
| §9.1 (v1.28, 2026-11-23) | Split arithmetic: quantity × r; entry and stops ÷ r; cost unchanged; original entry fields kept | Asserted | `tests/test_stock_split_adjustment.py::TestConfirmedAdjustmentOnRead`, `::TestPreviewMatchesTheWorkedExample`, `::TestConfirm` |
| §9.1 (v1.28) | Only a split effective after the entry date counts | Asserted | `tests/test_stock_split_adjustment.py::TestParseSplitEvents::test_only_splits_after_the_entry_date_count` |
| §9.1, §8.1 (v1.28) | Until confirmed: no stop-breach alert and no exit recommendation (§8.4 included) | Asserted | `tests/test_stock_split_adjustment.py::TestNoExitOnDayD`, `::TestStopAlertSkipsPending`, `::TestMonthEndSkipsPending` |
| §9.1 (v1.28) | A non-whole quantity is entered by the user, not confirmed automatically | Asserted | `tests/test_stock_split_adjustment.py::TestConfirm::test_non_whole_needs_the_count`, `::test_out_of_range_counts_are_refused` |
| §6.2 day numbering (display, v9.20) | Rule days 0–9 are shown as Day 1–Day 10, the entry day as Day 1, on Positions and in the grace alert. No rule text changed | Asserted | `tests/test_alerts_service.py` (grace warning day number); `tests/e2e/positions-grace-view.spec.js`; `tests/e2e/epic01-v34-lifecycle.spec.js` SC-GP-05; `tests/e2e/alert-history-values.spec.js` SC-AHV-05 |

**Documentation-only versions, no clause to test:** v1.18, v1.19, v1.22, v1.24, v1.25, v1.26, v1.29. (v1.25's sentence on AI-written text is §13, outside this matrix.)

## Maintenance

Re-run this mapping when `strategy_rules.md` §4–§8 changes (`§12.3` change control) or when a follow-up above lands. Update the row and the Summary counts in the same commit.
