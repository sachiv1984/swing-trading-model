# red_flag_journal.md

**Owner:** API Contracts & Documentation Owner
**Class:** Canonical Specification (Class 1)
**Status:** Canonical
**Version:** 1.3.0
**Last Updated:** 2026-12-24 (ST-44/ST-46, EPIC-05, v9.21, BLG-BE-186/BLG-BE-189 — plan overrides gain `plan_id` and, once linked, `position_id`; one `checklist_skipped` event per plan); prior — 2026-11-26 (ST-12, EPIC-02, v9.18, BLG-UX-19 — `checklist_skipped` counts judgement items only; items saved with `"auto": true` are not counted); prior — 2026-10-16 (ST-04, EPIC-01, v9.13, BLG-BE-182 — `checklist_skipped` written on incomplete-checklist plan saves; unwritten types marked); prior history retained — see prior entries in version control
**Shipped:** v3.9 — ST-07, EPIC-03, cycle 2026-05-21__release-v3.9
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md

## Overview

This document defines the **Red Flag Journal** endpoint — the Arc 5 Strategy Integrity audit log for strategy deviation events (SI-03).

The Red Flag Journal is a display-only audit log. It records instances where the operator acknowledged a pre-entry validation override, dismissed a strategy checklist, or dismissed a stop/drawdown prompt. No automated decisions are derived from journal entries.

**§13 compliance:** This endpoint is display-only. It does not produce recommendations, trigger alerts, or gate any action. Its sole purpose is retrospective review of operator overrides.

**Decision record:** `docs/product/decisions/` (SI-03 §13 review, v3.9)

**Backend implementation:** `backend/routers/red_flag_journal.py`

Global response envelopes, error shape, and defaults are defined in **conventions.md** and apply unless explicitly stated otherwise.

---

## Endpoints

- [GET /portfolio/red-flag-journal](#get-portfoliored-flag-journal)

---

## GET /portfolio/red-flag-journal

**Purpose**

Returns a paginated log of strategy deviation events. Events are written when the operator:
- Acknowledges a pre-entry validation override (rule status `fail` or `warn`) via the SI-01 advisory panel
- Saves a trade plan with a non-empty, incomplete entry checklist (`checklist_skipped`, v1.1.0). *(v1.2.0, ST-12, `ESC-EXEC-20261126-01`)* Only judgement items count: an item saved with `"auto": true` (the Trade Plan's system statuses "Position size checks" and "Stop level defined", `trade_plan.md` v1.30 §6.5) is left out of both `unchecked_items` and `total_items`, so the event fires only when "Strategy signal confirmed" or "Pre-trade research reviewed" is unticked. A size-check warning or fail is recorded as `pre_entry_override` when acknowledged. Items with no `auto` key (plans saved before v9.18) count, except the two system ids `heat_limit_checked` and `stop_defined`, which never count (one rule with the rules-followed evidence, `backend/utils/checklist.py`; ST-13 review).
- Dismisses a stop loss prompt (`stop_prompt_dismissed`) — **not yet recorded**: no writer exists
- Dismisses a drawdown prompt (`drawdown_prompt_dismissed`) — **not yet recorded**: no writer exists

Only `pre_entry_override` and `checklist_skipped` are written today. `tests/test_red_flag_checklist_skipped.py` checks that every declared type has a writer or a dated allow-list entry, and that the frontend's `RECORDED_EVENT_TYPES` matches the written set.

**Method & Path**

- `GET /portfolio/red-flag-journal`

**Idempotency**

- Safe and idempotent. Read-only. Each call returns the current state of the journal filtered by the supplied parameters.

### Request

#### Query Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| page | integer | No | 1 | Page number (min: 1) |
| page_size | integer | No | 20 | Items per page (min: 1, max: 100) |
| event_type | string | No | — | Filter by event type. See Event Types. |
| ticker | string | No | — | Filter by ticker symbol (case-insensitive) |
| since | string | No | — | ISO 8601 date/datetime — return events created on or after this value |

#### Event Types

| Value | Trigger |
|-------|---------|
| `pre_entry_override` | Operator acknowledged a `fail` or `warn` result from the SI-01 pre-entry validation panel |
| `checklist_skipped` | A trade plan was created or updated with its entry checklist saved non-empty and incomplete (at most one event per plan, v1.3.0) |
| `stop_prompt_dismissed` | Operator dismissed a stop loss advisory prompt. Not yet recorded |
| `drawdown_prompt_dismissed` | Operator dismissed a drawdown advisory prompt. Not yet recorded |

### Response (200 OK)

```json
{
  "status": "ok",
  "data": {
    "total": 12,
    "page": 1,
    "page_size": 20,
    "items": [
      {
        "id": "550e8400-e29b-41d4-a716-446655440000",
        "event_type": "pre_entry_override",
        "ticker": "AAPL",
        "position_id": null,
        "context": { "source": "trade_plan", "override_acknowledged": true },
        "created_at": "2026-05-22T10:30:00+00:00"
      }
    ]
  }
}
```

### Response Fields — `data`

| Field | Type | Description |
|-------|------|-------------|
| total | integer | Total matching events across all pages |
| page | integer | Current page number |
| page_size | integer | Number of items per page |
| items | array | Array of event records (see below) |

### Response Fields — `items[]`

| Field | Type | Nullable | Description |
|-------|------|----------|-------------|
| id | UUID string | No | Unique event ID |
| event_type | string | No | Event type — see Event Types table |
| ticker | string | No | Ticker symbol (stored and returned uppercase) |
| position_id | UUID string | Yes | Linked open position ID at time of event, if available |
| context | object | Yes | JSON snapshot of relevant context at event time (varies by event_type) |
| created_at | ISO 8601 string | No | Event timestamp with timezone offset |

#### `context` field structure by event type

The `context` field is a free-form JSONB object. Common fields by event type:

| event_type | Typical context fields |
|------------|----------------------|
| `pre_entry_override` | `source` (`"trade_plan"` or `"trade_entry"`), `override_acknowledged: true`; from a trade plan also `plan_id` (v1.3.0; absent on older entries) |
| `checklist_skipped` | `source: "trade_plan"`, `plan_id`, `unchecked_items` (integer), `total_items` (integer) |
| `stop_prompt_dismissed` | `source`, `position_id` |
| `drawdown_prompt_dismissed` | `source`, `drawdown_pct` (if available) |

Context is informational; callers must not depend on specific context fields for logic.

### Errors

| Code | Condition |
|------|-----------|
| 500 | Database error — detail string provided in response body |

### Notes

- Events are returned in reverse chronological order (`created_at DESC`).
- An empty `items` array is a valid response when no events match the filter.
- `position_id` may be null when the event was not associated with an open position (e.g. pre-entry override before position entry). A plan's override gains it when the plan is linked (v1.3.0); entries from before v9.21 name no plan, so they stay null.
- The `since` filter is inclusive — events with `created_at == since` are included.
- Ticker filtering is case-insensitive — `aapl` and `AAPL` return the same results.

### Write Path (Internal)

The `create_red_flag_event` function in `backend/database.py` is the only authorised write path. It is invoked by SI-01 (pre-entry override acknowledgement, `trade_plans.py::_maybe_write_override_event`) and by `POST /trade-plans` and `PUT /trade-plans/{id}` when the saved checklist is incomplete (`trade_plans.py::_maybe_write_checklist_skipped_event`, v1.1.0). An update that does not include `checklist_items` writes nothing. *(v1.3.0)* A plan has at most one `checklist_skipped` event however often it is saved: a later save returns the first event, whose counts stay as first recorded, and adds the position to it if the plan has been linked since. When a plan is linked to a position, `database.link_override_events_to_position` puts that position on the plan's `pre_entry_override` events, unless the plan no longer acknowledges the override (`data_model.md` DS-51); a failure there is recorded as a failed event write and does not fail the save. Both writes are non-blocking: the plan is saved even if the event write fails. This endpoint has no write surface; it is GET-only.

---

## Data Model

The Red Flag Journal is backed by the `red_flag_events` table:

```sql
CREATE TABLE red_flag_events (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    event_type TEXT NOT NULL,
    ticker TEXT NOT NULL,
    position_id UUID,
    context JSONB,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);
```

Indexes: `event_type`, `UPPER(ticker)`, `created_at DESC`.

---

## Change Log

| Version | Date | Change |
|---------|------|--------|
| 1.3.0 | 2026-12-24 | ST-44 (BLG-BE-186, EPIC-05, v9.21): a trade plan's `pre_entry_override` context gains `plan_id`, and the event gains `position_id` when the plan is linked. ST-46 (BLG-BE-189; ruling `DEL-20261224-01`): at most one `checklist_skipped` event per plan, keeping its first counts; it was one per save. No endpoint or schema change |
| 1.2.0 | 2026-11-26 | ST-12 (BLG-UX-19, EPIC-02, v9.18): `checklist_skipped` counts only items without `"auto": true` (judgement items), per `ESC-EXEC-20261126-01` (Product Owner and Head of UX & Design, 2026-11-26). Tests: `tests/test_red_flag_checklist_skipped.py`. No endpoint change. |
| 1.1.0 | 2026-10-16 | ST-04 (BLG-BE-182, EPIC-01, v9.13): `checklist_skipped` is now written, once per trade-plan create or update that saves a non-empty, incomplete checklist; context `source`, `plan_id`, `unchecked_items`, `total_items`. `stop_prompt_dismissed` and `drawdown_prompt_dismissed` are marked not yet recorded. No endpoint change. |
| 1.0.0 | 2026-05-22 | Initial contract authored — spec debt closure for SI-03 (shipped v3.9). Content extracted from portfolio_endpoints.md §GET /portfolio/red-flag-journal and expanded with data model, context field notes, and write path documentation. BLG-SPEC-33. Authority: API Contracts & Documentation Owner (OA-02, 2026-05-22__scheduled). |
