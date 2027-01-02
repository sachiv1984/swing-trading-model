# alerts_endpoints.md

**Owner:** API Contracts & Documentation Owner
**Class:** Canonical Specification (Class 1)
**Status:** Canonical
**Version:** 0.20
**Last Updated:** 2027-01-02 (ST-49, EPIC-04, v9.23, BLG-BE-217 — price alerts on a London ticker sent without `.L` are priced from London, and the threshold's units are stated); prior — 2026-12-29 (ST-45, EPIC-03, v9.22, BLG-BE-197 — the regime alert compares each market with its own last measured reading); prior — 2026-12-22 (ST-26, EPIC-05, v9.20, BLG-BE-184 — the Daily Portfolio Summary carries five numeric figures: open positions, unrealised P&L, change since the last earlier snapshot, near-stop and grace-ending counts); prior history retained — see prior entries in version control
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md
**ADR Reference:** `docs/adr/ADR-003-notification-delivery-architecture.md` — FastAPI BackgroundTasks delivery architecture
**Design Gate:** `claude/cycles/2026-03-18__release-v2.1/` — EPIC-02
**Signed off by:** Head of Specs Team
**Sign-off date:** 2026-03-20

---

## Overview

This document defines the **Alerts & Notifications** domain endpoints for EPIC-02 (v2.1).

The domain covers five concerns:

1. **Alert rule configuration** — per-type enable/disable and threshold settings (`/alerts/rules`)
2. **Alert evaluation** — trigger evaluation of all active rules against current portfolio state (`/alerts/evaluate`)
3. **Notification feed** — the log of triggered alert instances, with read/unread state (`/notifications`)
4. **Notification preferences** — per-type Telegram delivery configuration (`/notifications/preferences`; the field is still named `email_enabled`, v0.15)
5. **Custom price alerts** — user-defined, per-ticker threshold alerts, unconstrained by open positions (`/price-alerts`, v7.5 / ST-02 / BLG-FE-116)

### Architecture mode

Notification delivery uses **FastAPI `BackgroundTasks`** (ADR-003, Option C). Telegram delivery (the only channel; v0.15) is enqueued as a background task after the triggering API response is returned. No Redis, Celery, or external worker infrastructure is required.

Delivery tracking fields (`delivered`, `delivery_attempted_at`, `delivery_attempts`, `delivery_error`) are stored on the `notifications` table. Re-delivery is attempted on the next evaluation cycle if `delivered = false`, `delivery_attempts < 3`, **and `read = false`** (v0.9, BLG-BE-124 — a notification the operator has already read in the feed is never re-enqueued for delivery, regardless of its delivery outcome).

> **Note — table naming:** ADR-003's implementation contract sketch uses the name `alerts` for the delivery-tracking table. This spec supersedes that sketch. The canonical table name is `notifications`. The `deliver_notification` function signature and retry model from ADR-003 apply unchanged; only the table name differs.

### Router ordering constraint

The FastAPI router must declare `/notifications/mark-all-read` **before** `/notifications/{id}`. If declared after, FastAPI will route `POST /notifications/mark-all-read` to the `PATCH /notifications/{id}` handler with `id = "mark-all-read"`. This is a backend implementation requirement, not a contract difference.

### Alert types

| Type key | Description | Trigger condition |
|----------|-------------|-------------------|
| `stop_loss_approach` | Stop price close to current price | `(current_price − current_stop) / current_price × 100 ≤ threshold_percent` — evaluated per open position with `current_stop` and `current_price` populated |
| `grace_period_warning` | Position entering final grace days | `holding_days ≥ min_hold_days − 2` AND `holding_days < min_hold_days` — fires on the last two days of the grace period regardless of the configured `min_hold_days` value |
| `market_regime_change` | Market regime transitions to risk-off | `GET /market/status` regime changes to `risk_off` |
| `daily_portfolio_summary` | Daily portfolio digest | Scheduled trigger (once per day per portfolio) |
| `reflection_reminder` | Reminder to complete a trade reflection (v0.8, ST-04/BLG-FEAT-98) | A closed trade with **no saved reflection** whose close was recorded ≥ 48 h ago (bounded to the last 30 days), on the first `POST /alerts/evaluate` run at or after that mark. **Not a rule type:** it has no `alert_rules` row, is not accepted by `POST /alerts/rules`, and is governed only by its notification preference (`email_enabled`, **default `false`**). The in-app feed row is always created. |
| `split_to_confirm` | A stock split detected on a held position; its stop is paused until the split is confirmed (v0.16, ST-32/BLG-BE-231) | Written by `detect_position_splits()` when it records a **new** pending split (`create_pending_split_adjustment()` inserted a row), whichever path records it first: the nightly `POST /positions/nightly-stop-update`, `POST /alerts/evaluate` (split check before stop alerts), `GET /positions/analyze` and the risk-off update. Exactly one row per position and split date, ever (partial unique index `uq_notifications_split_to_confirm`, DS-45). **Not a rule type:** no `alert_rules` row, not accepted by `POST /alerts/rules`; governed only by its notification preference (`email_enabled`, **default `true`**: it reports a paused safety control, `strategy_rules.md` §9.1). The in-app feed row is always created; with the preference on, Telegram delivery starts at once on a background thread and an undelivered row is retried by the next `POST /alerts/evaluate`; with it off the row is written settled (`delivered = true`, `'Telegram off for this alert type'`). A failed write is logged and never undoes the split record; the nightly run (`POST /positions/nightly-stop-update`) writes the notice for any pending split that has none, which also covers splits recorded before v0.16. Title `"Split to confirm — {TICKER}"`; message `"{TICKER}: a {ratio_label} split effective {d MMM yyyy} was detected. The stop is paused until the split is confirmed on Positions."`; `context` = `{position_id, ticker, ratio_label, effective_date}` (`effective_date` ISO). |

Global response envelopes, error shape, and conventions are defined in **conventions.md** and apply unless explicitly stated otherwise.

---

## Endpoints

### Alert Rules

- [GET /alerts/rules](#get-alertsrules)
- [POST /alerts/rules](#post-alertsrules)
- [PATCH /alerts/rules/{rule_id}](#patch-alertsrulesrule_id)
- [DELETE /alerts/rules/{rule_id}](#delete-alertsrulesrule_id)

### Alert Evaluation

- [POST /alerts/evaluate](#post-alertsevaluate)

### Notifications

- [GET /notifications](#get-notifications)
- [PATCH /notifications/{id}](#patch-notificationsid)
- [POST /notifications/mark-all-read](#post-notificationsmark-all-read)

### Notification Preferences

- [GET /notifications/preferences](#get-notificationspreferences)
- [PATCH /notifications/preferences](#patch-notificationspreferences)

### Custom Price Alerts

- [GET /price-alerts](#get-price-alerts)
- [POST /price-alerts](#post-price-alerts)
- [DELETE /price-alerts/{id}](#delete-price-alertsid)

---

## Alert Rules

## GET /alerts/rules

**Purpose**

Return all alert rules for the portfolio. If no rules exist (first use), the backend seeds defaults for all four alert types before returning.

**Method & Path**

- `GET /alerts/rules`

**Idempotency**

- Safe to refresh (read-only).

#### Request

No parameters.

#### Response (200)

Response uses the standard success envelope from **conventions.md**.

##### `data` schema (array)

```json
[
  {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "type": "stop_loss_approach",
    "enabled": true,
    "threshold_percent": 5.0,
    "created_at": "2026-03-20T00:00:00Z",
    "updated_at": "2026-03-20T00:00:00Z"
  },
  {
    "id": "660e8400-e29b-41d4-a716-446655440001",
    "type": "grace_period_warning",
    "enabled": true,
    "threshold_percent": null,
    "created_at": "2026-03-20T00:00:00Z",
    "updated_at": "2026-03-20T00:00:00Z"
  }
]
```

##### Field definitions

| Field | Type | Nullable | Description |
|-------|------|----------|-------------|
| `id` | UUID | No | Alert rule identifier |
| `type` | string | No | One of: `stop_loss_approach`, `grace_period_warning`, `market_regime_change`, `daily_portfolio_summary` |
| `enabled` | boolean | No | Whether this rule is evaluated during `POST /alerts/evaluate` |
| `threshold_percent` | float | Yes | Only for `stop_loss_approach` — trigger when current stop is within this % of current price. `null` for all other types. Default: `5.0` |
| `created_at` | string (ISO 8601) | No | Rule creation timestamp |
| `updated_at` | string (ISO 8601) | No | Last update timestamp |

##### Default values (seeded on first use)

| Type | `enabled` | `threshold_percent` |
|------|-----------|---------------------|
| `stop_loss_approach` | `true` | `5.0` |
| `grace_period_warning` | `true` | `null` |
| `market_regime_change` | `true` | `null` |
| `daily_portfolio_summary` | `true` | `null` |

#### Error Responses

| HTTP Status | Condition |
|-------------|-----------|
| `500` | Internal server error |

**Error example (500):**

```json
{
  "status": "error",
  "message": "Internal server error"
}
```

---

## POST /alerts/rules

**Purpose**

Create an alert rule. Primarily used to restore a rule after deletion. Under normal operation, rules are seeded automatically by `GET /alerts/rules`. Returns `400` if a rule for the given type already exists (use `PATCH /alerts/rules/{rule_id}` to update).

**Method & Path**

- `POST /alerts/rules`

**Idempotency**

- Not idempotent by HTTP semantics (creates a resource), but double-submit-safe: a duplicate `POST` for a `type` that already exists returns `400` rather than creating a second rule for that type.

#### Request Body

```json
{
  "type": "stop_loss_approach",
  "enabled": true,
  "threshold_percent": 5.0
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `type` | string | Yes | Alert type. Must be one of the four valid type keys. |
| `enabled` | boolean | No | Default: `true` |
| `threshold_percent` | float | No | Required only for `stop_loss_approach`. Must be `> 0` and `≤ 100`. Ignored for other types. |

#### Validation rules

- `type` must be one of: `stop_loss_approach`, `grace_period_warning`, `market_regime_change`, `daily_portfolio_summary`
- A rule for the given `type` must not already exist for this portfolio
- `threshold_percent` must be `> 0` and `≤ 100` when provided
- `threshold_percent` is required when `type = stop_loss_approach`

#### Response (200)

```json
{
  "status": "ok",
  "data": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "type": "stop_loss_approach",
    "enabled": true,
    "threshold_percent": 5.0,
    "created_at": "2026-03-20T10:00:00Z",
    "updated_at": "2026-03-20T10:00:00Z"
  }
}
```

#### Error Responses

| HTTP Status | Condition |
|-------------|-----------|
| `400` | `type` missing or invalid |
| `400` | Rule for this `type` already exists |
| `400` | `threshold_percent` invalid or missing for `stop_loss_approach` |
| `500` | Internal server error |

---

## PATCH /alerts/rules/{rule_id}

**Purpose**

Update an alert rule. Supports partial update — include only the fields to change.

**Method & Path**

- `PATCH /alerts/rules/{rule_id}`

**Idempotency**

- Mutating. Partial update — repeating the same request body yields the same resulting rule state.

#### Path Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `rule_id` | UUID | Alert rule identifier |

#### Request Body

```json
{
  "enabled": false,
  "threshold_percent": 10.0
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `enabled` | boolean | No | Enable or disable this rule |
| `threshold_percent` | float | No | Only for `stop_loss_approach`. Must be `> 0` and `≤ 100` if provided. |

At least one field must be present.

#### Validation rules

- `rule_id` must exist
- `threshold_percent` must be `> 0` and `≤ 100` if provided
- `threshold_percent` is ignored (not an error) if the rule type is not `stop_loss_approach`

#### Response (200)

Returns the updated alert rule object (same shape as `GET /alerts/rules` items).

#### Error Responses

| HTTP Status | Condition |
|-------------|-----------|
| `400` | No updatable fields provided |
| `400` | `threshold_percent` out of valid range |
| `404` | `rule_id` not found |
| `500` | Internal server error |

---

## DELETE /alerts/rules/{rule_id}

**Purpose**

Delete an alert rule. The rule may be recreated via `POST /alerts/rules`.

**Method & Path**

- `DELETE /alerts/rules/{rule_id}`

#### Path Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `rule_id` | UUID | Alert rule identifier |

#### Response (200)

Uses the standard DELETE envelope from **conventions.md §12**:

```json
{
  "status": "ok",
  "data": {
    "deleted": true,
    "id": "550e8400-e29b-41d4-a716-446655440000"
  }
}
```

#### Error Responses

| HTTP Status | Condition |
|-------------|-----------|
| `404` | `rule_id` not found |
| `500` | Internal server error |

---

## Custom Price Alerts

User-defined, per-ticker threshold alerts (ST-02, BLG-FE-116, EPIC-02, v7.5). Unlike `/alerts/rules` (singleton-per-type, `alert_rules` table), a portfolio may have an arbitrary number of `price_alerts` rows, each scoped to any ticker (not limited to open positions or the watchlist). Evaluated as a step inside `POST /alerts/evaluate` — no separate trigger endpoint. Readiness baseline: `docs/specs/blg_fe_116_pre_implementation_readiness_pass.md`.

## GET /price-alerts

**Purpose**

Return all custom price alerts for the portfolio, most recently created first.

**Method & Path**

- `GET /price-alerts`

**Idempotency**

- Safe to refresh (read-only).

#### Request

No parameters.

#### Response (200)

```json
{
  "status": "ok",
  "data": [
    {
      "id": "770e8400-e29b-41d4-a716-446655440002",
      "ticker": "AAPL",
      "condition": "above",
      "threshold_price": 150.0,
      "active": true,
      "triggered_at": null,
      "created_at": "2026-07-17T10:00:00Z",
      "updated_at": "2026-07-17T10:00:00Z"
    }
  ]
}
```

##### Field definitions

| Field | Type | Nullable | Description |
|-------|------|----------|-------------|
| `id` | UUID | No | Price alert identifier |
| `ticker` | string | No | Any ticker accepted by the pricing utility — not constrained to open positions or watchlist |
| `condition` | string | No | `above` or `below` |
| `threshold_price` | float | No | Trigger price, `> 0` |
| `active` | boolean | No | `true` until triggered (single-fire) or explicitly deactivated |
| `triggered_at` | string (ISO 8601) | Yes | `null` until fired |
| `created_at` | string (ISO 8601) | No | Alert creation timestamp |
| `updated_at` | string (ISO 8601) | No | Last update timestamp |

#### Error Responses

| HTTP Status | Condition |
|-------------|-----------|
| `500` | Internal server error |

---

## POST /price-alerts

**Purpose**

Create a custom price alert.

**Method & Path**

- `POST /price-alerts`

**Idempotency**

- De-duplicated (ST-09, BLG-OPS-174, EPIC-02, v9.9): if an **active** alert already exists for this portfolio with the same `(ticker, condition, threshold_price)`, that existing alert is returned (same 200 shape, same `id`) instead of creating a second one. A past (inactive/triggered) alert with the same values does not block a new one. A concurrent double-submit is absorbed by the partial unique index `idx_price_alerts_active_unique` (`data_model.md` DS-28, ST-20, v9.11): the losing request returns the winner's alert. *(v0.14: this sentence said no DB-level constraint existed, which was stale from v9.11.)*
- `threshold_price` is compared and stored at 4 decimal places (`NUMERIC(10,4)`), rounded half away from zero, so submitting `100.12345` twice returns the same alert with `threshold_price` `100.1235` (ST-19, BLG-BE-170, EPIC-03, v9.15). Before v0.14, a threshold with 5+ decimal places never matched its stored row: the second submit returned `500`.

#### Request Body

```json
{
  "ticker": "AAPL",
  "condition": "above",
  "threshold_price": 150.0
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `ticker` | string | Yes | 1–10 alphanumeric characters (uppercased server-side); same validation as the Watchlist "Add Ticker" field. *(v0.20)* A ticker sent without `.L` that the app knows only as a London listing (ticker list or positions) is stored and returned with `.L`. A name listed in both markets is taken as the US one; send `.L` for the London one. The US-listed shares of a London company (for example BP's, in New York) cannot be chosen unless they are in the ticker list |
| `condition` | string | Yes | Must be `above` or `below` |
| `threshold_price` | float | Yes | In the listing's main currency: **pounds** for a London ticker (never pence), dollars for a US one *(units stated v0.20)*. Must be `> 0`; rounded to 4 dp before storage and comparison (v0.14) |

#### Validation rules

- `ticker` must match `^[A-Z0-9.]{1,10}$` (case-insensitive on input, uppercased before storage)
- `condition` must be `above` or `below`
- `threshold_price` must be `> 0`, both as submitted and after rounding to 4 dp (a value such as `0.00004` that rounds to `0`, or a non-finite value, returns `400`)
- The portfolio must have fewer than 50 active (`active = true`) price alerts — this cap bounds both abuse and the nightly evaluation job's runtime (readiness pass AC-03/AC-04)

#### Response (200)

```json
{
  "status": "ok",
  "data": {
    "id": "770e8400-e29b-41d4-a716-446655440002",
    "ticker": "AAPL",
    "condition": "above",
    "threshold_price": 150.0,
    "active": true,
    "triggered_at": null,
    "created_at": "2026-07-17T10:00:00Z",
    "updated_at": "2026-07-17T10:00:00Z"
  }
}
```

#### Error Responses

| HTTP Status | Condition |
|-------------|-----------|
| `400` | `ticker` missing or invalid format |
| `400` | `condition` missing or not one of `above`/`below` |
| `400` | `threshold_price` missing or not `> 0` |
| `400` | Active-alert cap (50) exceeded — message: `"You've reached the maximum number of active price alerts."` |
| `500` | Internal server error, including the rare case where the insert conflicts with an active alert that is gone by the time it is read back (`"Price alert conflicted with an active alert that could not be read back; retry the request."`; v0.14) |

---

## DELETE /price-alerts/{id}

**Purpose**

Delete a custom price alert (active or already-triggered).

**Method & Path**

- `DELETE /price-alerts/{id}`

**Idempotency**

- Idempotent in effect — a repeated call after the first successful delete returns `404` (already gone), same as any delete-by-id endpoint. See **conventions.md §12**.

#### Path Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `id` | UUID | Price alert identifier |

#### Response (200)

Uses the standard DELETE envelope from **conventions.md §12**:

```json
{
  "status": "ok",
  "data": {
    "deleted": true,
    "id": "770e8400-e29b-41d4-a716-446655440002"
  }
}
```

#### Error Responses

| HTTP Status | Condition |
|-------------|-----------|
| `404` | `id` not found |
| `500` | Internal server error |

---

### Evaluation & Notification Feed Integration

- `POST /alerts/evaluate` evaluates all `active = true` price alerts as an additional step (reuses the existing scheduled trigger — no second cron). For each: fetch current price via `utils.pricing.get_current_price(ticker, market)`, where `market` is `UK` for a stored ticker without `.L` that the app knows only as a London listing *(v0.20)*, compare against `threshold_price` per `condition`; on trigger, write a `notifications` row (`alert_type: 'custom_price_alert'`), set `active = false`, `triggered_at = now()`.
- Triggered custom price alerts appear in `GET /notifications` using the existing feed row shape — no new feed-row variant. Title format: `"Price Alert — {TICKER} {above/below} {threshold}"`.
- `GET /health/scheduler` surfaces evaluation status under the `custom_price_alerts` job key (`trigger_endpoints.custom_price_alerts = "co-invoked by POST /alerts/evaluate"`).
- §13 pre-check: **PASS** (readiness pass AC-05) — notification-only, no order placement or position mutation, advisory only.

---

## Alert Evaluation

## POST /alerts/evaluate

**Purpose**

Evaluate all enabled alert rules against the current portfolio state. For each triggered rule, a notification record is written and email delivery is enqueued as a FastAPI `BackgroundTask` (per ADR-003). The response is returned immediately — delivery happens after the response is sent.

Re-delivery: on each evaluation, if a prior notification has `delivered = false`, `delivery_attempts < 3`, and `read = false`, delivery is re-enqueued (v0.9 — a notification already read in the feed is never re-enqueued, BLG-BE-124).

**Method & Path**

- `POST /alerts/evaluate`

**Idempotency**

- Not idempotent. Each call may generate new notification records.
- `daily_portfolio_summary`: one notification per portfolio per calendar day (UTC). Duplicate evaluation on the same day does not create a second summary notification.

**Trigger evaluation rules**

| Type | Rule |
|------|------|
| `stop_loss_approach` | For each open position where `current_stop IS NOT NULL` and `current_price IS NOT NULL`: fire if `(current_price − current_stop) / current_price × 100 ≤ threshold_percent`. **Calendar-day deduplication:** one notification per position per alert type per UTC calendar day. If evaluation runs multiple times on the same day, only the first dispatch is sent; subsequent evaluations for the same (portfolio, type, ticker, date) are logged and skipped. |
| `grace_period_warning` | For each open position: fire if `holding_days >= settings.min_hold_days − 2` AND `holding_days < settings.min_hold_days`. With default `min_hold_days = 10`: fires at `holding_days` 8 and 9. *(v0.17, ST-25/BLG-BE-183)* The entry day is Day 1, as Positions numbers it: `grace_day = holding_days + 1`. Title `"Grace Period Warning — {TICKER}"`; message `"{TICKER}: grace period ends tomorrow (day 9 of 10)."` when `days_remaining` is 2 and `"{TICKER}: grace period ends today (day 10 of 10)."` when it is 1 (day numbers from `grace_day` and `GRACE_PERIOD_DAYS`; `notifications.md` v0.19 §Grace Period Warning Message). `context` = `{ticker, holding_days, min_hold_days, days_remaining, grace_day}`; `holding_days` stays the days since entry. **Calendar-day deduplication:** same (portfolio, type, ticker, date) key as `stop_loss_approach`. Duplicate dispatches are logged and skipped. |
| `market_regime_change` | Fire when a measured market (US or UK) moves from `risk_on` to `risk_off` (state change only, not sustained state). Each market is compared with its own last measured reading, held in process: its first reading after a start does not fire, and an unknown reading neither fires nor changes it, so the other market can still fire *(v0.19)*. |
| `daily_portfolio_summary` | Fire once per calendar day (UTC) per portfolio. Deduplication: check for existing `daily_portfolio_summary` notification with `created_at::date = CURRENT_DATE` before inserting. *(v0.18, ST-26/BLG-BE-184)* Numeric only, no narrative text. `context` (and `values_compared`) = `{open_positions, unrealised_pnl_gbp, pnl_change_gbp, pnl_change_since, near_stop_count, near_stop_threshold_pct, grace_ending_count}`, plus `stale_price_count` only when above 0. `unrealised_pnl_gbp` is the sum of `get_portfolio_summary().positions[].pnl` (GBP, 2 dp); `pnl_change_gbp` is `get_portfolio_summary().total_pnl` (deposit-adjusted) minus the `total_pnl` of the latest `portfolio_history` snapshot dated before today and no more than 7 days back, whose date is `pnl_change_since` (ISO); both money fields and `pnl_change_since` are `null` when that input is unavailable (no such snapshot, or the summary call fails; counts are still given). `near_stop_count` counts positions meeting the `stop_loss_approach` condition (same exclusions) at the rule row's `threshold_percent` whether or not the rule is enabled (`near_stop_threshold_pct`; 5.0 with no row); `grace_ending_count` counts positions on the grace warning's days (`holding_days` 8 or 9). Message: `"Daily summary for {Thu 17 Dec}: {4} open positions · unrealised P&L {+£1,234.56} · change since {Wed 16 Dec} {−£210.00} · {1} near its stop (within {5}%) · {1} grace period ending within 2 days."`; "0 open positions." alone when there are none; "change since last reading —" with no snapshot; " · {n} price(s) not updated today" appended when `stale_price_count` > 0 (`notifications.md` v0.19 §Daily Portfolio Summary Message). A same-day re-run writes no summary and records `values_compared` = `{open_positions}` only (no live price fetch). |
| `reflection_reminder` | (v0.8) For each `trade_history` row where the close timestamp (`created_at`, falling back to `exit_date`) is ≥ 48 h and ≤ 30 days ago and no `trade_reflections` row exists: insert one notification (`title` `"Reflection Reminder — {TICKER}"`, `context` `{trade_id, ticker, exit_date}`). **At most one per trade, ever** — skipped if any `reflection_reminder` notification (read or unread) already exists for the `trade_id`, and enforced by a partial unique index; never re-created after read, dismissal or completion. Delivery is enqueued only when the `reflection_reminder` preference is enabled (default off). With the preference off the row is created already settled (`delivered = true`, `delivery_error = 'email disabled'`), so turning the preference on later never re-sends earlier reminders (a later reminder is only delivered if it is created while the preference is on). Failures in this step are isolated (SAVEPOINT) and never abort the other evaluations. **(v0.9) NULL-portfolio trades never get a reminder:** this step is evaluated once per portfolio inside `POST /alerts/evaluate`'s per-portfolio loop, and its query filters `trade_history.portfolio_id = <this portfolio>`. A `trade_history` row with a `NULL` `portfolio_id` never matches that filter for any portfolio's run, so it is permanently excluded from reflection reminders — this is documented, expected behaviour (evaluation is portfolio-scoped by design), not a gap to be closed by this endpoint. **(v0.9) Rollback consistency:** if the evaluation step fails partway through its candidate loop, the whole step's inserts are rolled back via `SAVEPOINT`; the returned `reflection_reminders.notifications_created` / `delivery_tasks_enqueued` counts are reset to `0` in that case (not left at their pre-failure partial values), and delivery is never scheduled for a row whose insert was subsequently rolled back — delivery scheduling is deferred until after the `SAVEPOINT` is released. |

#### Request

No body required.

#### Response (200)

```json
{
  "status": "ok",
  "data": {
    "rules_evaluated": 4,
    "notifications_created": 2,
    "delivery_tasks_enqueued": 2,
    "redelivery_tasks_enqueued": 0,
    "reflection_reminders": {
      "candidates": 1,
      "notifications_created": 1,
      "delivery_tasks_enqueued": 0,
      "error": null
    }
  }
}
```

| Field | Type | Description |
|-------|------|-------------|
| `reflection_reminders` | object | (v0.8) Summary of the reflection-reminder step: `candidates` (trades eligible this run), `notifications_created`, `delivery_tasks_enqueued` (0 unless the preference is enabled), `error` (string, or `null`; non-null means the step failed in isolation and created nothing). Its counts are also included in the top-level `notifications_created` / `delivery_tasks_enqueued`. |
| `rules_evaluated` | integer | Number of enabled rules evaluated |
| `notifications_created` | integer | New notification records written this call |
| `delivery_tasks_enqueued` | integer | Background tasks enqueued for new notifications (where email is enabled in preferences) |
| `redelivery_tasks_enqueued` | integer | Background tasks enqueued for prior notifications where `delivered = false`, `delivery_attempts < 3`, and `read = false` (v0.9) |

#### Error Responses

| HTTP Status | Condition |
|-------------|-----------|
| `500` | Internal server error |

---

## Notifications

## GET /notifications

**Purpose**

Return the notification feed for the portfolio, newest first. Supports page-based pagination (50 items per page).

**Method & Path**

- `GET /notifications`

**Idempotency**

- Safe to refresh (read-only).

#### Query Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `page` | integer | No | `1` | Page number (1-indexed). |
| `since_days` | integer | No | none | Restrict to notifications created within the last N days. Applied before pagination. Added (v0.6, ST-02/EPIC-02/v7.7) so `weekly_digest.md`'s `Alerts Fired (7d)` / `Alerts Dismissed (7d)` values can deep-link here (`/notifications?since_days=7`). |
| `read` | boolean | No | none | Restrict to read-only (`true`) or unread-only (`false`) items. Applied before pagination. Added (v0.6, ST-02/EPIC-02/v7.7) for the `Alerts Dismissed (7d)` deep-link (`/notifications?since_days=7&read=true`). |

#### Validation rules

- `page` must be a positive integer if provided.
- `since_days` must be a positive integer if provided.

#### Response (200)

```json
{
  "status": "ok",
  "data": {
    "notifications": [
      {
        "id": "770e8400-e29b-41d4-a716-446655440000",
        "alert_type": "stop_loss_approach",
        "title": "Stop Loss Approach — AAPL",
        "message": "AAPL stop (210.00) is within 4.2% of current price (219.05). Consider reviewing your stop.",
        "read": false,
        "created_at": "2026-03-20T09:15:00Z",
        "delivery_status": "not_sent",
        "delivery_reason": "telegram_not_configured",
        "context": null
      },
      {
        "id": "880e8400-e29b-41d4-a716-446655440001",
        "alert_type": "custom_price_alert",
        "title": "Price Alert — TSLA above 250.00",
        "message": "TSLA crossed above your threshold of 250.00 (current: 251.30).",
        "read": false,
        "created_at": "2026-08-14T14:00:00Z",
        "delivery_status": "sent",
        "delivery_reason": null,
        "context": {
          "ticker": "TSLA",
          "condition": "above",
          "threshold_price": 250.0,
          "current_price": 251.3,
          "price_alert_id": "990e8400-e29b-41d4-a716-446655440002"
        }
      }
    ],
    "total": 3,
    "page": 1,
    "per_page": 50,
    "has_more": false
  }
}
```

##### Field definitions — `data`

| Field | Type | Description |
|-------|------|-------------|
| `notifications` | array | Notification items, newest first |
| `total` | integer | Total notification count for this portfolio |
| `page` | integer | Current page number |
| `per_page` | integer | Items per page (always `50`) |
| `has_more` | boolean | `true` if more pages exist beyond current page |

##### Field definitions — `notifications[]`

| Field | Type | Nullable | Description |
|-------|------|----------|-------------|
| `id` | UUID | No | Notification identifier |
| `alert_type` | string | No | `stop_loss_approach` \| `grace_period_warning` \| `market_regime_change` \| `daily_portfolio_summary` \| `custom_price_alert` \| `reflection_reminder` (v0.8, ST-04/BLG-FEAT-98; `context` = `{trade_id, ticker, exit_date}`) \| `split_to_confirm` (v0.16, ST-32/BLG-BE-231; `context` = `{position_id, ticker, ratio_label, effective_date}`) (doc-currency correction, ST-09 EPIC-02 v8.8 — `custom_price_alert` has existed since v0.5/ST-02/v7.5/BLG-FE-116 but was missed here) |
| `title` | string | No | Human-readable alert title (e.g. `"Stop Loss Approach — AAPL"`) |
| `message` | string | No | One-line description of the event |
| `read` | boolean | No | `false` for unread; `true` after mark-read |
| `created_at` | string (ISO 8601) | No | Timestamp the notification was created |
| `delivery_status` | string | No | *(v0.15 — ST-03, EPIC-01, v9.18, BLG-FE-318)* `sent` \| `not_requested` \| `pending` \| `not_sent`, derived server-side from the stored `delivered`, `delivery_attempts`, `delivery_error` and the alert type's preference — see §Delivery status derivation below. |
| `delivery_reason` | string | Yes | *(v0.15)* `telegram_not_configured` \| `delivery_failed` when `delivery_status` is `not_sent`; `null` otherwise. The stored `delivery_error` text is not returned. |
| `context` | object | Yes | *(v0.7 — ST-09, EPIC-02, v8.8, BLG-BE-84)* Alert-type-specific metadata, stored at creation time. Was already persisted but never exposed by this endpoint before this story. For `custom_price_alert`: `{ticker, condition, threshold_price, current_price, price_alert_id}` — `price_alert_id` is the triggering `price_alerts` row's id, used by the frontend's "create trade plan from this alert" path (`trade_plan_endpoints.md`'s `triggered_by_price_alert_id`). *(v0.18)* `grace_period_warning` and `daily_portfolio_summary` context keys: §Evaluation logic rows of `POST /alerts/evaluate`; `stop_loss_approach`: `{ticker, stop_price, current_price, proximity_percent}`. Other alert types' context is listed with their `alert_type` value above. |

##### Delivery status derivation (v0.15)

Design source: `docs/design/2026-11-18__release-v9.18/alert-delivery-truth/decision_record.md` §3.2, with two rulings by the API Contracts & Documentation Owner and Head of UX & Design (user, in session, 2026-11-19): the cause is exposed as `delivery_reason`, and pre-v9.18 rows stored `delivered = TRUE` with `'email not configured'` report `sent` (they are not rewritten). Evaluated top to bottom; first match wins:

| Stored state | `delivery_status` | `delivery_reason` |
|--------------|-------------------|-------------------|
| `delivery_error` is `'Telegram off for this alert type'` (or the pre-v9.18 `'email disabled'`) | `not_requested` | `null` |
| `delivered = true` | `sent` | `null` |
| `delivery_error = 'Telegram not configured'` | `not_sent` | `telegram_not_configured` |
| `delivery_attempts = 0` and the alert type's preference is off | `not_requested` | `null` |
| `delivery_attempts = 0` (preference on) | `pending` | `null` |
| `delivery_attempts ≥ 1` and no retry will run: `delivery_attempts ≥ 3`, or the row is read, or the preference is now off (re-delivery retries only unread rows of an enabled type) | `not_sent` | `delivery_failed` |
| otherwise (a retry is due) | `pending` | `null` |

A type with no preference row (`custom_price_alert`) counts as preference on, as in `POST /alerts/evaluate`. `PATCH /notifications/{id}` returns the same item shape, including both fields.

**Unconfigured Telegram (v0.15):** with `TELEGRAM_BOT_TOKEN` or `TELEGRAM_CHAT_ID` unset, delivery records `delivered = false`, `delivery_error = 'Telegram not configured'` and counts the attempt (was `delivered = true`, `'email not configured'`). Re-delivery retries it up to 3 times, each failing the same way.

#### Error Responses

| HTTP Status | Condition |
|-------------|-----------|
| `400` | `page` is not a positive integer |
| `400` | `since_days` is not a positive integer |
| `500` | Internal server error |

**Error example (400 — invalid `page`):**

```json
{
  "status": "error",
  "message": "page must be a positive integer"
}
```

---

## PATCH /notifications/{id}

**Purpose**

Mark a single notification as read. Sets `read = true`. Idempotent — calling again on an already-read notification returns success without error.

**Method & Path**

- `PATCH /notifications/{id}`

**Idempotency**

- Idempotent — calling again on an already-read notification returns success without error (see Purpose above).

#### Path Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `id` | UUID | Notification identifier |

#### Request

No body required.

#### Response (200)

Returns the updated notification object (same shape as items in `GET /notifications`):

```json
{
  "status": "ok",
  "data": {
    "id": "770e8400-e29b-41d4-a716-446655440000",
    "alert_type": "stop_loss_approach",
    "title": "Stop Loss Approach — AAPL",
    "message": "AAPL stop (210.00) is within 4.2% of current price (219.05). Consider reviewing your stop.",
    "read": true,
    "created_at": "2026-03-20T09:15:00Z"
  }
}
```

#### Error Responses

| HTTP Status | Condition |
|-------------|-----------|
| `404` | Notification `id` not found |
| `500` | Internal server error |

---

## POST /notifications/mark-all-read

**Purpose**

Mark all unread notifications as read. Idempotent — if all notifications are already read, returns success with `marked_read_count: 0`.

**Method & Path**

- `POST /notifications/mark-all-read`

#### Request

No body required.

#### Response (200)

```json
{
  "status": "ok",
  "data": {
    "marked_read_count": 12
  }
}
```

| Field | Type | Description |
|-------|------|-------------|
| `marked_read_count` | integer | Number of notifications updated from `read = false` to `read = true`. `0` if all were already read. |

#### Error Responses

| HTTP Status | Condition |
|-------------|-----------|
| `500` | Internal server error |

---

## Notification Preferences

## GET /notifications/preferences

**Purpose**

Return notification preferences for all six preference types (the four rule types plus `reflection_reminder`, v0.8, and `split_to_confirm`, v0.16). If any type has no row yet (first use, or a portfolio seeded before v0.8 or v0.16), the backend seeds the missing rows with their defaults — the four rule types and `split_to_confirm` enabled, `reflection_reminder` **disabled** — before returning.

**Method & Path**

- `GET /notifications/preferences`

**Idempotency**

- Safe to refresh (read-only).

#### Request

No parameters.

#### Response (200)

```json
{
  "status": "ok",
  "data": {
    "preferences": [
      {
        "alert_type": "stop_loss_approach",
        "email_enabled": true
      },
      {
        "alert_type": "grace_period_warning",
        "email_enabled": true
      },
      {
        "alert_type": "market_regime_change",
        "email_enabled": true
      },
      {
        "alert_type": "daily_portfolio_summary",
        "email_enabled": true
      },
      {
        "alert_type": "reflection_reminder",
        "email_enabled": false
      }
    ]
  }
}
```

##### Field definitions

| Field | Type | Description |
|-------|------|-------------|
| `preferences` | array | One entry per preference type. Always 6 items (v0.16; 5 from v0.8, 4 before). |
| `alert_type` | string | Alert type key |
| `email_enabled` | boolean | `true` = send email when this alert type triggers; `false` = suppress email. Governs delivery only — the in-app feed row is always created. `reflection_reminder` defaults to `false`; `split_to_confirm` defaults to `true` (v0.16). |

#### Error Responses

| HTTP Status | Condition |
|-------------|-----------|
| `500` | Internal server error |

---

## PATCH /notifications/preferences

**Purpose**

Update notification preferences for one or more alert types. Partial update — include only the types to change. Unspecified types are unaffected.

**Method & Path**

- `PATCH /notifications/preferences`

**Idempotency**

- Mutating. Partial update, per-key — repeating the same request body yields the same resulting preference state for the specified types; unspecified types are unaffected on every call.

#### Request Body

A JSON object where each key is an alert type and the value is a preferences update object:

```json
{
  "stop_loss_approach": { "email_enabled": false },
  "grace_period_warning": { "email_enabled": true }
}
```

#### Validation rules

- All keys must be valid preference type keys: the four rule types plus `reflection_reminder` (v0.8) and `split_to_confirm` (v0.16). (`POST /alerts/rules` still accepts only the four rule types.)
- At least one key must be present.
- `email_enabled` must be a boolean.

#### Response (200)

Returns the full updated preferences list (same shape as `GET /notifications/preferences`):

```json
{
  "status": "ok",
  "data": {
    "preferences": [
      { "alert_type": "stop_loss_approach", "email_enabled": false },
      { "alert_type": "grace_period_warning", "email_enabled": true },
      { "alert_type": "market_regime_change", "email_enabled": true },
      { "alert_type": "daily_portfolio_summary", "email_enabled": true },
      { "alert_type": "reflection_reminder", "email_enabled": false }
    ]
  }
}
```

#### Error Responses

| HTTP Status | Condition |
|-------------|-----------|
| `400` | No valid alert type keys provided |
| `400` | Unknown alert type key in request body |
| `400` | `email_enabled` is not a boolean |
| `500` | Internal server error |

---

## GET /alerts/history

Return alert evaluation history — the audit log of every rule evaluated by `POST /alerts/evaluate`.

**Query parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `last_n_days` | integer | No | Return evaluations from the last N calendar days. Default: 30. |
| `last_n_records` | integer | No | Return the last N records regardless of date. Takes precedence over `last_n_days` when both supplied. |

**Response (200):**

```json
{
  "status": "ok",
  "data": {
    "evaluations": [
      {
        "id": "uuid",
        "evaluation_timestamp": "2026-03-23T21:00:00Z",
        "rule_type": "stop_loss_approach",
        "symbol": "AAPL",
        "triggered": true,
        "notification_sent": true,
        "values_compared": {
          "stop_price": 42.10,
          "current_price": 43.50,
          "gap_pct": 3.3,
          "threshold_pct": 5.0
        }
      }
    ],
    "total": 47
  }
}
```

**Field descriptions:**

| Field | Type | Notes |
|-------|------|-------|
| `id` | UUID | Evaluation record ID |
| `evaluation_timestamp` | ISO 8601 | UTC timestamp of the evaluation |
| `rule_type` | string | One of the four alert type keys |
| `symbol` | string \| null | Position ticker for position-specific rules; `null` for `market_regime_change` and `daily_portfolio_summary` |
| `triggered` | boolean | Whether a new notification was created in this evaluation |
| `notification_sent` | boolean | Whether delivery was enqueued (false if triggered=false, or preference disabled, or calendar-day dedup applied) |
| `values_compared` | object | Key-value map of comparison values used in the evaluation. Schema varies by rule type (see below). |

**`values_compared` by rule type:**

| Rule type | Keys |
|-----------|------|
| `stop_loss_approach` | `stop_price`, `current_price`, `gap_pct`, `threshold_pct` |
| `grace_period_warning` | `holding_days`, `min_hold_days`, `days_remaining`, `grace_day` *(v0.17, ST-25: `holding_days + 1`; absent on rows written before v0.17)* |
| `market_regime_change` | `spy_risk_on`, `ftse_risk_on` (present only when triggered) |
| `daily_portfolio_summary` | `open_positions`; *(v0.18, ST-26)* when a summary is written also `unrealised_pnl_gbp`, `pnl_change_gbp`, `pnl_change_since`, `near_stop_count`, `near_stop_threshold_pct`, `grace_ending_count`, and `stale_price_count` when above 0 (see §Evaluation logic) |

**Error responses:**

| HTTP Status | Condition |
|-------------|-----------|
| `500` | Internal server error |

---

## Data Model Cross-Reference

All tables defined below are specified in full in `docs/specs/data_model.md §8`.

| Table | Purpose |
|-------|---------|
| `alert_rules` | Per-type rule configuration (enabled, threshold) |
| `notifications` | Triggered alert instances with delivery tracking |
| `notification_preferences` | Per-type email delivery preferences |
| `alert_evaluations` | Audit log of every rule evaluation (v0.3) |
| `price_alerts` | User-defined, per-ticker threshold alerts (v0.5, ST-02/BLG-FE-116) |

`notifications` and `notification_preferences` `alert_type` CHECK constraints, and a partial unique index enforcing one `reflection_reminder` per `trade_id`, were extended at v0.8 (DS-19, `data_model.md` v2.37), and again at v0.16 for `split_to_confirm`, with a partial unique index enforcing one `split_to_confirm` per position and split date (DS-45, `data_model.md` v2.75). The reflection-reminder step also reads `trade_history` and `trade_reflections`, and `POST /trades/{id}/reflection` (`trades` contract) marks that trade's unread reminder read as a side effect.

Delivery tracking columns on `notifications` (`delivered`, `delivery_attempted_at`, `delivery_attempts`, `delivery_error`) implement the retry model specified in ADR-003.

---

## Known Deviations

### DEV-ST04-01 — Notification delivery channel: Telegram instead of email

- **Description:** Notification delivery is implemented via Telegram Bot API. The spec and ADR-003 specify email delivery (Gmail SMTP). Email delivery is not active on Render free tier due to SMTP blocking (Gmail) and paid domain requirement (Brevo).
- **Canonical requirement:** `POST /alerts/evaluate` triggers email delivery via SMTP when a rule fires.
- **Priority:** P2
- **Target resolution release:** v2.2 (pending paid infrastructure)
- **Owner:** Head of Engineering + Infrastructure & Operations Owner
- **Backlog reference:** BLG-OPS-04 — Alert evaluation scheduling: trigger mechanism and rule behaviour design
- **Acceptance record:** Product Owner 2026-03-20; Director of Quality 2026-03-20. Core delivery behaviour confirmed on staging. Channel deviation accepted given Render free-tier constraint.

---

## Changelog

| Version | Date | Change |
|---------|------|--------|
| 0.20 | 2027-01-02 | ST-49 (v9.23, EPIC-04, BLG-BE-217): a price alert ticker sent without `.L` that the app knows only as a London listing is stored with `.L` and priced from London; before, it was priced as a US ticker. An alert already stored without `.L` is priced from London too, its notification names the `.L` ticker, and saving it again returns it instead of adding a second. `threshold_price` units stated: pounds for London, dollars for US. No request or response shape change, so no `openapi.yaml` change. |
| 0.19 | 2026-12-29 | ST-45 (v9.22, EPIC-03, BLG-BE-197): `POST /alerts/evaluate` raises `market_regime_change` when either measured market turns risk-off, compared with its own last reading. Before, nothing was raised while one market was unknown, or for the second market to turn. The message names the market that turned. No field changed. |
| 0.18 | 2026-12-22 | ST-26 (v9.20, EPIC-05, BLG-BE-184): the `daily_portfolio_summary` notification and evaluation carry five numeric figures (open positions, unrealised P&L GBP, change since the latest earlier snapshot within 7 days, near-stop count at the rule threshold, grace-ending count), plus a stale-price count when above 0; new message per `notifications.md` v0.19. Product Owner decision 2026-12-17 on the day's change. Opportunistic in-file fix: `GET /notifications` `context` no longer says no context is written for other types (stop, grace and summary rows have carried it since before v0.7). No new endpoint. |
| 0.17 | 2026-12-22 | ST-25 (v9.20, EPIC-05, BLG-BE-183): the `grace_period_warning` message numbers the entry day as Day 1, as Positions and the grace view ("{TICKER}: grace period ends tomorrow (day 9 of 10)." / "… ends today (day 10 of 10)."). `context` and `values_compared` gain `grace_day` (`holding_days + 1`). Firing rule unchanged. Design source: `docs/design/2026-12-17__release-v9.20/notification-content/decision_record.md` §2. No new endpoint. |
| 0.16 | 2026-12-14 | ST-32 (v9.19, EPIC-05, BLG-BE-231): Added the `split_to_confirm` alert type — a preference type with no rule, written by `detect_position_splits()` once per newly recorded pending split (all four detection paths), Telegram default **on**. `GET/PATCH /notifications/preferences` cover six types and backfill the new row (on) for already-seeded portfolios. `GET /notifications` `alert_type` gains `split_to_confirm` (`context` = `{position_id, ticker, ratio_label, effective_date}`). DS-45. Date in the message per the Head of UX & Design ruling 2026-12-14 (`d MMM yyyy`, as Positions). Design source: `docs/design/2026-12-10__release-v9.19/position-cues/decision_record.md` §3.1–§3.2. No new endpoint. |
| 0.15 | 2026-11-19 | ST-03 (v9.18, EPIC-01, BLG-FE-318): `GET /notifications` items gain derived `delivery_status` (`sent \| not_requested \| pending \| not_sent`) and `delivery_reason` (`telegram_not_configured \| delivery_failed \| null`); §Delivery status derivation added; `PATCH /notifications/{id}` returns them too; the re-delivery cap is one constant (3). Unconfigured Telegram is recorded `delivered = false`, `'Telegram not configured'` (was `true`, `'email not configured'`); the reflection reminder's preference-off error is `'Telegram off for this alert type'` (was `'email disabled'`). "Email" wording replaced by Telegram (field `email_enabled` unchanged). Design source: `docs/design/2026-11-18__release-v9.18/alert-delivery-truth/decision_record.md` §2–§3; `delivery_reason` and the legacy-row rule ruled 2026-11-19 (API Contracts & Documentation Owner, Head of UX & Design — the user, in session). |
| 0.14 | 2026-11-04 | ST-19 (v9.15, EPIC-03, BLG-BE-170): `POST /price-alerts` rounds `threshold_price` to 4 dp (half away from zero) before the de-dup SELECT, the insert and the unique-violation fallback SELECT, so a 5+ dp threshold resubmit returns the existing alert instead of `500`. If the fallback still finds no row, a clear error is raised rather than serialising `None`. A threshold that rounds to 0, or is not finite (NaN/infinity), returns `400`. Also corrected the Idempotency note, which still said no DB-level unique constraint existed (DS-28 added one at v9.11). No request or response shape change, so no `openapi.yaml` change. |
| 0.10 | 2026-09-24 | ST-10 (v9.7, EPIC-03, BLG-BE-124): Generic alert re-delivery (`POST /alerts/evaluate`) now also requires `read = false`, in addition to the existing `delivered = false` and `delivery_attempts < 3` — a notification the operator has already read in the feed is never re-enqueued for delivery just because its earlier delivery attempt failed. Unread, undelivered notifications are still retried up to 3 times (unchanged). No new endpoint. |
| 0.9 | 2026-09-24 | ST-09 (v9.7, EPIC-03, BLG-BE-123): Documented that `reflection_reminder` evaluation is portfolio-scoped, so a `trade_history` row with a `NULL` `portfolio_id` is permanently excluded from reflection reminders (expected behaviour, not a gap). Documented the `_evaluate_reflection_reminders` rollback-consistency fix: on a mid-loop failure the step's `SAVEPOINT` rollback now leaves `notifications_created`/`delivery_tasks_enqueued` reset to `0` (previously left at pre-failure partial counts), and delivery scheduling (`enqueue_delivery`) is deferred until after the `SAVEPOINT` releases so nothing is scheduled for a row that is subsequently rolled back. No new endpoint. |
| 0.8 | 2026-09-21 | ST-04 (v9.6, EPIC-01, BLG-FEAT-98): Added the `reflection_reminder` alert type — a preference type with no rule (not accepted by `POST /alerts/rules`), evaluated as an additional step of `POST /alerts/evaluate` (48 h after a closed trade with no saved reflection; at most one per trade, ever; feed row always created, delivery only when the preference is enabled, default off). `GET/PATCH /notifications/preferences` now cover five types and backfill the new row for already-seeded portfolios. `POST /alerts/evaluate` response gains `reflection_reminders`. `GET /notifications` `alert_type` gains `reflection_reminder` (`context` = `{trade_id, ticker, exit_date}`). No new endpoint. Opportunistic in-file fix: backfilled the missing v0.7 row below. |
| 0.7 | 2026-08-14 | ST-09 (v8.8, EPIC-02, BLG-BE-84): `GET /notifications` now exposes `context`; `alert_type` description corrected to include `custom_price_alert` (missed since v0.5). (Row backfilled at v0.8 from this file's prior header text; the header had read v0.7 with no changelog row.) |
| 0.6 | 2026-07-23 | ST-02 (v7.7, EPIC-02, BLG-FE-114): Added optional `since_days` / `read` query params to `GET /notifications` so `weekly_digest.md`'s `Alerts Fired (7d)` / `Alerts Dismissed (7d)` values can deep-link into the filtered Notification Feed. Both applied before pagination; absent params preserve prior unfiltered behaviour. |
| 0.5 | 2026-07-17 | ST-02 (v7.5, EPIC-02, BLG-FE-116): Added `## Custom Price Alerts` domain — `GET/POST /price-alerts`, `DELETE /price-alerts/{id}`. New `price_alerts` table (many-rows-per-portfolio, distinct from singleton `alert_rules`). Evaluation folded into the existing `POST /alerts/evaluate` step (no new cron). `GET /health/scheduler` surfaces a `custom_price_alerts` job key. Readiness baseline: `docs/specs/blg_fe_116_pre_implementation_readiness_pass.md`. |
| 0.4 | 2026-04-01 | ST-02 (v2.4): Trigger evaluation rules table updated — deduplication behaviour documented for all four alert types. `stop_loss_approach` and `grace_period_warning` dedup logging added (log and skip on second evaluation same UTC day). Calendar-day dedup key: (portfolio, type, ticker, date). |
| 0.3 | 2026-03-23 | ST-05 (v2.2): Added `## GET /alerts/history` endpoint. Added `alert_evaluations` table to Data Model Cross-Reference. `POST /alerts/evaluate` now persists one evaluation record per rule/position evaluated (calendar-day dedup applied to stop_loss_approach and grace_period_warning). |
| 0.2 | 2026-03-21 | Post-ship closure: Known Deviations section added. DEV-ST04-01 (Telegram delivery) filed per post_ship_closure STEP 5 — deviation compliance. |
| 0.1 | 2026-03-20 | Initial version. Full endpoint spec for EPIC-02 Alerts & Notifications. ST-02 — v2.1 release planning cycle 2026-03-18__release-v2.1. Architecture: FastAPI BackgroundTasks per ADR-003. HoST sign-off 2026-03-20: 4 review findings addressed (router ordering, grace period formula, proximity formula, table naming note). |
