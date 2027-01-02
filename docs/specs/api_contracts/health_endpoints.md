# health_endpoints.md

**Owner:** API Contracts & Documentation Owner
**Class:** Canonical Specification (Class 1)
**Status:** Canonical
**Version:** 1.15
**Last Updated:** 2027-01-02 (ST-67 and ST-68, EPIC-04, v9.23 — `GET /health` gains `startup_schema`; a failed AI journal query is logged); prior — 2026-12-29 (ST-40, EPIC-03, v9.22, BLG-BE-258 — `POST /test/endpoints` skips checks that change data on the live app); prior — 2026-12-29 (ST-38, EPIC-03, v9.22, BLG-BE-257 — `GET /health` reports `ai_journal` figures again); prior history retained — see prior entries in version control
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md

## Overview

This document defines **Health & Diagnostics** endpoints.

These endpoints are used for:

- Basic service health checks
- Detailed dependency diagnostics
- Automated endpoint test execution

> **Important:** Health endpoints do **not** follow the standard `{ status, data }` response envelope defined in `conventions.md`. They return custom top-level payloads by design.

---

## Endpoints

- [GET /health](#get-health)
- [GET /health/detailed](#get-healthdetailed)
- [GET /health/database](#get-healthdatabase)
- [POST /test/endpoints](#post-testendpoints)
- [GET /test/quick-health](#get-testquick-health)
- [POST /test/rate-limit-scenarios](#post-testrate-limit-scenarios)
- [GET /health/scheduler](#get-healthscheduler)

---

## GET /health

**Purpose**

Provide a lightweight operational health check indicating overall service status, database connectivity, and last operation timestamps.

Typically used by:
- Load balancers
- Uptime monitors
- Deployment verification
- Operational health check playbook (see `docs/operations/health_check_playbook.md`)

**Method & Path**

- `GET /health`

**Idempotency**

- Safe to refresh (read-only).

### Request

No parameters.

### Response (200)

```json
{
  "status": "ok",
  "db": "connected",
  "last_market_status_check": "2026-03-25T09:00:00Z",
  "last_alert_evaluation": "2026-03-25T09:01:00Z",
  "external_apis": {
    "alpaca": {
      "last_successful_call": "2026-08-07T09:14:02+00:00",
      "error_rate": 0.0,
      "p95_latency_ms": 214
    },
    "yahoo_finance": {
      "last_successful_call": "2026-08-07T09:10:47+00:00",
      "error_rate": 0.02,
      "p95_latency_ms": 340
    }
  },
  "ai_journal": {
    "usage_rate": 3.5714,
    "error_rate": 0.0,
    "p95_latency_ms": 1820
  },
  "red_flag_write_failures": 0,
  "startup_schema": {
    "status": "ok",
    "steps": {
      "ensure_alerts_tables": { "status": "ok", "error": null }
    }
  }
}
```

#### Field notes

- `status`: overall service health — `"ok"` when all subsystems are nominal; `"error"` when one or more are failing.
- `db`: database connectivity — `"connected"` when the database is reachable; `"error"` otherwise.
- `last_market_status_check`: ISO 8601 timestamp of the most recent market status check, or `null` if none has run since startup.
- `last_alert_evaluation`: ISO 8601 timestamp of the most recent alert evaluation run, or `null` if none has run since startup.
- `external_apis`: object keyed by external API name (currently `alpaca`, `yahoo_finance`). Each value is `{ last_successful_call: ISO-8601|null, error_rate: float (0–1, over a rolling window of the last 100 calls), p95_latency_ms: int|null }`. An API with no recorded calls since process start reports `last_successful_call: null`, `error_rate: 0.0`, `p95_latency_ms: null`. (ST-08, BLG-OPS-related)
- `ai_journal`: `{ usage_rate: float (AI summaries produced per day, 7-day window), error_rate: float (0–1, 24h window), p95_latency_ms: int|null }`. If no AI journal activity has occurred in the last 7 days (usage) or 24 hours (errors), or the underlying query fails, returns `{ "status": "unavailable" }` instead of the three metric fields. (ST-09) A failed query is logged at WARNING *(v1.15)*. Before v1.13 the section was `unavailable` even with activity, because the query result was read wrongly.
- `red_flag_write_failures`: integer, the number of `red_flag_events` writes that failed since process start (in memory; resets on restart or deploy, as `last_alert_evaluation` does). Counts the three non-blocking writers: the Trade Plan `pre_entry_override` and `checklist_skipped` events (`POST`/`PUT /trade-plans`) and the Trade Entry `pre_entry_override` event (`POST /portfolio/position`). Each failure is also logged at WARNING (logger `red_flag_events`) with the event type and ticker; the plan or position is saved regardless. Does not change `status`. *(v1.11, ST-27/BLG-BE-185)*
- `startup_schema`: the schema steps this process ran when it started, in order. `steps` maps each step name to `{ status: "ok"|"failed", error: string|null }`; the top `status` is `failed` if any step failed, `not_run` (with empty `steps`) if none has run. A lock timeout is retried once. `error` is the error type, plus the first line of the database's message when a statement failed; a connection error shows its type only, because this endpoint needs no key. Does not change the overall `status`. *(v1.15, ST-67/BLG-BE-249)*

### Status values

- `"ok"`: all subsystems operational
- `"error"`: one or more subsystems failing (see `db` field and `GET /health/detailed` for diagnostics)

### Notes

- This endpoint is intentionally fast and lightweight.
- Timestamp fields (`last_market_status_check`, `last_alert_evaluation`) may be `null` after a cold start before any background jobs have executed.
- For dependency-level detail use `GET /health/detailed`.

---

## GET /health/detailed

**Purpose**

Provide a comprehensive health report including dependency checks and response timing.

Used for:
- Diagnostics
- Incident investigation
- Internal monitoring dashboards

**Method & Path**

- `GET /health/detailed`

**Idempotency**

- Safe to refresh (read-only).

### Request

No parameters.

### Response (200)

```json
{
  "status": "healthy",
  "timestamp": "2026-02-17T10:30:00Z",
  "version": "1.5.0",
  "deployed_commit_sha": "5e38e1c8b43c0cf6a0f7c125a0cad3a62ec90fc5",
  "render_service_id": "srv-d6rtdg94tr6s73ce2j6g",
  "response_time_ms": 42.5,
  "checks": {
    "database": {
      "status": "healthy",
      "details": {
        "connected": true,
        "portfolio_exists": true
      }
    },
    "yahooFinance": {
      "status": "healthy",
      "details": {
        "gbp_usd_rate": 1.3642,
        "fx_rate_source": "live",
        "fx_rate_as_of": "2026-02-17T10:29:41+00:00",
        "spy_regime_source": "yahoo_finance",
        "ftse_regime_source": "yahoo_finance",
        "accessible": true
      }
    },
    "services": {
      "status": "healthy",
      "details": {
        "position_service": "available",
        "portfolio_service": "available",
        "cash_service": "available"
      }
    },
    "config": {
      "status": "healthy",
      "details": {
        "settings_loaded": true
      }
    }
  }
}
```

#### Field notes

- `version` reflects the deployed backend version. See note under `GET /health`.
- `deployed_commit_sha`: full commit SHA the running process was deployed from (ST-17, BLG-OPS-169, EPIC-04, v9.8) — read from Render's `RENDER_GIT_COMMIT` environment variable (set automatically for every Render service, no configuration needed), falling back to a local `git rev-parse HEAD` for environments with no Render env var. `null` if neither source is determinable (e.g. a minimal container with no `.git` directory and not running on Render) — a `null` value means "not determinable in this environment", not "not deployed". Unlike `version` (a manually-maintained semver string), this field is derived at request time and always reflects the exact commit the process booted from — this is what `.github/workflows/staging-smoke-test.yml`'s stale-deploy check compares against the merged commit on `main` (see `docs/ops/staging_deploy_notes.md` §7).
- `render_service_id`: the Render service the process runs as (ST-29, BLG-OPS-189, EPIC-05, v9.13), from Render's `RENDER_SERVICE_ID` environment variable (set automatically for every Render service). `null` off Render. The staging smoke test (`scripts/staging_smoke_test.py`) checks it equals the staging backend's ID, `srv-d6rtdg94tr6s73ce2j6g`, so a `STAGING_API_URL` pointing at another host fails loudly (`docs/ops/staging_deploy_notes.md` §4).
- `checks` key names and `details` structures are implementation-specific but stable within a version.
- `checks.yahooFinance` *(v1.9 — ST-06, BLG-OPS-194)*: reads the app's own fallback signals rather than only checking that a rate came back (the FX fetch never raises; it falls back). `healthy` when the GBP/USD rate is live (`fx_rate_source: "live"`, `portfolio_endpoints.md` §FX rate source) and both regime indices were measured from Yahoo Finance (`spy_regime_source`/`ftse_regime_source` = `yahoo_finance`). `degraded` when one of the two fell back: the FX rate is `last_known` or `constant`, or an index came from Alpaca (SPY only) or is unknown (`market_endpoints.md` v0.4). `unhealthy` when both did. Any non-healthy result carries `details.reason`, a plain string naming each fallback, for example `"GBP/USD fetch failed; using the last good rate 1.3301 from 2026-10-27T15:30:00+00:00; FTSE regime data unavailable; regime unknown"`. System Status shows `details` when the check is expanded. FX and regime results are each cached for 5 minutes, so the check reflects the latest cache window.
- Internal error details must not expose secrets or credentials.

### Notes

- Returns `"degraded"` overall status if any component is unhealthy.
- Use for post-deployment verification.

---

## GET /health/database

**Purpose**

Return current database size, percentage of the Render free tier limit used, and the configured alert threshold. Triggers a Telegram notification if usage is at or above the threshold.

Used for:
- Operational size monitoring
- FinOps visibility (Render free tier limit: 256 MB)
- Manual admin checks

**Method & Path**

- `GET /health/database`

**Idempotency**

- Safe to refresh (read-only with respect to data). May trigger a Telegram notification as a side effect if the threshold is exceeded and the alert cooldown (1 hour) has elapsed.

### Request

No parameters.

### Configuration

| Environment variable | Default | Description |
|---|---|---|
| `DB_SIZE_ALERT_THRESHOLD_PERCENT` | `80` | Percentage of the 256 MB limit at which a Telegram notification is sent |

### Response (200)

```json
{
  "size_bytes": 52428800,
  "size_mb": 50.0,
  "limit_bytes": 268435456,
  "limit_mb": 256.0,
  "used_percent": 19.53,
  "threshold_percent": 80.0,
  "status": "ok"
}
```

On query failure:

```json
{
  "size_bytes": null,
  "size_mb": null,
  "limit_bytes": 268435456,
  "limit_mb": 256.0,
  "used_percent": null,
  "threshold_percent": 80.0,
  "status": "error",
  "error": "<error message>"
}
```

#### Field notes

- `size_bytes`: raw database size in bytes as reported by `pg_database_size()`.
- `size_mb`: `size_bytes` converted to megabytes (2 d.p.).
- `limit_bytes`: Render free tier PostgreSQL limit — 268,435,456 bytes (256 MB). Fixed constant.
- `limit_mb`: `limit_bytes` in megabytes — always 256.0.
- `used_percent`: `size_bytes / limit_bytes × 100` (2 d.p.).
- `threshold_percent`: value of `DB_SIZE_ALERT_THRESHOLD_PERCENT` env var (default 80).
- `status`: `"ok"` when `used_percent < threshold_percent`; `"warning"` when at or above; `"error"` when the size query failed.

### Status values

- `"ok"`: usage below configured threshold — no action needed.
- `"warning"`: usage at or above threshold — Telegram notification sent (if credentials configured and cooldown elapsed). Notification-only; no automated cleanup.
- `"error"`: database size query failed — check database connectivity.

### Notes

- Alert delivery is **notification-only** — no automated data cleanup or deletion is triggered (§3 compliance).
- Alert cooldown prevents duplicate notifications within a 1-hour window (module-level state; resets on process restart).
- Requires `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` environment variables for Telegram delivery. If absent, the status is still returned but no notification is sent.

---

## POST /test/endpoints

**Purpose**

Execute a suite of automated endpoint tests and return a structured summary.

Used primarily for:
- Smoke testing
- CI/CD validation
- Manual diagnostics

**Method & Path**

- `POST /test/endpoints`

**Idempotency**

- On the live app, read-only: checks that change data are not run. On staging they run, and each row a check adds is removed again.

### Request

No request body.

### Response (200)

Not wrapped in the standard `data` envelope: `summary`, `results` and `timestamp` sit beside `status` at the top level (health endpoints are exempt, `conventions.md` §13.3).

```json
{
  "status": "ok",
  "timestamp": "2026-02-17T10:30:00Z",
  "summary": {
    "total": 18,
    "passed": 17,
    "failed": 0,
    "errors": 0,
    "skipped": 1,
    "success_rate": 100.0
  },
  "results": [
    {
      "endpoint": "GET /portfolio",
      "critical": true,
      "status": "pass",
      "status_code": 200,
      "response_time_ms": 45.0
    },
    {
      "endpoint": "GET /analytics/metrics (all_time)",
      "critical": true,
      "status": "pass",
      "status_code": 200,
      "response_time_ms": 312.0
    },
    {
      "endpoint": "POST /validate/calculations",
      "critical": true,
      "status": "pass",
      "status_code": 200,
      "response_time_ms": 28.0
    },
    {
      "endpoint": "POST /watchlist",
      "critical": false,
      "status": "skipped",
      "skip_reason": "changes_data",
      "status_code": null,
      "response_time_ms": null
    }
  ]
}
```

#### Field notes

- `critical` indicates whether a failure on this endpoint is considered a system-level issue.
- `total` counts every check, skipped ones included.
- `status`: `pass`, `fail`, `error` (no answer) or `skipped`. A check passes when the status code is one it expects: any 2xx, or for a call the endpoint must refuse, the refusal (for example `404` for an ID that does not exist). A check also fails if the row it added could not be removed.
- `skipped`: checks that change data and were not run. They carry `skip_reason: "changes_data"`. Checks that change data run only on staging, or where `DEPLOY_ENV` is `development`; an environment that cannot be told is treated as the live app.
- `success_rate`: `passed ÷ (total − skipped)` as a percentage, 1 decimal place; `null` when every check was skipped.

### Notes

- Failures indicate contract or environment issues.
- This endpoint must never mutate production data.
- On staging the rows added use a made-up ticker (`ZZTEST` and four characters) and are deleted straight after. The nightly jobs, the cost checks, the audit-log purge and the AI calls also run there; what they write is what their schedule or a user would, and it stays. The weekly digest is checked with `dry_run`, so it is never sent.
- Can take 10–30 seconds to complete (live price fetches for position/portfolio endpoints).

---

## GET /test/quick-health

**Purpose**

Quick health check that tests only critical endpoints (`GET /health`, `GET /settings`, `GET /portfolio`). Faster than `POST /test/endpoints`, intended for lightweight liveness checks.

**Method & Path**

- `GET /test/quick-health`

**Idempotency**

- Read-only.

### Request

No request body.

### Response (200)

```json
{
  "status": "healthy",
  "checks": [
    { "name": "Health", "healthy": true, "response_time_ms": 12.4, "status_code": 200 },
    { "name": "Settings", "healthy": true, "response_time_ms": 8.1, "status_code": 200 },
    { "name": "Portfolio", "healthy": true, "response_time_ms": 45.0, "status_code": 200 }
  ]
}
```

#### Field notes

- `status` is `"healthy"` only if every check in `checks` is healthy, else `"degraded"`.
- A check that raises an exception (timeout, connection error) is recorded with `healthy: false` and an `error` field instead of `response_time_ms`/`status_code`.

### Notes

- Base URL is auto-detected from the incoming request unless `API_BASE_URL` is explicitly set.
- Read-only with respect to business data.

---

## POST /test/rate-limit-scenarios

**Purpose**

Verifies rate-limiting logic for `POST /ai/daily-briefing` (limit=10) and `POST /ai/chat` (limit=30) using isolated test keys (`daily-briefing:__test__`, `chat:__test__`), so live traffic and real users are unaffected.

**Method & Path**

- `POST /test/rate-limit-scenarios`

**Idempotency**

- Read-only with respect to business data; resets its own isolated test keys before and after running.

### Request

No request body.

### Response (200)

```json
{
  "results": [
    { "endpoint": "POST /ai/daily-briefing", "status": "pass" },
    { "endpoint": "POST /ai/chat", "status": "pass" }
  ]
}
```

#### Field notes

- `status` is `"pass"` if the limiter correctly allows exactly `limit` requests then rejects the next one, else `"fail"` with an `error` field.

### Notes

- Uses `services.rate_limiter._ai_limiter` directly — does not consume real user rate-limit budget.
- Originating AC: AC-05 for ST-03 (BLG-OPS-81, EPIC-01, v6.3).

---

## Error handling

- Health endpoints do not use the standard error envelope.
- Failures are communicated via:
  - HTTP status codes
  - `status` fields in the response body

---

## Security considerations

- Health endpoints may be restricted or protected in production environments.
- Detailed diagnostics should not be exposed publicly without access controls.

---

## GET /health/scheduler

**Method:** GET  
**Path:** `/health/scheduler`  
**Auth:** API key required  
**Story:** ST-13 (BLG-OPS-79, EPIC-03, v6.3)

Returns last-run status, timestamps, and any error details for each nightly computation job.

**Architecture note:** The scheduler is GitHub Actions (external cron) calling HTTP endpoints — not an in-process background scheduler. The six tracked jobs are triggered by:
- `trailing_stop` — `POST /positions/nightly-stop-update`
- `rebalance_exit` — `POST /signals/rebalance-exit`
- `inv_vol_sizing` — co-invoked by `POST /signals/rebalance-exit`
- `custom_price_alerts` — co-invoked by `POST /alerts/evaluate` (ST-02/BLG-FE-116)
- `screener_refresh` — `POST /screener/run` (ST-01/BLG-OPS-144, EPIC-01, v8.8)
- `risk_off_alerts` — `POST /positions/risk-off-alerts` (ST-02/BLG-OPS-145, EPIC-01, v8.8)

### Request

No request body.

### Response (200)

```json
{
  "scheduler_type": "github_actions_external_cron",
  "trigger_endpoints": {
    "trailing_stop": "POST /positions/nightly-stop-update",
    "rebalance_exit": "POST /signals/rebalance-exit",
    "inv_vol_sizing": "co-invoked by rebalance-exit",
    "custom_price_alerts": "co-invoked by POST /alerts/evaluate",
    "screener_refresh": "POST /screener/run",
    "risk_off_alerts": "POST /positions/risk-off-alerts"
  },
  "overall_status": "ok",
  "status_source": "database",
  "jobs": {
    "trailing_stop": {
      "last_run_utc": "2026-06-29T16:00:00+00:00",
      "last_status": "ok",
      "last_error": null,
      "detail": { "positions_updated": 3 }
    },
    "rebalance_exit": {
      "last_run_utc": "2026-06-29T16:00:00+00:00",
      "last_status": "ok",
      "last_error": null,
      "detail": { "is_last_trading_day": false, "signals_created": 0 }
    },
    "inv_vol_sizing": {
      "last_run_utc": "2026-06-29T16:00:00+00:00",
      "last_status": "ok",
      "last_error": null,
      "detail": { "note": "co-invoked by rebalance-exit" }
    },
    "custom_price_alerts": {
      "last_run_utc": "2026-08-18T07:00:00+00:00",
      "last_status": "ok",
      "last_error": null,
      "detail": { "alerts_evaluated": 12, "triggered": 1 }
    },
    "screener_refresh": {
      "last_run_utc": "2026-08-18T07:05:00+00:00",
      "last_status": "ok",
      "last_error": null,
      "detail": { "run_id": "a1b2c3d4-...", "result": { "tickers_scanned": 20 } }
    },
    "risk_off_alerts": {
      "last_run_utc": "2026-08-18T07:10:00+00:00",
      "last_status": "ok",
      "last_error": null,
      "detail": { "flagged": 0 }
    }
  },
  "note": "Stored runs survive a restart. never_run means no run has been recorded."
}
```

#### Field notes

| Field | Type | Values |
|-------|------|--------|
| `scheduler_type` | string | Always `"github_actions_external_cron"` |
| `overall_status` | string | `"ok"` — all jobs ok or never_run; `"degraded"` — at least one job's last run was not ok |
| `status_source` | string | `"database"` — each job's newest run, stored or in this process; `"memory"` — the stored runs could not be read, so only this process's runs are shown |
| `jobs[*].last_run_utc` | ISO 8601 timestamp or null | When the last run finished (UTC); null if no run is recorded |
| `jobs[*].last_status` | string | `"ok"`, `"error"`, `"degraded"` (`custom_price_alerts` only: some alerts failed), `"never_run"` |
| `jobs[*].last_error` | string or null | Error message if `last_status == "error"` |
| `jobs[*].detail` | object or null | Job-specific result summary |

### Notes

- Each run is stored in `nightly_job_runs` (`data_model.md` DS-48) when it finishes, so the status survives a restart. `"never_run"` means that no run is recorded, or, with `status_source` `"memory"`, that none has finished in this process.
- `"degraded"` overall_status indicates at least one job's most recent run ended in `error` or `degraded`. Check `last_error` for the specific failure.

---

## Known Deviations

None — all known deviations resolved as of v1.1 (BLG-SPEC-D14, 2026-03-25).

> **Note:** DEV-HEALTH-001 was filed during v2.2 delivery verification. It documented that the `GET /health` implementation in v2.2 diverged from the v1.0 spec schema. This spec was updated to v1.1 in the v2.3 sprint (ST-07, EPIC-03) to document the correct v2.2+ schema. DEV-HEALTH-001 is now closed.

---

## Changelog

| Version | Date | Change |
|---------|------|--------|
| 1.15 | 2027-01-02 | ST-67 (EPIC-04, v9.23, BLG-BE-249): `GET /health` gains `startup_schema`, the outcome of each startup schema step. Additive. ST-68 (BLG-BE-253): a failed `ai_journal` query is logged. |
| 1.14 | 2026-12-29 | ST-40 (BLG-BE-258, EPIC-03, v9.22): `POST /test/endpoints` does not run checks that change data on the live app: `summary.skipped`, result status `skipped` and `skip_reason`. Each check has expected status codes; `success_rate` leaves out skipped checks and can be `null`. |
| 1.13 | 2026-12-29 | ST-38 (BLG-BE-257, EPIC-03, v9.22): `GET /health` `ai_journal` returns its three metric fields when there is AI journal activity; a fault made it always `unavailable`. No field changed. |
| 1.12 | 2026-12-23 | ST-13 (BLG-OPS-239, EPIC-02, v9.21): `GET /health/scheduler` reports each job's stored last run (`nightly_job_runs`, DS-48), so it survives a restart. New `status_source`. `last_status` `degraded` documented (already returned). Authority: Infrastructure & Operations Owner; Head of Engineering. |
| 1.11 | 2026-12-22 | ST-27 (BLG-BE-185, EPIC-05, v9.20): `GET /health` gains `red_flag_write_failures` (integer, since process start). A failed red-flag event write was discarded by `except Exception: pass`; it is now logged at WARNING with event type and ticker and counted. Non-blocking, as before. `openapi.yaml` v3.61.0. Authority: API Contracts & Documentation Owner. |
| 1.10 | 2026-11-05 | ST-34 (BLG-SPEC-194, EPIC-06, v9.15): `POST /test/endpoints` example now shows the top-level `"status": "ok"` that `backend/routers/test.py` returns, with a note that the response has no `data` envelope. `openapi.yaml` v3.47.3 corrects `OkEndpointTest` to the same flat shape (it had declared a `data` wrapper the handler never returned). Found by `scripts/check_contract_example_freshness.py`. Authority: API Contracts & Documentation Owner. |
| 1.9 | 2026-10-29 | ST-06 (BLG-OPS-194, EPIC-01, v9.14): `GET /health/detailed`'s `checks.yahooFinance` reads the FX source and the regime sources and reports `degraded` or `unhealthy`, with a `details.reason`, when Yahoo Finance fails; previously it reported `healthy` whenever the fallback FX rate came back. Also corrected: the example's check key is `yahooFinance` (as returned), not `yahoo_finance`. Authority: Infrastructure & Operations Owner. |
| 1.8 | 2026-10-27 | ST-29 (BLG-OPS-189, EPIC-05, v9.13): Added `render_service_id` to `GET /health/detailed` — lets the staging smoke test confirm the host behind `STAGING_API_URL` is the staging backend service. Authority: Infrastructure & Operations Owner. |
| 1.7 | 2026-09-29 | ST-17 (BLG-OPS-169, EPIC-04, v9.8): Added `deployed_commit_sha` to `GET /health/detailed` — lets `staging-smoke-test.yml` detect a merge to `main` that should have redeployed staging but did not. Authority: Infrastructure & Operations Owner. |
| 1.6 | 2026-08-18 | ST-18 (BLG-SPEC-130, EPIC-05, v8.9): `GET /health/scheduler`'s architecture note and response example only documented 3 of the 6 live jobs `_NIGHTLY_JOB_NAMES`/`get_scheduler_health()` actually track — added `custom_price_alerts`, `screener_refresh`, and `risk_off_alerts` to both, matching `backend/services/health_service.py` exactly. Authority: API Contracts & Documentation Owner. |
| 1.5 | 2026-08-07 | ST-05 (BLG-SPEC-114, EPIC-02, v8.4): `GET /health` example was missing the `external_apis` and `ai_journal` nested objects that `health_service.get_operational_health()` has returned since ST-08/ST-09. Added both to the example and field notes. Authority: API Contracts & Documentation Owner. |
| 1.4 | 2026-08-07 | ST-02 (BLG-SPEC-116, EPIC-02, v8.4): Added `GET /test/quick-health` and `POST /test/rate-limit-scenarios` — both routes existed in `backend/routers/test.py` but were undocumented, causing OpenAPI Drift Detection CI gate failures once `openapi.yaml`'s structural defect was fixed. Also added `GET /health/scheduler` to the Endpoints TOC (pre-existing section, TOC omission only). Authority: API Contracts & Documentation Owner. |
| 1.3 | 2026-06-29 | ST-13 (BLG-OPS-79): Added `GET /health/scheduler` — nightly computation job health monitoring endpoint. Returns last-run status for trailing_stop, rebalance_exit, inv_vol_sizing jobs. Authority: Infrastructure & Operations Owner. |
| 1.2 | 2026-03-25 | ST-08 (BLG-OPS-09): Added `GET /health/database` — database size monitoring endpoint with configurable alert threshold and Telegram notification. Authority: Head of Engineering + FinOps & Resource Architect. |
| 1.1 | 2026-03-25 | ST-07 (BLG-SPEC-D14): `GET /health` section updated to document actual v2.2 schema — `status: ok\|error`, `db: connected\|error`, `last_market_status_check`, `last_alert_evaluation`. DEV-HEALTH-001 closed. Authority: API Contracts & Documentation Owner. |
| 1.0 | 2026-03-18 | Initial spec. |
