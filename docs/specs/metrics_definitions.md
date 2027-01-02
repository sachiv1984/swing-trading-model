# Metrics Definitions – Canonical Specification
**Owner:** Metrics Definitions & Analytics Canonical Owner
**Class:** Class 1
**Status:** Canonical
**Version:** 1.51.0
**Last Updated:** 2027-01-02 (ST-53 and ST-55, EPIC-04, v9.23 — debrief R in post-split units; when the stop at exit is not known); prior — 2026-12-29 (ST-72, EPIC-07, v9.21, BLG-SPEC-212 — §Win Rate names the endpoint that returns a proportion); prior — 2026-12-29 (ST-71, EPIC-07, v9.21, BLG-SPEC-211 — §Thesis Adoption Rate retired: no live denominator); prior history retained — see prior entries in version control
**Review Cycle:** Monthly
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md

---

## Purpose
This document defines the **canonical calculation method** for every metric in the analytics system. All implementations (backend, frontend, validation) **MUST** match these specifications exactly.

**Authority**: This document supersedes any conflicting documentation in:
- `api_contracts.md`
- `frontend_spec.md`
- `implementation_notes.md`

**Completeness Guarantee**: Every metric returned by `GET /analytics/metrics` **MUST** have a corresponding section in this document. Any metric without a section is considered **undocumented and invalid** until this document is updated.

---

## Conventions (Applies Globally)
### Response Envelope
All successful responses use:
```json
{ "status": "ok", "data": {} }
```
All errors use:
```json
{ "status": "error", "message": "Human-readable explanation" }
```

### Currency
All monetary values returned by analytics endpoints are **GBP**.

### Period Filtering
`period` filters trades by `exit_date` and portfolio snapshots by `snapshot_date`. *(v1.51.0, ST-61, BLG-BE-239)* "Today" is the UTC date, whatever the server's time zone, the same as the weekly digest.

### Minimum Trades Threshold
If `total_trades < min_required`, the API returns HTTP 200 with `summary.has_enough_data: false` and empty `{}` metric objects. `summary.total_trades`, `win_rate` and `total_pnl` are still the period's real figures (a count, a percentage and a sum need no sample; BLG-FE-300, v9.17). Full list of empty fields: `analytics_endpoints.md` §summary.

---

## Metric Hierarchy
### Tier 1: Critical Metrics (Directly Affect Trading Decisions)
- Sharpe Ratio
- Max Drawdown
- Days Underwater
- R-Multiple (visualisation-only)
- Open R (visualisation-only)

### Tier 2: Important Metrics (Inform Strategy Refinement)
- Win Rate
- Profit Factor
- Risk/Reward Ratio
- Expectancy

### Tier 3: Supporting Metrics (Context and Detail)
- Win Streak / Loss Streak
- Average Holding Period (Winners vs Losers)
- Trade Frequency
- Capital Efficiency
- Recovery Factor
- Consistency Metrics (object)

---

# Tier 1 Metrics

## Sharpe Ratio
### Definition
Risk-adjusted return metric comparing average return to volatility.

### Canonical Formula
**Method Selection** (priority order):

1) **Portfolio-Based** (preferred; requires 30+ portfolio snapshots):

```text
Daily Returns = [(Value_today - Value_yesterday) / Value_yesterday] × 100
Sharpe = (Mean(Daily Returns) / StdDev(Daily Returns)) × √252
```

2) **Trade-Based** (fallback; requires 10+ closed trades):

```text
For each trade:
  Holding Days = max(1, (exit_date - entry_date).days)
  Annualized Return = (pnl_percent / Holding Days) × 252
Sharpe = Mean(Annualized Returns) / StdDev(Annualized Returns)
```

3) Otherwise: return `0.0` with `sharpe_method = "insufficient_data"`.

### Variance / Standard Deviation Convention (CANONICAL)
Sharpe ratio volatility calculations MUST use **sample standard deviation** (Bessel-corrected), i.e. variance divided by **(n − 1)**.

```text
Sample variance:  s² = Σ(xᵢ − x̄)² / (n − 1)
Sample std dev:   s  = √s²
```

**Implementation conformance:** Sample variance (÷ n−1) is implemented in `_calculate_sharpe()` for both portfolio and trade methods as of BLG-TECH-01 (2026-02-20). See Appendix E, Backlog Item 1 — resolved.

### Lookback Window (CANONICAL, ST-26, EPIC-06, v9.6, BLG-SPEC-146)

Neither the Method Selection nor Data Requirements sections above bound *how far back* a method looks — only the minimum sample size (30+ snapshots / 10+ trades). Left unstated, three independent Sharpe implementations in this codebase each picked a different answer. This section fixes that gap.

**Canonical window: trailing 252 trading days** (≈1 calendar year), applied as an upper bound on top of the existing method-selection priority — i.e. "portfolio method, ≥30 snapshots, within the trailing 252 days; else trade method, ≥10 trades, within the trailing 252 days; else insufficient_data." A user with fewer than 252 days of history simply uses everything available (no change from today for a new account); the window only starts trimming once more than a year of history has accumulated.

**Rationale:** (1) every implementation already annualises by `× √252`, so a 252-trading-day window makes the "annualised" framing literal rather than notional — a live reading that only ever asked "how has this year gone" is annualising a period it actually measured, not a mix of "however much history happens to exist" scaled up to a year. (2) This is a *live* risk-adjusted-return reading a user checks on an ongoing basis, not a fixed historical record — as an account accumulates multiple years of history, an unbounded/all-time window increasingly averages a stale early regime (different market conditions, possibly a different or less-tuned strategy version) into a number meant to answer "how is this doing right now." A rolling window keeps the reading current. (3) `production_strategy.py`, the one existing call site that already imposes an explicit fixed window, independently arrived at the same 252-day figure for its own backtest Sharpe — this canonicalises the convention already in de facto use there, rather than inventing a fourth number.

**Discrepancy against each current call site** (documentation only in this story — fixing any one of these is separate follow-on work):

1. **`backend/services/analytics_service.py::_build_executive_metrics`** (the canonical API field, `executive_metrics.sharpe_ratio`, served to the dashboard/analytics UI) — computes over `filtered_history`, i.e. whatever the caller's `period` filter selects (defaults to `all_time`, effectively unbounded). No 252-day cap is applied even when far more than a year of snapshots exists. This is the primary implementation the new canonical window is meant to constrain.
2. **`production_strategy.py`** (offline backtesting/research script, not a live API or UI call site) — already uses a fixed 252-trading-day `lookback` parameter for its own Sharpe (`cagr / vol`, both computed over that window). Conforms to the canonical window by coincidence, not by reading this spec; also uses a different formula shape (CAGR ÷ annualised vol, rather than mean(daily returns) ÷ stddev(daily returns) × √252) — a second, narrower discrepancy from the Canonical Formula above, noted here for completeness but out of this story's scope (window only).
3. **`src/pages/PerformanceAnalytics.js::calculateMetrics`** — an independent, frontend-only Sharpe calculation (does not consume the API's `executive_metrics.sharpe_ratio` field at all). Window is whatever the page's own period selector currently has set (`last_3_months` / `last_year` / `ytd` / unbounded default), not the canonical 252-day figure under any of those settings except by coincidence with `last_year`. Also diverges from the Canonical Formula in two further ways, noted here for completeness: it computes over per-trade `pnl_percent` values rather than daily portfolio-value returns (closer in shape to the spec's Trade-Based method, but without that method's 10+ trade minimum-sample check), and it divides by `returns.length` (population variance) rather than `returns.length − 1` (sample variance), contradicting the Variance Convention above.

### Data Requirements
- Portfolio method: `portfolio_history.total_value` with ≥30 `snapshot_date` points.
- Trade method: ≥10 trades with `entry_date`, `exit_date`, `pnl_percent`.

### Response Format
Returned under `executive_metrics`:
```json
{ "sharpe_ratio": 1.29, "sharpe_method": "portfolio" }
```

### Validation
Tolerance: ±0.01

### Failure Behaviour
- If method thresholds are not met: `sharpe_ratio = 0.0`, `sharpe_method = "insufficient_data"`.

---

## Max Drawdown
### Definition
Largest peak-to-trough decline in portfolio value over the period. Reported as percent (negative or zero) and amount (positive).

### Canonical Formula (as implemented)
Using `portfolio_history.total_value` in chronological order:

```text
peak_equity = 0
max_dd_amount = 0
max_dd_percent = 0
max_dd_date = null

for each snapshot:
  equity = snapshot.total_value
  if equity > peak_equity: peak_equity = equity
  dd_amount = peak_equity - equity
  dd_percent = (dd_amount / peak_equity) × 100 if peak_equity > 0 else 0
  if dd_amount > max_dd_amount:
    max_dd_amount = dd_amount
    max_dd_percent = dd_percent
    max_dd_date = snapshot.snapshot_date

max_drawdown.percent = -max_dd_percent
max_drawdown.amount  = max_dd_amount
max_drawdown.date    = max_dd_date
```

### Data Requirements
- `portfolio_history` with ≥1 snapshot; meaningful drawdown requires ≥2.

### Response Format
```json
{
  "max_drawdown": { "percent": -7.70, "amount": 419.07, "date": "2026-02-10" }
}
```

### Validation
- Percent tolerance: ±0.1 (percentage points).

### Failure Behaviour
- If no snapshots: return zeros and `date: null`.

---

## Current Drawdown
### Definition

`current_drawdown_percent` is the percentage decline of the current portfolio value from the all-time peak portfolio value recorded in `portfolio_history`. It is a **live, point-in-time metric** --- distinct from Max Drawdown, which records the largest historical peak-to-trough decline.

Current Drawdown is zero when the portfolio is at an all-time high. It is negative when the portfolio is below its peak.

### Canonical Formula

text

```
peak_portfolio_value = MAX(portfolio_history.total_value)

current_drawdown_percent =
  (current_portfolio_value - peak_portfolio_value) / peak_portfolio_value × 100
```

Result is ≤ 0.0. Zero means the portfolio is at peak.

### Data Requirements

-   `portfolio_history` table with ≥1 snapshot (for `peak_portfolio_value`)
-   Current `total_value` from the live portfolio state

### Data Sources (API)

This metric is **served via `GET /portfolio`**, not `GET /analytics/metrics`. Two new response fields are added to the `GET /portfolio` data object:

| Field | Type | Description |
| --- | --- | --- |
| `current_drawdown_percent` | float (≤ 0.0) | Current drawdown as a percentage. Negative or zero. |
| `peak_portfolio_value` | float (GBP) | All-time peak total portfolio value from `portfolio_history`. |

Both fields are always present in the response. Default to `0.0` when no `portfolio_history` exists.

### Related Fields (from GET /analytics/metrics)

The Current Drawdown widget also reads from `GET /analytics/metrics`:

| Field | Path | Used for |
| --- | --- | --- |
| `days_underwater` | `advanced_metrics.days_underwater` | Days since equity peak (trade-sequence method --- see Days Underwater section) |
| `max_drawdown.percent` | `advanced_metrics.max_drawdown.percent` | Historical maximum drawdown --- used to contextualise current drawdown as a proportion of worst-ever |

### Failure Behaviour

-   No `portfolio_history` snapshots: `current_drawdown_percent = 0.0`, `peak_portfolio_value = 0.0`
-   `peak_portfolio_value = 0`: widget renders "Establishing Peak" empty state; no percentage displayed.

### Validation

Not included in `POST /validate/calculations` --- this is a live point-in-time metric derived from current portfolio state, not a historical analytics metric.

### Implementation Note

The `peak_portfolio_value` field in `GET /portfolio` represents the all-time high across **all** `portfolio_history` snapshots regardless of the period filter. It is not period-scoped. This is consistent with the purpose of the widget (showing risk relative to the user's personal all-time best, not a windowed subset).

The progress bar in the Current Drawdown widget displays current drawdown as a proportion of `max_drawdown.percent` from `GET /analytics/metrics`. Colour thresholds (green ≤5%, amber ≤10%, orange ≤20%, red >20%) are a UX convention owned by Engineering --- they are not canonical business rules and are not defined in this document.

---

## Days Underwater
### Definition
`advanced_metrics.days_underwater` is defined as the **maximum number of days since the peak running equity**, computed from the cumulative sequence of trade P&L (trade-sequence method).

### Canonical Formula (trade-sequence based)
Trades ordered by `exit_date` ascending:

```text
running_equity = 0
peak_equity = 0
peak_date = null
max_days_underwater = 0

for each trade:
  running_equity += trade.pnl
  if running_equity >= peak_equity:
    peak_equity = running_equity
    peak_date = trade.exit_date
    current_days_underwater = 0
  else if peak_date is not null:
    current_days_underwater = (trade.exit_date - peak_date).days
    max_days_underwater = max(max_days_underwater, current_days_underwater)

days_underwater = max_days_underwater
```

### Data Requirements
- Closed trades with `pnl` and `exit_date`.

### Response Format
Returned under `advanced_metrics`:
```json
{ "days_underwater": 0, "peak_date": "2026-02-11" }
```

### Validation
Exact match (integer days).

### Notes
A portfolio-snapshot definition of "days underwater" exists in earlier drafts, but the live API field `advanced_metrics.days_underwater` is trade-sequence based.

---

## R-Multiple (Visualisation-Only)
### Definition
Ratio of profit/loss to initial risk based on stop distance. Used only for client-side visualisation.

### Formula
```text
R = (exit_price - entry_price) / (entry_price - stop_price)
```

### Implementation
Client-side only for visualisation (not part of `GET /analytics/metrics`). Trade History: `calcTradeR` in `src/lib/tradeR.js`.

---

## Open R (Visualisation-Only)
### Definition
An open position's gain or loss so far as a multiple of its initial risk. It is §R-Multiple (Visualisation-Only) with the current price as the exit price, so a closed trade's R in Trade History equals its last Open R at the exit price. (ST-02, v9.21, BLG-FEAT-106.)

### Formula
```text
open_r = (current_price_native - entry_price) / (entry_price - initial_stop)
```

- **Basis:** native. All three inputs are in the position's market currency, before `GET /positions` rounds them to 2 dp: a share priced under £1 loses too much precision when rounded. The formula has no FX term, so a US position with a NULL `entry_fx_rate` is computed normally (Product Owner decision, 2026-12-22). A legacy US row with no `fill_price` has its native entry derived from a rate by `native_entry_price()`, as everywhere else.
- **Rounding:** returned to 6 dp (`GET /positions` `open_r`); shown signed to 2 dp ("+0.85R", "−1.10R", "0.00R").
- **Not computed** (first match): a split is waiting to be confirmed; `initial_stop` is NULL or ≤ 0; `initial_stop` is at or above `entry_price`; there is no current price. The page shows "—" and the reason.
- A stale price and a position in grace are computed normally.

### Worked examples

| Input | Open R |
|-------|--------|
| UK: entry 1,000, initial stop 900, price 1,085 | +0.85R |
| US: entry 200.00, initial stop 180.00, price 178.00, `entry_fx_rate` NULL | −1.10R |
| Entry 123.45, initial stop 111.11, price 130.00 | +0.53R |
| UK: entry 0.5549, initial stop 0.5051, price 0.6049 | +1.00R (+1.25R from 2 dp prices) |

### Implementation
Server: `open_r` in `get_positions_with_prices()` (`backend/services/position_service.py`). `computeOpenR` in `src/lib/openR.js` adds the reason when it is null. Shown on Positions (`positions.md` §Open R).

---

## R-Multiple (Canonical Server-Side)
### Definition
The canonical R-multiple computation performed server-side using stored position initial stop prices. This is the authoritative R-multiple for distribution reporting and analytics. The `GET /analytics/r-multiple-distribution` endpoint uses this formula.

### Canonical Formula
```text
R = (exit_price - entry_price) / (entry_price - initial_stop_price)
```

Where:
- `exit_price` — the price at which the trade was closed (from `trade_history.exit_price`)
- `entry_price` — the price at which the position was entered (from `trade_history.entry_price`)
- `initial_stop_price` — the initial stop loss set at position entry (from `positions.initial_stop`)

### Qualifying Conditions
A trade qualifies for server-side R-multiple computation only if:
1. `initial_stop_price` is non-null (positions.initial_stop is populated)
2. `entry_price > initial_stop_price` (denominator > 0; short-side and lock-in stops above entry are excluded)
3. `exit_price` is non-null

Trades that do not qualify are excluded from distribution calculations; they do not contribute to bucket counts or summary statistics.

### Sign Convention
- Positive R: trade exited above entry price (profit)
- Negative R: trade exited below entry price (loss)
- Zero: trade exited at exactly entry price (break-even)

### Data Sources
- `trade_history.entry_price` — native currency
- `trade_history.exit_price` — native currency
- `positions.initial_stop` — native currency (joined via `trade_history.position_id → positions.id`)

### Response Format
Served via `GET /analytics/r-multiple-distribution`:
```json
{
  "has_enough_data": true,
  "total_qualifying_trades": 12,
  "buckets": [
    {"range": "< -2R", "count": 1},
    {"range": "-2R to -1R", "count": 2},
    {"range": "-1R to 0R", "count": 3},
    {"range": "0R to 1R", "count": 4},
    {"range": "1R to 2R", "count": 1},
    {"range": "2R to 3R", "count": 1},
    {"> 3R", "count": 0}
  ],
  "median_r": 0.3,
  "pct_above_1r": 16.7,
  "avg_winner_r": 1.4,
  "avg_loser_r": -0.8
}
```

### Minimum Data Requirement
5 qualifying trades required. Below threshold: `has_enough_data: false`.

### Failure Behaviour
- No positions.initial_stop data (migration not run): all trades non-qualifying; returns `has_enough_data: false`.
- Fewer than 5 qualifying trades: `has_enough_data: false`.

### Cross-Currency Normalization (BLG-SPEC-59)

**Applies to:** the canonical server-side R-multiple formula above and every metric derived from it (median R, `pct_above_1r`, `avg_winner_r`, `avg_loser_r`, cohort average R).

**Finding: no FX conversion is required.** Unlike absolute GBP-denominated metrics (Position Risk §below, Capital Efficiency §below) which explicitly apply `fx_adjustment` to avoid mixing USD and GBP currency units, R-multiple is **dimensionless by construction** — it is a ratio of two differences expressed in the same native currency:

```text
R = (exit_price − entry_price) / (entry_price − initial_stop_price)
```

`exit_price`, `entry_price`, and `initial_stop_price` are always the same native currency for a given trade (all three columns are populated from the same position — a UK position's three prices are all GBP; a US position's three prices are all USD). The currency unit cancels algebraically in both numerator and denominator, so the resulting `R` value carries no currency dimension.

**Consequence for aggregation:** because per-trade R values are already currency-neutral, aggregating R across a mixed portfolio of US and UK trades (mean, median, bucket counts, cohort averages) requires **no FX conversion at any step**. This differs from GBP-safety metrics like Capital Efficiency §below, where `pnl` and `total_cost` are absolute monetary values that must be normalised to a single currency (GBP) before summing or averaging — R-multiple has no equivalent risk, because it is never summed or averaged as a currency amount.

**Explicit non-requirement:** implementations must **not** apply `position.fx_rate` or any `fx_adjustment` factor to R-multiple inputs or outputs. Doing so would incorrectly treat a dimensionless ratio as a currency amount and silently corrupt the result (e.g. multiplying a US trade's R by `1/fx_rate` would scale it relative to GBP trades, breaking the ratio's currency-neutral property that makes cross-market R comparison valid in the first place).

**Validation:** a regression fixture should include at least one qualifying USD trade and one qualifying GBP trade with deliberately different `fx_rate` values and confirm `avg_winner_r`/`avg_loser_r`/`median_r` are unaffected by the FX rate difference (i.e. R depends only on each trade's own three native-currency prices, never on `fx_rate`).

### Sign-off

- **Metrics Definitions & Analytics Owner:** agent-mediated sign-off cleared 2026-07-09 (ST-08, EPIC-03, v6.8)

---

## Debrief R Achieved Against the Plan Target

**Added:** v1.41.0 — ST-22 (EPIC-03, v9.19, `BLG-BE-226`). Ruling: Metrics Definitions & Analytics Owner (the user in session, 2026-12-15, `DEL-20261215-02`).

### Definition
The R multiple the post-trade debrief (`POST /trades/{trade_id}/debrief`) states against the trade plan's R target. A plan's `r_target` is measured from the plan's own stop, so the debrief measures R achieved from the same stop whenever it can. This is not the canonical R-Multiple above, which analytics keeps using.

### Formula
```text
R_debrief = (exit_price - entry_price) / (entry_price - stop)

stop = trade_plans.planned_stop_price   when the linked plan is not abandoned,
                                         r_target > 0 and
                                         0 < planned_stop_price < entry_price
     = positions.initial_stop            otherwise (canonical basis)
```
Rounded to 2 dp. R vs target = R_debrief − `r_target`, rounded to 2 dp. *(v1.51.0)* **Stock splits:** every price is in the units of the trade's own entry and exit. Those are the units of every split confirmed by the time the exit was entered. The plan's entry and stop, written in the units of the day of their last logged edit (else the plan's creation), are converted to them and rounded to 4 dp, so R is the same as for a trade with no split. When `entry_price − stop` is missing, zero or negative, R is not computed.

### Why the two stops differ
`positions.initial_stop` is the strategy's initial stop, 5 × ATR below entry (`INITIAL_ATR_MULTIPLIER`, strategy_rules.md §5), set when the position is entered. `trade_plans.planned_stop_price` is the stop the user planned. On every plan-linked production trade read on 2026-12-15 (5 trades) the plan stop was well above the 5×ATR stop.

### Worked examples (production figures)
| Trade | Entry | Exit | 5×ATR stop | Plan stop | Canonical R | Debrief R | Target |
|-------|-------|------|------------|-----------|-------------|-----------|--------|
| MU, exit 2026-09-30 | $926.80 | $1,058.60 | $702.85 | $868.00 | +0.59R | +2.24R | 2.2R |
| SNDK, exit 2026-09-28 | $1,571.00 | $1,684.14 | $1,046.47 | $1,440.00 | +0.22R | +0.86R | 2.2R |
| INTC, exit 2026-09-08 | $93.14 | $105.50 | $60.83 | $85.00 | +0.38R | +1.52R | 2.2R |

Boundary cases: no plan, an abandoned plan, a plan with no stop, a stop of 0 or below, a stop at or above entry, or no `r_target` (or one of 0 or below) — the debrief uses the canonical basis (MU: +0.59R). With several plans on one position the debrief reads the `active` or `closed` one, else the newest plan not abandoned. The debrief summary names the basis when it is the plan stop ("+2.24R against a 2.2R target, measured from your planned stop of $868.00"), and the focus-area prompt receives the same figures and basis.

### Not changed
- `GET /analytics/r-multiple-distribution` and every other analytics R figure: canonical basis.
- ~~The Trade History Plan vs Reality panel still compares canonical R with the plan target (`BLG-BE-245`).~~ *(v1.43.0, ST-16, EPIC-03, v9.20)* The panel (`GET /trades/{trade_id}/plan-vs-reality`) now uses this definition and the debrief's plan choice through one shared helper (`services/trade_r_basis.py`), so both show the same R achieved for the same trade (MU: +2.24R, +0.04R vs target). The panel's figures were never stored: `trade_history.plan_vs_reality` has no writer, and the endpoint computes on read.
- Debriefs stored before `prompt_version` v1.2 keep their figures until regenerated.

## Debrief Stop-Hit Tolerance

**Added:** v1.42.0 — ST-17 (EPIC-03, v9.20, `BLG-BE-246`). Ruling: Metrics Definitions & Analytics Owner (the user in session, 2026-12-21, `ESC-EXEC-20261221-01`). Design source: `docs/design/2026-12-17__release-v9.20/trade-figures/decision_record.md` §3.

### Definition
Whether the post-trade debrief (`POST /trades/{trade_id}/debrief`) may say a recorded stop was hit. The stop at exit is `positions.current_stop`, the last stop stored on the position, which may not be the level the trade actually left at (for example a stop that was never trailed in the record). *(v1.51.0, ST-53, BLG-BE-227)* When the exit was recorded after its date, or the stop moved after the exit, the debrief treats that stop as not known unless this tolerance, below the stop as well as above it, is met (rules: `trade_endpoints.md`, `summary_text`).

### Rule
```text
stop counted as the exit level  ⇔  exit reason is a stop exit
                                    and stop_at_exit is recorded
                                    and exit_price ≤ stop_at_exit × (1 + T)

T = 0.02 (2%), inclusive at the boundary
```
A stop exit is an exit reason containing "stop" (`Stop Loss Hit`, `Trailing Stop`). The comparison is in the trade's native price currency. An exit below the stop (a gap fill) counts. The rule applies to both stop sentences of the summary: the trailing-stop sentence (stop above entry) and the plain stop sentence.

### Wording
| Case | Summary sentence 1 |
|------|--------------------|
| Counted, stop above entry | "… exited at {exit} when the trailing stop (raised from {initial} to {stop}) was hit …" |
| Counted, stop at or below entry | "… exited at {exit} when the stop at {stop} was hit …" |
| Stop exit, not counted | "… exited at {exit} ({exit reason}) …" — no stop named |
| Stop exit, no stop recorded | "… exited at {exit} (exit reason: {exit reason}) …" (unchanged) |
| Not a stop exit | "… exited at {exit} (exit reason: {exit reason}) …" (unchanged) |

The focus-area prompt receives the same result as a computed line ("yes", "no, the exit was well above it", or "not applicable"), and its trailing-stop flag is "yes" only for a counted stop above entry.

### Worked examples
| Trade | Exit | Stop at exit | Exit reason | Counted? |
|-------|------|--------------|-------------|----------|
| DELL, exit 2026-09-24 | $540.50 | $548.50 | Stop Loss Hit | yes (below the stop) |
| INTC, exit 2026-09-08 | $105.50 | $60.83 | Trailing Stop | no (73% above) |
| MU, exit 2026-09-30 | $1,058.60 | $1,010.73 | Stop Loss Hit | no (4.7% above) |
| exit = stop × 1.02 | $102.00 | $100.00 | Stop Loss Hit | yes (boundary) |
| just above | $102.01 | $100.00 | Stop Loss Hit | no |

R achieved and every other debrief figure are unchanged by this rule.

## Cohort Metrics
### Definition
Per-cohort aggregated trading performance, grouping closed trades by their entry period. Cohort period granularity: month, quarter, or year.

### Canonical Formulas
```text
# Trade count per cohort
cohort_trade_count = count(trades where entry_date falls in cohort period)

# Win rate per cohort (same formula as overall win rate)
cohort_win_rate = (count(pnl > 0) / cohort_trade_count) × 100

# Total net P&L per cohort
cohort_total_pnl = sum(trade.pnl) for trades in cohort  # GBP

# Average R-multiple per cohort (server-side canonical formula, qualifying trades only)
cohort_avg_r_multiple = mean(R) for qualifying trades in cohort
  where R = (exit_price - entry_price) / (entry_price - initial_stop_price)
  and entry_price > initial_stop_price
  Returns null if no qualifying trades in cohort.
```

### Period Definitions
| Granularity | Grouping Key | Period Label Format |
|-------------|-------------|---------------------|
| `month` | `entry_date` truncated to YYYY-MM | "Mar 2026" |
| `quarter` | `entry_date` year + quarter number | "Q1 2026" |
| `year` | `entry_date` year | "2026" |

Rows sorted descending by period key (most recent first).

### Insufficient History
Fewer than 3 distinct cohort periods available: `has_enough_data: false`. Frontend shows: "Not enough closed trades to show [period] cohorts".

### Response Format
Served via `GET /analytics/cohort?period={month|quarter|year}`:
```json
{
  "period": "month",
  "has_enough_data": true,
  "cohorts": [
    {
      "period_label": "Mar 2026",
      "trade_count": 5,
      "win_rate": 60.0,
      "avg_r_multiple": 0.8,
      "total_pnl": 320.50
    }
  ]
}
```

### Data Sources
- `trade_history.entry_date` — for cohort period grouping
- `trade_history.pnl` — GBP
- `trade_history.entry_price`, `trade_history.exit_price` — for R-multiple
- `positions.initial_stop` — joined via `trade_history.position_id`

### Failure Behaviour
- No closed trades: empty `cohorts` array, `has_enough_data: false`.
- No `initial_stop` data: `avg_r_multiple: null` for all cohorts; other metrics unaffected.

---

# Tier 2 Metrics

## Win Rate
### Definition
Percentage of closed trades with positive P&L.

### Formula
```text
win_rate = (count(pnl > 0) / total_trades) × 100
```

**Scale exception:** `GET /analytics/strategy-version-comparison` returns the same measure as a proportion from 0.0 to 1.0, not a percentage, and `null` when there are no trades (`strategy_version_comparison_contract.md`).

### Validation
Tolerance: ±0.5 (percentage points).

### Failure Behaviour
- If no trades: `0.0`.

### Terminology Note (ST-37, EPIC-05, v9.1, BLG-SPEC-100)
`"Win Rate"` is this system's sole canonical term for `count(pnl > 0) / total_trades`. `"Hit rate"` is **not** a term used anywhere else in this codebase — confirmed via a full-repo search of `docs/specs/` and `src/` (2026-09-07) — it does not appear in any other spec, page, or component. This system therefore has no live inconsistency between the two terms; "Win Rate" is used exclusively and consistently. This note exists to close the loop explicitly (rather than leave the absence unstated) and to make clear that if "hit rate" phrasing is ever proposed again — e.g. in a new feature idea or design discussion — it should be treated as a synonym for Win Rate as defined above, not a distinct metric, unless a future canonical decision explicitly introduces a differently-scoped metric under that name.

---

## Profit Factor
### Definition
Gross profit divided by gross loss. Returns `0.0` when there are no losing trades.

### Formula
```text
gross_profit = sum(pnl where pnl > 0)
gross_loss   = abs(sum(pnl where pnl < 0))
profit_factor = gross_profit / gross_loss if gross_loss > 0 else 0.0
```

### Validation
Tolerance: ±0.02

---

## Risk/Reward Ratio
### Definition
Average winner divided by absolute average loser. Returns `0.0` if there are no losing trades.

### Formula
```text
avg_win  = mean(pnl where pnl > 0)
avg_loss = mean(pnl where pnl < 0)  # negative
risk_reward_ratio = avg_win / abs(avg_loss) if avg_loss != 0 else 0.0
```

### Validation
Tolerance: ±0.02

### Failure Behaviour
- No losers: returns 0.0.

---

## Expectancy
### Definition
Expected average GBP profit/loss per trade computed from win rate and average win/loss sizes.

### Formula
```text
loss_rate = 100 - win_rate
expectancy = (win_rate/100 × avg_win) + (loss_rate/100 × avg_loss)
```

### Validation
Tolerance: ±0.10 (GBP).

---

# Tier 3 Metrics

## Recovery Factor
### Definition
Period net profit divided by maximum drawdown amount (currency). Returns `0.0` if the period is unprofitable or drawdown is zero.

### Formula
```text
period_profit = last_total_value - first_total_value
recovery_factor = period_profit / max_drawdown_amount if period_profit > 0 and max_drawdown_amount > 0 else 0.0
```

### Validation
Tolerance: ±0.05

---

## Capital Efficiency
### Definition
Percent return generated per unit of average deployed capital **in GBP** over the measurement window.

### Canonical Formula (SPEC — GBP-SAFE)
This metric MUST use a GBP-denominated cost basis to avoid currency mixing across markets.

```text
total_pnl_gbp = Sum(trade.pnl)  # trade_history.pnl is GBP
avg_position_value_gbp = Mean(trade.total_cost)  # trade_history.total_cost is GBP

capital_efficiency = (total_pnl_gbp / avg_position_value_gbp) × 100
if avg_position_value_gbp == 0: capital_efficiency = 0.0
```

### Data Requirements
Closed trades from `trade_history` with:
- `pnl` (GBP)
- `total_cost` (GBP)

### Response Format
Returned under `advanced_metrics`:
```json
{ "capital_efficiency": 0.22 }
```

### Validation
Tolerance: ±0.05

### Failure Behaviour
- No trades → 0.0
- avg_position_value_gbp == 0 → 0.0

### Implementation Conformance
**Conformant as of BLG-TECH-01 (2026-02-20).** `_calculate_advanced_metrics()` uses `Mean(trade.total_cost)` (GBP) as the cost basis. The previous non-conformant implementation (`entry_price × shares`, which mixed USD and GBP in multi-market portfolios) has been corrected. See Appendix E, Backlog Item 2 — resolved.

---

## Trade Frequency
### Definition
Trades per week computed from the span between the first trade entry and the last trade exit in the period.

### Formula
```text
if trade_count < 2: 0.0
else:
  day_span = (last_exit_date - first_entry_date).days
  trade_frequency = (trade_count / day_span) × 7 if day_span > 0 else 0.0
```

### Validation
Tolerance: ±0.2

---

## Win Streak / Loss Streak
### Definition
Maximum consecutive winning trades and maximum consecutive losing trades, ordered by `exit_date` ascending.

**Consecutive Losing Streak (`loss_streak`):** The maximum number of consecutive closed trades with `pnl <= 0` in the filtered dataset, ordered by `exit_date` ascending. Historical closed trades only — open positions are excluded. A zero-pnl trade (`pnl == 0`) counts as a loss for streak counting purposes.

**Consecutive Winning Streak (`win_streak`):** The maximum number of consecutive closed trades with `pnl > 0` in the filtered dataset.

### Formula
```text
win_streak = loss_streak = cur_w = cur_l = 0
for each trade t (ordered exit_date ASC):
    if t.pnl > 0: cur_w += 1; cur_l = 0
    else:         cur_l += 1; cur_w = 0
    win_streak  = max(win_streak,  cur_w)
    loss_streak = max(loss_streak, cur_l)
```

### Response location
`advanced_metrics.loss_streak` and `advanced_metrics.win_streak` in `GET /analytics/metrics` response.

### Display
Displayed in the analytics dashboard alongside expectancy and win rate.

### Validation
Exact match.

---

## Average Holding Period (Winners vs Losers)
### Definition
Average `holding_days` for winners (`pnl > 0`) and losers (`pnl < 0`), rounded to 1 decimal place.

### Data Note (Holding Days)
Implementations MUST treat stored `holding_days` as authoritative for holding-period metrics.

### Validation
±0.5 days for each average.

---

## Consistency Metrics
### Definition
Object containing four fields derived from `monthly_data` (last 12 months in the filtered dataset).

### Fields
- `consecutive_profitable_months`: longest run of months with `pnl > 0`.
- `current_streak`: current run ending at the most recent month with `pnl > 0`.
- `win_rate_std_dev`: population std dev of monthly win_rate, rounded to 2 dp.
- `pnl_std_dev`: population std dev of monthly pnl, rounded to 2 dp.

### Failure Behaviour
If `monthly_data` is empty, return zeros for all fields.

---

---

# Portfolio Risk Metrics

## Position Risk

### Definition
The GBP-denominated risk capital exposed by a single open position — the maximum loss if the stop price is hit from the current entry. This is the canonical "R" unit for portfolio heat calculation.

### Canonical Formula (TASK-06 — v1.7)

```text
# For GBP-denominated positions (UK market):
Position_Risk_GBP = (entry_price_gbp − stop_price_gbp) × shares

# For non-GBP positions (US market, priced in USD):
Position_Risk_GBP = (entry_price_usd − stop_price_usd) × shares ÷ fx_rate_gbp_usd

# General form:
Position_Risk_GBP = (entry_price_native − stop_price_native) × shares × fx_adjustment

where:
  fx_adjustment = 1.0            for GBP positions (UK market)
  fx_adjustment = 1 / fx_rate   for USD positions (US market)
  fx_rate = GBP/USD rate at time of position entry (stored as position.fx_rate)
```

**Important constraints:**
- `entry_price` and `stop_price` must be in the same native currency before applying fx_adjustment.
- UK prices stored in pence must be converted to pounds before applying the formula: `price_gbp = price_pence / 100`.
- Position Risk is always ≥ 0. If stop_price ≥ entry_price (e.g. lock-in stop above entry), Position Risk = 0.
- Position Risk is a point-in-time metric: it uses the entry stop, not a trailing stop.

### Data Sources
- Native entry price: `positions.fill_price` for a **US** position (USD); `positions.entry_price` for a **UK** position, where the native currency is GBP. For a US row, `positions.entry_price` is the GBP entry and must not be used in `(entry − stop)` against the native `initial_stop`; a US row with a NULL `fill_price` uses `entry_price × fx_rate` (`data_model.md` §2 v2.60). *(Corrected v1.33.1, ST-13, BLG-SPEC-190: this line said `positions.entry_price` was native currency. v1.35.0, ST-23, BLG-SPEC-198: names the native entry for both markets.)*
- `positions.initial_stop` — native currency (the stop set at entry; the old `positions.stop_price` column was dropped by DS-24)
- `positions.shares`
- `positions.fx_rate` — GBP/USD rate at entry (1.0 for GBP positions)
- `positions.market` — `"UK"` or `"US"` (determines fx_adjustment)

---

## Portfolio Heat

### Definition
The aggregate stop-loss risk exposure of all open positions, expressed as a percentage of total portfolio value. Answers: "If every open position hits its stop simultaneously, what percentage of the portfolio is lost?"

### Canonical Formula (TASK-07 — v1.7)

```text
Portfolio_Heat_Percent = (Sum of Position_Risk_GBP for all open positions) / Portfolio_Value_GBP × 100

where:
  Portfolio_Value_GBP = portfolio.total_value (GBP, from GET /portfolio)
  Position_Risk_GBP   = canonical Position Risk formula above, for each open position
```

**Important constraints:**
- Portfolio Heat uses **open positions only** — closed trades are excluded.
- Portfolio Value is the live total portfolio value (cash + open position market values), not invested capital only.
- If Portfolio_Value_GBP = 0, return 0.0.
- Portfolio Heat is a live, point-in-time metric — it is not stored in `portfolio_history` and is not period-filterable.

### Response Format
Served via `GET /portfolio` as an additional field in the `data` object:
```json
{
  "portfolio_heat_percent": 12.4,
  "position_risks": [
    { "ticker": "AAPL", "position_risk_gbp": 85.20 },
    { "ticker": "FRES.L", "position_risk_gbp": 42.00 }
  ]
}
```

---

## Portfolio Heat Display Thresholds (TASK-08 — v1.7)

These are canonical business thresholds, not UX conventions. All implementations (backend, frontend, reporting) **MUST** use these exact bands.

| Band | Range | Colour | Meaning |
|------|-------|--------|---------|
| Low | 0% ≤ heat < 10% | Green (`#22c55e`) | Portfolio is within safe risk parameters |
| Moderate | 10% ≤ heat < 20% | Amber (`#f59e0b`) | Risk is elevated; monitor positions |
| High | 20% ≤ heat < 30% | Orange (`#f97316`) | Risk is high; consider reducing exposure |
| Extreme | heat ≥ 30% | Red (`#ef4444`) | Critically over-exposed; immediate review required |

**Threshold rationale:**
- A 10% maximum portfolio heat target is the canonical risk management rule for this strategy (per `claude/strategy/strategy_rules.md` §5).
- The 10% boundary therefore defines the green/amber transition.
- Each subsequent 10-point band represents a proportional escalation of risk severity.
- Colour codes are canonical hex values; frontend must not substitute alternatives without a spec update.

### Validation
Portfolio Heat is a live metric and is **not** included in `POST /validate/calculations`. Threshold correctness is verified by frontend integration tests only.

---

---

# Discipline & Compliance Metrics

Served via `GET /analytics/compliance-metrics`. These metrics measure adherence to the trading plan's journalling and risk management rules. No period filter — computed across all closed trades. The response includes `trade_count` (the denominator) so the frontend can render "last N trades" sub-labels.

## Journal Completion Rate

### Definition
Percentage of closed trades where the trader recorded at least one journal note (entry note or exit note).

### Canonical Formula

```text
trades_with_notes = count(trades where entry_note IS NOT NULL AND entry_note != ''
                           OR exit_note IS NOT NULL AND exit_note != '')
journal_completion_rate = (trades_with_notes / total_trades) × 100
if total_trades = 0: return 0.0
```

### Data Sources
- `trade_history.entry_note` (TEXT, nullable)
- `trade_history.exit_note` (TEXT, nullable)

### Response Format
Returned in `GET /analytics/compliance-metrics` data object:
```json
{ "journal_completion_rate": 72.5, "trade_count": 40 }
```

Also returned by `GET /digest/weekly` (Weekly Digest) with the same formula and predicate, so both surfaces show the same figure for the same data (v1.37.0, ST-14, BLG-SPEC-204):

| Digest field | Meaning | Equals |
|--------------|---------|--------|
| `journal_completion_rate_current` | rate over all closed trades | `journal_completion_rate` |
| `closed_trades_total` | its denominator | `trade_count` |
| `journal_completion_rate_7d_ago` | rate over trades with `exit_date` before the digest's 7-day cutoff, using today's notes | — |
| `closed_trades_total_7d_ago` | its denominator | — |

The digest's older `compliance_score_current`/`_7d_ago` names are deprecated aliases of the same values. This figure is a journal completion rate; no surface labels it a compliance score.

### Worked Examples
| Closed trades (with a note) | Before the cutoff (with a note) | `journal_completion_rate_current` | `journal_completion_rate_7d_ago` | Weekly Digest shows |
|---|---|---|---|---|
| 0 (0) | 0 (0) | 0.0 | 0.0 | "No closed trades yet" |
| 3 (0) | 3 (0) | 0.0 | 0.0 | "0.0%", "A week ago: 0.0%" |
| 3 (2) | 0 (0) | 66.7 | 0.0 | "66.7%", "A week ago: no closed trades" (ruling 2026-11-27) |
| 40 (29) | 37 (26) | 72.5 | 70.3 | "72.5%", "A week ago: 70.3%" |

### Failure Behaviour
- No trades: `journal_completion_rate = 0.0`, `trade_count = 0` (digest: `closed_trades_total = 0`).

---

## Stop-Based Exit Rate

### Definition
Percentage of closed trades where the exit was triggered by a stop-loss or trailing-stop mechanism (i.e., the trader did not exit manually).

### Canonical Formula

```text
stop_exits = count(trades where exit_reason IN ('Stop Loss Hit', 'Trailing Stop'))
stop_exit_rate = (stop_exits / total_trades) × 100
if total_trades = 0: return 0.0
```

### Data Sources
- `trade_history.exit_reason` — canonical values per data_model.md §3 Exit Reason Values.

### Response Format
```json
{ "stop_exit_rate": 55.0, "trade_count": 40 }
```

### Failure Behaviour
- No trades: `stop_exit_rate = 0.0`.
- Null `exit_reason` values are treated as non-stop exits (they map to `"Manual Exit"`).

### Relationship to §8
`stop_exits` is exactly the trades whose Exit Condition Category (below) is §8.1 Stop-loss trigger.

---

## Exit Condition Category

### Definition
The `strategy_rules.md` §8 exit condition a closed trade's `exit_reason` maps to. §8 defines four (v1.17): §8.1 Stop-loss trigger, §8.2 Market risk-off override, §8.3 Manual exit and §8.4 Month-end rebalance exit. Every allowed `exit_reason` maps to exactly one of them (v1.30.0; ST-02, BLG-SPEC-186). §8.4 has one value, `Rebalance Exit` (v1.44.0; ST-28, BLG-SPEC-206). Rebalance exits recorded before v9.20 were stored as `Manual Exit` and stay §8.3.

### Canonical Mapping

| `exit_reason` | Exit condition category |
|---------------|-------------------------|
| `Stop Loss Hit` | §8.1 Stop-loss trigger |
| `Trailing Stop` | §8.1 Stop-loss trigger |
| `Risk-Off Signal` | §8.2 Market risk-off override |
| `Rebalance Exit` | §8.4 Month-end rebalance exit |
| `Manual Exit` | §8.3 Manual exit |
| `Target Reached` | §8.3 Manual exit |
| `Partial Profit Taking` | §8.3 Manual exit |
| `NULL` | §8.3 Manual exit (read as `Manual Exit`) |

`Target Reached` and `Partial Profit Taking` are §8.3 because §8 has no target-based or partial exit rule: both are the user's decision.

### Canonical Formula

```text
exit_condition(trade) = CATEGORY[trade.exit_reason ?? "Manual Exit"]
```

### Data Sources
- `trade_history.exit_reason`: allowed values and their category per `data_model.md` §3 Exit Reason Values. DS-34's CHECK constraint rejects any other value, so the mapping is total.
- Code copies: `backend/exit_reasons.py` (`EXIT_REASONS`) and `src/constants/exitReasons.js`. `tests/test_exit_reason_values.py` checks that the backend copy matches `data_model.md`.
- Consumer (v1.33.2; ST-24, BLG-FEAT-99): `GET /reports/monthly-pnl` returns each month's realised P&L and trade count by this category as `by_exit_condition` (`stop_loss` = §8.1, `risk_off` = §8.2, `manual` = §8.3), computed in `backend/services/reports_service.py` from `backend/exit_reasons.py` on the same `trade_history.pnl` basis as the month's realised P&L, so the three categories sum to it. The Reports Monthly tab's "Realised P&L by exit condition" card displays it (`reports.md` §Exit Condition Breakdown).

### Failure Behaviour
- No unmapped value can be stored after DS-34, so there is no "unknown" category. A legacy snake-case spelling read from a source DS-34 did not cover (for example an export made before the backfill) resolves through the alias table in `data_model.md` DS-34.

---

## Average Position Size (% of Portfolio)

### Definition
Average size of a closed trade as a percentage of the portfolio value at the time of trade entry. Answers: "On average, how large a fraction of the portfolio did each trade represent at entry?"

### Canonical Formula

```text
For each closed trade t:
  portfolio_value_at_entry(t) = total_value from portfolio_history
                                 where snapshot_date <= t.entry_date
                                 ORDER BY snapshot_date DESC LIMIT 1

  position_size_pct(t) = (t.total_cost / portfolio_value_at_entry(t)) × 100

avg_position_size_pct = mean(position_size_pct(t))
                        computed only over trades where portfolio_value_at_entry(t) > 0
```

### Data Sources
- `trade_history.total_cost` — GBP entry cost
- `trade_history.entry_date`
- `portfolio_history.total_value`, `portfolio_history.snapshot_date`

### Response Format
```json
{ "avg_position_size_pct": 4.82, "trade_count": 40 }
```

### Failure Behaviour
- No trades: `avg_position_size_pct = 0.0`.
- No portfolio snapshots (or no snapshot on or before any trade entry): `avg_position_size_pct = 0.0`.
- Trades with no matching snapshot are excluded from the average; if all trades are excluded, returns `0.0`.

---

## Rules Followed (per closed trade)

*(v1.36.0, ST-13, BLG-FE-320, EPIC-02, v9.18. Definition approved by the Metrics Definitions & Analytics Owner, the user in session, 2026-11-24 — `ESC-EXEC-20261124-03`; revised by the same owner, 2026-11-26 — `ESC-EXEC-20261126-02`: plan-time events join through the plan, and the evidence date is when the position row was created; and `ESC-EXEC-20261126-03`: a skipped checklist is judged by the linked plan's last saved checklist, not by past `checklist_skipped` events. Design source: `docs/design/2026-11-18__release-v9.18/rules-followed-filter/decision_record.md`.)*

### Definition
For each closed trade, whether the recorded evidence shows the strategy's entry rules were followed. A deterministic classification of the user's own recorded events: no score, ranking or advice (§13).

### Fields
Served per trade on `GET /trades` (`trade_endpoints.md`):
- `rules_followed`: `true` | `false` | `null`
- `rules_broken`: `string[]` — the distinct reason codes, sorted; `[]` unless `rules_followed` is `false`

### Canonical Rule
Evaluated in this order, for a `trade_history` row `t`:

```text
if t.position_id is null:
    rules_followed = null                      # Not known: no position link

broken = distinct event_type of red_flag_events e where e.position_id = t.position_id
         and e.event_type <> 'checklist_skipped'
         (pre_entry_override, stop_prompt_dismissed, drawdown_prompt_dismissed)
       ∪ the same for red_flag_events e where e.position_id is null
         and e.context->>'plan_id' names a trade_plans p with p.position_id = t.position_id
       ∪ {"pre_entry_override"} if any trade_plans p with p.position_id = t.position_id
                                    has p.pre_entry_override_acknowledged = true
       ∪ {"checklist_skipped"} if any trade_plans p with p.position_id = t.position_id
                                  has, in its saved checklist_items, an entry that is a
                                  judgement item (id not heat_limit_checked / stop_defined,
                                  and not "auto": true; a non-dict entry counts) with checked <> true
         or, when no plan is linked to the position (deleted or unlinked), a
            red_flag_events row of type checklist_skipped with e.position_id = t.position_id
if broken is not empty:
    rules_followed = false; rules_broken = sorted(broken)

else if (any trade_plans p with p.position_id = t.position_id
          and p.pre_entry_validation_snapshot is not null)
     or date(positions.created_at of t.position_id) >= 2026-11-04:
    rules_followed = true                      # nothing broken, and the checks provably ran

else:
    rules_followed = null                      # Not known: no evidence the checks ran
```

- **Why the plan join:** events written when a Trade Plan is saved (a `pre_entry_override` acknowledged on the plan) are written before the position exists. From v9.21 (ST-44, BLG-BE-186) linking the plan puts the position on them, and an event found only through its plan counts only while the plan still acknowledges the override, because the trader can withdraw it before entry; older ones keep a null `red_flag_events.position_id`. The plan's own `pre_entry_override_acknowledged` records the override, and an event naming the plan in `context.plan_id` joins through the plan's later `position_id` link.
- **Why the plan's saved checklist, not `checklist_skipped` events:** an event is written when a plan is saved with an unticked judgement item, drafts included (on every such save until v9.21, once per plan since: ST-46, BLG-BE-189), so a plan saved before research and completed later would have marked the trade broken for good; events written before v9.18 also counted the two old system ticks, which `ESC-EXEC-20261126-01` no longer counts. The plan that backed the trade, as last saved, is the record of what the trader confirmed. An empty or missing checklist has no unticked item. With no plan left to read (deleted or unlinked), a `checklist_skipped` event written with the position's id is the remaining record and still counts. The same judgement-item rule decides whether the writer logs the event (`backend/utils/checklist.py`, shared by both). Known limit: a linked plan's checklist can still be edited after entry, and that edit changes the result (tracked as BLG-BE-237).
- **Why 2026-11-04, and why `created_at`:** from that date (v9.15 ST-01, commit `e0a78667`) the pre-entry checks run on every Trade Entry route. `positions.created_at` is when the position was entered in the app; `entry_date` is typed by the user and can be back- or forward-dated, so it is not used. A position created outside Trade Entry (setup or programmatic add) still passes the date test; no per-entry marker of the checks exists today.
- **Exit reason never counts as broken:** `strategy_rules.md` §8.3 allows a manual exit at any time.
- **`checklist_skipped`** as a reason code means the plan's saved checklist has an unticked judgement item; the events of that type stay in the Red flags journal (written for judgement items only from v9.18, `ESC-EXEC-20261126-01`, `red_flag_journal.md` contract v1.2.0) but are not read here.
- **`pre_entry_validation_log`** is not used: it has no position link.
- Partial exits of one position share the position's evidence, so they classify the same.

### Worked Examples
| Trade | Evidence | `rules_followed` | `rules_broken` |
|---|---|---|---|
| A | position linked; linked plan has a snapshot; no red flags; stop exit | `true` | `[]` |
| B | position linked; `pre_entry_override` event with its `position_id` | `false` | `["pre_entry_override"]` |
| C | position linked; linked plan with `pre_entry_override_acknowledged = true`; event `position_id` null | `false` | `["pre_entry_override"]` |
| C2 | position linked; the linked plan's last saved checklist has "Pre-trade research reviewed" unticked | `false` | `["checklist_skipped"]` |
| C3 | position linked; a draft of the linked plan was saved with an item unticked (`checklist_skipped` event written), and the plan was later saved with both judgement items ticked; plan has a snapshot | `true` | `[]` |
| C4 | position linked; pre-v9.18 plan whose only unticked item is the old "Position size within heat limits"; plan has a snapshot | `true` | `[]` |
| D | no `position_id` (legacy trade) | `null` | `[]` |
| E | position linked; red flag with `position_id` null for the same ticker the same day; no plan; position created 2026-10-01 | `null` | `[]` (never joined by ticker) |
| F | position linked; no plan; no red flags; position created 2026-11-10 (after 2026-11-04) | `true` | `[]` |
| F2 | as F, but `entry_date` typed as 2026-10-01 (back-dated); position created 2026-11-10 | `true` | `[]` |
| G | position linked; a `stop_prompt_dismissed` event, and the linked plan's saved checklist has a judgement item unticked | `false` | `["checklist_skipped", "stop_prompt_dismissed"]` |
| H | position linked; manual exit; nothing else; position created 2026-11-05 | `true` | `[]` |

### Failure Behaviour
- The evidence query fails: every trade returns `rules_followed: null`, `rules_broken: []`, and the trades list still loads. A missing `trade_plans` table (created on first use) means no plans exist: the plan evidence is empty and the event evidence still counts.

---

# Cohort Analysis Metrics

Served via `GET /analytics/cohort?period={month|quarter|year}`. Groups closed trades by entry period and returns aggregate performance per cohort.

## Cohort Metric Definitions

### Period Grouping

```text
period = "month":   group by date_trunc('month', entry_date)
                    label format: "MMM YYYY"  (e.g. "Mar 2026")

period = "quarter": group by date_trunc('quarter', entry_date)
                    label format: "QN YYYY"   (e.g. "Q1 2026")

period = "year":    group by date_trunc('year', entry_date)
                    label format: "YYYY"      (e.g. "2026")
```

### Per-Cohort Fields

| Field | Formula |
|-------|---------|
| `period_label` | Formatted period string (see above) |
| `trade_count` | `count(*)` for trades in that period |
| `win_rate` | `count(pnl > 0) / trade_count × 100`, rounded to 1dp |
| `avg_r_multiple` | Mean R-multiple for trades with a valid stop price (see R-Multiple formula below); `null` if no stop-price data available |
| `total_pnl` | `sum(pnl)` GBP, rounded to 2dp |

### Minimum Data Threshold
If fewer than 3 periods are available, the endpoint returns `{ "has_enough_data": false, "cohorts": [] }`.

### Ordering
Rows ordered descending by period (most recent first).

---

# R-Multiple Distribution (Backend)

Served via `GET /analytics/r-multiple-distribution`. Computes server-side R-multiple for each closed trade (using the canonical formula below), then buckets the distribution.

## Canonical R-Multiple Formula (Backend)

```text
R(t) = (exit_price(t) - entry_price(t)) / (entry_price(t) - stop_price(t))

where:
  stop_price(t) = positions.initial_stop for the originating position
                  (joined via trade_history.position_id → positions.id)
  entry_price(t) = trade_history.entry_price (native currency)
  exit_price(t)  = trade_history.exit_price  (native currency)

Constraint: if stop_price IS NULL OR stop_price >= entry_price: trade excluded from distribution.
Constraint: prices must be in the same native currency before applying the formula.
```

**Note:** This is the same formula as the Tier 1 R-Multiple (Visualisation-Only) entry above. This section provides the backend-canonical definition for server-side computation and validation.

## Distribution Buckets

Eight fixed buckets:

| Bucket label | Range |
|---|---|
| `< -3R` | R < -3.0 |
| `-3R to -2R` | -3.0 ≤ R < -2.0 |
| `-2R to -1R` | -2.0 ≤ R < -1.0 |
| `-1R to 0R` | -1.0 ≤ R < 0.0 |
| `0R to 1R` | 0.0 ≤ R < 1.0 |
| `1R to 2R` | 1.0 ≤ R < 2.0 |
| `2R to 3R` | 2.0 ≤ R < 3.0 |
| `> 3R` | R ≥ 3.0 |

## Summary Statistics

| Field | Formula |
|-------|---------|
| `median_r` | Median R across all trades with valid R, rounded to 2dp |
| `pct_above_1r` | `count(R ≥ 1.0) / count(valid R trades) × 100`, rounded to 1dp |
| `avg_winner_r` | Mean R for trades with R > 0, rounded to 2dp; `null` if none |
| `avg_loser_r` | Mean R for trades with R < 0, rounded to 2dp; `null` if none |

## Response Format

```json
{
  "status": "ok",
  "data": {
    "has_enough_data": true,
    "trade_count": 28,
    "buckets": [
      { "label": "< -3R",     "count": 1 },
      { "label": "-3R to -2R","count": 2 },
      { "label": "-2R to -1R","count": 4 },
      { "label": "-1R to 0R", "count": 6 },
      { "label": "0R to 1R",  "count": 5 },
      { "label": "1R to 2R",  "count": 7 },
      { "label": "2R to 3R",  "count": 2 },
      { "label": "> 3R",      "count": 1 }
    ],
    "median_r": 0.72,
    "pct_above_1r": 35.7,
    "avg_winner_r": 1.54,
    "avg_loser_r": -0.91
  }
}
```

## Minimum Data Threshold
Requires ≥ 5 trades with a valid stop price. Below threshold: `has_enough_data: false`, `buckets: []`, summary stats `null`.

---

## Fee Drag

**Added:** v1.9.0 — ST-09 (EPIC-03, v2.5)

Fee drag measures the proportion of gross sale proceeds consumed by broker exit fees. It is a per-trade cost metric and portfolio aggregate.

### Canonical Formula

```
fee_drag_pct = exit_fees / gross_proceeds × 100
```

Where:
- `exit_fees` — total broker exit fees in GBP (commission + platform charges at exit, as recorded in `trade_history.exit_fees`)
- `gross_proceeds` — gross sale proceeds in GBP before exit fees (`trade_history.gross_proceeds`)

**Qualifying condition:** `gross_proceeds > 0`. If `gross_proceeds` is null or zero, `fee_drag_pct` is `null` for that trade.

**Sign convention:** Always non-negative. Fee drag is always a cost; green/red colour treatment is not applicable. Amber/neutral tone is used in the UI.

**Precision:** Rounded to 2 decimal places.

### Portfolio Average

```
avg_fee_drag_pct = mean(fee_drag_pct) across all trades where fee_drag_pct is not null
```

Computed server-side as a simple arithmetic mean. Returned as `avg_fee_drag_pct` in the `GET /trades` response envelope. `null` when no qualifying trades exist.

### Data Source

| Field | Source |
|-------|--------|
| `fee_drag_pct` (per trade) | `GET /trades` → `trades[].fee_drag_pct` |
| `avg_fee_drag_pct` | `GET /trades` → top-level `avg_fee_drag_pct` |

Computed in `backend/services/trade_service.py` from `trade_history.exit_fees` and `trade_history.gross_proceeds`. No schema change required — these columns already exist.

### Display

- **Trade History table:** "Fee Drag %" column (after Slippage column). Format: `+X.XX%`. Amber colour. Sortable ascending/descending.
- **Trade History summary bar:** "Avg Fee Drag" StatsCard. Format: `+X.XX%`. Amber gradient. Always rendered (no null state once trades exist).

### Relationship to Other Metrics

Fee drag is distinct from slippage:
- **Slippage** = entry-side execution cost (fill price vs limit price)
- **Fee drag** = exit-side cost (fees as a proportion of sale proceeds)

Both are logged per trade. Neither is included in P&L calculations — they are analytical overlays only.

---

## Price and Currency Effect (US Trades)

**Added:** v1.39.0 — ST-18 (EPIC-02, v9.19, `BLG-FEAT-102`). Design source: `docs/design/2026-12-10__release-v9.19/us-trade-fx-split/decision_record.md` §2.

For a closed US trade, the GBP P&L mixes two things: the share price moving in dollars, and the pound–dollar rate moving between entry and exit. This splits one into the other. It is computed per `trade_history` row, so a partial exit is its own row with its own split.

### Inputs (one `trade_history` row, `market = 'US'`)

| Symbol | Column | Currency |
|--------|--------|----------|
| q | `shares` | — |
| Pₓ | `exit_price` | USD (native) |
| fₑ | the linked position's `positions.fx_rate` (DECIMAL(10,6)), else `entry_fx_rate` (NUMERIC(10,4)) | USD per £1 (the rate the entry cost was converted at) |
| G | `gross_proceeds` (= q × Pₓ ÷ exit rate) | GBP |
| C | `total_cost` (the entry cost of these shares, including entry fees) | GBP |
| Fₑ, Fₓ | `entry_fees`, `exit_fees` | GBP |
| P | `pnl` (= `net_proceeds` − `total_cost`) | GBP |

### Canonical Formula

```
exit_value_at_entry_rate  V = q × Pₓ ÷ fₑ
price_effect_gbp            = round(V − (C − Fₑ), 2)
fees_gbp                    = round(Fₑ + Fₓ, 2)
fx_effect_gbp               = P + fees_gbp − price_effect_gbp
```

- **Price effect:** what the trade made or lost in GBP had the exchange rate not moved. Since the entry cost before fees is q × Pₑ ÷ fₑ (`add_position()` converts at the stored rate), this is q × (Pₓ − Pₑ) ÷ fₑ.
- **Currency effect:** the gain or loss from the pound–dollar rate moving between entry and exit. It equals G − V; it is computed as the remainder so that **price effect + currency effect − fees = `pnl` exactly**, to the penny, on every row and in every total. (Each stored column is rounded to 2 dp on its own, so G − V can differ from the remainder by up to £0.03; the remainder keeps the displayed parts adding up to the displayed P&L.)
- **Fees** are both sides' fees, shown as a cost.

**Sign convention:** signed GBP. Positive = gain. Fees are shown as a negative line.

**Rate precision:** `add_position()` converts the entry cost at the position's `fx_rate`, kept to 6 dp; the trade row's `entry_fx_rate` keeps it to 4 dp. Dividing by the 4 dp copy puts up to about 4 × 10⁻⁵ of the exit value into the wrong part (for example −£0.21 price, +£0.21 currency on a $50,000 exit at an unchanged price and rate). So fₑ is the position's rate when the row's `position_id` links one, and `entry_fx_rate` otherwise.

**Not available** (`null`, shown as "—", never 0) when `entry_fx_rate` is null or ≤ 0, or when `exit_price`, `total_cost`, `pnl`, `entry_fees` or `exit_fees` is null. UK trades have no currency effect: both fields are `null` and no split is shown.

### Period Totals

Over the closed US trades in the period (the same `exit_date` period filter as `summary.total_pnl`):

```
us_price_effect_gbp   = Σ price_effect_gbp     (rows where the split is available)
us_fx_effect_gbp      = Σ fx_effect_gbp        (same rows)
us_fees_gbp           = Σ fees_gbp             (same rows)
us_split_trade_count  = number of those rows
us_split_excluded_count = US rows in the period where the split is not available
```

The totals cover only the available rows, so `us_price_effect_gbp + us_fx_effect_gbp − us_fees_gbp` equals the sum of those rows' `pnl`, not the period's US P&L when rows are excluded; the excluded count is always shown with them.

### Worked Example

10 shares bought at $100.00 with £1 = $1.25: £800.00 plus £4.00 entry fees, `total_cost` £804.00. Sold at $120.00 with £1 = $1.30: `gross_proceeds` $1,200 ÷ 1.30 = £923.08, exit fees £5.00, `net_proceeds` £918.08, `pnl` £114.08.

| Step | Value |
|------|-------|
| V = 10 × 120 ÷ 1.25 | £960.00 |
| Price effect = 960.00 − (804.00 − 4.00) | **+£160.00** |
| Fees = 4.00 + 5.00 | **£9.00** |
| Currency effect = 114.08 + 9.00 − 160.00 | **−£36.92** (= 923.08 − 960.00: the dollar weakened, so each dollar of proceeds bought fewer pounds) |
| Check: 160.00 − 36.92 − 9.00 | £114.08 = `pnl` ✓ |

Price fell, currency rose (£1 = $1.30 → $1.20, $100 → $95, 10 shares, no fees): price effect −£38.46, currency effect +£60.90, P&L +£22.44. Same rate at entry and exit: currency effect £0.00.

### Data Source

| Field | Source |
|-------|--------|
| `price_effect_gbp`, `fx_effect_gbp`, `fees_gbp` (per trade; `fees_gbp` = `entry_fees + exit_fees` for every trade) | `GET /trades` → `trades[]` |
| `us_price_effect_gbp`, `us_fx_effect_gbp`, `us_fees_gbp`, `us_split_trade_count`, `us_split_excluded_count` | `GET /analytics/metrics` → `summary` |

Computed server-side from stored `trade_history` columns; the browser does not compute them. No schema change.

**Row provenance:** every `trade_history` row comes from `exit_position()` (`backend/services/position_service.py`), which writes the native `exit_price` and the position's stored `fx_rate` as `entry_fx_rate` (null for a US position with none). The legacy `backend/portfolio_setup.py` path writes a local JSON file only, never `trade_history`.

### Display

- **Trade History** expanded row, US trades: "Price and currency" block — Price move, Currency move, Fees, P&L (`trade_history.md` §Price and Currency Effect).
- **Performance** Analytics section: "US trades: price and currency" period line (`performance.md` §US Price and Currency Effect).

Deterministic arithmetic on the user's own closed trades: no score and no advice (§13). "Currency move" describes what happened; it does not suggest hedging.

---

## Thesis Adoption Rate (Retired)

**Added:** v1.12.0 — ST-08 (EPIC-03, v6.5, BLG-FEAT-41). **Retired:** 2026-12-29, v1.50.0.

**Retired (Metrics Definitions & Analytics Canonical Owner, 2026-12-29; `DEL-20261229-01`).** Do not compute this metric. The definition below is kept as history. Reasons:

- Its denominator counts plans on which `POST /trade-plans/{plan_id}/generate-thesis` was called. That endpoint was removed in v9.14.
- Its replacement, `POST /trade-plans/generate-plan`, runs before the plan is saved, so its audit rows never hold a `plan_id`. No live data can supply the denominator.
- No endpoint or page ever showed the figure.

The Useful / Not useful answers on AI drafts are still saved in `trade_plans.thesis_feedback`. No metric reads them.

### Definition

```
thesis_adoption_rate = COUNT(trade_plans with non-empty setup_thesis, restricted to plans a thesis was generated for)
                        / COUNT(DISTINCT trade_plans a thesis was generated for)
```

- **Numerator:** trade plans where a thesis was generated AND `trade_plans.setup_thesis` is non-empty at entry (i.e. the user kept the generated thesis, whether unedited or lightly edited — see ST-07's feedback mechanism for finer-grained adoption signal).
- **Denominator:** distinct trade plans for which `POST /trade-plans/{plan_id}/generate-thesis` was called at least once.
- **Returns:** `null` if the denominator is 0 (no thesis generation calls recorded yet).

### Query Approach

**Join key correction (verified against `backend/database.py` at implementation time):** the sprint scope for this item names `claude_audit_log` as the join target, but `claude_audit_log` (see `backend/database.py` `ensure_claude_audit_log_table`) has no `plan_id` column — it cannot be joined to `trade_plans`. The table that actually carries the per-plan linkage is `gemini_audit_log` (`backend/database.py` `ensure_gemini_audit_log_table`), which has an indexed `plan_id UUID` column populated by `generate_setup_thesis()` (`backend/services/gemini_service.py`) on every `POST /trade-plans/{plan_id}/generate-thesis` call. This matches the AC's intent (join the AI thesis-generation audit trail to `trade_plans`) even though the literal table name differs — see implementation note below.

```sql
SELECT
  COUNT(*) FILTER (WHERE tp.setup_thesis IS NOT NULL AND tp.setup_thesis != '') AS adopted,
  COUNT(*) AS total_generated
FROM trade_plans tp
WHERE tp.id IN (
  SELECT DISTINCT plan_id
  FROM gemini_audit_log
  WHERE plan_id IS NOT NULL
);

-- thesis_adoption_rate = adopted::float / NULLIF(total_generated, 0)
```

**Why `plan_id IS NOT NULL` isolates thesis-generation calls:** `gemini_audit_log` is also written by `generate_full_plan()` (`POST /trade-plans/generate-plan`, called before a plan exists — no `plan_id` available, always `NULL`). Only `generate_setup_thesis()` (`POST /trade-plans/{plan_id}/generate-thesis`, requires an existing plan) passes a non-null `plan_id`. `gemini_audit_log` does not store the calling endpoint, so this `plan_id IS NOT NULL` filter is the only way to isolate thesis-generation rows from full-plan-generation rows in that table.

### Data Source

| Field | Source |
|-------|--------|
| `setup_thesis` | `trade_plans.setup_thesis` (existing column) |
| Thesis-generated flag | `gemini_audit_log.plan_id` (existing column, indexed `idx_gal_plan_id`) — no schema change required |

### Implementation Note

No new endpoint or schema change is required to compute this metric — both source columns already exist. This section documents the query approach only; no `GET` endpoint has been built for this metric as of v6.5 (ST-08 scope is metric definition, not endpoint delivery per `stage4_backlog_slice.md#ST-08`: "Design Not Applicable — no UI acceptance criterion").

**Caveat:** the query does not account for `trade_plans` rows deleted after thesis generation — a dangling `gemini_audit_log.plan_id` reference would silently drop from the denominator. Not a defect (no delete-cascade concern is evident today), but worth a one-line check if this metric is later exposed via an endpoint.

### Sign-off

- **Metrics Definitions & Analytics Owner:** agent-mediated sign-off cleared 2026-07-03 (ST-08, EPIC-03, v6.5)
- **Financial Reporting & Records Owner:** agent-mediated sign-off cleared 2026-07-03 (ST-08, EPIC-03, v6.5)
- **Product Owner:** pending — Product Owner sign-off is always a human decision (execution_prompt.md §5.3), not agent-mediated. See PR review comment for Product Owner acceptance of this story.

---

## Trailing Stop Action Rate

**Added:** v1.13.0 — ST-10 (EPIC-03, v6.8, BLG-SPEC-61)

Trailing stop action rate measures whether the system's ATR-based trail-stop recommendations (`GET /positions/{id}/stop-trail`) are actually applied by the user, versus shown and ignored. It is the ratio needed to evaluate the ROI of the v6.2 trailing-stop feature investment (BLG-FEAT-46), analogous in purpose to Thesis Adoption Rate (§above) for AI thesis generation.

**Scope clarification (important — two distinct trailing-stop mechanisms exist in this system):**

1. **Automatic nightly ratchet** (`run_nightly_trailing_stop_update()`, `backend/services/position_service.py:509`) — recomputes and writes `positions.current_stop` for every open position every night, fully automatically, with no user decision point. This is the value shown as "Trail Stop" in Table/Grid views (`positions.md` §Trailing Stop Column). It is **not** in scope for this metric — there is no "action" to measure because the system always applies it.
2. **Manual trail-stop recommendation** (`GET /positions/{id}/stop-trail`, `backend/main.py:1431`, surfaced via the "Trail Stop" button/modal for PROFITABLE/EXIT ZONE positions, `positions.md` §Trail Stop Action) — computes `atr_trail_stop = current_price − (ATR × 2.0)` and displays it as a recommendation (`recommendation: "Raise stop to {atr_trail_stop}"`, explicitly `§13 display-only`). The user then either applies it (clicking the modal's confirm button, which issues `PATCH /positions/{id}` with `stop_price: atr_trail_stop`) or dismisses the modal, leaving the stop unchanged. **This is the computed-vs-acted-upon decision point BLG-SPEC-61 is measuring.**

### Definition

```
trailing_stop_action_rate = COUNT(recommendations where the recommended stop was applied within the capture window)
                             / COUNT(recommendations generated)
```

- **Numerator:** trail-stop recommendations (`GET /positions/{id}/stop-trail` calls) for which a subsequent `PATCH /positions/{id}` set `stop_price` to (or above) the recommended `atr_trail_stop` value for the same position, within the capture window.
- **Denominator:** total trail-stop recommendations generated (`GET /positions/{id}/stop-trail` calls, one per modal open).
- **Returns:** `null` if the denominator is 0 (no recommendations generated yet).

### Data Capture Requirement (instrumented — ST-07, BLG-BE-50, v7.0)

Both sides of this ratio are now capturable. `trailing_stop_recommendation_log` is written on every `GET /positions/{id}/stop-trail` call (`backend/main.py`'s `get_stop_trail_endpoint`, fire-and-forget via `database.log_trailing_stop_recommendation()`), following the existing `pre_entry_validation_log` pattern (`backend/database.py`):

```sql
CREATE TABLE trailing_stop_recommendation_log (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    position_id UUID NOT NULL REFERENCES positions(id),
    current_stop_at_recommendation DECIMAL(10,4),
    recommended_stop DECIMAL(10,4) NOT NULL,
    recommended_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);
```

The action-rate query joins each log row to the earliest `PATCH /positions/{id}` that set `current_stop >= recommended_stop` within the capture window — **24 hours from `recommended_at`, Product Owner-confirmed at v7.0 sprint planning (delegated authority, consistent with the `2026-07-10__release-v6.9` sign-off precedent)**. No separate PATCH-side capture table was needed: `positions.current_stop` (the live stop column) and `positions.updated_at` (set on every `update_position()` call) already provide the join target — `current_stop >= recommended_stop AND updated_at BETWEEN recommended_at AND recommended_at + INTERVAL '24 hours'`.

**Still open (not part of ST-07's scope — capture only):** no dedicated `GET /analytics/...` endpoint computes and returns `trailing_stop_action_rate` yet; the join above is documented and computable ad hoc against the two tables, but exposing it as a first-class metric endpoint is separate follow-up work.

### Tooling Assessment (AC-02)

**Note on this AC:** `stage4_backlog_slice.md#ST-10` AC-02 reads "Tooling assessment recorded on whether version tagging adds drift-detection value beyond existing `quality_gate.yml` OpenAPI validation" — wording that describes CI/OpenAPI-contract drift tooling (the subject of the unrelated ST-12/BLG-GOV-134 story in this same EPIC), not trailing-stop metrics. This appears to be a sealed-artefact copy/paste carry-over from sprint planning rather than a deliberate AC for this story; flagged here transparently per `execution_prompt.md` standard-mode ambiguity handling (proceed with an explicit assumption, do not silently guess or block the whole item). The backlog slice is sealed and cannot be corrected retroactively, so AC-02 is answered on its literal terms below rather than left unaddressed.

Applying the question as literally asked to this metric's documentation: `metrics_definitions.md` already uses manual version tagging (the `**Version:**` header plus the `## Document History` table). Assessed whether this adds drift-detection value beyond `quality_gate.yml`'s OpenAPI validation (which checks that `docs/reference/openapi.yaml` reflects `backend/routers/` endpoints — a mechanically detectable code-vs-contract signal): **not directly comparable, and no new automated tooling is recommended at this time.** Metric *formula* drift (backend calculation logic silently diverging from this document) has no code-side symbol as clean as a `@router.get` decorator to key an automated check off; the existing safeguard is the agent-mediated sign-off gate at write time (§5.3), which is a prevention control rather than a detection control like the OpenAPI gate. If metric-implementation drift incidents occur in production (analogous to the Capital Efficiency currency-basis defect resolved as Appendix E, Backlog Item 2), an automated drift check would become justified — noted as a future candidate, not actioned now.

### Validation Tolerances (ST-03, BLG-SPEC-85, v8.9)

The rate itself is bounded by construction (`0.0`–`1.0`, or `null` per the Returns rule above) — the tolerances below define when a reading should be trusted as statistically meaningful versus flagged for review, mirroring the explicit numeric bands used elsewhere in this document (e.g. Portfolio Heat's Low/Moderate/High/Extreme thresholds).

| Condition | Numeric bound | Interpretation |
|-----------|---------------|-----------------|
| Insufficient sample | Denominator (recommendations generated) `< 5` in the reporting window | Reading is not statistically meaningful — display as "insufficient data", do not treat as a genuine low/high rate |
| Expected range (sufficient sample) | `0.05 ≤ rate ≤ 0.95` with denominator `≥ 5` | Normal operating range — no action needed |
| Anomalously low | `rate < 0.05` with denominator `≥ 10` | Recommendations are being generated but essentially never applied — investigate UI friction on the confirm action or a possible mismatch between `recommended_stop` and what users are actually setting |
| Anomalously high | `rate > 0.95` with denominator `≥ 10` | Near-universal application — plausible if the confirm flow is low-friction, but also consistent with the join over-matching (e.g. capture window too wide, or unrelated PATCHes coincidentally clearing the `current_stop >= recommended_stop` condition); spot-check a sample of joined rows before trusting the reading |
| Stale capture | No new `trailing_stop_recommendation_log` row for `> 30 days` while ≥1 open position is `PROFITABLE`/`EXIT ZONE`-eligible | Capture pipeline likely broken (endpoint not being hit, or `log_trailing_stop_recommendation()` failing silently) — treat any rate computed after this point as unreliable until confirmed |
| Capture window | Fixed at `24 hours` from `recommended_at` (Product Owner-confirmed, v7.0 planning) | Not itself a tolerance band, restated here for completeness — a PATCH landing after 24h is correctly excluded from the numerator, not a data quality issue |

### Sign-off

- **Metrics Definitions & Analytics Owner:** agent-mediated sign-off cleared 2026-07-09 (ST-10, EPIC-03, v6.8); Validation Tolerances subsection agent-mediated sign-off cleared 2026-08-17 (ST-03, EPIC-01, v8.9)

---

## Stop Freshness

**Added:** v1.32.0 — ST-10 (EPIC-02, v9.13, BLG-SPEC-188)

Stop freshness measures how recently the stops on open positions were recalculated. `strategy_rules.md` §7.1 says the ATR, and with it the stop, is recalculated daily (on-load recompute and the nightly job). Since v9.9 each recompute stamps `positions.stop_calculated_at` (`data_model.md` DS-22). This metric makes that rule visible in operation. It is shown on System Status (`system_status.md` v1.3 §Stop Freshness Panel) and served by `GET /positions/stop-freshness` (`position_endpoints.md` v2.17.0).

### Definition

```
age_i              = as_of − positions.stop_calculated_at_i     (hours)
                     for each open position i with stop_calculated_at NOT NULL
median_stop_age    = MEDIAN(age_i)
max_stop_age       = MAX(age_i), with that position's ticker and stop_calculated_at
never_recalculated = COUNT(open positions with stop_calculated_at IS NULL)
```

- **Population:** `positions` rows with `status = 'open'` in the portfolio.
- **Source:** `positions.stop_calculated_at` (TIMESTAMPTZ, DS-22), written by `GET /positions/analyze` on a post-grace recompute and by `POST /positions/nightly-stop-update`. In-grace positions are not recomputed (§6.3), so a position inside its grace period may have no stamp yet.
- **`as_of`:** the server's UTC time when the figures are computed.
- **NULL handling:** positions with a NULL `stop_calculated_at` are **excluded** from the median and the maximum and counted in `never_recalculated`. They are never treated as age 0 or as infinitely old.
- **Median:** the middle age; with an even count, the mean of the two middle ages.
- **Rounding:** ages in hours to 2 dp (API); System Status formats them (one decimal while that rounds below 48 h, else days and hours; `system_status.md` §Stop Freshness Panel).
- **Returns:** the age fields are `null` when no open position has a stamp; the counts are still returned.
- **Threshold:** none. This is a neutral reading. Weekend and holiday gaps are expected, so age alone does not show a fault; a missed nightly stop run is alerted by the nightly-stop staleness check (ST-13, BLG-OPS-239), not by this panel. Decided 2026-12-22 (Product Owner).

### Manual check

The displayed figures can be reproduced in SQL (read-only):

```sql
SELECT ticker, stop_calculated_at,
       EXTRACT(EPOCH FROM (now() - stop_calculated_at)) / 3600 AS age_hours
FROM positions
WHERE status = 'open'
ORDER BY stop_calculated_at NULLS FIRST;
```

The median of `age_hours` over non-NULL rows, the maximum with its ticker, and the NULL row count should match System Status at the same moment, allowing for the seconds between the two reads.

### Sign-off

Metrics Definitions & Analytics Owner: definition per the v9.13 design record (`docs/design/2026-10-16__release-v9.13/stop-freshness-status/decision_record.md`), 2026-10-17.

---

## AI Chat Engagement

**Added:** v1.27.0 — ST-24 (EPIC-04, v9.11, BLG-FEAT-60)

Three measures of how much the AI chat advisor (`POST /ai/chat`) is used and whether its answers are useful. They are defined before the first new AI feature of v9.11 (the monthly P&L narrative, ST-25) ships, so that feature's effect on engagement can be read against the 2026-09-24 usage review baseline (`docs/ops/ai_feature_usage_review_2026-09-24.md`; sequencing per `BLG-GOV-366`).

### Data Source

`claude_audit_log` rows with `endpoint = 'POST /ai/chat'` (one row per question, written by `ai_service.ai_chat`). From v9.11 (ST-06, DS-27) a model call that fails after retries also writes a row, with `compliance_check_result = 'model_call_failed'`. A failed call still counts as a question asked; it never counts as an accepted response. The chat is stateless and single-user (no per-user column), so the measures are portfolio-wide.

### Chat Session (building block)

A **session** is a run of chat questions where each question follows the previous one by **30 minutes or less**. A gap of more than 30 minutes starts a new session. A session belongs to the ISO week (Monday 00:00 UTC) in which its first question was asked.

```sql
WITH q AS (
  SELECT generated_at,
         CASE WHEN generated_at - LAG(generated_at) OVER (ORDER BY generated_at) <= INTERVAL '30 minutes'
              THEN 0 ELSE 1 END AS new_session
  FROM claude_audit_log
  WHERE endpoint = 'POST /ai/chat'
), s AS (
  SELECT generated_at, SUM(new_session) OVER (ORDER BY generated_at) AS session_id FROM q
)
SELECT session_id, MIN(generated_at) AS started_at, COUNT(*) AS questions
FROM s GROUP BY session_id;
```

The 30-minute gap is the conventional web-analytics session timeout. It is a definition, not a measured property of this app. Revisit it if most sessions turn out to be single questions separated by just over 30 minutes.

### 1. Chat Sessions per Week

```
chat_sessions_per_week = COUNT(sessions started in the ISO week)
```

Reported per week, and as a trailing 4-week mean. Returns `0` (not `null`) for a week with no questions.

### 2. Questions per Session

```
questions_per_session = COUNT(questions in sessions started in the window) / COUNT(sessions started in the window)
```

Reported as the mean and the median over a trailing 4-week window. Returns `null` when the window has no sessions.

### 3. Response Acceptance Rate

```
response_acceptance_rate = COUNT(chat responses the user marked useful)
                           / COUNT(chat responses the user rated)
```

- **Numerator:** successful chat responses (not `model_call_failed`) rated "useful".
- **Denominator:** successful chat responses rated "useful" or "not useful". Unrated responses are excluded, the same convention as the trade-plan thesis feedback (`trade_plans.thesis_feedback`, DS-09).
- **Returns:** `null` when no response has been rated.

**Instrumentation status: instrumented from v1.33.0** (ST-22, EPIC-03, v9.13, BLG-FE-208). Each AI chat answer that the model produced carries an `answer_id` (its `claude_audit_log.id`) and a useful / not-useful control in the chat widget (`positions.md` §AI Trade Advisor Widget §Answer Rating). One rating per answer is stored in `chat_answer_ratings` (`data_model.md` DS-35) by `POST /ai/chat/{answer_id}/rating`. Ratings exist only from the v9.13 release, so a window starting earlier counts only answers rated since then.

**Query** (implemented as `database.get_response_acceptance_rate(date_from, date_to)`; the window is on the answer's `generated_at`, `date_from` inclusive, `date_to` exclusive):

```sql
SELECT COUNT(*) AS rated,
       COUNT(*) FILTER (WHERE r.rating = 'useful') AS useful,
       COUNT(*) FILTER (WHERE r.rating = 'useful')::numeric / NULLIF(COUNT(*), 0) AS response_acceptance_rate
FROM chat_answer_ratings r
JOIN claude_audit_log a ON a.id = r.answer_id
WHERE a.endpoint = 'POST /ai/chat'
  AND a.compliance_check_result IS DISTINCT FROM 'model_call_failed'
  AND a.generated_at >= :date_from AND a.generated_at < :date_to;
```

`response_acceptance_rate` is `NULL` when no answer in the window has been rated (`NULLIF` on a zero denominator); the function returns `rate: None` in that case. Report it with its denominator (`rated`): a rate from a handful of ratings is not meaningful.

### Baseline (from the 2026-09-24 usage review)

| Measure | Baseline, 2026-06-25 to 2026-10-05 (102 days) | Basis |
|---|---|---|
| Chat sessions per week | ≈ 0.2 (at most 3 sessions in 14.6 weeks) | 10 chat calls on 3 active days. Per-call timestamps were not in the review's output, so 1 session per active day is assumed; the true count is between 3 and 10 |
| Questions per session | ≈ 3.3 (10 questions / 3 sessions) | Same assumption. 1.0 if every question was its own session |
| Response acceptance rate | Not instrumented | No rating control existed (instrumented from v9.13, ST-22; first reading at the 2027-01-03 review) |

The next real reading is due at the 2027-01-03 AI feature usage review (tracked by ST-28).

### Validation Tolerances

| Condition | Bound | Interpretation |
|---|---|---|
| Insufficient sample | Fewer than 5 sessions in the 4-week window | Report "insufficient data" for questions per session; do not compare with the baseline |
| Stale capture | No `POST /ai/chat` row for more than 30 days while the endpoint is deployed | Either no use (the 2026-09-24 pattern) or audit logging is broken. Check `create_claude_audit_entry` warnings before reading it as zero use |
| Acceptance rate sample | Fewer than 10 rated responses | Report "insufficient data" |

### Sign-off

- **Metrics Definitions & Analytics Owner:** defined at ST-24 (v9.11). Review against the first quarter of real data at the 2027-01-03 review.

---

## AI Monthly P&L Narrative Usage

**Added:** v1.28.0 — ST-26 (EPIC-04, v9.11, BLG-SPEC-174)

How often the AI summary on the Monthly P&L report (ST-25, `BLG-FEAT-59`; `reports.md` §AI Summary) is generated. This is the narrative usage count that the 2027-01-03 AI feature usage review (`BLG-GOV-382`, tracked by ST-28) names as its evidence for this feature. It is read alongside AI Chat Engagement above, against the 2026-09-24 usage review baseline.

### Generation (unit counted)

A **generation** is one completed request that wrote a new summary: a `POST /reports/monthly-pnl/narrative` that called the model and stored either model text (`source = 'ai'`) or the code-written fallback (`source = 'fallback'`). These are **not** generations:
- a request answered from the stored summary (no model call);
- a request refused by the rate limit or the daily cap (429), or that failed (503);
- the first, failed attempt inside a request that then regenerated (that request is one generation, not two).

A request whose first attempt failed its checks and whose regeneration call then raised **is** a generation: it stores the code-written fallback, and the failed call's audit row carries the terminal result `fail_fallback:model_call_failed`, which the `fail\_fallback:%` pattern below counts once as a fallback (v1.34.4, ST-21, `BLG-BE-172`). A first call that raises writes `model_call_failed` and stores nothing, so it is not a generation. The terminal-result set is unchanged.

Each generation ends with exactly one `claude_audit_log` row carrying a terminal check result. A model-call count (every audit row) over-counts by the regenerations and failed calls, and so is not this measure. That matters for the cost cap (`ai_endpoint_security_checklist.md`, ST-25), which counts calls, not generations.

### Data Source and Query

`claude_audit_log` rows with `endpoint = 'POST /reports/monthly-pnl/narrative'` and a terminal `compliance_check_result`:

```sql
SELECT COUNT(*) AS generations,
       COUNT(*) FILTER (WHERE compliance_check_result IN ('pass', 'pass_on_regenerate')) AS ai,
       COUNT(*) FILTER (WHERE compliance_check_result LIKE 'fail\_fallback:%') AS fallback
FROM claude_audit_log
WHERE endpoint = 'POST /reports/monthly-pnl/narrative'
  AND (compliance_check_result IN ('pass', 'pass_on_regenerate')
       OR compliance_check_result LIKE 'fail\_fallback:%')
  AND generated_at >= :from AND generated_at < :to;
```

The same rule is implemented in code as `database.count_monthly_pnl_narrative_generations(date_from, date_to)` and `monthly_pnl_narrative_service.is_generation_row()`. `tests/test_monthly_pnl_narrative.py::TestUsageCountRule` and `tests/test_monthly_pnl_narrative_db.py` (real Postgres, CI Phase B) keep the two in agreement. Rows are kept for 730 days (`POST /ops/purge-audit-logs`), which covers the review window.

### Measures

```
narrative_generations(window) = COUNT(generations in window)
narrative_months_used(window) = COUNT(DISTINCT calendar month (UTC) of generations in window)
narrative_fallback_rate(window) = fallback / generations   # null when generations = 0
```

- `narrative_generations` is the headline usage count. It returns `0` (not `null`) for a window with none.
- `narrative_months_used` is the measure the Product Owner's success test uses (design record `docs/design/2026-10-08__release-v9.11/monthly-pnl-ai-narrative/decision_record.md` §9): **keep the feature if the summary is generated in at least 3 of the calendar months between launch and the 2027-01-03 review, or if AI usage outside launch week rises.**
- `narrative_fallback_rate` is a quality signal, not usage. A high rate means the output checks are rejecting most model text, so users mostly see the code-written summary.

**Baseline:** none. The feature did not exist at the 2026-09-24 review, so the first window starts at the ST-25 deploy.

**Not measured:** views of a stored summary, Hide/Show use and per-user counts. The product is single-user, and storage is per browser.

---

## Realized / Unrealized P&L Split

**Added:** v1.16.0 — ST-06 (EPIC-03, v7.1, BLG-SPEC-83)

Formalises the realized-vs-unrealized P&L split shipped in v7.0 (EPIC-03 ST-14, `BLG-FEAT-70`, Tax Year and Monthly P&L reports) — no prior entry existed in this document for it.

### Definitions

- **Realized P&L (`realised_pnl_gbp`):** the GBP profit/loss of a **closed** trade — `exit_proceeds_gbp − total_cost_gbp` (fees already netted into both legs at their respective transaction time). One value per closed trade; summed across trades for a period total.
- **Unrealized P&L (`estimated_unrealised_pnl`):** the GBP profit/loss of currently **open** positions, marked to a reference price. A current-snapshot figure with no period/year attribution.

### Ownership Decision (stored vs. computed-on-read)

- **Realized:** stored. `trade_history.pnl` is written once, at exit time (`exit_position()`, `backend/services/position_service.py`), and never recomputed afterward. Reports sum this stored, immutable value — a closed trade's realized P&L cannot drift after the fact.
- **Unrealized:** computed live on every request, on the Positions page (`GET /positions` → `get_positions_with_prices()`) and in the reports: `estimated_unrealised_pnl` (`get_estimated_unrealised_pnl()`, `backend/services/reports_service.py`) sums the same live `pnl`, so the two pages agree at the same moment. A position whose live price fetch fails is valued at its stored price. Before v9.18 the reports summed the stored `positions.pnl`, refreshed once a night (`reports.md` `DEV-REPORTS-ST06-01`, resolved).

### Basis: Why Realized and Unrealized Differ

**Decision (Data Model & Domain Schema Owner, 2026-12-29):** the two figures keep different bases.

| Figure | Basis |
|--------|-------|
| Unrealized `pnl` and `pnl_pct` | The native price move since entry; a US amount is converted at today's rate. No fees, no currency movement on the principal |
| Realized `pnl` and `pnl_pct` | Net proceeds less total cost in GBP, each at its own day's rate, fees included |

An open position shows how its price has moved, which matches §Open R and the profitable or losing status. A closed trade shows what was made. The accepted drawback is that a US position's P&L can jump when it closes. Full rationale and a worked example: `data_model_positions_dictionary.md` §5.2 and §5.3.

### Currency & Rounding Rules (Base44 frontend prompt)

- **Currency:** GBP only, for both realized and unrealized. US-market trades/positions are converted to GBP server-side (via the stored or live FX rate, per the ownership rule above) before the `pnl`/`realised_pnl_gbp` field is populated — the frontend never performs currency conversion for these fields.
- **Rounding:** `round(value, 2)` (2 decimal places) is applied server-side at computation time for every realized and unrealized figure returned by `/reports/*` and `/positions` (confirmed in `reports_service.py` and `position_service.py`). The frontend must display the value as received — no client-side re-rounding, which would risk producing a different-looking value than what a re-fetch of the same underlying row would show.
- **Sign convention:** positive = profit, negative = loss, matching every other P&L figure in the app (no separate sign convention for this feature).

### Fee-Netting Basis (ST-07, EPIC-02, v9.6, BLG-FR-04)

**Finding: `realised_pnl_gbp` is net of fees, on both legs.** `trade_history.pnl = net_proceeds − total_cost`, where `total_cost` includes entry commission/stamp duty (`total_cost_gbp`, derived from `positions.fees_paid` at entry — see `position_service.py`'s `entry_fees` computation) and `net_proceeds` is gross exit proceeds less exit commission (`exit_fees`). No further fee adjustment is applied at report time. This confirms `reports_endpoints.md`'s existing "Fee treatment" derivation note (`GET /reports/tax-year`) applies identically to `GET /reports/monthly-pnl` and `GET /reports/daily-pnl`, since all three sum the same stored `pnl` column.

**Audit finding: a NULL fee leg is silently treated as zero, not as unknown.** `trade_history.entry_fees`/`exit_fees` are nullable columns (`data_model.md` §3). If either is `NULL` for a given closed trade, the trade's `total_cost`/`net_proceeds`/`pnl` were computed with that fee leg contributing nothing, rather than being flagged as fee-basis-incomplete. This means such a trade's stored `pnl` may overstate realised profit (or understate a loss) by the amount of the missing fee. *(v1.31.0 — ST-11, EPIC-02, v9.13, BLG-SPEC-180)* A NULL `positions.fees_paid` is **not** a reachable cause: the column is `NOT NULL` with no default on staging and production (`data_model.md` DS-23, applied 2026-10-05), and `exit_position()` raises on a NULL value, so no exit path can write a `trade_history` row from one. The reachable sources are legacy `trade_history` rows written before DS-23 or before both fee legs were recorded, and rows inserted manually (SQL editor or seed scripts) without them. **Disposition (RISK-02):** this is an audit-and-flag finding, not a figure correction — no stored `pnl`/`total_cost`/`net_proceeds` value is recomputed or changed by this story. A trade found to have a genuine gross-vs-net discrepancy is tracked as its own fix item, not corrected retroactively inside a reporting change.

**Flag, not fix:** `GET /reports/monthly-pnl`'s per-month response gains `null_fee_trade_count` (v0.13) — the count of that month's closed trades where `entry_fees IS NULL OR exit_fees IS NULL` (`backend/database.py::get_monthly_pnl()`). A non-zero count is visible in the Monthly P&L table as the audit signal; it does not gate or alter the displayed `realised_pnl_gbp` total. See `reports_endpoints.md` §GET /reports/monthly-pnl for the full field definition.

**Month-end immutability and restatement (ST-08, EPIC-02, v9.6, BLG-FR-05):** every closed calendar month's `realised_pnl_gbp`/`trade_count` is baselined exactly once into `monthly_pnl_snapshots` (`data_model.md` DS-20) the first time it is read as closed, and never overwritten thereafter. `GET /reports/monthly-pnl` and `GET /reports/tax-year` both compare the live-computed figure against that baseline on every read and flag a mismatch (`restated` / `restated_month_count`). As of this story, no live write path exists that could actually change a closed trade's `pnl`/`exit_date` after creation, so a restatement cannot currently occur in production — the mechanism is real and tested, but its trigger condition is presently unreachable (see DS-20 for the full disclosure). This is distinct from `fee_drag`/cost-basis disclosures above, which describe how a figure was computed; the snapshot mechanism instead detects whether a previously-reported figure has since changed.

### Reconciliation Rule

`realised_pnl_gbp` (summed over a period, or lifetime) plus `estimated_unrealised_pnl` (current snapshot) is an **approximate**, not exact, tie-back to the portfolio-level `total_pnl` field (`GET /portfolio`, balance-sheet method: `total_value − net_cash_flow`) — the two are independently derived. They diverge because open positions' `pnl` leaves out entry fees and currency movement on the principal (see Basis above), plus minor FX-timing and rounding effects. See `docs/specs/frontend/pages/reports.md` §Combined Total Line for the full reconciliation rule text and a verified production example (2026-07-14: realised £1,100.46 + unrealised −£126.25 = £974.21 vs `total_pnl` £988.19, diff £13.98/≈1.4%).

### Visual Treatment

Profit `text-emerald-400`, loss `text-rose-400` — aligned with (not distinct from) the pre-existing Open Positions Panel P&L colour convention, so the same figure reads consistently wherever it appears. See `positions.md` and `reports.md` §Unrealised P&L Card for the full visual spec (closed this cycle via direct design gate edit to `reports.md` v0.9).

### Data Sources (API)

- `GET /reports/tax-year` — `summary.total_realised_pnl`, per-trade `trades[].realised_pnl_gbp`, `estimated_unrealised_pnl`
- `GET /reports/monthly-pnl` — per-month `data[].realised_pnl_gbp`, `estimated_unrealised_pnl`
- `GET /positions` — per-position live `pnl` (open positions only)
- `GET /portfolio` — `total_pnl` (lifetime, balance-sheet method — see Reconciliation Rule)

### Sign-off

- **Metrics Definitions & Analytics Owner:** agent-mediated sign-off cleared 2026-07-14 (ST-06, EPIC-03, v7.1)

---

# Core Loop Metrics

## This Week's Loop (per ISO week)

*(v1.38.0, ST-17, BLG-FEAT-103, EPIC-03, v9.18. Shown on the Weekly Digest (`weekly_digest.md` §2 This Week's Loop) and served by `GET /digest/weekly` `loop` (`digest_endpoints.md`). Rulings by the Metrics Definitions & Analytics Owner, the user in session, 2026-11-27: Signals count distinct tickers; Reviews count distinct UTC days; the Due today action is recorded, not counted; steps are dated by when they were recorded.)*

### Definition
How much of the core loop (signal → plan → entry → reflection → review) the user used in the current ISO week. Five counts, one per step, in loop order. They are counts of the user's own activity in the app, not a judgement of it.

### Window
The current ISO week in UTC: from Monday 00:00 UTC (`week_start`) to the time of the request. On a Monday the window is Monday so far. Timestamps stored without a time zone (`TIMESTAMP`) are read as UTC, the database and server time zone. A date column (`signal_date`) is in the window when it is on or after `week_start`'s date.

### The five step counts

| Step | Field | Counts | Source |
|------|-------|--------|--------|
| 1 Signals | `signals` | Distinct (`ticker`, `market`) pairs with a `signal_date` in the window. A ticker that signals on several days counts once. | `signals.ticker`, `signals.market`, `signals.signal_date` |
| 2 Plans | `plans` | Trade plans created in the window, any status (drafts included). A System Status "Run Tests" run deletes the draft its `POST /trade-plans` check creates (`backend/routers/test.py` `cleanup_delete`), so test runs add no plans. | `trade_plans.created_at` |
| 3 Entries | `entries` | Positions recorded in the window. A back-dated entry counts in the week it was recorded. | `positions.created_at` |
| 4 Reflections | `reflections` | Trade reflections written in the window, whichever week the trade closed. | `trade_reflections.created_at` |
| 5 Reviews | `reviews` | Distinct UTC days in the window with at least one `weekly_digest_opened` event. Several opens on one day count once. Range 0–7. | `loop_events` (`data_model.md` DS-43) |

Each count is a non-negative integer, or `null` when its query fails (never 0 for a failure).

### Step-to-step completion rates (analysis only, not shown)

```text
rate(step n → step n+1) = count(n+1) / count(n)   for the same ISO week
if count(n) = 0: null
```

The four rates are plans ÷ signals, entries ÷ plans, reflections ÷ entries and reviews ÷ reflections. They compare counts in one week, not the same items moving through the loop (a reflection this week may be on a trade entered last month), so a rate can exceed 1. With weekly counts of 0–5 a rate is noise, so the Weekly Digest shows counts only (`weekly_digest.md` §2).

### Recorded, not counted: Due today action
`loop_events` also records `due_today_action`: one row per click on a Today list link (Review exit, the Month-end rebalance row, a Grace or Stops row, Research, Plan this). It is defined here for analysis and is not one of the five counts and not shown in v9.18. Nothing else is tracked; there is no other page-view tracking.

### Events
- `weekly_digest_opened`: one row per Weekly Digest page load, written by the page once on mount, not on a refetch or a Refresh click.
- `due_today_action`: one row per Today list link click.

### Worked Examples

Week of Monday 23 Nov 2026 (`week_start` 2026-11-23T00:00Z):

| Case | Activity in the window | signals | plans | entries | reflections | reviews | Rates |
|------|------------------------|---------|-------|---------|-------------|---------|-------|
| Quiet week | No activity | 0 | 0 | 0 | 0 | 0 | all null |
| Week with no signals | No signals; 1 plan from last week's signal; 1 entry; the digest opened Tue and Thu | 0 | 1 | 1 | 0 | 2 | plans÷signals null; entries÷plans 1.0; reflections÷entries 0.0; reviews÷reflections null |
| Reflection written the week after the exit | Trade closed Fri 20 Nov; its reflection written Mon 23 Nov | 0 | 0 | 0 | 1 | 0 | reflections÷entries null; reviews÷reflections 0.0 |
| Repeated signal and opens | VOD (UK) signals Mon–Fri (5 rows); AAPL (US) on Wed; the digest opened 3 times on Wed | 2 | 0 | 0 | 0 | 1 | plans÷signals 0.0 |
| UTC midnight | A plan created Sun 22 Nov 23:59 UTC; another Mon 23 Nov 00:00 UTC | 0 | 1 | 0 | 0 | 0 | — |
| Same ticker, two markets | GSK (US) and GSK.L (UK) both signal | 2 | 0 | 0 | 0 | 0 | — |

### Failure Behaviour
- A failed count query returns `null` for that count only; the other counts and the rest of the digest still compute.
- No `loop_events` table yet (before the DS-43 migration runs): `reviews` is `null`.

---

# Gate-Metric Naming (ST-48, BLG-SPEC-128, v9.2)

**Canonical term:** the **SI-02 Data-Sufficiency Gate** — the `closed_trades >= 20` (and, per `reports.md`'s Gate Condition 2, `linked closed_trades >= 20`) threshold that must be met before SI-02 drift-detection metrics (`docs/specs/metrics/si02_drift_score.md`) have enough data to compute. Backed by `GET /portfolio/gate-metrics` (`gate_threshold`, `gate_met` fields).

**Audit finding:** every current surface already uses a name consistent with this term — no renames required. Recorded here as the single glossary entry a reader can start from when jumping between surfaces:

| Surface | Name used | Notes |
|---------|-----------|-------|
| `claude/roadmap/current_roadmap.md` | "SI-02 gate" / "gate NOT MET" | Roadmap-level status tracking (e.g. "0/11 linked trade plans"). |
| Dashboard `GateProgressStrip.js` / `dashboard.md` §6 | "Gate Progress" strip; user-facing copy deliberately avoids the `SI-02` code name ("… more to unlock quality insights" — `BLG-SPEC-73` resolution, benefit-oriented framing for end users) | Single headline count only. |
| Reports page `reports.md` | "SI-02 Gate Status" section; "Gate Condition 1/2/3" | Full 3-condition breakdown, distinct by design from the Dashboard's single-count strip (`reports.md` explicitly cross-references this distinction). |
| SI-05 Weekly Digest (`claude/roadmap/current_roadmap.md` SI-05 entry) | "compliance score trend" | Digest surfaces the Arc 5 composite compliance score (this document, Tier 2 §Arc 5 Compliance) alongside — not part of — the SI-02 gate itself; the two are related but distinct metrics and the digest does not conflate their names. |

**Historical note — `PT-04` is not part of this gate's live naming.** Dashboard `dashboard.md`'s Change Log (v2.2/v2.7) shows early copy drafts labelled the threshold "PT-04/SI-02 gate" — `PT-04` (Setup Quality Score) shared the same 20-closed-trade design-time threshold as SI-02 at v6.1, but PT-04 permanently gate-cleared at 15 trades that same cycle and has not been gated since (`current_roadmap.md`, Arc 2 ✅ Fully Complete). No current spec or shipped copy uses "PT-04" for this gate; the coupling was cycle-specific and historical. Do not reintroduce a combined "PT-04/SI-02" label in new copy — if a future feature needs its own data-sufficiency gate, give it its own name rather than bundling it with SI-02's.

**Metrics Definitions & Analytics Canonical Owner sign-off:** Confirmed — audit complete across `current_roadmap.md`, `dashboard.md`, `reports.md`, and the SI-05 digest entry; naming already consistent, no renames required; this glossary entry and the PT-04 historical-coupling note are the standardising artefact. 2026-09-08.

---

## Weekly Digest Alert Counts

**Added:** v1.40.0 — ST-36 (EPIC-05, v9.19, BLG-SPEC-205)

The Weekly Digest's alerts card (`weekly_digest.md` row 3) shows how many alerts were raised in the last 7 days and how many of those are now read. Served by `GET /digest/weekly` (`digest_endpoints.md` v0.9) as `alerts_fired_7d` and `alerts_dismissed_7d`.

### Definition

```
window              = [as_of − 7 × 24h, as_of]          (rolling, UTC)
alerts_fired_7d     = COUNT(notifications with created_at in window)
alerts_dismissed_7d = COUNT(notifications with created_at in window AND read = TRUE)
```

- **Population:** every `notifications` row, any `alert_type`, sent or not.
- **"Dismissed" means "now read", for alerts raised in the window.** It is not the number of alerts read in the last 7 days: `notifications` stores whether a row is read, not when. An alert raised 30 days ago and read today is not counted; an alert raised and read inside the window is. So `alerts_dismissed_7d ≤ alerts_fired_7d`, always.
- **Why this definition (Metrics Definitions & Analytics Owner ruling, 2026-12-14):** it is what the query has computed since the field shipped, the page shows it as "{n} marked read" under "Alerts, last 7 days", and its link (`/notifications?since_days=7&read=true`) filters the Feed by the same raised date and read flag, so the number and the list it opens agree. Counting by a read time would need a new `read_at` column, undercount for a week after it ships, and no longer match that link. BLG-SPEC-205 recorded the mismatch: the router docstring said "marked read in the last 7 days".
- **Null:** each is `null` when its query fails (`digest_endpoints.md` v0.8).

### Manual check

```sql
SELECT COUNT(*) AS fired,
       COUNT(*) FILTER (WHERE read) AS dismissed
FROM notifications
WHERE created_at >= now() - interval '7 days';
```

### Tests

`tests/test_weekly_digest_postgres.py::test_alerts_dismissed_counts_alerts_raised_in_the_window_that_are_now_read` (real Postgres): rows either side of the boundary, and an old alert read this week, which is not counted.

---

## Appendix A: Data Lineage (Referential)

This Metrics Definitions document is the canonical source for **metric semantics and formulas**.

Canonical data lineage and field mapping live in:
- `data_model.md` (database schema, GBP vs native currency rules, API field mappings)
- `analytics_endpoints.md` (endpoint schema, response object shapes, and data sourcing rules)

Any future lineage changes MUST be made in those documents and referenced here.

---

## Appendix B — API Schema Coverage (Quick Audit Checklist)
The `GET /analytics/metrics` response contains the following top-level fields and MUST remain in sync with this spec:
- `summary`, `executive_metrics`, `advanced_metrics`, `market_comparison`, `exit_reasons`, `monthly_data`, `day_of_week`, `holding_periods`, `top_performers`, `consistency_metrics`, `trades_for_charts`.

Additional endpoints introduced in v1.7.0:
- `GET /analytics/compliance-metrics` — `journal_completion_rate`, `stop_exit_rate`, `avg_position_size_pct`, `trade_count`
- `GET /analytics/cohort?period={month|quarter|year}` — `has_enough_data`, `cohorts[]` (period_label, trade_count, win_rate, avg_r_multiple, total_pnl)
- `GET /analytics/r-multiple-distribution` — `has_enough_data`, `trade_count`, `buckets[]`, `median_r`, `pct_above_1r`, `avg_winner_r`, `avg_loser_r`

---

## Appendix C — Validation Alignment (Source of Truth)
Validation is performed by `POST /validate/calculations` comparing computed metrics to `test_data/validation_data.py` expected values and tolerances.

### Metrics validated (current)
- `sharpe_ratio` (±0.01)
- `max_drawdown_percent` (±0.1)
- `recovery_factor` (±0.05)
- `expectancy` (±0.10)
- `profit_factor` (±0.02)
- `risk_reward_ratio` (±0.02)
- `win_rate` (±0.5)
- `win_streak` (exact)
- `loss_streak` (exact)
- `avg_hold_winners` (±0.5)
- `avg_hold_losers` (±0.5)
- `trade_frequency` (±0.2)
- `capital_efficiency` (±0.05)
- `days_underwater` (exact)

---

## Appendix D — Change Log
| Date | Version | Change | Author |
|---|---|---|---|
| 2027-01-02 | 1.51.0 | ST-53 and ST-55 (EPIC-04, v9.23, `BLG-BE-227`, `BLG-BE-262`): §Debrief R Achieved Against the Plan Target — a plan's prices are converted for confirmed stock splits, in the debrief and the Plan vs Reality panel. §Debrief Stop-Hit Tolerance — when the recorded stop is treated as not known. R for a trade with no split is unchanged. ST-61 (`BLG-BE-239`): §Period Filtering — periods start from the UTC date. | Sprint Execution Engine (ST-53, ST-55) |
| 2026-12-29 | 1.50.1 | ST-72 (EPIC-07, v9.21, `BLG-SPEC-212`): §Win Rate names the one endpoint that returns a 0.0–1.0 proportion. No formula change. | Metrics Definitions & Analytics Canonical Owner (agent-mediated) |
| 2026-12-29 | 1.50.0 | ST-71 (EPIC-07, v9.21, `BLG-SPEC-211`): §Thesis Adoption Rate retired; its definition stays as history. Its endpoint was removed in v9.14 and the replacement records no plan id. | Metrics Definitions & Analytics Canonical Owner (the user, in session; `DEL-20261229-01`) |
| 2026-12-29 | 1.49.0 | ST-73 (EPIC-07, v9.21, `BLG-SPEC-213`): Appendix F effort normalisation — an hour- or minute-scale estimate is converted at 8 hours a day with a 0.15 minimum (was a flat 0.15), and `m` is read as minutes. The five backfilled readings are unchanged. | Metrics Definitions & Analytics Canonical Owner |
| 2026-12-29 | 1.48.0 | ST-74 and ST-75 (EPIC-07, v9.21, `BLG-SPEC-218`, `BLG-SPEC-219`): §Realized / Unrealized P&L Split gains a Basis subsection with the decision to keep the two bases different. Its ownership text now says the reports' unrealized figure is live (true since v9.18, `BLG-SPEC-203`). No formula change. | Data Model & Domain Schema Owner (the user, in session; `DEL-20261229-02`, `DEL-20261229-03`) |
| 2026-12-24 | 1.47.0 | ST-44 and ST-46 (EPIC-05, v9.21, `BLG-BE-186`, `BLG-BE-189`): §Rules Followed — linking a plan puts the position on its overrides, unless the trader withdrew the acknowledgement before entry; at most one `checklist_skipped` event per plan. No formula change. | Sprint Execution Engine (ST-44, ST-46) |
| 2026-12-23 | 1.46.0 | ST-02 (EPIC-01, v9.21, `BLG-FEAT-106`): new §Open R (Visualisation-Only), native price basis, the same formula as Trade History's R (Product Owner decision 2026-12-22). ST-05 (EPIC-01, v9.21, `BLG-FEAT-100`): §Stop Freshness "Threshold: none" gives the decision and its reason. | Sprint Execution Engine (ST-02, ST-05) |
| 2026-12-23 | 1.45.0 | ST-01 (EPIC-01, v9.21, `BLG-FEAT-105`): §Core Loop Metrics — the Today list's Month-end rebalance row joins the links that record `due_today_action` (`dashboard.md` TL-39). No formula change. | Sprint Execution Engine (ST-01) |
| 2026-12-22 | 1.44.0 | ST-28, EPIC-05, v9.20, BLG-SPEC-206: §Exit Condition Category adds `Rebalance Exit` → §8.4 Month-end rebalance exit; `GET /reports/monthly-pnl` `by_exit_condition` gains `rebalance`. Earlier rebalance exits stay `Manual Exit` (§8.3). | Metrics Definitions & Analytics Owner |
| 2026-12-21 | 1.43.0 | §Debrief R Achieved Against the Plan Target, Not changed: the Trade History Plan vs Reality panel now uses this definition and the debrief's plan choice (shared helper), resolving `BLG-BE-245`; its figures are computed on read and were never stored. ST-16 (EPIC-03, v9.20). | Sprint Execution Engine (ST-16; definition unchanged) |
| 2026-12-21 | 1.42.0 | New §Debrief Stop-Hit Tolerance: the debrief summary names a recorded stop as hit only when the exit is a stop exit and `exit_price ≤ stop_at_exit × 1.02` (T = 2%, inclusive), in both stop sentences; otherwise it states the exit reason. ST-17 (EPIC-03, v9.20, `BLG-BE-246`). | Metrics Definitions & Analytics Owner (the user, in session; ESC-EXEC-20261221-01) |
| 2026-12-17 | 1.41.1 | Appendix E Backlog Item 4 (`BLG-FE-240`) marked Resolved: superseded by v9.15 ST-12, which removed the legacy Dashboard that held both widgets. Status only; no definition change. Owner ruling at post-ship closure `2026-12-10__release-v9.19` (deviation consolidation reviews 2026-11-11 and 2026-12-17, Finding 1). | Metrics Definitions & Analytics Owner (the user, in session) |
| 2026-12-15 | 1.41.0 | ST-22 (EPIC-03, v9.19, `BLG-BE-226`): new §Debrief R Achieved Against the Plan Target — the debrief measures R achieved from the plan stop when the linked plan has an `r_target` and a stop below entry, else from `positions.initial_stop`; canonical R and analytics unchanged; worked examples MU/SNDK/INTC. Numbered 1.41.0 because EPIC-05 (ST-36) holds 1.40.0 (CLAUDE.md §8 step 2a). Ruled by the Metrics Definitions & Analytics Owner (the user in session, 2026-12-15, `DEL-20261215-02`). | Sprint Execution Engine (ST-22) |
| 2026-12-14 | 1.40.0 | ST-36 (EPIC-05, v9.19, `BLG-SPEC-205`): new §Weekly Digest Alert Counts — `alerts_fired_7d` and `alerts_dismissed_7d` over a rolling 7 × 24h window by `created_at`; "dismissed" is alerts raised in the window that are now read, not alerts read in the window (no read time is stored). Definition changed to match the computation, not the reverse: Metrics Definitions & Analytics Owner ruling 2026-12-14 (the user, in session). | Sprint Execution Engine |
| 2026-12-11 | 1.39.0 | ST-18 (EPIC-02, v9.19, `BLG-FEAT-102`): new §Price and Currency Effect (US Trades) — per `trade_history` row, price effect = exit value at the entry rate − cost before fees, fees = entry + exit fees, currency effect = `pnl` + fees − price effect (equal to gross proceeds − exit value at the entry rate up to 3p of rounding, so the parts add to `pnl` exactly); fₑ is the position's 6 dp `fx_rate` when linked, else `entry_fx_rate`; `null` when the entry rate is missing or ≤ 0; period totals over available rows with an excluded count; worked examples. Approved by the Metrics Definitions & Analytics Owner (the user in session, 2026-12-11, `ESC-EXEC-20261211-01`). | Sprint Execution Engine (ST-18) |
| 2026-11-27 | 1.38.0 | ST-17 (EPIC-03, v9.18, `BLG-FEAT-103`): new §Core Loop Metrics — five step counts per ISO week in UTC (signals as distinct ticker and market, plans, entries, reflections by `created_at`, reviews as distinct UTC days with a `weekly_digest_opened` event), step-to-step rates for analysis only, the recorded-not-counted `due_today_action`, worked examples. Approved by the Metrics Definitions & Analytics Owner (the user in session, 2026-11-27, `ESC-EXEC-20261127-01`). | Sprint Execution Engine (ST-17) |
| 2026-11-27 | 1.37.0 | ST-14 (EPIC-03, v9.18, `BLG-SPEC-204`): §Journal Completion Rate names its second surface, `GET /digest/weekly` (`journal_completion_rate_current`/`_7d_ago`, `closed_trades_total`, `closed_trades_total_7d_ago`; `compliance_score_*` deprecated aliases), confirms the same predicate as `get_compliance_core_counts`, and adds worked examples. No formula change. `closed_trades_total_7d_ago` per Metrics Definitions & Analytics Owner / Product Owner ruling (the user in session, 2026-11-27). | Sprint Execution Engine (ST-14) |
| 2026-11-26 | 1.36.0 | ST-13 (EPIC-02, v9.18, `BLG-FE-320`): new §Rules Followed (per closed trade) under Discipline & Compliance Metrics — `rules_followed` true/false/null and `rules_broken` on `GET /trades`, from `red_flag_events` by `position_id`, the linked plan's override acknowledgement and snapshot, and the 2026-11-04 pre-entry-check date. Definition approved by the Metrics Definitions & Analytics Owner (the user in session, 2026-11-24, `ESC-EXEC-20261124-03`), revised 2026-11-26 (`ESC-EXEC-20261126-02`: plan-time events join through `context.plan_id`; evidence date is `positions.created_at`; `ESC-EXEC-20261126-03`: `checklist_skipped` from the linked plan's last saved checklist, judgement items only). | Sprint Execution Engine (ST-13) |
| 2026-11-16 | 1.35.1 | ST-06 (EPIC-02, v9.17, `BLG-FE-300`): §Minimum Trades Threshold — below the minimum, `summary.total_trades`, `win_rate` and `total_pnl` are still the period's real figures (the service returned 0.0 for the last two); the flag sits in `summary`. No formula change. Product Owner decision 2026-11-16; Metrics Definitions & Analytics Canonical Owner role held by the same user in session. | Sprint Execution Engine (ST-06) |
| 2026-11-04 | 1.35.0 | ST-23 (EPIC-03, v9.15, `BLG-SPEC-198`): §Position Risk Data Sources names the native entry for both markets — `fill_price` (US) and `entry_price` (UK) — so `(entry − stop)` never mixes the GBP US `entry_price` with the native `initial_stop`. Open-position `pnl` basis (live FX, not net of fees) is recorded in `data_model_positions_dictionary.md` v0.7 §5.2 (ruling `ESC-EXEC-20261104-04`). No formula change. | Metrics Definitions & Analytics Owner |
| 2026-11-04 | 1.34.4 | ST-21 (EPIC-03, v9.15, `BLG-BE-172`): § AI Monthly P&L Narrative Usage — a failed regeneration call stores the fallback and ends with `fail_fallback:model_call_failed`, counted once as a fallback generation. The terminal-result set and the query are unchanged. | Metrics Definitions & Analytics Owner |
| 2026-11-04 | 1.34.3 | ST-15 (EPIC-03, v9.15, `BLG-FE-239`): Appendix E Backlog Item 3 resolved. Trade History now counts a win as `pnl > 0`, per §Win Rate. Implementation fix only; no definition change. | Metrics Definitions & Analytics Owner |
| 2026-11-03 | 1.34.2 | Owner review of Appendix E Backlog Items 3 (`BLG-FE-239`) and 4 (`BLG-FE-240`), added by post-ship closure `2026-10-29__release-v9.14`: both confirmed accurate against the code; Item 3 records that a `pnl = 0` trade is in neither Avg Win nor Avg Loss (§Risk/Reward Ratio). Documentation only; no definition change. | Metrics Definitions & Analytics Owner |
| 2026-11-03 | 1.34.1 | Post-ship closure `2026-10-29__release-v9.14` STEP 5: Appendix E Backlog Items 3 and 4 added — Known Deviations for the two accepted P2 win-rate defects found by ST-50 (`BLG-FE-239` Trade History counts `pnl = 0` as a win; `BLG-FE-240` Dashboard win-rate widgets read open positions only), both targeted to v9.15. No definition change. | Post-Ship Closure Engine (PMO Lead) |
| 2026-11-02 | 1.34.0 | ST-48 (EPIC-07, v9.14, BLG-SPEC-191): Appendix F effort normalisation table rewritten so it and `scripts/compute_effort_weighted_pvr.py` weight exactly the same values (hour/minute-scale and `<` → 0.15; only a leading quantity in a band's parenthetical is read; `VS` and band ranges unweighted), with a parity test. Correcting the script's parenthetical parse changes two backfilled readings: v9.1–v9.5 0.021 → 0.024 and v9.3–v9.7 0.093 → 0.104 (`XS (~15min)` had weighed 15 days). Status names `roadmap_prompt.md` STEP 2.4 (v9.32) as where the effort-weighted reading is recorded; the D-split and U-pool indicator stay proposal-only. | Metrics Definitions & Analytics Owner |
| 2026-11-02 | 1.33.2 | ST-24 (EPIC-04, v9.14, BLG-FEAT-99): §Exit Condition Category Data Sources names `GET /reports/monthly-pnl`'s `by_exit_condition` (and the Reports Monthly tab card) as a consumer of the category. No definition change. | Metrics Definitions & Analytics Owner |
| 2026-10-30 | 1.33.1 | ST-13 (EPIC-02, v9.14, BLG-SPEC-190): §Position Risk Data Sources — the native entry is `positions.fill_price`; `positions.entry_price` is GBP for every market (was "native currency"). Documentation only. |
| 2026-10-27 | 1.33.0 | ST-22 (EPIC-03, v9.13, BLG-FE-208): §AI Chat Engagement measure 3 (Response Acceptance Rate) is instrumented — ratings stored in `chat_answer_ratings` (DS-35) against the answer's `claude_audit_log` row; the query is documented and implemented as `database.get_response_acceptance_rate()`; `null` when nothing is rated. "Not instrumented" status removed. |
| 2026-10-17 | 1.32.0 | ST-10 (EPIC-02, v9.13, BLG-SPEC-188): new §Stop Freshness — median and maximum age of `positions.stop_calculated_at` across open positions, with formula, source (DS-22), NULL exclusion (counted as never recalculated) and a manual-check query. No threshold. Served by `GET /positions/stop-freshness`; shown on System Status. | Metrics Definitions & Analytics Owner |
| 2026-10-17 | 1.31.0 | ST-11 (EPIC-02, v9.13, BLG-SPEC-180): Fee-Netting Basis — removed the claim that a NULL `positions.fees_paid` can cause a NULL `trade_history` fee leg (the column is `NOT NULL` since DS-23 and `exit_position()` raises on NULL); the reachable sources are legacy and manually inserted `trade_history` rows. No change to `null_fee_trade_count`'s contract or computation. | Metrics Definitions & Analytics Owner |
| 2026-10-16 | 1.30.0 | ST-02 (EPIC-01, v9.13, BLG-SPEC-186): added Exit Condition Category, mapping each allowed `exit_reason` to one of `strategy_rules.md` §8's three exit conditions (`Target Reached` and `Partial Profit Taking` → §8.3; `NULL` read as `Manual Exit`). Stop-Based Exit Rate gains a note that its `stop_exits` set is the §8.1 category. Allowed values enforced by `data_model.md` DS-34. | Metrics Definitions & Analytics Owner |
| 2026-10-13 | 1.29.0 | ST-36 (EPIC-05, v9.12, BLG-SPEC-181): Trailing Stop Action Rate — the join condition and its anomaly note use `positions.current_stop`, the live stop column; `positions.stop_price` was dropped by DS-24 (`data_model.md`). Position Risk's data sources list `positions.initial_stop` (the entry stop the metric uses) instead of `stop_price`. No formula change. | Metrics Definitions & Analytics Owner |
| 2026-10-09 | 1.28.0 | ST-26 (EPIC-04, v9.11, BLG-SPEC-174): Added AI Monthly P&L Narrative Usage. A generation is one completed request that stored a new summary (one terminal `claude_audit_log` row), not a model call. Defines the SQL query and three measures (generations, distinct months used, fallback rate); the months-used measure carries the Product Owner's success test. Named as evidence for the 2027-01-03 review (BLG-GOV-382). | Metrics Definitions & Analytics Owner |
| 2026-10-08 | 1.27.0 | ST-24 (EPIC-04, v9.11, BLG-FEAT-60): Added AI Chat Engagement — chat session (30-minute gap) and three measures: sessions per week, questions per session, response acceptance rate (not yet instrumented; rating control filed as a backlog item). Baseline from the 2026-09-24 usage review. | Metrics Definitions & Analytics Owner |
| 2026-09-30 | 1.26.0 | ST-31 (EPIC-06, v9.8, BLG-GOV-339): Added the PVR Measurement Package to Appendix F — (1) Effort-Weighted PVR, backfilled and cross-validated against `product_value_ratio_history.md`'s recorded counts for the last 5 windows (v7.5–v9.7), via new `scripts/compute_effort_weighted_pvr.py`; the two ratios diverge meaningfully in places (e.g. `v9.1–v9.5`: 0.046 story-count vs 0.021 effort-weighted, since that window's U-items ran disproportionately small); (2) a definitions-only user-protective vs. hygiene split of the `D` bucket, forward-looking, no historical re-tag; (3) a definitions-only "ungated build-and-ship U-pool" leading indicator, to be first computed at the next rebalance. `roadmap_prompt.md` STEP 2.4/§7.1 unchanged — `BLG-GOV-339`'s own scope note restricts any live tagging/computation change there to proposal-only pending Head of Specs Team + Product Owner sign-off. Metrics Definitions & Analytics Canonical Owner sign-off cleared 2026-09-30. | Metrics Definitions & Analytics Canonical Owner |
| 2026-09-30 | 1.25.0 | ST-32 (EPIC-06, v9.8, BLG-GOV-340): Added two delivery-flow metrics to Appendix F — Delivery Lead Time by Priority Band (median filed→shipped days, from `backlog_archive.md`'s `**Source:**`/`**Retired:**` fields, with an honest 2-tier filed-date convention and a 3-item disclosed exclusion) and Ready-Pool Runway Forecast ("cycles until empty", rolling-3-cycle trailing net-change average against §7.3's existing leftover-pool figures). Both backfilled for the last 5 shipped cycles (v9.3–v9.7); 4 of the 5 runway readings report "N/A — pool growing" rather than a fabricated cycle-count, with the first finite reading (~4.0 cycles) at v9.7. Metrics Definitions & Analytics Canonical Owner sign-off cleared 2026-09-30. | Metrics Definitions & Analytics Canonical Owner |
| 2026-09-24 | 1.24.0 | ST-19 (EPIC-05, v9.7, BLG-GOV-327): Added the Quarterly Governance Overhead Ratio metric to Appendix F — governance-side wall-clock time ÷ total wall-clock time, per `shared_standards.md` §22's logging convention. First baseline reading recorded as "not yet meaningfully computable" (3 governance-side readings totaling 1h53m42s found; 0 shipped-side/Sprint Execution readings exist yet, since only `roadmap_prompt.md` is currently wired to capture Session start/end) rather than a fabricated ratio. Metrics Definitions & Analytics Canonical Owner sign-off cleared 2026-09-24. | Metrics Definitions & Analytics Canonical Owner |
| 2026-09-23 | 1.23.0 | ST-26 (EPIC-06, v9.6, BLG-SPEC-146): Added the Lookback Window (CANONICAL) subsection under Sharpe Ratio — trailing 252 trading days, with the discrepancy documented explicitly against each of the 3 current call sites (`analytics_service.py` unbounded `all_time`, `production_strategy.py` already-conforming 252-day backtest window with a differing formula shape, `PerformanceAnalytics.js` frontend-only recomputation with a page-selector-driven window, population variance, and no minimum-sample check). Documentation only — no call-site fix in this cycle. | Metrics Definitions & Analytics Canonical Owner |
| 2026-09-08 | 1.20.0 | ST-48 (EPIC-05, v9.2, BLG-SPEC-128): Add Gate-Metric Naming section — canonical "SI-02 Data-Sufficiency Gate" term, surface-name mapping across roadmap/dashboard/reports/digest, and historical note that `PT-04` is no longer part of this gate's live naming (gate-cleared v6.1). Also relabelled the v1.19.0 Governance Metrics appendix from "Appendix D" (duplicate of the existing Change Log heading) to "Appendix F" (next free letter). Metrics Definitions & Analytics Canonical Owner sign-off cleared 2026-09-08. | Metrics Definitions & Analytics Canonical Owner |
| 2026-09-08 | 1.19.0 | ST-35 + ST-40 (EPIC-04, v9.2, BLG-GOV-277 + BLG-GOV-276): Added the "Appendix D — Governance Metrics (Cross-Reference Only)" section below Appendix C — PVR rolling-window boundary-trade handling rules and the Skill-Silo skill-category taxonomy. (This row backfilled by ST-48, EPIC-05, v9.2 — the original EPIC-04 commit bumped the header version but omitted this Change Log entry.) | Metrics Definitions & Analytics Canonical Owner |
| 2026-09-07 | 1.18.0 | ST-37 (EPIC-05, v9.1, BLG-SPEC-100): Win Rate section gains a Terminology Note — confirmed via a full-repo search that "hit rate" is not used anywhere else in `docs/specs/` or `src/`, so no live inconsistency exists between the two terms; "Win Rate" is this system's sole canonical term. Metrics Definitions & Analytics Owner agent-mediated sign-off cleared 2026-09-07. | Metrics Definitions & Analytics Owner |
| 2026-08-17 | 1.17.0 | ST-03 (EPIC-01, v8.9, BLG-SPEC-85): Add Validation Tolerances subsection to Trailing Stop Action Rate — numeric bounds for insufficient-sample, expected range, anomalously low/high, and stale-capture conditions, replacing the previously qualitative-only description. Metrics Definitions & Analytics Owner agent-mediated sign-off cleared 2026-08-17. | Metrics Definitions & Analytics Owner |
| 2026-07-14 | 1.16.0 | ST-06 (EPIC-03, v7.1, BLG-SPEC-83): Add Realized/Unrealized P&L Split section — formalises the v7.0 feature (no prior entry existed). Documents stored-vs-computed-on-read ownership decision (realized: stored at exit, immutable; unrealized: live on Positions page vs nightly-snapshot on Reports page — a genuine ambiguity surfaced this cycle, tracked as `BLG-SPEC-87`), currency/rounding rules (GBP, 2dp server-side, no client re-rounding), reconciliation rule (approximate tie-back to portfolio `total_pnl`, verified against production data), and visual treatment (aligned with Open Positions Panel convention). Metrics Definitions & Analytics Owner sign-off cleared 2026-07-14. | Metrics Definitions & Analytics Owner |
| 2026-02-16 | 1.5.0 | Initial comprehensive spec | Analytics Team |
| 2026-02-17 | 1.5.1 | FIX-MD-01: Add missing system metrics | Analytics Team |
| 2026-02-17 | 1.5.2 | FIX-MD-02: Add Risk/Reward Ratio and Expectancy | Analytics Team |
| 2026-02-17 | 1.5.3 | FIX-MD-03: Align Days Underwater to trade-sequence method | Analytics Team |
| 2026-02-17 | 1.5.5 | FIX-MD-04 backlog + FIX-MD-05: Specify Sharpe sample variance (canonical) and capital efficiency GBP-safe cost basis | Analytics Team |
| 2026-02-17 | 1.5.6 | ADVISORY-MD-D: Remove drift-prone lineage appendix; reference `data_model.md` and `analytics_endpoints.md` as lineage sources | Analytics Team |
| 2026-02-21 | 1.5.7 | BLG-TECH-01 resolution: mark Appendix E Backlog Items 1 and 2 as resolved. Update inline conformance notes in Sharpe Ratio and Capital Efficiency sections. Update Capital Efficiency response format example value to 0.22. Validation confirmed 13/13 pass at 2026-02-21T00:24:41Z. Canonical Owner sign-off granted. | Metrics Definitions & Analytics Canonical Owner |
| 2026-02-25 | 1.5.8 | BLG-FEAT-01: Add Current Drawdown section. Defines current_drawdown_percent formula, data sources (GET /portfolio new fields), relationship to days_underwater and max_drawdown metrics, failure behaviour, and implementation notes. QWB pre-alignment D1. | Metrics Definitions owner |
| 2026-03-12 | 1.7.0 | ST-03 (EPIC-02 v1.9): Add Cohort Metrics section — canonical formulas for cohort trade count, win rate, avg R-multiple, total P&L; period definitions (month/quarter/year); response format for GET /analytics/cohort. ST-04 (EPIC-02 v1.9): Add R-Multiple (Canonical Server-Side) section — server-side formula, qualifying conditions, sign convention, distribution bucket format for GET /analytics/r-multiple-distribution; minimum 5 qualifying trades. Analytics Team.
| 2026-03-02 | 1.6.0 | EPIC-03 (v1.7): Add Portfolio Risk Metrics section — canonical Position Risk formula (GBP-adjusted, FX handling for US positions, pence conversion for UK), Portfolio Heat formula (sum of position risks / portfolio value × 100), and explicit display threshold bands (Low <10%, Moderate 10–20%, High 20–30%, Extreme ≥30%) with canonical hex colour codes. TASK-06 through TASK-10 complete. Head of Specs Team lifecycle sign-off granted 2026-03-02 (Delegated Authority). v1.8 pre-alignment gate cleared. | Metrics Definitions & Analytics Owner + Head of Specs Team |
| 2026-03-11 | 1.7.0 | EPIC-01/02 (v1.9): Add Discipline & Compliance Metrics section (ST-01) — Journal Completion Rate, Stop-Based Exit Rate, Average Position Size % formulas for GET /analytics/compliance-metrics. Add Cohort Analysis Metrics section (ST-03 batch) — period grouping, per-cohort field definitions, minimum data threshold. Add R-Multiple Distribution (Backend) section (ST-04 batch) — canonical server-side R-multiple formula, 8 fixed buckets, summary statistics. Appendix B updated to list all three new endpoints. Metrics Definitions & Analytics Owner + Head of Engineering sign-off granted 2026-03-11 (EPIC-01 ST-01 delivery). | Metrics Definitions & Analytics Owner + Head of Engineering |
| 2026-04-06 | 1.9.0 | ST-09 (EPIC-03, v2.5): Add Fee Drag section — canonical formula (`exit_fees / gross_proceeds × 100`), portfolio average (`avg_fee_drag_pct`), qualifying conditions, sign convention, data source (existing columns, no schema change), display spec. Head of Specs Team co-authorship confirmed (ST-09 design gate cleared). | Metrics Definitions & Analytics Owner + Head of Specs Team |
| 2026-07-13 | 1.15.0 | ST-07 (EPIC-02, v7.0, BLG-BE-50): Trailing Stop Action Rate — instrumented the capture side. `trailing_stop_recommendation_log` table created and populated on every `GET /positions/{id}/stop-trail` call (`database.log_trailing_stop_recommendation()`, fire-and-forget). Capture window (24h) Product Owner-confirmed at planning. No PATCH-side schema change needed — `positions.stop_price`/`updated_at` already support the action-rate join. Metric-computation endpoint remains separate follow-up work. |
| 2026-07-03 | 1.12.0 | ST-08 (EPIC-03, v6.5, BLG-FEAT-41): Add Thesis Adoption Rate section — definition (adopted / generated), query approach joining `trade_plans.setup_thesis` to `gemini_audit_log.plan_id` (corrects the sprint scope's literal `claude_audit_log` reference, which has no `plan_id` column — see section's Query Approach note), data source, no schema/endpoint change required. Metrics Definitions & Analytics Owner + Financial Reporting & Records Owner + Product Owner sign-off. | Metrics Definitions & Analytics Owner |

---

## Appendix E — Known Deviations & Backlog Items

### Backlog Item 1 — Sharpe variance method
**Status: ✅ RESOLVED — 2026-02-21 (BLG-TECH-01)**

**Issue:** Implementation used population variance (÷ n) for Sharpe volatility.

**Canonical requirement:** Sample variance (÷ n−1).

**Resolution:** `_calculate_sharpe()` updated to use sample variance (÷ n−1) for both portfolio and trade methods (commit ref: AP-06, 2026-02-20). Validation confirmed: `POST /validate/calculations` 13/13 pass at 2026-02-21T00:24:41Z. Canonical Owner sign-off granted 2026-02-21.

---

### Backlog Item 2 — Capital Efficiency currency basis
**Status: ✅ RESOLVED — 2026-02-21 (BLG-TECH-01)**

**Issue:** Implementation computed average position value as `entry_price × shares` (native currency), mixing USD and GBP in multi-market portfolios.

**Canonical requirement:** Use `trade_history.total_cost` (GBP) as the cost basis.

**Resolution:** `_calculate_advanced_metrics()` updated to use `Mean(trade.total_cost)` (GBP) as cost basis (commit ref: AP-07, 2026-02-20). `validation_data.py` expected value updated from 0.17 → 0.22 to reflect corrected basis. `capital_efficiency` validation block added to `routers/validation.py` (was previously absent). Validation confirmed: `POST /validate/calculations` 13/13 pass at 2026-02-21T00:24:41Z. Canonical Owner sign-off granted 2026-02-21.

---

### Backlog Item 3 — Trade History counts a break-even trade as a win
**Status: ✅ RESOLVED — 2026-11-04 (ST-15, EPIC-03, v9.15, `BLG-FE-239`)**

**Resolution:** `src/pages/TradeHistory.js` now counts a win as `t.pnl > 0`, both for the summary win rate, the `W / L` subtitle and Avg Win, and for the Win result filter. A `pnl = 0` trade counts in Total Trades but in neither the W nor the L count and in neither average, as the owner review below records. Verified by `tests/e2e/trade-history-win-rate.spec.js` (SC-THWR-01 to 03: trades of +10, 0 and −10 show 33.3%, `1W / 1L`, Avg Winner +£10.00).

**Description:** `src/pages/TradeHistory.js` computes its summary win rate with `t.pnl >= 0`, so a trade with `pnl = 0` counts as a win and is averaged into Avg Win. The same trades show a lower win rate on every other surface. Pre-existing; found by the ST-50 win rate surface consistency check (`docs/specs/metrics/win_rate_surface_consistency_2026-11-02.md`, cycle `2026-10-29__release-v9.14`).

**Canonical requirement:** §Win Rate — `win_rate = (count(pnl > 0) / total_trades) × 100`. A break-even trade is not a win.

**Priority:** P2

**Target resolution release:** v9.15

**Owner:** Metrics Definitions & Analytics Canonical Owner; Frontend Specifications & UX Documentation Owner

**Backlog reference:** `BLG-FE-239`

**Owner review (Metrics Definitions & Analytics Owner, 2026-11-03, agent-mediated per §5.3, user-directed):** Entry confirmed accurate against `src/pages/TradeHistory.js` (`winningTrades = filteredTrades.filter((t) => t.pnl >= 0)`, lines 160–166, feeding the win rate, the `W / L` subtitle and Avg Win). The fix's open scope question — where a `pnl = 0` trade belongs — is already answered canonically: §Win Rate counts it in `total_trades` but not as a win, and §Risk/Reward Ratio defines `avg_win = mean(pnl where pnl > 0)` and `avg_loss = mean(pnl where pnl < 0)`, so a break-even trade is in **neither** average and in neither the W nor the L count. No definition change is needed; the fix is implementation-only. (§Consecutive Losing Streak's `pnl <= 0` is a separate, deliberate convention and is not affected.)

**Accepted by:** Product Owner + Director of Quality, 2026-11-02 (`verification_report.md` §4, cycle `2026-10-29__release-v9.14`), on condition it stays P2 and targeted to v9.15. Entry added by Post-Ship Closure STEP 5 (routed from Delivery Verification).

---

### Backlog Item 4 — Dashboard win-rate widgets are fed from open positions only
**Status: ✅ RESOLVED — 2026-12-17 (superseded: v9.15 ST-12 removed the legacy Dashboard, `BLG-FE-240` bannered at post-ship closure `2026-11-03__release-v9.15`)**

**Resolution:** Both widgets existed only on the legacy `src/pages/Dashboard.js`, which v9.15 ST-12 removed; the file is absent on `main` and no `src/` file references `WinRateWidget` or `win_rate_chart`, so the defect left with the page. No metric definition changes. Marked resolved by the Metrics Definitions & Analytics Owner (the user, in session, 2026-12-17) at post-ship closure `2026-12-10__release-v9.19`, closing deviation consolidation reviews 2026-11-11 Finding 1 and 2026-12-17 Finding 1.

**Description:** `src/pages/Dashboard.js` builds its closed-trade list by filtering `GET /positions` for `status = "closed"`, but that endpoint returns open positions only. The `win_rate` widget therefore always shows 0%, and the `win_rate_chart` widget renders from undefined `winRate`/`wins`/`losses` props. Pre-existing; found by the ST-50 win rate surface consistency check (`docs/specs/metrics/win_rate_surface_consistency_2026-11-02.md`, cycle `2026-10-29__release-v9.14`).

**Canonical requirement:** §Win Rate — computed over closed trades, `win_rate = (count(pnl > 0) / total_trades) × 100`.

**Priority:** P2

**Target resolution release:** v9.15

**Owner:** Metrics Definitions & Analytics Canonical Owner; Frontend Specifications & UX Documentation Owner

**Backlog reference:** `BLG-FE-240`

**Owner review (Metrics Definitions & Analytics Owner, 2026-11-03, agent-mediated per §5.3, user-directed):** Entry confirmed accurate. `src/pages/Dashboard.js` line 154 filters `allPositions` for `status === "closed"`, but `GET /positions` returns open positions only (`position_endpoints.md` §GET /positions; `database.get_positions` callers pass `status='open'`), so the list is always empty. Line 462 renders `<WinRateChart trades={closedPositions} />` while `WinRateChart.js` reads `winRate`, `wins` and `losses`. Both widgets must take closed trades (`trade_history`, or the `GET /trades` summary `win_rate`) and compute per §Win Rate, with break-even trades treated as in Backlog Item 3. No definition change is needed; the fix is implementation-only.

**Accepted by:** Product Owner + Director of Quality, 2026-11-02 (`verification_report.md` §4, cycle `2026-10-29__release-v9.14`), on condition it stays P2 and targeted to v9.15. Entry added by Post-Ship Closure STEP 5 (routed from Delivery Verification).

---

## Arc 5 Compliance Metrics

**Introduced:** v4.0 (ST-01, BLG-FEAT-36)
**Endpoint:** `GET /analytics/arc5-compliance`
**Log Table:** `pre_entry_validation_log`

### validation_pass_rate_by_rule

- **Definition:** For each `rule_type`, `pass_rate = pass_count / (pass_count + fail_count)` over the requested `period`.
- **Rule types:** `regime_gate`, `cash_constraint`, `sector_concentration`, `earnings_proximity`, `sizing_validity`
- **Source table:** `pre_entry_validation_log` — logged by `GET /portfolio/pre-entry-validation` on every call (non-blocking write)
- **Default period:** rolling 7 days (`validated_at >= NOW() - INTERVAL '7 days'`)
- **Returns:** `{}` if no log data exists yet

### events_per_week

- **Definition:** `COUNT(*) FROM red_flag_events WHERE created_at >= NOW() - INTERVAL '7 days'` divided by 7.0 (always rolling 7 days regardless of `period` parameter)
- **Unit:** events per day × 7 (float)
- **Source:** `red_flag_events` table

### override_rate

- **Definition:** `COUNT(*) FROM red_flag_events WHERE event_type='pre_entry_override' AND created_at >= NOW()-7d` / `COUNT(*) FROM pre_entry_validation_log WHERE validated_at >= NOW()-7d`
- **Returns:** null if no validation attempts in the last 7 days
- **Always rolling 7 days**

### top_rule_breach

- **Definition:** `rule_type` with the highest `fail_count` in `pre_entry_validation_log` over the requested `period`
- **Returns:** null if no failures

### trade_plan_adherence_rate

- **Definition:** `COUNT(DISTINCT th.id) FROM trade_history th JOIN trade_plans tp ON tp.position_id=th.position_id` / `COUNT(*) FROM trade_history`
- **Window:** all-time (not period-filtered)
- **Returns:** null if no closed trades, or if `position_id` migration not run (`UndefinedColumn` caught gracefully)
- **Gate condition confirmed:** PO confirmed 2026-05-23 that trade-plan position_id linkage is actively captured

---

## Arc 5 Compliance Composite Score

**Introduced:** v4.1 (ST-08, BLG-FEAT-40)
**Endpoint data source:** `GET /analytics/arc5-compliance`
**Display:** percentage (0–100%)

### Formula

```
composite_score = (1 - override_rate) * 0.40 +
                  (1 - min(events_per_week / 10, 1)) * 0.30 +
                  trade_plan_adherence_rate * 0.20 +
                  (1 - top_rule_breach_severity_normalized) * 0.10
```

**Result range:** 0.0–1.0 (displayed as a percentage, e.g. 0.82 → 82%).

### Input Fields

| Field | Source | Notes |
|-------|--------|-------|
| `override_rate` | `GET /analytics/arc5-compliance` | Proportion of pre-entry validations overridden. Null treated as 0.0. |
| `events_per_week` | `GET /analytics/arc5-compliance` | Rolling 7-day red flag events per week. Clamped to 10 before normalisation. |
| `trade_plan_adherence_rate` | `GET /analytics/arc5-compliance` | All-time proportion of closed trades with linked trade plan. Null treated as 0.0. |
| `top_rule_breach` | `GET /analytics/arc5-compliance` | Rule type with highest fail count. Mapped to `top_rule_breach_severity_normalized`. |

### Severity Mapping

`top_rule_breach_severity_normalized` is derived from the `top_rule_breach` rule type:

| Rule type | Normalised severity |
|-----------|---------------------|
| `regime_gate` | 1.0 (high) |
| `sector_concentration` | 0.5 (medium) |
| `earnings_proximity` | 0.5 (medium) |
| `cash_constraint` | 0.5 (medium) |
| `sizing_validity` | 0.0 (low) |
| null | 0.0 (no breach) |

### Composite Score Unavailability

When any required input field is unavailable from the API (e.g. null `override_rate` with no data), the composite score is not computed. Individual metric components are displayed instead (per FEAT-42 §AC-05 fallback).

### v6.9 On-Demand Compliance Recheck — Confirmed No Formula Gap (ST-10, EPIC-03, v8.2, BLG-GOV-214)

**Question:** Does the v6.9 on-demand compliance recheck feature (`GET /positions/{position_id}/compliance-recheck`, `docs/design/2026-07-10__release-v6.9/on-demand-compliance-recheck/ux_spec.md`) affect any input to the Arc 5 composite formula above?

**Finding: No gap — confirmed already correct.** The on-demand recheck is session-local and non-persisted by design (its own service module states "no persisted state, no automation — §13"). It does not write to `pre_entry_validation_log` (source of `validation_pass_rate_by_rule`, `override_rate`, `top_rule_breach`) or `red_flag_events` (source of `events_per_week`) — verified by inspecting `backend/services/compliance_recheck_service.py` for writes to either table (none found) and confirming `compliance_recheck` is not among `red_flag_events`' `_VALID_EVENT_TYPES` enum (`pre_entry_override`, `checklist_skipped`, `stop_prompt_dismissed`, `drawdown_prompt_dismissed` only). The composite formula's four inputs are therefore entirely sourced from tables the recheck feature never touches — no formula update required.

### Sign-off

- **Metrics Definitions & Analytics Owner:** agent-mediated sign-off cleared 2026-05-27 (ST-08, EPIC-03, v4.1)
- **Product Owner:** agent-mediated sign-off cleared 2026-05-27 (ST-08, EPIC-03, v4.1)
- **Metrics Definitions & Analytics Canonical Owner (v6.9 no-gap confirmation):** agent-mediated sign-off cleared 2026-08-04 (ST-10, EPIC-03, v8.2, BLG-GOV-214)

---

## Appendix F — Governance Metrics (Cross-Reference Only)

**Heading correction (ST-48, EPIC-05, v9.2):** this section was originally titled "Appendix D", duplicating the existing Appendix D (Change Log) heading above — a labelling collision from the original EPIC-04 commit, corrected here to the next free letter (Appendix E is already in use for Known Deviations & Backlog Items).

**Scope note:** the metrics in this appendix are **not** returned by `GET /analytics/metrics` and are exempt from this document's Completeness Guarantee (§Purpose) — they are governance-process metrics (roadmap/backlog composition), not product analytics. They are documented here, in the file owned by the Metrics Definitions & Analytics Canonical Owner, because that role is this system's single accountable owner of metric-definition rigor generally, governance metrics included — not because they belong to the API surface this document otherwise governs. The authoritative computation for each metric below lives in its cited governance prompt; this appendix is a definitional cross-reference, not a second source of truth.

**Placement decision (ST-15, EPIC-04, v9.4, BLG-SPEC-138):** whether this content should instead live in `docs/governance/` was raised as an open Product Owner question (this scope note's own rationale had never been put to that question explicitly). Decided: **stays here** — see `docs/product/decisions/decisions--2026-09-14__release-v9.4--ST-15-appendix-f-governance-metrics-placement.md` for the full reasoning (Product Owner + Metrics Definitions & Analytics Canonical Owner, 2026-09-15). No relocation.

### Product Value Ratio (PVR) — Rolling-Window Boundary-Trade Handling (ST-40, EPIC-04, v9.2, BLG-GOV-276)

**Authoritative computation:** `claude/system/roadmap_prompt.md` STEP 2.4; historical readings: `claude/roadmap/product_value_ratio_history.md`.

**Definition:** PVR = U ÷ (U + G + D + P), computed over all stories shipped in the last 3 completed cycles ("rolling window"), where U/G/D/P is each story's ship-time classification (per `post_ship_closure.md` STEP 11.2's ship-time tagging, closing the reconstruction-variance gap identified at `2026-07-02__scheduled` FI-3 and applied at `2026-07-03__scheduled`).

**Boundary-trade rule (this story's addition):** two ambiguities were previously undocumented in how "last 3 completed cycles" resolves at a boundary:

1. **What counts as a "cycle" for window purposes.** The window is defined by **shipped release-version range**, not by count of rebalance *events* — a scheduled rebalance that produces no full U/G/D/P breakdown (several rows in `product_value_ratio_history.md` are annotated "breakdown not recorded") still occupies its place in version-range sequence; it is not skipped or backfilled from an adjacent cycle. If a window's stated range (e.g. "v8.1-v8.5") cannot be reconstructed to 3 full cycles because an early row's breakdown is genuinely unrecoverable, record the reading with the recoverable subset and note the shortfall explicitly (do not silently substitute a 4th cycle to compensate).
2. **A story reclassified after its window has already produced a recorded PVR reading.** If a story's U/G/D/P tag is corrected post-hoc (e.g. via a deviation, or a later audit finding it was mistagged at ship time), the **historical PVR reading is not retroactively recomputed** — `product_value_ratio_history.md`'s existing rows are append-only by convention (§ Maintenance in that file). The correction applies only to *future* readings once the corrected tag is in place. If the correction is material enough to change a historical reading's tier (e.g. Advisory → Alert), add a footnote to that row (not an edit to the ratio/tier columns themselves) flagging the known-stale classification and pointing to the correcting story.

**Sign-off:** Metrics Definitions & Analytics Canonical Owner — Approved. Rule (1) correctly treats the window as version-range-based rather than event-count-based, consistent with how existing rows are already labelled (`v8.1-v8.5`, not "5 rebalances"); rule (2) correctly protects the append-only historical record from retroactive rewriting while still surfacing known staleness via a footnote rather than silence. Sprint Execution Engine (agent-mediated, Metrics Definitions & Analytics Canonical Owner role — §5.3), 2026-09-08.

### PVR Measurement Package — Effort-Weighted PVR, User-Protective/Hygiene D-Split, Leading U-Pool Indicator (ST-31, EPIC-06, v9.8, BLG-GOV-339)

**Status at v9.8 (superseded for sub-metric 1 by the v9.14 update below): definitions and backfill only.** Per `BLG-GOV-339`'s own scope note, any change to `roadmap_prompt.md` STEP 2.4/§7.1's live tagging or computation logic — the D-split re-tagging convention and wiring the leading indicator into the rebalance routine itself — is **proposal-only** pending Head of Specs Team + Product Owner sign-off and the CLAUDE.md §6 checklist. Nothing in `roadmap_prompt.md` is changed by this story. The three sub-metrics below are fully defined and, where the AC calls for it, backfilled; live computation is deferred to that future sign-off.

**Status update (ST-48, v9.14, BLG-SPEC-191):** sub-metric 1, effort-weighted PVR, is now live: `roadmap_prompt.md` STEP 2.4 (v9.32, ST-34/`BLG-GOV-355`) records it at every rebalance in `product_value_ratio_history.md`'s `Effort-weighted Ratio` column, using the normalisation table below. Sub-metrics 2 (the `D` split) and 3 (the leading U-pool indicator) remain **proposal-only**, as stated above.

**Authoritative computation:** effort-weighted PVR (sub-metric 1) — `claude/system/roadmap_prompt.md` STEP 2.4 (v9.32), recorded in `claude/roadmap/product_value_ratio_history.md`, weights per the table below, as computed by `scripts/compute_effort_weighted_pvr.py`. Sub-metrics 2 and 3 — `roadmap_prompt.md` STEP 2.4 / §7.1 once adopted (not yet wired, proposal-only; see Status above). Backfilled readings are recorded here pending `BLG-GOV-353`'s resolution of a canonical `claude/roadmap/` write-scope carve-out for extending `product_value_ratio_history.md` directly (same underlying write-scope constraint already raised for ST-33's role-share history and ST-32's runway forecast — see `ESC-EXEC-20260930-02`).

**1. Effort-weighted PVR.**

**Definition:** Effort-weighted PVR = (effort-days of U stories) ÷ (effort-days of U+G+D+P stories), over the same rolling shipped-release-version window as the existing story-count PVR (`claude/roadmap/product_value_ratio_history.md`'s `Window` column). Each shipped story's effort-days weight is read from its own cycle's `sprint_backlog.md` `**Estimated effort:**` field for that `ST-xx`, using the following normalisation (the field's format has varied across releases — this table covers every format observed v7.5–v9.7):

| Source format | Examples | Weight used |
|---|---|---|
| Direct numeric with unit | `8.00d`, `4.0 days` | The number itself |
| Numeric with band annotation | `0.5 (XS)`, `4.0 (L)`, `9.0 (S+S+S+M+M+M+S)` | The number itself (the parenthetical is descriptive only; a `+`-joined band string marks a consolidated multi-story batch counted once under its own `ST-xx`) |
| Bare numeric, no unit | `0.1`, `0.75`, `0.5` | The number itself (unit-less entries are always days in this field, confirmed by cross-checking against adjacent dated entries) |
| Band with a day range at the start of its parenthetical | `S (~0.5-1d)`, `M (~1–2 days)`, `S (~0.5–1d, pending root cause)` | Midpoint of the stated range |
| Band with a single day quantity at the start of its parenthetical | `S (~0.5d)`, `S (~1 day)`, `M (~2 days, 3 small sub-items)` | That quantity |
| Band with `<` at the start of its parenthetical | `XS (<1h)`, `XS (<1 hour)` | 0.15 |
| Band with an hour- or minute-scale quantity at the start of its parenthetical (`h`, `hr`, `hour`, lower-case `m`, `min`, `minute`) | `M (~10 hrs)` = 1.25, `S (~4 hrs)` = 0.5, `XS (~0.5 hr)` = 0.15, `XS (~30m)` = 0.15 | Converted to days at 8 hours a day (a range uses its midpoint), never below 0.15 |
| Band whose parenthetical does not start with a quantity that has a day/hour/minute unit or `<` | `M (Product Owner-confirmed scope, 2026-08-14 — see below)`, `XS (confirmation only, …)`, `M (2026-08-14 PO-confirmed)`, `S (3 sub-items)` | The fixed band midpoint (next row). Numbers later in the note (dates, counts) are never read as effort |
| Band alone, no annotation | `S`, `M` | A fixed band midpoint: XS=0.4, S=0.75, M=1.75, L/VL=3.5, VH=12.0 (used only when no cycle-specific range is stated) |
| Anything else | `S–M (~1–2d)` (a band range), `VS` (no defined band) | Not weighted. The story is excluded from the weighted sum and reported as a missing effort lookup in the Coverage column |

**Table–script parity (ST-48, BLG-SPEC-191):** `scripts/compute_effort_weighted_pvr.py` `parse_effort_weight()` implements exactly the rows above, in order, and `tests/test_compute_effort_weighted_pvr.py` pins one example per row. A change to either must change both. Before v9.14 the script also matched a `VS` band with no midpoint, and read any number in a band's parenthetical, so `XS (~15min)` weighed 15 days and a dated note could weigh 1,017; the two affected readings below are corrected. Before v9.21 every hour-scale quantity weighed 0.15, so `M (~10 hrs)` counted as about an hour (ST-73, `BLG-SPEC-213`). The five readings below do not change: re-run 2026-12-29.

**Cross-validation method:** for each window, the same `**Source:**`-tag parse used by `roadmap_prompt.md` STEP 2.4 (via `docs/product/changelog.md`'s `### Tech backlog items shipped` list) was independently re-run and checked against `product_value_ratio_history.md`'s already-recorded U/G/D/P/Total counts for that window before trusting the effort-weighted figure — see `scripts/compute_effort_weighted_pvr.py`.

**Readings (last 5 windows):**

| Window | Story-count PVR (recorded) | Effort-weighted PVR | U-days | Total-days | Coverage |
|--------|-------------------------------|--------------------------|--------|------------|----------|
| v7.5–v7.9 | 0.380 (reconstructed; matches the 0.38 recorded at `2026-07-28__scheduled`, no breakdown was on file to cross-validate against directly) | **0.457** | 40.25 | 88.00 | 48/50 stories (96.0%) |
| v8.1–v8.5 | 0.110 | **0.115** | 14.95 | 129.60 | 127/127 (100%) |
| v8.9–v9.3 | 0.092 | **0.109** | 14.25 | 130.45 | 172/174 (98.9%) |
| v9.1–v9.5 | 0.046 | **0.024** *(corrected v9.14 ST-48; was 0.021 / 151.80 total-days)* | 3.25 | 136.45 | 195/195 (100%) |
| v9.3–v9.7 | 0.089 | **0.104** *(corrected v9.14 ST-48; was 0.093 / 141.00 total-days)* | 13.05 | 125.65 | 158/158 (100%) |

**Reading notes:** effort-weighting moves the ratio in both directions depending on whether that window's U-items ran larger or smaller than its G/D/P items — it is not a uniform correction. `v9.1–v9.5` is the sharpest divergence: story-count PVR (0.046) already reads Alert, but effort-weighted PVR (0.024, corrected from 0.021 at v9.14) is worse still, meaning that window's 9 U-stories were disproportionately small (3.25 effort-days of 136.45 total) relative to the debt they were credited against — story-count alone *understates* how thin real user-value delivery was that window. `v8.9–v9.3` moves the other way (0.092 → 0.109, still Alert-tier either way) — that window's U-items ran somewhat larger than average. The `v7.5–v7.9`/`v8.9–v9.3` rows have 2 stories each with no matching `sprint_backlog.md` `#### ST-xx` header in their cycle (excluded from the weighted sum, not assigned a fabricated weight) — both at ≥96% coverage, a small and disclosed gap, not a silent one.

**2. User-protective vs. hygiene split of `D`.**

**Definition:** within the existing `D` (debt-shaped) classification, split by whether a user would directly experience incorrect, unsafe, or untrustworthy behaviour if the item were left unfixed:
- **User-protective `D`:** the item is a bug, security defect, or data-integrity/correctness fault whose absence-of-fix means a user could see wrong numbers, lose data, be exposed to an unsafe state, or have their trust-relevant output (e.g. a trade P&L figure, an AI disclaimer, an audit log) silently misbehave. Test: *"if not fixed, does something the user relies on become wrong or unsafe?"* — yes → user-protective.
- **Hygiene `D`:** everything else classified `D` — internal code-quality, refactors, test/tooling debt, governance-process debt, documentation drift, and performance/reliability work with no user-visible correctness or safety stake. Test fails ("no") → hygiene.

This is a **re-tag, not a new tag** — `D` remains the top-level bucket in `roadmap_prompt.md` STEP 2.4's existing U/G/D/P scheme; the split is a sub-classification applied at ship time (same STEP 11.2 hook that assigns the top-level tag), analogous to how `docs/product/changelog.md`'s `[D]` markers already exist per story. **Not applied retroactively** — going forward only, once STEP 2.4/STEP 11.2 are amended under the sign-off this story's own scope note requires. No historical `D` items are re-tagged by this story.

**3. Leading indicator: ungated, build-and-ship U-pool.**

**Definition:** at each rebalance, count the backlog items in `claude/backlog/backlog.md` that are simultaneously (a) shaped as build-and-ship user-value work (the kind of item that would ship tagged `U`, not debt/governance/ops-shaped — judged the same way `roadmap_prompt.md` §7.1's Skill-Category Taxonomy already judges "build-and-ship" candidates for the Skill-Silo pull-forward check), and (b) **ungated** (no `**Gate criteria:**` field, and no substantively-gating language in `Provisional-Target`/`Type` per the same "data-quality-flagged" convention `run_manifest.md`'s Ready Pool construction already applies). This is a **stock**, not a flow: it measures how many U-shaped items are sitting ready for selection *right now*, independent of whether any given rebalance actually pulls one forward — directly answering this story's own problem statement, that PVR's and Skill-Silo's mandatory-pull-forward clauses both assume a replenishing U-item supply that neither clause itself replenishes.

**Not computed this story** — the AC ("Leading indicator computed at the next rebalance") is explicitly forward-looking; this definition is what the next `run roadmap` invocation should apply. No `roadmap_prompt.md` wiring is added here (Proposal-only scope, see Status above) — the next rebalance computing this reading does so as a manual/advisory count against this definition, the same way a brand-new metric is normally piloted once before being wired into a STEP.

**Sign-off:** Metrics Definitions & Analytics Canonical Owner — Approved. The effort-weighted PVR backfill is independently cross-validated against `product_value_ratio_history.md`'s own recorded counts (4 of 5 windows matched exactly; the 5th had no recorded breakdown to check against but reconstructed to the recorded ratio itself) rather than assumed correct from the parser alone. The D-split and leading-indicator definitions are correctly scoped as definitions-only, honouring `BLG-GOV-339`'s explicit proposal-only restriction on `roadmap_prompt.md` STEP 2.4/§7.1 rather than silently implementing a live behaviour change without the required sign-off. Sprint Execution Engine (agent-mediated, Metrics Definitions & Analytics Canonical Owner role — §5.3), 2026-09-30.

### Quarterly Governance Overhead Ratio (ST-19, EPIC-05, v9.7, BLG-GOV-327)

**Authoritative computation:** derived from `Session start (UTC)`/`Session end (UTC)` pairs recorded per `shared_standards.md` §22 (Governance-Cycle Wall-Clock Cost Logging Convention) across each cycle's session records (`run_manifest.md` and equivalents).

**Definition:** Governance Overhead Ratio = (sum of elapsed wall-clock time for governance-classified routine sessions) ÷ (sum of elapsed wall-clock time for **all** routine sessions), over a trailing quarter (90 days). "Governance-classified" routines are Roadmap Rebalance, Release Planning, Design Gate, Sprint Planning, Delivery Verification, and Post-Ship Closure — process/coordination sessions that do not themselves write shipped product code. "Shipped-side" routines are Sprint Execution sessions (the only routine whose own work directly produces merged product commits). This mirrors the Skill-Category Taxonomy's governance-heavy/execution-heavy split above, applied to session time rather than role headcount.

**First baseline reading (2026-09-24, this story):** **Not yet meaningfully computable.** §22's logging convention is applied from `2026-08-03__release-v8.1` onward, but has only actually been wired into an engine's own STEP list for `roadmap_prompt.md` (per `OPERATIONAL_GUIDE.md` changelog row 4.192) — `execution_prompt.md`, `sprint_planning_prompt.md`, `delivery_verification_prompt.md`, `post_ship_closure.md`, and `design_gate_prompt.md` do not yet capture `Session start`/`Session end` in their own written records, and `release_planning_prompt.md`'s own manifests happen to carry the fields without a corresponding `§22` citation in that prompt's own text (an undocumented-but-present case, not separately investigated here — out of this story's S-effort scope). Real recorded readings found (all governance-side; grepped across `claude/cycles/**/run_manifest.md`):

| Cycle | Routine | Elapsed |
|-------|---------|---------|
| `2026-09-19__scheduled` | Roadmap Rebalance | 36m01s |
| `2026-09-21__release-v9.6` | Release Planning | 9m00s |
| `2026-09-23__release-v9.7` | Release Planning | 1h08m41s |

**Governance-side total: 1h53m42s. Shipped-side (Sprint Execution) total: 0 (no session has recorded a Session start/end pair yet).** A ratio computed today (governance ÷ total) would trivially read 100% for lack of any shipped-side denominator data — not a real reading of governance overhead, just an artefact of incomplete instrumentation. The metric is correctly defined and ready to compute a first genuine reading once at least one Sprint Execution session's own wall-clock time is captured; recording that gap explicitly here (rather than a fabricated or extrapolated ratio) satisfies this story's own "first baseline reading recorded" AC.

**Sign-off:** Metrics Definitions & Analytics Canonical Owner — Approved. Defining the metric and honestly reporting the current data-availability gap, rather than computing a ratio from an incomplete/one-sided denominator, is the correct disposition — a fabricated first reading would be worse than none. Sprint Execution Engine (agent-mediated, Metrics Definitions & Analytics Canonical Owner role — §5.3), 2026-09-24.

### Skill-Category Taxonomy Used for Skill-Silo Classification (ST-35, EPIC-04, v9.2, BLG-GOV-277)

**Authoritative computation:** `claude/system/roadmap_prompt.md` §7.1 (Skill-Silo Alert) and §7.2 (Cross-Role Workload Balance Check).

§7.1 classifies each initiative as **Governance-heavy** or **Execution-heavy** but, prior to this story, did not name the exact role-to-bucket mapping used to make that call — leaving it to per-cycle judgement. This taxonomy fixes the mapping:

| Bucket | Roles |
|--------|-------|
| **Governance-heavy** | Product Owner, Strategy Rules & System Intent Owner, Head of Specs Team, PMO Lead, Director of HR, AI Compliance Governance Officer, Facilitator |
| **Execution-heavy** | Head of Engineering, Backend Engineering Owner, Director of Quality, QA Lead, QA & Testing Owner, Frontend Specs & UX Documentation Owner, Base44 Frontend Prompt Owner, Head of UX & Design, Infrastructure & Operations Owner, Cybersecurity & Trust Lead, Data Model & Domain Schema Owner, API Contracts & Documentation Owner |
| **Cross-cutting (classify by story content, not role alone)** | FinOps & Resource Architect, Metrics Definitions & Analytics Canonical Owner, Financial Reporting & Records Owner — these roles sign off across both governance-shaped and execution-shaped stories; §7.1's per-initiative story-shape classification (via STEP 2.4's U/G/D/P) governs when a story's owning role is one of these three, not a fixed bucket assignment. |

This taxonomy is the same role list §7.2 already tallies by `**Owner:**` field — §7.1's "workload composition" framing (see the companion `roadmap_prompt.md` §7.1 patch, ST-24, this cycle) uses this table to classify by *who actually did the work*, distinct from STEP 2.4's U/G/D/P classification of *why the work matters* (product-value lens). The two lenses can diverge for a single story (e.g. an audit-shaped `D`-classified story executed primarily by Backend Engineering Owner is execution-heavy by workload even though it is governance/debt-shaped by product value) — this is the gap ST-24 names and this taxonomy makes concrete.

**Sign-off:** Metrics Definitions & Analytics Canonical Owner — Approved. The taxonomy correctly separates the workload-composition lens (this table) from the product-value lens (STEP 2.4's existing U/G/D/P), rather than conflating them as the pre-ST-24 §7.1 text did; the three-role "cross-cutting" carve-out is honest about roles that genuinely span both buckets rather than forcing a false binary. Sprint Execution Engine (agent-mediated, Metrics Definitions & Analytics Canonical Owner role — §5.3), 2026-09-08.

### Delivery Lead Time by Priority Band (ST-32, EPIC-06, v9.8, BLG-GOV-340)

**Authoritative computation:** `claude/backlog/backlog_archive.md` (each retired item's `**Source:**` line and `**Retired:**`/`**Priority at retirement:**`/`**Shipped in:**` fields), cross-referenced against `docs/product/changelog.md`.

**Definition:** for each backlog item shipped in a given release cycle, lead time (days) = `Retired` date − filed date, where **filed date** is: (a) the explicit trailing `— YYYY-MM-DD` citation at the end of the item's `**Source:**` line, when present; or (b) for idea-intake-sourced items whose `**Source:**` line has no trailing citation, the roadmap-rebalance/promotion date embedded in that same line's own text (e.g. `"...roadmap rebalance 2026-09-14__scheduled"` → `2026-09-14`) — the date the idea was promoted into `backlog.md`, which is this convention's own definition of when a backlog item starts existing. Metric reported as the **median** lead time per priority band (`P0`–`P4`) per cycle, not the mean, since a small number of very old or same-day items would otherwise dominate a mean for the smaller priority bands.

**Known limitation:** items whose `**Source:**` line names neither an explicit date nor a reconstructable rebalance/intake date (3 of 158 items scanned across the last 5 cycles: `BLG-GOV-301`, `BLG-GOV-302`, `BLG-GOV-304`) are excluded from the reading rather than assigned a fabricated date. This is a small, disclosed gap, not a silent one.

**Readings (last 5 shipped cycles):**

| Cycle | n | P0 | P1 | P2 | P3 | P4 |
|-------|---|----|----|----|----|----|
| v9.3 | 26 | — | — | — | 68.0d (n=26) | — |
| v9.4 | 25 | — | — | 1.0d (n=6) | 1.0d (n=19) | — |
| v9.5 | 46 | — | 4.0d (n=2) | 1.0d (n=3) | 8.0d (n=40) | 31.0d (n=1) |
| v9.6 | 32 | — | — | 4.0d (n=8) | 7.5d (n=24) | — |
| v9.7 | 29 | — | 80.0d (n=1) | 7.0d (n=7) | 10.0d (n=21) | — |

**Reading notes:** v9.3's archive records only P3 completions that cycle (a debt-clearance-shaped release, consistent with that cycle's own Skill-Silo reading). The v9.4–v9.7 P2/P3 medians of 1–10 days are genuine, not a parsing artefact: most items shipped in those cycles were promoted into the ready pool and selected within the same or an adjacent rebalance, so "filed → shipped" for the bulk of the backlog's throughput is short by construction — this backlog is dominated by same-cycle or near-term findings (PR-review deviations, opportunistic fixes), not a queue of long-aged feature requests. The two outlier high-median readings (v9.3's 68.0d P3 median, v9.7's single 80.0d P1) both reflect genuinely long-aged items reaching the front of the queue, not a computation error — spot-checked against their own `**Source:**` dates directly.

**Sign-off:** Metrics Definitions & Analytics Canonical Owner — Approved. The two-tier filed-date convention (explicit citation, falling back to the embedded promotion date) is the correct reading of an already-inconsistent `**Source:**` line format rather than inventing a new required field; excluding the 3 unreconstructable items is preferable to fabricating a date for them. Sprint Execution Engine (agent-mediated, Metrics Definitions & Analytics Canonical Owner role — §5.3), 2026-09-30.

### Ready-Pool Runway Forecast — "Cycles Until Empty" (ST-32, EPIC-06, v9.8, BLG-GOV-340)

**Authoritative computation:** `claude/system/roadmap_prompt.md` §7.3 (Ready-Pool Capacity Gap Trend), which already tracks the underlying leftover-pool figures this metric projects from; historical readings recorded here pending `BLG-GOV-353`'s resolution of a canonical `claude/roadmap/` history-file location (see `claude/cycles/2026-09-28__release-v9.8/role_share_history.md`'s own interim-location precedent, same underlying write-scope constraint).

**Definition:** distinct from §7.3's existing gap-trend check (which compares the *absolute* leftover-pool size against the capacity-band ceiling), this metric projects **how many future release cycles at the current trend it would take the carrying-forward unselected ready pool to reach zero**, given the pool's own recent net rate of change (intake of newly-ready items minus capacity consumed per cycle). Computed as: `cycles_until_empty = current_leftover_pool_days ÷ |rolling_trailing_average_net_change_per_cycle|`, using the trailing average of up to the 3 most recent cycle-over-cycle net-change readings (mirroring the rolling-3-cycle window already used by PVR and Skill-Silo). If the trailing average net change is zero or positive (pool flat or growing), the pool does not project to empty at the current trend — reported honestly as **"N/A — pool growing"**, not a fabricated or infinite-looking number.

**Inputs (from each cycle's own `run_manifest.md` "Ready pool" / "Result" figures):**

| Cycle | Starting pool (days) | Selected (days) | Leftover (days) | Δ leftover vs. prior cycle |
|-------|----------------------|-------------------|-------------------|------------------------------|
| v9.3 | ~41.0 | 27.50 | 13.10 | — (no v9.2 comparable reading exists; §7.3 tracking began at v9.4) |
| v9.4 | ~65.05 | 27.55 | 37.50 | +24.40 |
| v9.5 | ~43.79 | 27.99 | 16.80 | −20.70 |
| v9.6 | ~61.75 | 28.00 | 33.75 | +16.95 |
| v9.7 | ~61.35 | 28.00 | 21.35 | −12.40 |

**Readings (last 5 shipped cycles, using only data available as of each cycle — no look-ahead):**

| Cycle | Trailing Δ's used (n) | Rolling avg Δ/cycle | Cycles until empty |
|-------|--------------------------|----------------------|----------------------|
| v9.3 | 0 | N/A | N/A — insufficient trend data (first tracked reading) |
| v9.4 | 1 (+24.40) | +24.40 | N/A — pool growing (low confidence, n=1) |
| v9.5 | 2 (+24.40, −20.70) | +1.85 | N/A — pool growing (n=2) |
| v9.6 | 3 (+24.40, −20.70, +16.95) | +6.88 | N/A — pool growing (n=3, full window) |
| v9.7 | 3 (−20.70, +16.95, −12.40) | −5.38 | **≈4.0 cycles** (21.35 ÷ 5.38), n=3, full window |

**Reading notes:** the pool grew for 3 of the last 4 tracked cycle-over-cycle deltas — consistent with the "ready pool more than doubled" watch-item §7.3 already flags for `v9.3→v9.4`, and the further idea-intake-driven growth into `v9.6`. Only at `v9.7` does the trailing-3 average turn net-negative, producing the first finite runway reading (~4 cycles, i.e. into roughly `v10.1`–`v10.2` territory at the current rate) — this is the figure ST-32's own AC requires citing at the next rebalance's STEP 7.3. Because the average includes 2 growing-quarter deltas, this reading is a fragile, recent reversal, not a confirmed shrinking trend — the next rebalance's own fresh reading should be treated as the real confirmation or refutation of it, not this backfilled figure alone.

**Sign-off:** Metrics Definitions & Analytics Canonical Owner — Approved. Reporting "N/A — pool growing" for 4 of the 5 backfilled cycles rather than a negative or fabricated cycle-count is the correct disposition — a runway projection is only meaningful once the trend is actually shrinking. The rolling-3-cycle window matches existing PVR/Skill-Silo convention rather than inventing a new window length. Sprint Execution Engine (agent-mediated, Metrics Definitions & Analytics Canonical Owner role — §5.3), 2026-09-30.
