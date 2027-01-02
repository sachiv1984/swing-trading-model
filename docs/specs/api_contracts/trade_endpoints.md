# trade_endpoints.md

**Owner:** API Contracts & Documentation Owner
**Class:** Canonical Specification (Class 1)
**Status:** Canonical
**Version:** 2.15.0
**Last Updated:** 2027-01-02 (ST-53 and ST-55, EPIC-04, v9.23 — the debrief leaves out a stop that may not be the one in force at the exit; plan prices follow confirmed splits); prior — 2026-12-29 (ST-54, EPIC-03, v9.22, BLG-BE-212 — Plan vs Reality `entry_delta_pct` is measured from the linked plan's planned entry); prior — 2026-12-29 (ST-52, EPIC-03, v9.22, BLG-BE-209 — `net_r_multiple` of a US trade with no entry exchange rate); prior history retained — see prior entries in version control
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md

## Overview

This document defines **Trade** domain endpoints.

- Retrieve immutable, closed trade history
- Includes trade-level statistics and a list of closed trades

Global response envelopes, error shape, and conventions are defined in **conventions.md** and apply unless explicitly stated otherwise.

---

## Endpoints

- [GET /trades](#get-trades)
- [GET /trades/export/csv](#get-tradesexportcsv)
- [GET /trades/{trade_id}/reflection](#get-tradestrade_idreflection)
- [POST /trades/{trade_id}/reflection](#post-tradestrade_idreflection)
- [GET /trades/{trade_id}/debrief](#get-tradestrade_iddebrief)
- [POST /trades/{trade_id}/debrief](#post-tradestrade_iddebrief)

---

## GET /trades

**Purpose**

Retrieve all **closed trades** along with summary statistics.

- Records are immutable (closed positions only).
- Results are sorted by `exit_date` descending (newest first).

**Method & Path**

- `GET /trades`

**Idempotency**

- Safe to refresh (read-only).

### Request

No parameters.

### Response (200)

Response uses the standard success envelope from **conventions.md**.

#### `data` schema

```json
{
  "total_trades": 42,
  "win_rate": 58.5,
  "total_pnl": 5200.00,
  "avg_slippage_pct": -0.05,
  "avg_fee_drag_pct": 0.38,
  "trades": [
    {
      "id": "750e8400-e29b-41d4-a716-446655440000",
      "ticker": "NVDA",
      "market": "US",
      "entry_date": "2026-01-15",
      "exit_date": "2026-02-17",
      "shares": 10.5,
      "entry_price": 622.00,
      "exit_price": 920.00,
      "fill_price": 621.25,
      "slippage_pct": -0.12,
      "fee_drag_pct": 0.38,
      "pnl": 3200.00,
      "pnl_pct": 35.8,
      "pnl_percent": 35.8,
      "holding_days": 33,
      "exit_reason": "Target Reached",
      "entry_note": "Breakout above $800",
      "exit_note": "Hit target",
      "tags": ["momentum", "winner"],
      "commission_gbp": 12.50,
      "spread_cost_gbp": 3.20,
      "net_r_multiple": 2.145,
      "rules_followed": false,
      "rules_broken": ["pre_entry_override"],
      "price_effect_gbp": null,
      "fx_effect_gbp": null,
      "fees_gbp": 11.95
    }
  ]
}
```

#### Field notes

| Field | Notes |
|-------|-------|
| `trades` | Closed trades only. Empty array if no closed trades exist |
| `avg_slippage_pct` | Portfolio average slippage across all trades where `fill_price` is present. Computed server-side as the mean of per-trade `slippage_pct`. `null` when no trades have `fill_price` recorded |
| `avg_fee_drag_pct` | Portfolio average fee drag across all trades where `gross_proceeds > 0`. Computed server-side as the mean of per-trade `fee_drag_pct`. `null` when no qualifying trades exist. Always non-negative |
| `fill_price` | Actual fill price in native currency at entry. `null` for trades entered before v2.1 (Fill Price capture not yet active) |
| `slippage_pct` | Per-trade slippage as a percentage: `(fill_price − entry_price) / entry_price * 100`. Negative = favourable (filled below market). Positive = unfavourable (filled above market). `null` when `fill_price` is `null`. Rounded to 2 decimal places |
| `fee_drag_pct` | Per-trade fee drag as a percentage: `exit_fees / gross_proceeds * 100`. Always non-negative. `null` when `gross_proceeds` is null or zero. Rounded to 2 decimal places |
| `commission_gbp` | Commission paid at entry and exit (GBP). `null` until recorded via `PATCH /trades/{id}/costs` |
| `spread_cost_gbp` | Bid-ask spread cost estimate (GBP). `null` until recorded via `PATCH /trades/{id}/costs` |
| `net_r_multiple` | Net-of-costs R-multiple: `(pnl − commission_gbp − spread_cost_gbp) / initial_risk_gbp`. `null` when `commission_gbp` or `spread_cost_gbp` is absent, or when `stop_price_at_entry` is unavailable. A US trade's risk is converted at `entry_fx_rate`, or at `exit_fx_rate` when no entry rate is stored; `null` when neither is *(v2.14.1)*. Rounded to 3 decimal places |
| `rules_followed` | *(v2.7.0, ST-13, BLG-FE-320)* `true` \| `false` \| `null`, server-computed per `metrics_definitions.md` §Rules Followed (per closed trade): `null` when the trade has no `position_id` or there is no evidence the pre-entry checks ran; `false` when a `red_flag_events` row (other than `checklist_skipped`) has the trade's `position_id` or names (`context.plan_id`) a plan linked to the position, a linked plan acknowledged a pre-entry override, or a linked plan's saved checklist has an unticked judgement item (`checklist_skipped`); `true` otherwise when a linked plan holds a `pre_entry_validation_snapshot` or the position row was created (`positions.created_at`) on or after 2026-11-04. The exit reason never counts. If the evidence query fails, every trade returns `null` and the list still loads |
| `rules_broken` | *(v2.7.0)* `string[]`: the distinct reason codes, sorted (`pre_entry_override`, `checklist_skipped`, `stop_prompt_dismissed`, `drawdown_prompt_dismissed`). `[]` unless `rules_followed` is `false` |
| `price_effect_gbp`, `fx_effect_gbp` | *(v2.8.0, ST-18, BLG-FEAT-102)* number \| `null`, GBP, signed, 2 dp, server-computed per `metrics_definitions.md` §Price and Currency Effect (US Trades). Price effect = `shares × exit_price ÷ fₑ − (total_cost − entry_fees)`, where fₑ is the linked position's `fx_rate` (6 dp), else `entry_fx_rate`; currency effect = `pnl + entry_fees + exit_fees − price_effect_gbp`, so price effect + currency effect − both fees = `pnl` exactly. `null` for UK trades, and for a US trade whose `entry_fx_rate` is null or ≤ 0 or with any input column null |
| `fees_gbp` | *(v2.8.0, ST-18)* number \| `null`, GBP, 2 dp: `entry_fees + exit_fees` for every trade (UK and US). `null` when either column is null. For a US trade with the split, `price_effect_gbp + fx_effect_gbp − fees_gbp = pnl` |
| `pnl`, `pnl_pct`, `pnl_percent` | *(v2.8.1, BLG-BE-242)* number \| `null`. `trade_history.pnl` and `pnl_pct` are nullable; a row with no stored value returns `null` (never `0`), and its `net_r_multiple`, `price_effect_gbp` and `fx_effect_gbp` are `null`. `pnl_pct` and `pnl_percent` carry the same value, for compatibility |
| `total_pnl`, `win_rate`, `total_trades` | *(v2.8.1)* `total_pnl` sums the known `pnl` values; a `null` adds nothing. `win_rate` follows `metrics_definitions.md` §Win Rate: trades with `pnl > 0` ÷ `total_trades` × 100, 1 dp, so a `null` row counts as a trade but not a win. `total_trades` counts every closed trade |
| `holding_days` | Number of calendar days from `entry_date` to `exit_date` inclusive |
| `exit_reason` | The reason recorded at exit. `null` values are normalised to `"Manual Exit"` in the analytics service but stored as-is here |
| `entry_note`, `exit_note` | May be `string` or `null` |
| `tags` | Array of tag strings copied from the position at time of exit. May be empty array |

### Validation rules & constraints

- Trade records are read-only via this endpoint.
- The endpoint returns an empty `trades` array when there are no closed trades.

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

## GET /trades/export/csv

**Purpose**

Export the full closed trade history as a downloadable CSV file. Intended for tax reporting, external analysis, and record-keeping.

**Method & Path**

-   `GET /trades/export/csv`

**Idempotency**

-   Safe to repeat (read-only). Returns a fresh export on every call.

### Request

No parameters. No request body.

> **v1.6.1 scope note:** Date range filtering is not supported in v1.6.1. The endpoint always returns the full closed trade history. Filtering is a planned future enhancement.

### Response (200)

```
Content-Type: text/csv
Content-Disposition: attachment; filename="trade_history.csv"
```

The response body is a UTF-8 encoded CSV file. The first row is a header row.

#### CSV columns (in order)

| Column | Source field | Notes |
| --- | --- | --- |
| `ticker` | `trade_history.ticker` | Stock symbol |
| `market` | `trade_history.market` | `"US"` or `"UK"` |
| `entry_date` | `trade_history.entry_date` | Format: `YYYY-MM-DD` |
| `exit_date` | `trade_history.exit_date` | Format: `YYYY-MM-DD` |
| `shares` | `trade_history.shares` | Up to 4 decimal places |
| `entry_price` | `trade_history.entry_price` | Native currency (USD for US, GBP for UK) |
| `exit_price` | `trade_history.exit_price` | Native currency |
| `pnl` | `trade_history.pnl` | GBP. Signed (negative = loss) |
| `pnl_pct` | `trade_history.pnl_pct` | Percentage of entry cost. Signed |
| `holding_days` | `trade_history.holding_days` | Integer. Calendar days from entry to exit inclusive |
| `exit_reason` | `trade_history.exit_reason` | String or empty string if null |
| `tags` | `trade_history.tags` | Semicolon-separated string. Empty string if no tags |
| `entry_note` | `trade_history.entry_note` | String or empty string if null |
| `exit_note` | `trade_history.exit_note` | String or empty string if null |

#### Example CSV output

csv

```
ticker,market,entry_date,exit_date,shares,entry_price,exit_price,pnl,pnl_pct,holding_days,exit_reason,tags,entry_note,exit_note
NVDA,US,2026-01-15,2026-02-17,10.5,622.00,920.00,3200.00,35.8,33,Target Reached,momentum;winner,Breakout above $800,Hit target
AAPL,US,2026-01-20,2026-02-10,20.0,180.00,175.00,-100.00,-2.8,21,Risk-Off Signal,,,,
```

#### Null handling

All nullable fields (`exit_reason`, `tags`, `entry_note`, `exit_note`) are returned as empty strings in the CSV --- never as `"null"` or omitted. Tags array is serialised as a semicolon-separated string; empty array becomes an empty string.

#### Empty export

If no closed trades exist, the response is a CSV containing only the header row. HTTP status is still 200.

### Errors

Errors use the standard error envelope from **conventions.md**. Note: on error, the response is JSON (not CSV), even though the successful response is CSV.

| Code | Condition |
| --- | --- |
| 500 | Database error during trade history retrieval |

---

## GET /trades/{trade_id}/reflection

**Purpose:** Retrieve an existing reflection for a closed trade. Used to pre-populate the reflection modal when a user re-opens it.

**Method & Path:** `GET /trades/{trade_id}/reflection`

### Path parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| trade_id | UUID string | Yes | `id` from `trade_history` |

### Response (200)

```json
{
  "status": "ok",
  "data": {
    "id": "uuid",
    "trade_id": "uuid",
    "trade_rationale": "string | null",
    "what_worked": "string | null",
    "what_didnt_work": "string | null",
    "discipline_assessment": "string | null",
    "key_takeaway": "string | null",
    "created_at": "ISO-8601 string",
    "updated_at": "ISO-8601 string"
  }
}
```

### Errors

| Code | Condition |
|------|-----------|
| 404 | No reflection saved for this trade, or trade_id not found |
| 500 | Database error |

---

## POST /trades/{trade_id}/reflection

**Purpose:** Create or update (upsert) the reflection for a closed trade. All five reflection fields are optional — any subset, including all null, is accepted. Idempotent — repeated calls update the existing record.

**Method & Path:** `POST /trades/{trade_id}/reflection`

**Idempotency**

- Idempotent — upsert semantics (see Purpose above); a repeated call with the same body produces the same stored reflection.

### Path parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| trade_id | UUID string | Yes | `id` from `trade_history` |

### Request body

```json
{
  "trade_rationale": "string | null",
  "what_worked": "string | null",
  "what_didnt_work": "string | null",
  "discipline_assessment": "string | null",
  "key_takeaway": "string | null"
}
```

All fields optional. Max 500 characters each (validated at API layer; error 422 if exceeded via standard validation, or 404 ValueError path).

### Response (200)

Same shape as GET response — returns the full saved reflection after upsert.

### Errors

| Code | Condition |
|------|-----------|
| 404 | trade_id not found in trade_history |
| 500 | Database error |

---

## GET /trades/{trade_id}/plan-vs-reality

**Auth:** Required (X-API-Key)

Returns the plan vs reality comparison for a closed trade that has a linked trade plan. Computes comparison on-demand from trade_history, positions, and trade_plans data.

### Path parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| trade_id | UUID string | Yes | `id` from `trade_history` |

### Response (200) — closed trade with plan

```json
{
  "status": "ok",
  "data": {
    "plan_linked": true,
    "trade_plan_id": "uuid",
    "r_achieved": 1.8,
    "r_basis": "initial_stop",
    "r_stop": 702.85,
    "r_target": 2.0,
    "r_delta": -0.2,
    "entry_delta_pct": null,
    "stop_discipline": "on_plan",
    "exit_reason_actual": "target hit",
    "exit_reason_planned": "Close below 50-day MA",
    "lifecycle_state_at_exit": "GRACE",
    "plan_adherence_flag": "on_plan",
    "deviation_note": null
  }
}
```

**Which plan (v2.12.0, ST-16, BLG-BE-245):** the position's `active` or `closed` plan, else its newest plan not `abandoned`, else its newest plan — the debrief's choice (`services/trade_r_basis.choose_trade_plan`). Before v2.12.0 the endpoint looked for `active`, `completed` or `draft`, and `trade_plans.status` has no `completed`, so a newer draft was picked over the closed plan that was traded.

**Stored figures:** nothing is stored. The endpoint computes on every read; `trade_history.plan_vs_reality` (added by `ensure_plan_vs_reality_columns()`) has no writer or reader, and production held no non-null value on 2026-12-21 (26 rows, read-only check). Existing trades show the new basis with no recompute.

**`entry_delta_pct`** (v2.14.2, ST-54, BLG-BE-212) compares the entry with `trade_history.planned_entry_price`, which the exit copies from the linked plan's `planned_entry_price`, divided by the ratio of any confirmed stock split that took effect after that price was written, so it is in the same units as `entry_price`. *(v2.15.0, ST-55, BLG-BE-262)* Written means the price's last edit in `trade_plan_audit_log`, else the plan's creation. The plan's stop, used for `r_achieved` and `stop_discipline`, is converted to the units of the trade's own entry and exit (every split confirmed by the time the exit was entered; 4 dp), here and in the debrief (`services/trade_r_basis.py::in_trade_units`). It is null when no plan was linked at exit or the plan had no planned entry. Trades closed before v9.22 keep what was stored then: the ticker's signal price at exit.

### Response (200) — position still open

```json
{"status": "trade_open"}
```

### Response fields

| Field | Type | Description |
|-------|------|-------------|
| plan_linked | boolean | Whether a trade plan was linked |
| trade_plan_id | uuid | ID of the linked trade plan |
| r_achieved | float \| null | R achieved: (exit − entry) / (entry − stop), rounded to 2 dp. *(v2.12.0, ST-16, BLG-BE-245)* The stop is the debrief's basis (`metrics_definitions.md` §Debrief R Achieved Against the Plan Target, shared helper `services/trade_r_basis.py`): the plan's `planned_stop_price` when the plan is not `abandoned`, has `r_target` above 0 and a stop above 0 and below entry; otherwise `positions.initial_stop`. Null when entry, exit or the stop is missing, or entry − stop is zero or negative (before v2.12.0: initial stop always, and null only when entry − stop was zero). The panel and the debrief show the same value for the same trade |
| r_basis | string \| null | *(v2.12.0)* `"planned_stop"` or `"initial_stop"`: the stop `r_achieved` is measured from. Null when `r_achieved` is null |
| r_stop | float \| null | *(v2.12.0)* That stop, in the trade's native currency. Null when `r_achieved` is null |
| r_target | float \| null | Planned R target from trade_plans.r_target |
| r_delta | float \| null | r_achieved − r_target |
| entry_delta_pct | float \| null | Entry timing accuracy: % deviation from the linked plan's planned entry (above). |
| stop_discipline | string | "on_plan" / "minor_deviation" / "deviation" / "not_captured". *(v2.12.0)* A plan stop of 0 or below is "not_captured" (before, it divided by zero and the endpoint returned 500) |
| exit_reason_actual | string \| null | trade_history.exit_reason |
| exit_reason_planned | string \| null | trade_plans.early_exit_conditions |
| lifecycle_state_at_exit | string \| null | Position lifecycle state at close |
| plan_adherence_flag | string | "on_plan" / "entry_deviation" / "stop_deviation" / "early_exit" |
| deviation_note | string \| null | User annotation (populated via ST-06 frontend view) |

### Errors

| Code | Condition |
|------|-----------|
| 404 | trade_id not found in trade_history, or no trade plan linked to the trade's position |
| 500 | Database error |

---

## PATCH /trades/{trade_id}/costs

**Auth:** Required (X-API-Key)

Record or update commission and spread costs (in GBP) for a closed trade. Both fields are optional — send only the fields to update. A subsequent call overwrites the previous value. Once both fields are populated, `GET /trades` will compute and return `net_r_multiple` for the trade.

**Story:** ST-03 (EPIC-02, v6.0) — BLG-FEAT-20

**Idempotency**

- Idempotent — a repeated call with the same body overwrites with the same values (see Purpose above).

### Path parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| trade_id | UUID string | Yes | `id` from `trade_history` |

### Request body

```json
{
  "commission_gbp": 12.50,
  "spread_cost_gbp": 3.20
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `commission_gbp` | float \| null | No | Total commission paid (GBP), entry + exit |
| `spread_cost_gbp` | float \| null | No | Estimated bid-ask spread cost (GBP) |

### Response (200)

```json
{
  "status": "ok",
  "data": { "trade_id": "uuid-string" }
}
```

### Errors

| Code | Condition |
|------|-----------|
| 404 | trade_id not found in trade_history for the active portfolio |
| 500 | Database error |

---

## GET /trades/{trade_id}/debrief

**Auth:** Required (X-API-Key)

**Story:** ST-06 (EPIC-02, v8.9) — BLG-FEAT-90

Returns the existing AI-generated post-trade debrief for a closed trade, if one has already been generated. Does not trigger generation — see `POST /trades/{trade_id}/debrief` below for on-demand generation. §13 review: `docs/product/decisions/decisions--2026-08-17__release-v8.9--ST-06-section13-review.md` (CONDITIONAL, 9 binding conditions).

**"Linked journal entries" sourcing (BLG-BE-108, ST-03, v9.0 — Product Owner decision, resolves `ESC-EXEC-20260821-01`):** the AC's "linked journal entries where present" draws on **both** of the following, not one or the other — passed to the model as free-text prompt context only, never as a source of numbers (§13 Condition 2 applies solely to quantitative claims):
1. The trade's own `entry_note`/`exit_note` — the fields the UI itself labels "Trade Journal", directly adjacent to the Debrief panel in `TradeHistoryTable.js`. Included first, as the user's own contemporaneous reflection.
2. The trade's own Red Flag Journal events, retained as additional context for the focus-area recommendation. *(v2.14.0, ST-44, BLG-BE-186)* An event is the trade's if it carries the trade's `position_id` or names a plan linked to that position, and is dated (UTC) inside the trade's window: from the entry to the exit, each as dated or as recorded, whichever is wider, and from the first linked plan's creation if that is earlier. What a linked plan last saved decides: an override it withdrew and a checklist it completed are left out. Until v2.13.0 the latest five events for the ticker were used, whatever their date or trade.

### Path parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| trade_id | UUID string | Yes | `id` from `trade_history` |

### Response (200)

```json
{
  "status": "ok",
  "data": {
    "available": true,
    "summary_text": "Entered at the planned $926.80 and exited at $1,058.60 when the trailing stop (raised from $702.85 to $1,055.00) was hit after 16 days. Result: +2.24R against a 2.2R target, measured from your planned stop of $868.00 (+£217.56, +15.80%).",
    "focus_area_text": "This trade exited at 2.24R when the trailing stop at 1055.00 was hit.",
    "generation_status": "ok",
    "model_version": "claude-haiku-4-5-20251001",
    "prompt_version": "v1.4",
    "generated_at": "2026-08-20T09:00:00Z"
  }
}
```

### Response fields

| Field | Type | Description |
|-------|------|--------------|
| available | boolean | Always true when a debrief exists (404 otherwise) |
| summary_text | string | Deterministic, non-AI factual plan-vs-reality summary — computed from `trade_history`/`trade_plans`/`positions`, never model-generated (§13 Condition 2). From v9.11 (ST-01, BLG-BE-152) it states, in plain language: entry and exit (prices in the market's currency, the entry price not repeated when it matched the plan), the stop at exit (`positions.current_stop`), a profitable stop-out described as a trailing stop raised from `positions.initial_stop`, R achieved against the plan's R target, and P&L in GBP. R achieved is (exit − entry) / (entry − stop), rounded to 2 dp. *(v2.9.0, ST-22, BLG-BE-226; ruling DEL-20261215-02)* When the linked plan is not `abandoned` and has a `planned_stop_price` above 0 and below entry and an `r_target` above 0, the stop is the plan's stop, because the R target is measured from it, and the sentence says so: "+2.24R against a 2.2R target, measured from your planned stop of $868.00" (the plan sentence then does not repeat that stop). Otherwise it is `positions.initial_stop` (the strategy's 5×ATR stop), as before; when that is missing or not below entry R is stated as not recorded. The trailing-stop clause still names `positions.initial_stop`. *(v2.11.0, ST-17, BLG-BE-246; ruling ESC-EXEC-20261221-01)* A stop is named as hit, in the trailing-stop or the plain stop clause, only when the exit reason is a stop exit and `exit_price ≤ stop_at_exit × 1.02` (`metrics_definitions.md` §Debrief Stop-Hit Tolerance); otherwise a stop exit reads "exited at $105.50 (Trailing Stop)", naming no stop. A stop exit with no recorded stop, and a non-stop exit, keep "(exit reason: …)". *(v2.15.0, ST-53, BLG-BE-227)* `positions.current_stop` is left out, here and in the focus-area prompt, when it may not be the stop in force at the exit; the summary then adds "The stop in force at the exit is not known: …" with the reason. That is so when the stop moved after the exit date, or when the exit was recorded on a later day (`trade_history.created_at`). It also covers a stop that moved on the exit date itself (the nightly job raises it after the close), unless the exit was entered that day and closed the position. The stop is still used when it last moved before the exit date, was never raised on a position recorded by then, or is within 2% of a stop exit's price. The plan read is the position's `active` or `closed` plan, else its newest plan not `abandoned` (before v2.9.0 the code looked for a `completed` status that does not exist, so it read the newest plan of any status) |
| focus_area_text | string \| null | The one AI-generated pattern-surfacing sentence, or null if omitted — see `generation_status` |
| generation_status | string | `"ok"` (focus area present), `"fallback_no_focus_area"` (§13 Condition 9 compliance check failed twice — summary still shown; *(v2.9.0, ST-23, BLG-AI-35)* a number the trade's own `entry_note` or `exit_note` marks with `$`, `£` or `%` passes the number check exactly as written, with the same symbol (a currency amount with decimals may also be written bare); dates, counts and other unmarked note numbers do not count, since the notes are `trade_history` data passed into the prompt (Condition 2; ruling 2026-12-15, `docs/ops/debrief_numeric_check_failures_20261215.md`); a number calculated from them, or a rounding of one, still fails, and an R multiple must still equal R achieved, the target or their difference. A failed check logs the unmatched numbers only, never the sentence), or `"ai_unavailable"` (no `ANTHROPIC_API_KEY`, or the `anthropic` package is absent, or a generation error occurred) |
| model_version | string | Model used to generate `focus_area_text` |
| prompt_version | string | Prompt template version. `v1.4` from v9.21 (ST-32, ST-34, ST-35; BLG-AI-41, BLG-AI-44, BLG-AI-45, BLG-AI-36, BLG-AI-49): the system prompt says to write no date or day number from a note, to write a note number only exactly as the note does, to work out no new difference, never to call a note's price move the trade's gain or loss, never to describe how the stop moved (only the stop at exit is known), and to state how far below the stop a stop exit was sold without blaming the stop for the loss. Two computed lines are added: how far below the recorded stop a stop exit was sold, as a % of that stop ("not applicable" for any other exit or an exit at or above the stop), and, for an exit that was not a stop exit, whether its price was "above it" or "at or below it" (the recorded stop), or, on holding days 0–9, that it was in the grace period, when stops are not enforced (`strategy_rules.md` §6.3). Both are given only for the exit that closed the position, since the recorded stop may move after an earlier partial exit. `v1.3` from v9.20 (ST-14, BLG-AI-41): every prompt figure carries its unit (prices in the trade's price currency, named: USD, GBP, or "the trade's price currency" when the market is not recorded; P&L in GBP including any exchange-rate move; P&L % as the return on the GBP cost), the exit price is labelled as the price the position was sold at (and the entry as the entry price, not a broker fill: `trade_history.fill_price` is not passed), the stop at exit as the stop level recorded on the position (not the exit price), and the journal context as the trader's own words whose figures belong to the note. The system prompt adds that the GBP P&L, never a price move, decides whether the trade made money. Also in v1.3 (ST-17, BLG-BE-246): a computed line says whether the recorded stop at exit is the level the stop exit closed at ("yes", "no, the exit was well above it", "not applicable"), the trailing-stop flag is "yes" only when it is, and the system prompt says never to call that stop hit when it is not. Values and the Condition 9 number check are unchanged. `v1.2` from v9.19 (ST-22): R achieved and R achieved minus target use the summary's basis, and the prompt also receives which stop R is measured from ("the planned stop" or "the initial stop"); a debrief stored before v1.2 keeps its figures until regenerated. `v1.1` from v9.11 (ST-01): the focus-area prompt also receives holding days, the initial stop, the stop at exit, whether the exit was a trailing stop above entry, entry slippage vs plan, R achieved and R achieved minus target. Figures marked "(computed)" are derived in code and added to the Condition 9 numeric cross-check source values (AI Compliance & Governance Officer Condition 2 ruling, 2026-10-08). A number written as an R multiple must also equal R achieved, R target or their difference exactly; a value equal to another R figure is a known limitation of the value-only check |
| generated_at | ISO 8601 datetime | When this debrief was last (re)generated |

### Errors

| Code | Condition |
|------|-----------|
| 404 | No debrief generated yet for this trade — call `POST /trades/{trade_id}/debrief` to generate one |
| 500 | Database error |

---

## POST /trades/{trade_id}/debrief

**Auth:** Required (X-API-Key)

**Story:** ST-06 (EPIC-02, v8.9) — BLG-FEAT-90

Generate (or regenerate) the AI post-trade debrief for a closed trade, on demand. Regeneration overwrites the prior debrief for this trade. **Implementation note:** generation is on-demand only — there is no hook into the live position-close event path; the story's own acceptance criteria explicitly names on-demand as an accepted fallback ("real-time generation, or on-demand if real-time isn't feasible").

Always returns 200 with a debrief — the deterministic `summary_text` is never unavailable, even when the AI-generated `focus_area_text` is omitted. See `generation_status` in the response.

**Idempotency**

- Idempotent by storage effect — regeneration overwrites the prior debrief row rather than appending (see above), so repeated calls never accumulate duplicate records. `focus_area_text` itself is not byte-identical across calls (fresh LLM generation each time), but this is expected regeneration behaviour, not a double-submit defect.

**§13 Condition 9 (output-side enforcement):** before `focus_area_text` is returned or persisted, the generated text is scanned for prescriptive phrasing (Condition 1) and every numeric token in it is cross-checked against the deterministic source values passed into the prompt (Condition 2). *(v2.13.0, v9.21)* Numbers written as words, one to ninety-nine, are read as numbers ("six days" passes only when a source value is 6; "one", and a word after "the" or "between" as in "the two prices", count only before a unit). Two §13.2 checks also apply: the briefing's stop, sizing and setup check (`ai_endpoints.md`, `POST /ai/daily-briefing` check 4; `trading_change`), and a sentence saying the stop allowed, let, permitted or caused the loss (`stop_blamed_for_loss`; naming the gap below the stop as the cause passes, as does "the gap, not the stop, caused the loss"; it is a pattern check, so a rare wording can still be judged wrongly). AI Compliance & Governance Officer rulings, 2026-12-23 (`DEL-20261223-08`, `DEL-20261223-10`). On a failure, generation is retried once; a second failure on the regenerated text is terminal for this call — the debrief is returned with `focus_area_text: null` and `generation_status: "fallback_no_focus_area"`, never with non-compliant text. Every generation call's compliance-check outcome is logged to `claude_audit_log` (Condition 5/9), independent of the debrief response itself. Each request writes exactly one `claude_audit_log` row: if the regeneration raises after a failed first attempt, that row is `model_call_failed` and carries the first attempt's tokens and cost (ST-19, v9.14, BLG-BE-164; previously a second row with `compliance_check_result` null was also written).

### Path parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| trade_id | UUID string | Yes | `id` from `trade_history` |

### Response (200)

Same shape as `GET /trades/{trade_id}/debrief` above.

### Errors

| Code | Condition |
|------|-----------|
| 404 | trade_id not found in trade_history |
| 500 | Database error |

---

## Changelog

| Version | Date | Change |
|---------|------|--------|
| 2.15.0 | 2027-01-02 | EPIC-04, v9.23. ST-53 (BLG-BE-227): `POST /trades/{trade_id}/debrief` leaves out a recorded stop that may not be the one in force at the exit and says so; `prompt_version` `v1.5`. ST-55 (BLG-BE-262): a plan's entry and stop are divided by confirmed splits that took effect after they were written, in the debrief and in `GET /trades/{trade_id}/plan-vs-reality`. No shape change. |
| 2.14.2 | 2026-12-29 | ST-54 (EPIC-03, v9.22, BLG-BE-212): `entry_delta_pct` on `GET /trades/{trade_id}/plan-vs-reality` is measured from the linked plan's planned entry for trades closed from this version, not the ticker's signal price at exit. No fallback. No field change. |
| 2.14.1 | 2026-12-29 | ST-52 (EPIC-03, v9.22, BLG-BE-209): `GET /trades` `net_r_multiple` for a US trade with no stored `entry_fx_rate` uses `exit_fx_rate`, or is `null` when neither is stored. It was computed at a rate of 1.0. No field changed. |
| 2.14.0 | 2026-12-24 | ST-44 (EPIC-05, v9.21, BLG-BE-186): `POST /trades/{trade_id}/debrief` gives the model only red flags belonging to the trade and dated inside its window, not the ticker's latest five. No request, response or `prompt_version` change |
| 2.13.0 | 2026-12-23 | ST-32, ST-34, ST-35, ST-39 (EPIC-04, v9.21; BLG-AI-41, BLG-AI-44, BLG-AI-45, BLG-AI-36, BLG-AI-49, BLG-AI-37): `POST /trades/{trade_id}/debrief` `prompt_version` v1.3 → v1.4 (note dates and numbers, stop history, gap below the stop, a non-stop exit's position against the stop). The output check also reads number words and fails `trading_change` and `stop_blamed_for_loss` text; both can appear in the stored omission reason and in `compliance_check_result`. Response schema unchanged; no `openapi.yaml` change. |
| 2.12.0 | 2026-12-21 | ST-16 (EPIC-03, v9.20, BLG-BE-245): `GET /trades/{trade_id}/plan-vs-reality` measures `r_achieved` (and `r_delta`) on the debrief's plan choice and R basis through one shared helper, and gains `r_basis` and `r_stop`; a plan stop of 0 or below gives `stop_discipline: "not_captured"` instead of a 500. `trade_history.plan_vs_reality` is not written or recomputed (no writer; computed on read). `openapi.yaml` updated. |
| 2.11.0 | 2026-12-21 | ST-17 (EPIC-03, v9.20, BLG-BE-246; ruling ESC-EXEC-20261221-01, T = 2%): `POST /trades/{trade_id}/debrief` `summary_text` names a stop as hit only when the exit is a stop exit at or below the stop × 1.02, in both stop sentences; otherwise it states the exit reason ("exited at $105.50 (Trailing Stop)"). The focus-area prompt (still `v1.3`, one combined bump with ST-14, neither shipped) gains the matching computed line. Response schema unchanged; no `openapi.yaml` change. |
| 2.10.0 | 2026-12-21 | ST-14 (EPIC-03, v9.20, BLG-AI-41): debrief focus-area prompt `v1.2` → `v1.3` — each figure labelled with its unit (price currency, GBP P&L, GBP-cost return), the exit price as the sale price, the stop at exit as a stop level, the notes as the trader's own words; three system-prompt rules to match. No value, number-check or response-schema change; no `openapi.yaml` change. |
| 2.9.0 | 2026-12-15 | ST-23 (EPIC-03, v9.19, BLG-AI-35; ruling 2026-12-15): debrief number check accepts `$`/`£`/`%` numbers written in the trade's own notes, exactly as written with the same symbol; failures log the unmatched numbers only. Also ST-22 (BLG-BE-226; ruling DEL-20261215-02): `POST /trades/{trade_id}/debrief` `summary_text` measures R achieved from the plan stop when the plan is not abandoned and has a stop above 0 and below entry and an R target above 0, and names it; otherwise from `positions.initial_stop` as before. The debrief now reads the position's `active`/`closed` plan first (the old filter named a non-existent `completed` status). `prompt_version` v1.1 → v1.2 (the prompt also receives the R basis). Response schema unchanged; no `openapi.yaml` change. |
| 2.8.1 | 2026-12-14 | EPIC-02 PR #2361 review follow-up (v9.19, BLG-BE-242, null-P&L half): `pnl`, `pnl_pct`, `pnl_percent` documented as nullable; `total_pnl` sums known values; a `null` row is not a win but stays in the §Win Rate denominator. Before this, a null `pnl` made `GET /trades` fail with a 500. Not a breaking change: the fields were already nullable in the data model. |
| 2.8.0 | 2026-12-11 | ST-18 (EPIC-02, v9.19, BLG-FEAT-102): `GET /trades` gains `price_effect_gbp` and `fx_effect_gbp` per trade (number or `null`; `null` for UK and for a US trade with no entry exchange rate) and `fees_gbp` (entry + exit fees, every trade), per `metrics_definitions.md` §Price and Currency Effect (US Trades) v1.39.0. Additive. |
| 2.7.0 | 2026-11-26 | ST-13 (EPIC-02, v9.18, BLG-FE-320): `GET /trades` gains `rules_followed` (true/false/null) and `rules_broken` (string[]) per trade, computed server-side per `metrics_definitions.md` v1.36.0 §Rules Followed (Metrics Definitions & Analytics Owner approval, `ESC-EXEC-20261124-03`). Additive; no other field changes. Tests: `tests/test_rules_followed.py`, `tests/test_rules_followed_db.py`, `tests/test_pilot_contract_schemas.py`. |
| 2.6.2 | 2026-10-30 | ST-19 (EPIC-03, v9.14, BLG-BE-164): `POST /trades/{trade_id}/debrief` writes exactly one `claude_audit_log` row per request. A first output that fails compliance followed by a regeneration that raises now writes a single `model_call_failed` row with the first attempt's tokens and cost, instead of that row plus a second row with `compliance_check_result` null. No response change. |
| 2.6.1 | 2026-10-08 | ST-09 (EPIC-01, v9.11, BLG-BE-142): Debrief `model_version` example shows the pinned snapshot `claude-haiku-4-5-20251001` (`backend/ai_models.py`). |
| 2.6.0 | 2026-10-08 | ST-01 (EPIC-01, v9.11, BLG-BE-152): Debrief `summary_text` states R achieved vs target and the stop at exit in plain language; focus-area prompt receives code-derived figures; `prompt_version` v1.1. |
| 2.5.1 | 2026-08-21 | ST-03 (EPIC-01, v9.0, BLG-BE-108): Clarified "linked journal entries" sourcing for GET/POST /trades/{trade_id}/debrief — draws on both `entry_note`/`exit_note` and Red Flag Journal events, per Product Owner decision resolving `ESC-EXEC-20260821-01`. No request/response schema change — `backend/services/debrief_service.py::_journal_context_for_trade` internal implementation only. |
| 2.5.0 | 2026-08-20 | ST-06 (EPIC-02, v8.9, BLG-FEAT-90): Add GET /trades/{trade_id}/debrief and POST /trades/{trade_id}/debrief — Automated AI Post-Trade Debrief. New table `trade_debriefs` (data_model.md#DS-16). §13 review CONDITIONAL (9 binding conditions): `docs/product/decisions/decisions--2026-08-17__release-v8.9--ST-06-section13-review.md`. AI Compliance & Governance Officer sign-off recorded in `qa_evidence_EPIC-02.md`. |
| 1.8.4 | 2026-02-17 | Initial spec — GET /trades, GET /trades/export/csv. Both `pnl_pct` and `pnl_percent` fields documented for backward compatibility |
| 1.9.0 | 2026-03-02 | S2-08 (EPIC-06/BLG-TECH-09): Backend fix — `holding_days` added to `formatted_trades` dict in `trade_service.py` (was present in DB and spec but absent from API response). `GET /trades` now returns `holding_days` per spec. OBS-QWB-R3-01 resolved. TASK-28/29/30 complete. API Contracts owner sign-off granted 2026-03-02 (Delegated Authority). |
| 2.0.0 | 2026-03-11 | ST-02 (EPIC-01, v1.9): Add GET /trades/{trade_id}/reflection and POST /trades/{trade_id}/reflection. Schema: trade_reflections table (data_model.md v1.8). Spec: trade_reflection.md §7. |
| 2.1.0 | 2026-03-20 | ST-14 (EPIC-05, v2.1): Add `fill_price` (float\|null) and `slippage_pct` (float\|null) per trade; add `avg_slippage_pct` (float\|null) to top-level summary. Data model gate cleared: Data Model & Domain Schema Owner + Head of Specs Team countersigned 2026-03-20. |
| 2.2.0 | 2026-04-06 | ST-09 (EPIC-03, v2.5): Add `fee_drag_pct` (float\|null) per trade; add `avg_fee_drag_pct` (float\|null) to top-level summary. No schema change. |
| 2.3.0 | 2026-05-15 | ST-05 (EPIC-02, v3.5): Add GET /trades/{trade_id}/plan-vs-reality — PO-01 Plan vs Reality comparison endpoint. New JSONB column `plan_vs_reality` on `trade_history`; new `planned_stop_price` column on `trade_plans`. Migration: ensure_plan_vs_reality_columns(). |
| 2.2.0 | 2026-04-06 | ST-09 (EPIC-03, v2.5): Add `fee_drag_pct` (float\|null) per trade (`exit_fees / gross_proceeds * 100`); add `avg_fee_drag_pct` (float\|null) to top-level summary. No schema change — uses existing `exit_fees` and `gross_proceeds` columns. Head of Specs Team co-authorship confirmed. |
| 2.4.0 | 2026-06-19 | ST-03 (EPIC-02, v6.0): Add `PATCH /trades/{trade_id}/costs` endpoint; add `commission_gbp`, `spread_cost_gbp`, `net_r_multiple` to `GET /trades` per-trade response. Schema migration: data_model.md DS-08 (v2.9). |
| 2.4.1 | 2026-07-29 | v7.10 ST-15 (BLG-SPEC-104): `GET /trades` JSON example updated to include `commission_gbp`, `spread_cost_gbp`, `net_r_multiple` — these fields were documented in the field notes table since 2.4.0 but omitted from the example object. Also corrected header `**Version:**` from 2.3.0 to reflect the already-published 2.4.0 changelog row (per shared_standards.md §9.1). No functional change. |
