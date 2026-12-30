**Owner:** Infrastructure & Operations Owner; API Contracts & Documentation Owner
**Class:** Canonical (Class 1)
**Status:** Canonical
**Version:** 1.7
**Last Updated:** 2026-12-30 (ST-75, EPIC-05, v9.22, BLG-OPS-247 — POST /ops/purge-audit-logs also deletes AI output samples after 90 days); prior — 2026-12-29 (ST-43, EPIC-03, v9.22, BLG-TECH-32 — GET /ops/alpaca-call-report counts the attributed `alpaca_data` rows); prior — 2026-11-13 (ST-15, EPIC-06, v9.17, BLG-OPS-217 — GET /ops/api-call-attribution: a 404 from `fc.yahoo.com`, yfinance's cookie request, is counted as a success); prior history retained — see prior entries in version control
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md

---

# Ops / Cost Monitoring Endpoints — API Contract

This document specifies operations and cost-monitoring endpoints for the Momentum Trading Assistant — external API call-count instrumentation and reporting, distinct from `ai_endpoints.md`'s Claude spend-tracking endpoints (which track per-call cost/tokens, not call volume).

All endpoints in this document are read-only aggregates over `api_call_log` (`backend/database.py`) — no side effects, no writes triggered by a GET request.

---

## Table of Contents

- [GET /ops/alpaca-call-report](#get-opsalpaca-call-report)
- [GET /ops/research-session-report](#get-opsresearch-session-report)
- [GET /ops/api-call-attribution](#get-opsapi-call-attribution)
- [POST /ops/purge-audit-logs](#post-opspurge-audit-logs)

---

## GET /ops/alpaca-call-report

Returns Alpaca Data API call counts for the requested window (today, or the last 7 days), aggregated from `api_call_log`.

Added for ST-11 (BLG-OPS-17, EPIC-03, v9.3) — the reference instrumentation pattern for external-API call-count tracking, reused by `GET /ops/research-session-report` below (RISK-03). Counts the `api_call_log` rows with `service = "alpaca_data"`, one per HTTP request to the Alpaca Data API including retries, written by `backend/utils/api_attribution.py` (news calls are `alpaca_news` and not counted here). **Cut-over (v1.6, v9.22, 2026-12-29):** until then the report counted separate rows with `service = "alpaca"`, one per `get_ohlcv_bars()` call whatever its retries. Those rows are no longer written; older ones stay in the table until the 90-day purge. `alpaca_data` rows go back to v9.13 (2026-10-27), so the daily and weekly windows have no gap.

**§13 Status:** N/A — no AI output; a call-count aggregate.

### Request

```
GET /ops/alpaca-call-report?window=daily
```

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `window` | string | No | `daily` (default, today UTC) or `weekly` (last 7 days). Any other value returns 422 (FastAPI `pattern` validation). |

### Response — 200 OK

```json
{
  "status": "ok",
  "data": {
    "service": "alpaca",
    "window": "daily",
    "total_calls": 42,
    "success_count": 40,
    "failure_count": 2
  }
}
```

| Field | Type | Description |
|-------|------|--------------|
| `service` | string | Always `"alpaca"` for this endpoint. |
| `window` | string | Echoes the requested window. |
| `total_calls` | integer | HTTP requests in the window, retries included. |
| `success_count` | integer | Requests answered with a status below 400. |
| `failure_count` | integer | Requests answered with 400 or above, or not answered. |

### Error responses

| Status | Condition |
|--------|-----------|
| 422 | `window` is not `daily` or `weekly`. |
| 500 | Internal failure — returns zeroed counts rather than propagating the error (matches `get_monthly_claude_cost`'s existing fail-safe convention in `ai_endpoints.md`), so this endpoint does not return a 500 body under normal operation. |

---

## GET /ops/research-session-report

Returns per-session external-call counts for `GET /research/{ticker}` over the last 7 days, with a computed baseline (mean calls/session) and sessions flagged as anomalous when their call count exceeds a configurable multiplier (default 2×) of that baseline.

Added for ST-12 (BLG-OPS-20, EPIC-03, v9.3). Reuses ST-11's `api_call_log` instrumentation (RISK-03) rather than a separate logging mechanism — one `session_id` (a UUID) is generated per cache-miss `GET /research/{ticker}` request, and each of that request's 4 external-source calls (`_get_price_data`, `_get_market_cap`, `_get_news`, `_get_earnings` — the endpoint's genuinely external calls; `_get_regime`, `_get_signal`, `_get_sector`, `_get_screener` are internal/DB-backed and not logged here) is tagged with that session_id. A cache-hit request makes no external calls and is not logged.

**§13 Status:** N/A — no AI output; a call-count/anomaly-detection aggregate.

### Request

```
GET /ops/research-session-report
```

No parameters.

### Response — 200 OK

```json
{
  "status": "ok",
  "data": {
    "service": "research",
    "period_days": 7,
    "session_count": 12,
    "baseline_calls_per_session": 3.8,
    "anomaly_multiplier": 2.0,
    "sessions": [
      {"session_id": "a1b2c3d4-...", "call_count": 4, "anomalous": false},
      {"session_id": "e5f6a7b8-...", "call_count": 9, "anomalous": true}
    ]
  }
}
```

| Field | Type | Description |
|-------|------|--------------|
| `service` | string | Always `"research"` for this endpoint. |
| `period_days` | integer | Always `7` — the fixed lookback window. |
| `session_count` | integer | Number of distinct research request sessions in the window. |
| `baseline_calls_per_session` | float | Mean `call_count` across all sessions in the window. `0.0` if no sessions. |
| `anomaly_multiplier` | float | The threshold multiplier applied (`ANOMALY_MULTIPLIER` in `backend/routers/cost_monitoring.py`, default `2.0`, matching this story's ">2x baseline" acceptance criterion). |
| `sessions` | array | One entry per session, ordered by `call_count` descending. |
| `sessions[].session_id` | string | The UUID generated for that research request. |
| `sessions[].call_count` | integer | External calls logged for that session (max 4, per the 4 external-source helpers). |
| `sessions[].anomalous` | boolean | `true` when `call_count > baseline_calls_per_session × anomaly_multiplier` (always `false` when the baseline is `0`). |

### Error responses

| Status | Condition |
|--------|-----------|
| 500 | Internal failure — returns an empty `sessions` array and zeroed baseline rather than propagating the error, so this endpoint does not return a 500 body under normal operation. |

### Implementation constraints

- Read-only endpoint: no writes to any table.
- 7-day fixed lookback (not currently configurable via query parameter).
- A session with 0 external calls (all 4 helpers unexpectedly skipped) never appears — only sessions with at least 1 logged call are counted, since `session_id IS NOT NULL` is required by the underlying query and a session_id is only ever logged alongside a call.

---

## GET /ops/api-call-attribution

Returns calls to market-data providers over the requested window, grouped by the feature that triggered them and by provider, with an estimated cost and the top 3 features.

Added for ST-31 (BLG-OPS-19, EPIC-05, v9.13).

**How calls are counted.** `backend/utils/api_attribution.py` wraps `requests.Session.request` and curl_cffi's `Session.request` (yfinance's transport), so every HTTP request to a provider host is counted, whichever code made it. Each HTTP attempt is one call, so internal retries count. A call fails on an exception or an HTTP status of 400 or above, except a status that is the provider's normal answer (`api_attribution.EXPECTED_STATUSES`): a 404 from `fc.yahoo.com`, which answers yfinance's cookie request with 404 while setting the cookie (v1.5, ST-15, BLG-OPS-217). Before v1.5 every such cookie request was counted as a failed Yahoo call. Calls are written to `api_call_log` (DS-36) in batches at the end of each request, at the end of each screener run, and every 100 calls. Hosts and service names:

| Service | Host |
|---------|------|
| `alpaca_data` | `data.alpaca.markets` (bars and quotes) |
| `alpaca_news` | `data.alpaca.markets`, paths under `/v1beta1/news` |
| `alpaca_paper` | `paper-api.alpaca.markets` |
| `alpaca_trading` | `api.alpaca.markets` |
| `yahoo` | `query1.finance.yahoo.com`, `query2.finance.yahoo.com`, `finance.yahoo.com`, `fc.yahoo.com`, `guce.yahoo.com` |
| `twelve_data` | `api.twelvedata.com` |
| `stooq` | `stooq.com` |

Other hosts (Anthropic, Telegram, Supabase, Render) are not counted here; Anthropic calls are already attributed per endpoint in `claude_audit_log`. These service names are separate from the `alpaca` rows behind `GET /ops/alpaca-call-report` and the `research` rows behind `GET /ops/research-session-report`, which are unchanged.

**Feature.** For a call made while handling an API request, the feature is `"<METHOD> <route template>"`, e.g. `"POST /screener/run"` or `"GET /news/{ticker}"`. Background tasks keep the feature of the request that started them. Calls made at application startup are `"startup"`. Any other call is `"unattributed"`.

**Cost.** `estimated_cost_usd` is call count × the provider's unit cost in `utils/api_attribution.UNIT_COST_USD`, returned as `unit_cost_usd`. Every provider is free at current usage (`docs/operations/data_provider_risk_assessment.md` §1), so every unit cost is 0.0 and features are ranked by call count.

**§13 Status:** N/A — no AI output; a call-count aggregate.

### Request

```
GET /ops/api-call-attribution?window=weekly
```

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `window` | string | No | `weekly` (default, last 7 days) or `daily` (today UTC). Any other value returns 422 (FastAPI `pattern` validation). |

### Response — 200 OK

The figures below are illustrative, not measured.

```json
{
  "status": "ok",
  "data": {
    "window": "weekly",
    "total_calls": 5310,
    "estimated_cost_usd": 0.0,
    "unit_cost_usd": {"alpaca_data": 0.0, "alpaca_news": 0.0, "alpaca_paper": 0.0, "alpaca_trading": 0.0, "yahoo": 0.0, "twelve_data": 0.0, "stooq": 0.0},
    "by_feature": [
      {"feature": "POST /screener/run", "total_calls": 4820, "failure_count": 31, "estimated_cost_usd": 0.0, "by_service": {"alpaca_data": 2390, "yahoo": 2430}},
      {"feature": "POST /positions/nightly-stop-update", "total_calls": 310, "failure_count": 0, "estimated_cost_usd": 0.0, "by_service": {"alpaca_data": 140, "yahoo": 170}},
      {"feature": "GET /news/{ticker}", "total_calls": 180, "failure_count": 2, "estimated_cost_usd": 0.0, "by_service": {"alpaca_news": 180}}
    ],
    "by_service": [
      {"service": "yahoo", "total_calls": 2600, "failure_count": 25, "estimated_cost_usd": 0.0},
      {"service": "alpaca_data", "total_calls": 2530, "failure_count": 6, "estimated_cost_usd": 0.0},
      {"service": "alpaca_news", "total_calls": 180, "failure_count": 2, "estimated_cost_usd": 0.0}
    ],
    "top_contributors": ["POST /screener/run", "POST /positions/nightly-stop-update", "GET /news/{ticker}"]
  }
}
```

| Field | Type | Description |
|-------|------|-------------|
| `window` | string | Echoes the requested window. |
| `total_calls` | integer | Provider calls in the window. |
| `estimated_cost_usd` | number | Sum of `by_feature[].estimated_cost_usd`. |
| `unit_cost_usd` | object | USD per call for each service. |
| `by_feature` | array | One entry per feature, ranked by `estimated_cost_usd` descending, then `total_calls` descending, then name. `by_service` maps each service to that feature's calls. |
| `by_service` | array | One entry per service, ranked by `total_calls` descending. |
| `top_contributors` | array of string | The first 3 features of `by_feature` (fewer if fewer exist). |

An empty window returns `total_calls: 0` and empty arrays.

### Error responses

| Status | Condition |
|--------|-----------|
| 422 | `window` is not `daily` or `weekly`. |
| 503 | The `api_call_log` query failed: `{"status": "error", "error": "attribution_query_failed", "message": ...}`. A failure is never reported as zero calls. |

---

## POST /ops/purge-audit-logs

Deletes `gemini_audit_log` rows older than 90 days, `claude_audit_log` rows older than 730 days (24 months), and `api_call_log` and `ai_output_boundary_samples` rows older than 90 days — enforcing the retention windows documented in `docs/ops/ai_audit_log_retention_policy.md`.

Added for ST-13 (BLG-OPS-94, EPIC-03, v9.3). `api_call_log` added ST-07 (BLG-OPS-154, EPIC-02, v9.5); `ai_output_boundary_samples` added ST-75 (BLG-OPS-247, EPIC-05, v9.22). Idempotent — safe to call repeatedly (e.g. from a daily scheduled workflow, matching this codebase's other maintenance endpoints like `POST /portfolio/snapshot`); deletes nothing when no rows qualify. Protected by the app-wide `X-API-Key` middleware (`backend/main.py::api_key_middleware`), same as every other non-GET endpoint when `API_KEY` is configured — no route-local auth dependency.

**Silent-purge-failure visibility (ST-06 sub-item 3, BLG-OPS-153, EPIC-02, v9.5):** each purge function fails safe (returns `0` on any DB error), so a `0`-deleted result is ambiguous between "nothing qualified" and "the purge is broken." After each table's purge, an independent read-only row count against the same retention cutoff disambiguates: `0` deleted + `0` rows still past the cutoff is healthy; `0` deleted + rows still past the cutoff means the purge itself likely failed. Any table matching the latter is both logged as a `WARNING` and listed in the new `possible_silent_failure` response field.

**§13 Status:** N/A — no AI output; a maintenance/deletion operation. Three of the tables hold call metadata only; `ai_output_boundary_samples` holds sampled AI answers in full (`docs/ops/claude_api_log_hygiene_policy.md` §2.4), which this endpoint deletes and never returns.

**Idempotency**

- Idempotent — safe to call repeatedly (see Purpose above); deletes nothing when no rows qualify.

### Request

```
POST /ops/purge-audit-logs
```

No parameters, no request body.

### Response — 200 OK

```json
{
  "status": "ok",
  "data": {
    "gemini_audit_log_rows_deleted": 0,
    "claude_audit_log_rows_deleted": 0,
    "api_call_log_rows_deleted": 0,
    "ai_output_boundary_samples_rows_deleted": 0,
    "possible_silent_failure": []
  }
}
```

| Field | Type | Description |
|-------|------|--------------|
| `gemini_audit_log_rows_deleted` | integer | Rows deleted from `gemini_audit_log` (older than 90 days). `0` if none qualified, or on internal failure (fail-safe — see below). |
| `claude_audit_log_rows_deleted` | integer | Rows deleted from `claude_audit_log` (older than 730 days). `0` if none qualified, or on internal failure. |
| `api_call_log_rows_deleted` | integer | Rows deleted from `api_call_log` (older than 90 days). `0` if none qualified, or on internal failure. |
| `ai_output_boundary_samples_rows_deleted` | integer | Rows deleted from `ai_output_boundary_samples` (older than 90 days). `0` if none qualified, if no sample was ever taken (the first one creates the table), or on internal failure. |
| `possible_silent_failure` | array of string | Table names (subset of `gemini_audit_log`, `claude_audit_log`, `api_call_log`, `ai_output_boundary_samples`) where `0` rows were deleted but an independent count found rows still past that table's retention window — signals a likely broken purge rather than nothing-to-delete. Empty in the normal case. |

### Error responses

| Status | Condition |
|--------|-----------|
| 401 | Missing or invalid `X-API-Key` header (when `API_KEY` is configured in the deployment environment). |
| 500 | Not expected under normal operation — each underlying purge function (`purge_gemini_audit_log_older_than_90_days`, `purge_claude_audit_log_older_than_730_days`, `purge_api_call_log_older_than_90_days`, `purge_ai_output_boundary_samples_older_than_90_days`) fails safe internally (returns `0` rather than propagating an exception), matching this table's sibling functions' existing convention. |

### Implementation constraints

- Hard `DELETE`, not a soft-delete/archive flag — per `docs/ops/ai_audit_log_retention_policy.md`'s "delete" procedure choice (no archival store configured for this codebase; see that document's rationale).
- Each table's purge runs independently — a failure purging one table does not prevent the others from being attempted (every purge function is always called; each fails safe on its own).
- No response field distinguishes "0 rows deleted because none qualified" from "0 rows deleted because of an internal failure" for the purge count itself — both currently produce the same `0` value, matching the pre-existing `purge_gemini_audit_log_older_than_90_days()` fail-safe convention this endpoint extends to the other tables. `possible_silent_failure` narrows this ambiguity (a read-only count check, not a purge-function-internal distinction) but does not eliminate it: a purge that fails *and* whose independent count check also fails (e.g. same broken credential) still reports a clean `0`/not-flagged result — this is a best-effort signal, not a guarantee.

---

## Changelog

| Version | Date | Change |
|---------|------|--------|
| 1.7 | 2026-12-30 | ST-75 (EPIC-05, v9.22, BLG-OPS-247): `POST /ops/purge-audit-logs` also deletes `ai_output_boundary_samples` rows older than 90 days, returns `ai_output_boundary_samples_rows_deleted`, and can list the table in `possible_silent_failure`. Additive. |
| 1.6 | 2026-12-29 | ST-43 (EPIC-03, v9.22, BLG-TECH-32): `GET /ops/alpaca-call-report` counts `alpaca_data` rows, one per HTTP request; the separate `alpaca` rows are no longer written. Same fields. |
| 1.5 | 2026-11-13 | ST-15 (EPIC-06, v9.17, BLG-OPS-217): `GET /ops/api-call-attribution` — a 404 from `fc.yahoo.com` (yfinance's cookie request, answered 404 while setting the cookie) is counted as a success, not a failure. No shape change. Infrastructure & Operations Owner. |
| 1.4 | 2026-10-27 | ST-31 (EPIC-05, v9.13, BLG-OPS-19): Added `GET /ops/api-call-attribution` — market-data provider calls by triggering feature, with estimated cost and the top 3 contributors. `openapi.yaml` 3.39.0 updated in the same commit. |
| 1.2 | 2026-09-16 | ST-07/ST-06 (EPIC-02, v9.5, BLG-OPS-154/BLG-OPS-153): `POST /ops/purge-audit-logs` now also purges `api_call_log` (>90 days) and returns a `possible_silent_failure` field flagging any table where 0 rows were deleted despite stale rows still being present. `openapi.yaml` updated in the same commit. Infrastructure & Operations Owner sign-off. |
| 1.1 | 2026-09-10 | ST-13 (EPIC-03, v9.3, BLG-OPS-94): Added `POST /ops/purge-audit-logs` — deletes gemini_audit_log (>90 days) and claude_audit_log (>730 days) rows per the new retention policy (`docs/ops/ai_audit_log_retention_policy.md`). `openapi.yaml` updated in the same commit. Infrastructure & Operations Owner sign-off. |
| 1.0 | 2026-09-10 | ST-11/ST-12 (EPIC-03, v9.3, BLG-OPS-17/BLG-OPS-20): Initial specification. Added `GET /ops/alpaca-call-report` and `GET /ops/research-session-report`. `openapi.yaml` updated in the same commit. Infrastructure & Operations Owner sign-off (per sprint_backlog.md AC). |
