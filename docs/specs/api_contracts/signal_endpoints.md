# signal_endpoints.md

**Owner:** API Contracts & Documentation Owner
**Class:** Canonical Specification (Class 1)
**Status:** Canonical
**Version:** 1.19
**Last Updated:** 2027-01-02 (ST-50, EPIC-04, v9.23, BLG-BE-218 — UK signal prices and ATRs are converted from the listing's own quote currency); prior — 2026-12-29 (ST-41, EPIC-03, v9.22, BLG-BE-261 — `POST /signals/rebalance-exit` evaluates each market on a run that measured its regime); prior — 2026-12-29 (ST-70, EPIC-07, v9.21, BLG-SPEC-210 — `market_regime` flags can be null on `POST /signals/generate`); prior history retained — see prior entries in version control
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md

## Overview

This document defines **Signal** domain endpoints:

- Generate momentum signals
- List signals (optionally filtered by status)
- Update signal status
- Delete a signal

Global response envelopes, error shape, defaults, and conventions are defined in **conventions.md** and apply unless explicitly stated otherwise.

> **Data model note:** The `signals` table schema is formally documented in `data_model.md` Section 7. Key design points relevant to these endpoints: a `UNIQUE(portfolio_id, ticker, signal_date)` constraint prevents duplicate signal records for the same ticker on the same day; `position_id` is only set when `status = 'entered'`; `suggested_shares` is always an integer (whole shares only at generation time).

---

## Endpoints

- [POST /signals/generate](#post-signalsgenerate)
- [POST /signals/rebalance-exit](#post-signalsrebalance-exit)
- [GET /signals](#get-signals)
- [PATCH /signals/{signal_id}](#patch-signalssignal_id)
- [DELETE /signals/{signal_id}](#delete-signalssignal_id)

---

## POST /signals/generate

**Purpose**

Generate a ranked set of momentum signals using deterministic server-side logic.

- Returns a summary (counts, date, available cash, market regime) and an array of generated signals.
- Signals may be marked as already held if a matching open position exists.

**Method & Path**

- `POST /signals/generate`

**Idempotency**

- Not explicitly classified. Treat as a server-side generation action that returns current deterministic outputs based on live market data. Repeated calls on the same day may return different rankings if prices have changed. The `UNIQUE(portfolio_id, ticker, signal_date)` database constraint prevents duplicate signal records for the same ticker on the same day — re-running generation does not accumulate duplicates.

### Request

#### Query parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `lookback_days` | integer | No | `252` | Momentum lookback period in days |
| `top_n` | integer | No | `5` | Number of signals to generate |

*(v1.15, BLG-BE-207)* Only a run with the default settings (252 days, top 5) writes the completion marker (`data_model.md` DS-39), so a run with other settings never becomes the ranking that `POST /signals/rebalance-exit` tests or `GET /positions` returns. Its signals are still saved.

No request body.

### Response (200)

Response uses the standard success envelope from **conventions.md**.

#### `data` schema

```json
{
  "signals_generated": 5,
  "new_signals": 4,
  "already_held": 1,
  "signal_date": "2026-02-17",
  "fx_rate": 1.3650,
  "available_cash": 5000.00,
  "market_regime": {
    "spy_risk_on": true,
    "ftse_risk_on": true
  },
  "signals": [
    {
      "id": "950e8400-e29b-41d4-a716-446655440000",
      "ticker": "TSLA",
      "market": "US",
      "rank": 1,
      "momentum_percent": 45.2,
      "current_price": 850.00,
      "price_gbp": 623.00,
      "atr_value": 18.50,
      "volatility": 2.2,
      "initial_stop": 780.00,
      "status": "new",
      "allocation_gbp": 1000.00,
      "suggested_shares": 1,
      "total_cost": 986.00,
      "signal_date": "2026-02-17",
      "created_at": "2026-02-17T10:30:00Z"
    }
  ]
}
```

#### Field notes

| Field | Notes |
|-------|-------|
| `market_regime.spy_risk_on`, `market_regime.ftse_risk_on` | `boolean` \| `null`. `null` when that market's index could not be measured. A market that is unknown gets no new entry signals, the same as risk-off (`strategy_rules.md` §4.2.1). |
| `suggested_shares` | Always an integer (whole shares). Fractional share sizing is not supported in signal generation. Actual position entry via `POST /portfolio/position` supports fractional shares. For a new signal it is the largest whole number of shares whose `total_cost` (fees included) is within `allocation_gbp`: `floor(allocation_gbp / price_gbp)`, less one share at a time until the fees fit. Because the weights sum to 1.0, the batch's summed `total_cost` never exceeds the available cash (v1.12, BLG-BE-178). |
| `current_price` | Native currency price at signal generation time. Point-in-time — will diverge from live price as time passes. Do not use as a live price |
| `price_gbp` | GBP equivalent at signal generation time. Point-in-time |
| `atr_value` | ATR at generation time, **in GBP for both markets**: UK is the native ATR in pounds (converted from the listing's own quote currency: pence ÷ 100, pounds unchanged; a UK ticker whose quote has no currency gets no signal), the same currency as `current_price`; US is the native USD ATR ÷ the live FX rate at generation time (`signal_service.py`), so it is **not** in the same currency as a US `current_price` or `initial_stop`. The native US ATR is `(current_price − initial_stop) / 5`. Stored for auditability; not updated after generation. *(Currency documented v1.13, BLG-FE-296; behaviour unchanged.)* |
| `initial_stop` | Suggested stop in native currency: `current_price − (atr_multiplier_initial × ATR)`. Uses `atr_multiplier_initial` at generation time |
| `volatility` | Volatility measure computed at generation time. Stored for auditability; not used for position sizing |
| `allocation_gbp` | GBP share of available cash assigned to the signal by inverse-volatility weighting (`available_cash × inv_vol_weight`, from `sizing_service.size_batch_inv_vol()`). Excludes fees; see `total_cost`. (v6.2 ST-04 BLG-FEAT-48: changed from fixed risk-based `size_position()` to inverse-volatility batch sizing. Manual sizing via `POST /portfolio/size` remains unchanged.) |
| `relative_strength_pct` | **Supplementary (ST-09, display-only).** Stock momentum % minus benchmark momentum % over `lookback_days`. US benchmark: SPY; UK benchmark: ^FTSE. Labelled "vs. benchmark (informational)" in UI. Does **not** affect `rank` or signal ordering. `null` if benchmark data unavailable. |
| `week52_high_proximity_pct` | **Supplementary (ST-09, display-only).** `(current_native_price − 52w_high) / 52w_high × 100`. Negative value means price is below the 52-week high. `null` if insufficient history. |
| `avg_daily_volume_20d` | **Supplementary (ST-09, display-only).** Average daily trading volume over the last 20 trading days (integer, native exchange units). `null` if data unavailable. |
| `price_vs_50d_ma` | **Supplementary (ST-09, display-only).** `(current_native_price − 50d_MA) / 50d_MA × 100`. Positive = above MA, negative = below MA. Does **not** affect `rank`. `null` if insufficient history. |
| `total_cost` | **GBP**, for both markets: the estimated cost of `suggested_shares` including estimated entry fees (`sizing_service.size_batch_inv_vol()`). UK: `suggested_shares × current_price + stamp duty + commission`. US: `(suggested_shares × current_price + commission + FX fee) / fx_rate`, the US fees being computed on the USD gross and converted at the generation-time `fx_rate`. `0` when `suggested_shares` is 0. (v1.8, BLG-BE-158: before v1.8 the fees were read from a non-existent key and were always 0, and a US value was left in USD.) |
| `inv_vol_weight` | The signal's normalised inverse-volatility weight. A signal with zero or missing ATR is excluded from the 5%–20% clamp and renormalisation: it gets `inv_vol_weight` 0, `suggested_shares` 0 and a `reason`, and the other signals' weights sum to 1.0 (v1.8, BLG-BE-157). |
| `reason` | Human-readable sizing note. Set when sizing produces `suggested_shares = 0` (e.g. invalid initial stop, or `sizing_service.size_position()` returns `valid: false`). `null` when sizing completes normally. Zero-ATR strings (v1.10, ST-07, BLG-FE-219): `"No size suggested: this ticker's 14-day ATR (its average daily price range) isn't available."` when this signal has no ATR, and `"No size suggested: no ticker in this list has a 14-day ATR available."` when no signal in the batch has one. They replace `"Inv-vol sizing: ATR unavailable for this signal"` and `"Inv-vol sizing: no valid ATR values"`. The frontend shows `reason` as-is. |

### Validation rules & constraints

- `lookback_days` must be a positive integer when provided.
- `top_n` must be a positive integer when provided.

### Errors

Errors use the standard error envelope from **conventions.md**.

---

## POST /signals/rebalance-exit

**Purpose** (v6.2 ST-03 BLG-FEAT-47)

Generates `exit_rebalance` signals on the last trading day of each calendar month for open positions not in the current top-5 momentum list.

**Method & Path**

- `POST /signals/rebalance-exit`

**Logic** (implements `strategy_rules.md` §8.4, v1.17; updated v1.9, ST-05, BLG-GOV-391; v1.11, ST-30/ST-32):
1. Finds the month-end to evaluate (v1.14, BLG-BE-251): the last trading day of a month whose job time, 22:45 UTC, has passed, up to 7 days ago. GitHub Actions starts scheduled runs late, often after midnight, so the job does not rely on today being that day. With none, it returns `is_last_trading_day: false` and creates nothing. *(v1.16, ST-45)* The last trading day comes from each market's own exchange calendar (NYSE for US, London Stock Exchange for UK), full-day holidays included. The two differ when only one exchange closes at the month's end (August 2026: UK the 28th, US the 31st); each date is then evaluated for its own market's positions only, and a run that finds both waiting evaluates both, oldest first, and returns the later date with the signals of both. If that month-end was already evaluated, it returns `already_evaluated: true` and creates nothing, so a later run cannot restore a dismissed signal. `run_date` is the month-end; `signal_date` is the date of the newest momentum run (v1.15: including one with non-default settings), so the exits show with that run's entry signals. Positions opened after the month-end are skipped. *(v1.18, ST-41)* Each market is evaluated and recorded on its own, so one can be done while the other waits for a later run.
2. Reads the momentum ranking from the completion marker that the momentum signal run (`POST /signals/generate`) writes once it has saved its signals (`data_model.md` DS-39): the tickers that run ranked. It uses the latest run completed between 16:00 UTC on the month-end and the end of the next NYSE session (v1.16: one run can supply both markets' month-ends when they differ). Price history stops the day before a run, so any run in that window ranks on the month-end's closes or, on the month-end itself, the day before's. *(v1.18, ST-41, BLG-BE-261)* For each market it uses the latest run in the window that measured that market's regime: a run whose SPY or FTSE download failed is no ranking for that market. The signal rows' statuses since (`entered`, `dismissed`, `expired` and so on) do not change the ranking.
3. If no momentum signal run that measured the market completed in that window (no marker; this includes a run that failed part way or used non-default settings), creates no signals for that market and returns **503** with `screener_run_missing: true` (see Errors). The job is recorded as an error in `GET /health/scheduler`, and `rebalance-exit.yml`'s `curl -f` step fails, which is the alert (BLG-OPS-190). The other market, if it was measured, is still evaluated and its signals are saved and returned with the 503. A completed run that ranked no tickers for a measured market (none passed the trend and regime filters, or the market is risk-off) is an empty ranking, not a missing run: every open position in it is then outside the ranking, and the job returns 200 (BLG-OPS-192).
4. For each open position NOT in the ranking, creates an `exit_rebalance` signal, except:
   - a position with `risk_off_exit = true`: §8.2 governs it;
   - a position whose `current_price ≤ current_stop`: §8.1 governs it.
5. Saves the signals and records the month-end as evaluated (`momentum_signal_runs.evaluated_month_end`, DS-39) in one transaction. If either fails, neither is kept and the next run evaluates the month-end again.

While a market's month-end has no completed momentum run that measured it, every run in the 7 days returns 503, so a missed month-end keeps alerting. The exception is a market with no position held at that month-end, when the other market was measured: nothing was missed, so it is not reported (v1.18).

**Inv-vol sizing note:** `exit_rebalance` signals do not include share sizing fields (`suggested_shares = 0`). These are exit signals, not entries.

### Request

No body required.

### Response (200)

```json
{
  "status": "ok",
  "data": {
    "run_date": "2026-06-30",
    "is_last_trading_day": true,
    "signals_created": 2,
    "top5_tickers": ["NVDA", "AAPL", "MSFT", "GOOGL", "META"],
    "exit_rebalance_signals": [
      {
        "ticker": "TSLA",
        "market": "US",
        "status": "exit_rebalance",
        "reason": "Month-end rebalance: TSLA not in top-5 momentum list as of 2026-06-30"
      }
    ]
  }
}
```

### Errors

Errors use the standard error envelope from **conventions.md**.

| Status | Condition |
|--------|-----------|
| 404 | Portfolio not found |
| 503 | A month-end is due, but for at least one market no completed momentum signal run measured its regime (DS-39). No signals are created for that market. A completed run that ranked no tickers for a measured market is not this error (v1.11). Body: `{"status": "error", "message": "No completed momentum signal run recorded for <date> with the <market> regime measured: ...", "data": {"run_date", "is_last_trading_day": true, "screener_run_missing": true, "signals_created", "message"}}`; two such messages are joined with "; ". `data` also has the 200 response's fields for a market that was evaluated (v1.9, v1.18) |
| 500 | Unexpected error |

---

## GET /signals

**Purpose**

List existing signals, optionally filtered by status.

**Method & Path**

- `GET /signals`

**Idempotency**

- Safe to refresh (read-only).

### Request

#### Query parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `status` | string | No | Filter by signal status. If omitted, all signals are returned |

#### Status values

| Value | Description |
|-------|-------------|
| `new` | Not yet acted upon |
| `entered` | User entered a position based on this signal |
| `dismissed` | User dismissed the signal |
| `expired` | Signal expired (> 7 days old without action) |
| `already_held` | A matching open position already existed when the signal was generated |
| `allocation_insufficient` | Legacy status (v1.3/v1.4). No longer generated by the signal service as of v6.0 (BLG-BE-36). Existing database records retaining this status remain valid and are returned by `GET /signals` without modification. |
| `exit_rebalance` | Month-end rebalance exit signal. Position not in current top-5 momentum list on the last trading day of the month. Generated by `POST /signals/rebalance-exit`. (v6.2 ST-03 BLG-FEAT-47) |

### Response (200)

Response uses the standard success envelope from **conventions.md**.

#### `data` schema (array)

```json
[
  {
    "id": "950e8400-e29b-41d4-a716-446655440000",
    "ticker": "TSLA",
    "status": "new",
    "momentum_percent": 45.2,
    "signal_date": "2026-02-17"
  }
]
```

### Notes

- Returns `[]` if no signals match the filter.

### Errors

Errors use the standard error envelope from **conventions.md**.

**Error example (401 — missing/invalid API key):**

```json
{
  "status": "error",
  "message": "Invalid or missing API key"
}
```

---

## PATCH /signals/{signal_id}

**Purpose**

Update the status of a signal.

**Method & Path**

- `PATCH /signals/{signal_id}`

**Idempotency**

- Mutating. Replaces signal status with the provided value.

### Request

#### Path parameters

- `signal_id` (string, required): UUID of the signal.

#### Body

```json
{
  "status": "entered"
}
```

#### Allowed status values

- `entered`: user entered a position based on this signal
- `dismissed`: user dismissed the signal
- `expired`: signal expired
- `watchlisted`: user added the ticker to the watchlist from this signal

### Response (200)

Response uses the standard success envelope from **conventions.md**.

#### `data` schema

```json
{
  "id": "950e8400-e29b-41d4-a716-446655440000",
  "ticker": "TSLA",
  "status": "entered",
  "updated_at": "2026-02-17T10:30:00Z"
}
```

### Validation rules & constraints

- `signal_id` must identify an existing signal.
- `status` must be one of the allowed values listed above.

### Errors

Errors use the standard error envelope from **conventions.md**.

- `400` Invalid status value (not one of: entered, dismissed, expired, watchlisted)
- `404` Signal not found

---

## DELETE /signals/{signal_id}

**Purpose**

Permanently delete a signal record.

Typically used to remove stale or unwanted signals from the list. This is a hard delete — the record cannot be recovered.

**Method & Path**

- `DELETE /signals/{signal_id}`

**Idempotency**

- Non-idempotent. A second call for the same `signal_id` returns `404`.

### Request

#### Path parameters

- `signal_id` (string, required): UUID of the signal to delete.

No request body.

### Response (200)

Response uses the standard success envelope from **conventions.md**.

#### `data` schema

```json
{
  "deleted": true,
  "id": "950e8400-e29b-41d4-a716-446655440000"
}
```

### Errors

Errors use the standard error envelope from **conventions.md**.

- `404` Signal not found

---

## Changelog

| Version | Date | Change |
|---------|------|--------|
| 1.19 | 2027-01-02 | ST-50 (v9.23, EPIC-04, BLG-BE-218): a UK signal's `current_price`, `atr_value` and `initial_stop` are converted from the listing's own quote currency. Before, every UK price was divided by 100, so a listing quoted in pounds gave figures 100 times too small. A UK ticker whose quote has no currency gets no signal. No shape change. |
| 1.18 | 2026-12-29 | ST-41 (EPIC-03, v9.22, BLG-BE-261): `POST /signals/rebalance-exit` uses, for each market, the latest run in the window that measured its regime, and records each market's evaluation separately. A failed SPY or FTSE download gives a 503 naming the market and no exits for it, and later runs try again; the other market is still evaluated. If no position is held in the unmeasured market and the other one was measured, nothing was missed and the response is 200. A measured risk-off market is unchanged. |
| 1.17 | 2026-12-29 | ST-70 (EPIC-07, v9.21, BLG-SPEC-210): `POST /signals/generate` — the `market_regime` flags can be `null`; an unknown market gets no entry signals. No behaviour change. |
| 1.16 | 2026-12-24 | ST-45 (EPIC-05, v9.21, BLG-BE-187): `POST /signals/rebalance-exit` uses the NYSE and London Stock Exchange calendars, holidays included, to find each market's last trading day of the month; it skipped weekends only. No schema change |
| 1.15 | 2026-12-23 | ST-01 (EPIC-01, v9.21, BLG-BE-207): `POST /signals/generate` writes the completion marker only for a run with the default `lookback_days` and `top_n`. |
| 1.14 | 2026-12-23 | Hotfix (BLG-BE-251): `POST /signals/rebalance-exit` evaluates the latest month-end whose 22:45 UTC job time has passed, up to 7 days ago, once (`already_evaluated: true` afterwards), and skips positions opened after it. `POST /signals/generate` leaves an `exit_rebalance` row of the same date unchanged while the ticker is held, and replaces it once it is not. API Contracts & Documentation Owner. |
| 1.13 | 2026-11-16 | ST-14 follow-up (EPIC-05, v9.17, BLG-FE-296; PR #2260 review P2): the `atr_value` field note now states its currency, GBP for both markets (US: native ATR ÷ live FX), and how to get the native US ATR. Documentation of existing behaviour; no shape or value change. API Contracts & Documentation Owner. |
| 1.12 | 2026-11-13 | ST-17 (EPIC-06, v9.17, BLG-BE-178): `suggested_shares` for a new signal is reduced one whole share at a time until its fee-inclusive `total_cost` fits its `allocation_gbp`. Before v1.12 shares were floored from the allocation and fees added on top, so a batch's summed `total_cost` could exceed available cash by up to its fees. No shape change. API Contracts & Documentation Owner. |
| 1.11 | 2026-11-05 | ST-30/ST-32 (EPIC-05, v9.15, BLG-OPS-190/BLG-OPS-192): `POST /signals/rebalance-exit` reads today's ranking from the momentum run's completion marker (`data_model.md` DS-39) instead of today's signal rows. No marker today (missing or unfinished run) → 503, as before; the message now reads "No completed momentum signal run recorded for <date>". A completed run that ranked nothing → an empty ranking, §8.4 signals for eligible positions, and 200 (previously a false 503). No shape change. API Contracts & Documentation Owner. |
| 1.10 | 2026-11-04 | ST-07 (EPIC-01, v9.15, BLG-FE-219): the two zero-ATR `reason` strings are reworded in plain English (`signals.md` v0.8; design record `signal-card-cost-and-sizing-reason`). No shape change. API Contracts & Documentation Owner. |
| 1.9 | 2026-10-16 | ST-05 (EPIC-01, v9.13, BLG-GOV-391; absorbs BLG-OPS-190): `POST /signals/rebalance-exit` implements `strategy_rules.md` §8.4 (v1.17). The ranking is every ticker today's momentum signal run wrote, whatever its status; `risk_off_exit` positions are skipped (§8.2 governs), as are positions at their stop (§8.1); with no run recorded today it creates nothing and returns 503 (`screener_run_missing: true`). Strategy Rules & System Intent Owner ruling `ESC-EXEC-20261016-01`. |
| 1.8 | 2026-10-13 | ST-07/ST-08 (EPIC-02, v9.12; BLG-BE-157, BLG-BE-158): `total_cost` field note added: GBP for both markets, including estimated entry fees (UK stamp duty and commission; US commission and FX fee converted at `fx_rate`). `inv_vol_weight` field note added: zero/missing-ATR signals get weight 0, 0 shares and a reason. `allocation_gbp` description corrected (excludes fees). API Contracts & Documentation Owner. |
| 1.5 | 2026-06-19 | ST-01 (BLG-BE-36, v6.0): Replace cash-allocation sizing model with risk-based `sizing_service.size_position()` per `strategy_rules.md §4.1`. `suggested_shares` now reflects `portfolio_value × risk_percent / stop_distance` — independent of concurrent signal count. `allocation_gbp` is now estimated_cost from the canonical sizing calculator. `reason` field updated: no longer describes cap-overshoot; now set when sizing produces 0 shares (invalid stop, or sizing invalid). `allocation_insufficient` status is legacy — no longer generated. `volatility` field description corrected (not used for sizing). API Contracts & Documentation Owner. |
| 1.4 | 2026-06-03 | Hotfix: Revise `allocation_insufficient` semantics — now only fires when total cash < price of 1 share. When 20% cap prevents 1 share but total cash is sufficient, signal stays `new` with `suggested_shares = 1` and `reason` note. Update `reason` field description accordingly. |
| 1.3 | 2026-06-03 | ST-06 (BLG-FEAT-43, v5.0): Add `allocation_insufficient` status for signals where 1 share exceeds position allocation; add `reason` field with human-readable explanation; `reason` is `null` for all other statuses. DB: `signals` table extended with nullable `reason` column; `signals_status_check` constraint extended. Frontend: `SignalCard` displays reason inline with orange styling. API Contracts & Documentation Owner. |
| 1.2 | 2026-05-18 | ST-01 (BLG-FE-33, v3.7): Add `watchlisted` as an allowed PATCH status value — user added ticker to watchlist from signal card. Updated Allowed status values section and Errors 400 description. Corresponds to `signals_status_check` DB constraint extension in `data_model.md` v2.8. API Contracts & Documentation Owner. |
| 1.1 | 2026-04-15 | ST-09 (BLG-BE-10, v2.7): Add 4 supplementary indicator fields to `POST /signals/generate` response per signal: `relative_strength_pct`, `week52_high_proximity_pct`, `avg_daily_volume_20d`, `price_vs_50d_ma`. All display-only — §13 COMPLIANT (SRB-v1.7 Feature 3). Fields do not affect `rank` or signal ordering. API Contracts & Documentation Owner. |
| 1.0 | 2026-03-18 | Initial version |
