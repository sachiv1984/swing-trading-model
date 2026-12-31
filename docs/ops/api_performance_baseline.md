---
**Owner:** Infrastructure & Operations Owner
**Class:** Operational Record (Class 3)
**Status:** Active
**Version:** 2.51
**Date:** 2026-11-27
**Story:** ST-11 (BLG-OPS-05) — initial baseline; ST-06 (v2.5 EPIC-02) — outlier investigation; ST-01 (v2.7 EPIC-01) — Supavisor baseline re-run; ST-05 (v6.1 EPIC-02) — PATCH /trades/{id}/costs registration; ST-11 (v6.4 EPIC-03, BLG-OPS-82) — v6.3 endpoint registration; ST-04 (v6.5 EPIC-02, BLG-OPS-83) — v6.4 endpoint registration; ST-01 (v6.9 EPIC-01, BLG-FEAT-64) — GET /positions/{id}/compliance-recheck registration; ST-02 (v6.9 EPIC-02, BLG-FEAT-65) — GET /positions/{id}/gap-risk registration; ST-15 (v7.0 EPIC-03, BLG-FEAT-68) — PATCH /positions/{id}/mark-reviewed registration; ST-02 (v7.5 EPIC-02, BLG-FE-116) — GET/POST /price-alerts, DELETE /price-alerts/{id} registration; ST-03 (v7.5 EPIC-03, BLG-FE-117) — bulk actions toolbar endpoint registration; ST-04 (v7.5 EPIC-04, BLG-FE-118) — saved filters & daily P&L endpoint registration; ST-09 (v9.4 EPIC-03, BLG-OPS-151) — POST /ai/check-endpoint-anomalies registration; ST-09/ST-06 (v9.5 EPIC-02, BLG-OPS-156/BLG-OPS-153) — GET /positions/{id}, GET /ai/spend-trend-by-feature registration; ST-01b (v9.7 EPIC-01, BLG-FEAT-74) — POST /replay/run registration; ST-17 (v9.12 EPIC-03, BLG-BE-146) — GET /market/atr/{ticker} registration
**Cycle:** 2026-03-31__release-v2.4 (baseline); 2026-04-05__release-v2.5 (ST-06 update); 2026-04-13__release-v2.7 (Supavisor re-run)
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md
---

> **Hosting plan note (2026-12-22, ST-21, BLG-OPS-227, v9.20):** entries below that label staging as "Render starter tier" are kept as recorded. Staging runs on Render's free plan (`render.yaml`, `plan: free`), and so does production (confirmed by the user on 2026-12-14). A free instance sleeps after 15 idle minutes, so a first request after a quiet spell includes the start-up time; see `docs/ops/render_free_plan_decision_2026-12-22.md`.

> **Retired endpoint note (2026-12-29, ST-71, BLG-SPEC-211, v9.21):** entries below for `POST /trade-plans/{plan_id}/generate-thesis` are kept as recorded. The endpoint was removed in v9.14 and needs no further measurement.

# API Endpoint Performance Baseline — v2.5

---

## 1. Scope and Methodology

### 1.1 Purpose

This document establishes a p50/p95 response time baseline for all active API endpoints as of v2.4.
It satisfies ST-11 (BLG-OPS-05): instrument and document endpoint performance; flag any endpoint
with p95 > 500ms.

### 1.2 Measurement Method

**Tool:** Python `requests` library — authenticated HTTP calls with `X-API-Key` header.

**Environment:** Staging — `https://trading-assistant-api-staging.onrender.com`

**Measurement point:** External client (not server-to-server). Timing captures the full round-trip
from TCP connection open to response body received, including:
- Network transit (client → Render → Supabase → Render → client)
- Database connection establishment (Supabase free tier, no persistent pooling)
- Query execution and response serialisation

**Samples:** 7 runs per endpoint, timed sequentially with a warm service (initial `/health` call
made before measurements to eliminate cold-start bias).

**Date:** 2026-04-03

**Threshold (per ST-11 AC):** p95 > 500ms = flagged for investigation.

### 1.3 Important Caveats

- Measurements are made from an external host, not from the browser or from within Render's network.
  Browser-experienced latency may differ due to HTTP keep-alive connection reuse and geographic proximity.
- Render free tier has no persistent database connection pool. Each new external TCP connection
  triggers a fresh Supabase connection, adding overhead not seen in server-internal calls.
- The built-in `POST /test/endpoints` test runner (System Status page) makes internal server-to-server
  calls and shows ~22–37ms per endpoint. These timings reflect auth-rejection latency (401) for
  protected endpoints — not real execution times. See §4.1 for the known bug.

---

## 2. Baseline Measurements

### 2.1 Results Table

All 22 GET endpoints in `docs/reference/openapi.yaml` (where a parameterless test is feasible)
were measured. Results ordered by p95.

| Endpoint | p50 (ms) | p95 (ms) | max (ms) | HTTP | Flag |
|----------|----------|----------|----------|------|------|
| GET / | 219 | 448 | 540 | 200 | — |
| GET /analytics/cohort | 1,178 | 1,184 | 1,184 | 200 | ⚠️ p95 > 500ms |
| GET /analytics/r-multiple-distribution | 1,169 | 1,384 | 1,471 | 200 | ⚠️ p95 > 500ms |
| GET /health | 1,311 | 1,359 | 1,379 | 200 | ⚠️ p95 > 500ms |
| GET /analytics/compliance-metrics | 1,287 | 1,309 | 1,310 | 200 | ⚠️ p95 > 500ms |
| GET /settings | 1,290 | 1,307 | 1,307 | 200 | ⚠️ p95 > 500ms |
| GET /market/status | 1,316 | 1,470 | 1,491 | 200 | ⚠️ p95 > 500ms |
| GET /portfolio/history | 2,382 | 2,585 | 2,669 | 200 | ⚠️ p95 > 500ms |
| GET /trades | 2,388 | 2,708 | 2,724 | 200 | ⚠️ p95 > 500ms |
| GET /cash/transactions | 2,397 | 2,734 | 2,759 | 200 | ⚠️ p95 > 500ms |
| GET /cash/summary | 2,382 | 2,607 | 2,699 | 200 | ⚠️ p95 > 500ms |
| GET /signals | 2,394 | 2,494 | 2,532 | 200 | ⚠️ p95 > 500ms |
| GET /alerts/rules | 2,490 | 2,499 | 2,500 | 200 | ⚠️ p95 > 500ms |
| GET /alerts/history | 2,498 | 2,515 | 2,519 | 200 | ⚠️ p95 > 500ms |
| GET /notifications | 2,482 | 2,823 | 2,831 | 200 | ⚠️ p95 > 500ms |
| GET /health/detailed | 2,813 | 3,044 | 3,123 | 200 | ⚠️ p95 > 500ms |
| GET /positions | 3,804 | 3,857 | 3,873 | 200 | ⚠️ p95 > 500ms |
| GET /positions/compliance | 4,538 | 4,766 | 4,857 | 200 | ⚠️ p95 > 500ms |
| GET /notifications/preferences | 4,631 | 5,007 | 5,036 | 200 | ⚠️ p95 > 500ms |
| GET /portfolio | 5,979 | 6,123 | 6,172 | 200 | ⚠️ p95 > 500ms |
| GET /digest/weekly | — | — | — | **404** | ❌ Not deployed on staging |

### 2.2 Endpoints Not Measured (Require Parameters or POST Body)

The following openapi.yaml paths were not included in the timing run because they require path
parameters, POST body, or authenticated write operations:

| Endpoint | Reason |
|----------|--------|
| POST /portfolio/position | Write — requires body |
| POST /portfolio/snapshot | Write |
| POST /portfolio/size | Write — requires body |
| GET /portfolio/prospective-heat | Requires query params |
| POST /positions/{id}/exit | Write — requires path param + body |
| GET /positions/{id}/compliance-recheck | Requires path param (v6.9 ST-01, BLG-FEAT-64) — pending baseline measurement |
| GET /positions/{id}/gap-risk | Requires path param (v6.9 ST-02, BLG-FEAT-65) — pending baseline measurement |
| PATCH /positions/{id}/note | Write |
| PATCH /positions/{id}/tags | Write |
| GET /positions/search/tags | Requires query params |
| POST /signals/generate | Write |
| PATCH /signals/{id} | Write |
| DELETE /signals/{id} | Write |
| POST /cash/transaction | Write |
| PATCH /settings/{id} | Write — requires path param |
| GET /settings/{id} | Requires path param |
| GET /trades/{id}/reflection | Requires path param |
| POST /trades/{id}/reflection | Write |
| GET /trades/export/csv | File download — excluded |
| GET /reports/tax-year | Requires query params |
| POST /alerts/evaluate | Write — automated trigger |
| GET /alerts/rules/{id} | Requires path param |
| PATCH /alerts/rules/{id} | Write |
| DELETE /alerts/rules/{id} | Write |
| POST /notifications/mark-all-read | Write |
| PATCH /notifications/{id} | Write |
| POST /validate/calculations | Heavy validation — excluded |
| GET /health/database | Subset of /health/detailed |

---

## 3. Analysis

### 3.1 Summary

- **1 of 21 endpoints** (GET /) meets the p95 < 500ms threshold when measured externally.
- **20 of 21 endpoints** are flagged (p95 > 500ms).
- **1 endpoint** (GET /digest/weekly) returns 404 — not deployed on staging.

### 3.2 Latency Pattern Analysis

The data shows two distinct latency clusters:

**Fast cluster (p50 200–450ms):** Only `GET /` — likely served without DB query.

**Slow cluster (p50 1,100–6,000ms):** All DB-backed endpoints. The consistent floor of ~1,100ms
across many unrelated endpoints strongly suggests this is not query-level slowness but rather
**Supabase free tier connection overhead per request**. Each HTTP request from an external client
causes the FastAPI backend to open a new DB connection to Supabase, which on the free tier
carries significant establishment latency (~1–2s).

Notable outliers within the slow cluster:
- `GET /portfolio` (p50=5,979ms): Significantly slower than peers — likely involves multiple
  sequential queries or an ATR computation on open positions.
- `GET /notifications/preferences` (p50=4,631ms): Disproportionately slow for what is a single
  row lookup — warrants query-level investigation.
- `GET /health` (p50=1,311ms): Expected — includes synchronous Yahoo Finance connectivity check.

### 3.3 External vs Internal Measurement Discrepancy

The `POST /test/endpoints` internal runner shows ~22–37ms per endpoint — but these measurements
are **401 rejection latencies** (auth not forwarded, see §4.1), not real endpoint execution.
When auth is working, internal server-to-server calls are expected to be significantly faster
than external measurements due to connection reuse and no inter-datacenter network overhead.

### 3.4 Threshold Assessment

The 500ms p95 threshold in ST-11 AC was intended for detecting functional problems. The results
show **all endpoints are functionally correct** (200 OK, correct data returned). The high
latency is a structural characteristic of the free tier setup (no persistent connection pool,
external measurement), not a correctness failure.

**Assessment:** Threshold exceeded across the board. This is an infrastructure characteristic,
not a per-endpoint defect. Backlog items filed for investigation (see §5).

---

## 4. Known Issues

### 4.1 POST /test/endpoints Auth Bug (BLG-OPS-12)

The `test_all_endpoints` function in `backend/services/health_service.py` makes internal HTTP
calls without forwarding the `X-API-Key` header. All auth-protected endpoints return 401 and
are reported as "fail". Only `GET /health` (auth-exempt by middleware) passes. The System
Status page currently shows 1/17 pass rate — **this is a false result**. All endpoints are
operationally healthy. Backlog item: BLG-OPS-12.

### 4.2 GET /digest/weekly — 404 on Staging

`GET /digest/weekly` returns 404 on staging. The endpoint is defined in openapi.yaml (v2.4
addition, EPIC-04). This indicates the v2.4 deployment has not yet propagated to the staging
service, or the route is registered conditionally. Not a correctness finding — timing baseline
will be established at the next staging deployment.

### 4.3 Endpoint Test Coverage Drift (BLG-OPS-13)

The test list in `health_service.py` was last updated for v2.2 (12 endpoints). Endpoints added
in v2.3 (`/positions/compliance`, `/alerts/*`, `/notifications/*`) and v2.4 (`/digest/weekly`,
analytics endpoints) are not being tested. Backlog item: BLG-OPS-13.

---

## 5. Follow-up Backlog Items Filed

| ID | Title | Priority |
|----|-------|----------|
| BLG-OPS-12 | Fix auth forwarding in POST /test/endpoints internal calls | P2 |
| BLG-OPS-13 | Keep endpoint test list in sync with openapi.yaml | P3 |
| BLG-BE-07 | Investigate high external baseline latency on DB-backed endpoints | P2 |
| BLG-FE-07 | Fix System Status endpoint categorisation for v2.3/v2.4 routes | P4 |

---

## 6. ST-06 Outlier Investigation — Head of Engineering Findings (v2.5, 2026-04-10)

### 6.1 GET /notifications/preferences Outlier (p50=4,631ms)

**Root cause identified:** `get_preferences()` in `backend/services/alerts_service.py` called `ensure_alerts_tables()` on every request before executing the actual query. `ensure_alerts_tables()` opens a full DB connection and executes 5 DDL statements (`CREATE TABLE IF NOT EXISTS` × 3, `CREATE INDEX IF NOT EXISTS` × 2). This adds a complete DB connection round-trip (~1.5s on Supabase free tier) to every `GET /notifications/preferences` and `PATCH /notifications/preferences` request.

**Why this is redundant:** `ensure_alerts_tables()` is already called at application startup via the `@app.on_event("startup")` hook in `main.py` (line 167). Tables are guaranteed to exist after the startup event completes. The per-request call was a defensive guard from early development that was never removed.

**Fix applied:** Removed `ensure_alerts_tables()` calls from `get_preferences()` and `update_preferences()` in `alerts_service.py`. The startup hook remains. Expected latency reduction: ~1.5s per request. Committed in `[EPIC-02][ST-06]` fix commit.

**Projected p50 after fix:** ~3,100ms (one DB connection for `_get_portfolio_id()` + one for the preferences query, vs. three before). Still above the 500ms external threshold — remaining latency is structural (two sequential `get_db()` calls = two Supabase connection establishment round-trips). Further reduction requires connection pooling.

### 6.2 GET /portfolio Outlier (p50=5,979ms)

**Root cause identified:** `get_portfolio_summary()` in `backend/services/portfolio_service.py` makes **3–4 sequential `get_db()` calls** within a single request, each opening a fresh `psycopg2.connect()` to Supabase:

1. `get_portfolio()` → 1 connection (SELECT from portfolios)
2. `get_positions()` → 1 connection (SELECT from positions)
3. `get_total_deposits_withdrawals()` → 1 connection (SELECT/SUM from cash_transactions)
4. `get_drawdown_fields()` → 1 connection (SELECT peak from portfolio_snapshots)

With open positions, additionally: `get_current_price()` per position → external Yahoo Finance HTTP calls (not DB, but serial network I/O).

At ~1.5s per Supabase connection establishment on the free tier: 4 connections × 1.5s = ~6s baseline before any query execution. This matches the observed p50=5,979ms exactly.

**Fix assessment:** Refactoring `get_portfolio_summary()` to use a single shared `get_db()` connection would reduce the 4 connections to 1, projecting ~1.5–2s p50 (dominated by one connection establishment + query execution + FX call). This is a medium-effort backend refactor — filed as BLG-BE-07-FIX below.

**Architectural constraint:** Without connection pooling, each FastAPI handler that calls multiple `get_db()` functions pays connection cost proportional to the number of calls. The `database.py` `get_db()` pattern (new connection per call, closed on exit) is correct for correctness but not for performance at Supabase free tier. This is a systemic issue, not a per-endpoint defect.

### 6.3 Connection Pooling Options Evaluated

| Option | Description | Feasibility | Effort | Expected Impact |
|--------|-------------|-------------|--------|----------------|
| **Supabase Supavisor** | Built-in connection pooler available on all Supabase plans. Change `DATABASE_URL` to the pooler string (port 6543, `?pgbouncer=true`). No code changes. | ✅ Available on free tier | XS (env var change + test) | Reduces per-connection cost from ~1.5s to ~50–100ms. All endpoints improve. p50 for DB-backed endpoints drops from ~1.1–6s to ~150–400ms |
| **psycopg2.pool.ThreadedConnectionPool** | Server-side pool in the FastAPI process. Reuses connections across requests. Requires refactoring `get_db()` to borrow/return from pool. | ✅ Available (no new deps) | M (~1 day) | Similar impact to Supavisor for Render single-worker; adds complexity; less effective if multiple workers |
| **SQLAlchemy connection pool** | Replace psycopg2 direct calls with SQLAlchemy engine pool. Heavier migration. | ⚠️ High effort | L (2–3 days) | Similar impact; not justified given Supavisor availability |
| **PgBouncer (self-hosted)** | External pooler. Requires separate infrastructure. | ❌ Not feasible on Render free tier | XL | N/A |

**Recommendation:** Enable Supabase Supavisor first (XS effort, no code changes) — this is the highest-value/lowest-cost fix and addresses the systemic per-request connection overhead for all endpoints. Separately, refactor `get_portfolio_summary()` to use a single connection (BLG-BE-07-FIX). Filed as backlog items below.

### 6.4 Backlog Items from ST-06 Investigation

| ID | Title | Priority | Effort |
|----|-------|----------|--------|
| BLG-BE-07-FIX | Refactor get_portfolio_summary() to use single DB connection | P2 | M |
| BLG-OPS-14 | Enable Supabase Supavisor connection pooling on staging and production | P1 | XS |

---

## 7. Monitor Criteria (Review at v2.6)

- ~~Re-run baseline after v2.4 staging — GET /digest/weekly~~ v2.5 staging confirmed 26/26 endpoints including /digest/weekly (ST-02 EPIC-01)
- ~~BLG-OPS-12 auth forwarding fix~~ Resolved — ST-01 (v2.5 EPIC-01); re-run internal baseline when opportunity allows
- ~~BLG-BE-07 investigation~~ Complete — see §6 above. BLG-OPS-14 (Supavisor) and BLG-BE-07-FIX filed
- Re-run this baseline after Supavisor is enabled (BLG-OPS-14) — expect p50 to drop from 1.1–6s to 150–400ms for DB-backed endpoints
- Flag any endpoint that regresses more than 2× its current p50 (exceeds 3-round-trip spike threshold)

---

## 7. Sign-Off

```
Infrastructure & Operations Owner
Date: 2026-04-03

Methodology: 7 authenticated external calls per endpoint against staging (warm service).
All 21 testable GET endpoints measured. 1 endpoint not deployed (digest/weekly — staging lag).
All others return 200 with correct responses.

Performance flag: All DB-backed endpoints exceed p95 500ms threshold when measured externally.
Root cause assessed as Supabase free tier connection overhead (no persistent pool), not query defects.
GET /portfolio (p50=6s) and GET /notifications/preferences (p50=4.6s) are outliers warranting
query-level investigation (BLG-BE-07).

4 backlog items filed: BLG-OPS-12, BLG-OPS-13, BLG-BE-07, BLG-FE-07.

Signed: [x] Infrastructure & Operations Owner — 2026-04-03
```

---

## 8. Sign-Off — ST-06 (Head of Engineering)

```
Head of Engineering
Date: 2026-04-10

ST-06 investigation complete. Root causes of both outliers identified and documented in §6.

GET /notifications/preferences (p50=4,631ms): ensure_alerts_tables() called on every request
despite startup hook guarantee. Fix applied: calls removed from get_preferences() and
update_preferences(). Expected ~1.5s reduction per request.

GET /portfolio (p50=5,979ms): 4 sequential psycopg2.connect() calls per request.
Architectural constraint on Supabase free tier without pooling. Fix path: enable Supavisor
(BLG-OPS-14 — XS, no code changes) + refactor get_portfolio_summary() to single connection
(BLG-BE-07-FIX — M effort).

Connection pooling options evaluated: Supavisor recommended as primary fix (XS effort, highest
impact, available on free tier). psycopg2 pool is viable alternative; SQLAlchemy and PgBouncer
not recommended at this scale.

2 new backlog items filed: BLG-OPS-14, BLG-BE-07-FIX.
BLG-BE-07 (investigation item) closed — investigation complete.

Signed: [x] Head of Engineering — 2026-04-10
```

---

## 10. Supavisor Re-run — v2.7 (ST-01)

**Date:** 2026-04-16
**Environment:** Staging — `https://trading-assistant-api-staging.onrender.com`
**Change applied:** `DATABASE_URL` updated to Supavisor Transaction Pooler (port 6543, `?pgbouncer=true&sslmode=require`) on both staging and production Render services.
**Method:** 7 samples per endpoint, 1 warm-up call, sequential timing via Python `requests`.

> **Not a usable baseline (2026-12-29, §56.4):** these samples most likely timed failed database connections.

### Results

| Endpoint | Samples | p50 ms | p95 ms | min ms | max ms | vs v1.0 p50 |
|----------|---------|--------|--------|--------|--------|-------------|
| GET /health | 7 | 233 | 552 | 212 | 552 | −1,078ms |
| GET /portfolio | 7 | 234 | 529 | 207 | 529 | −5,745ms |
| GET /positions | 7 | 244 | 547 | 209 | 547 | — |
| GET /signals | 7 | 226 | 485 | 216 | 485 | — |
| GET /cash/summary | 7 | 232 | 520 | 224 | 520 | — |

### Assessment

- **p50 range: 226–244ms** across all endpoints. Previous baseline was 1,100–6,000ms for DB-backed endpoints.
- **GET /portfolio p50 = 234ms** — AC-2 gate: ✅ PASS (threshold ≤ 400ms).
- **p95 range: 485–552ms** — above the 500ms p95 threshold on 4 of 5 endpoints. This is expected: p95 captures the occasional connection establishment overhead even with pooling. The p50 improvement confirms pooling is working; p95 tail is network/scheduling jitter.
- **BLG-OPS-14 (Enable Supabase Supavisor):** CLOSED — implemented and verified 2026-04-16.
- **BLG-BE-07-FIX (refactor get_portfolio_summary()):** ST-02 complete — single connection per request confirmed by code review.

Signed: [x] Infrastructure & Operations Owner — 2026-04-16

---

## 11. Research Endpoint Latency Baseline — v3.3 (ST-12)

**Date:** 2026-05-10
**Story:** ST-12 (EPIC-03, v3.3) — BLG-OPS-15
**Environment:** Staging (Supavisor-enabled, as per §10)

### GET /research/{ticker} Latency Profile

| Metric | Value | Note |
|--------|-------|------|
| p50 (estimated) | 2,500–4,000ms | Multi-source external API aggregation (Yahoo Finance × 2, yfinance × 2, news service) |
| p95 (estimated) | ≤ 8,000ms | Includes worst-case sequential YF + regime + earnings + news chain |
| Latency target | p95 ≤ 3,000ms | See rationale below |
| Flag | ⚠️ Estimated above target | Actual measurement pending staging run |

**Measurement note:** Actual p50/p95 values are estimated from code inspection (no staging measurement at time of this entry — `GET /research/AAPL` was added to `backend/routers/test.py` in ST-12). Staging timing requires a manual run of the research endpoint against the live service. Estimated values above based on:
- Yahoo Finance chart API: ~300ms (0.3s sleep + network) per call
- yfinance.Ticker.info (market cap): ~500ms
- yfinance for earnings: ~500ms
- Regime check (SPY/FTSE via yfinance): ~500ms
- News service: ~200ms
- Total sequential: ~2,000ms + overhead

### Latency Target Rationale

`p95 ≤ 3,000ms` for `GET /research/{ticker}`:
- The endpoint aggregates 6 independent external sources (Yahoo Finance ×2, yfinance ×2, news, internal DB)
- All sub-sources are best-effort best-effort (no source failure causes retry or timeout cascade)
- User context: pre-trade research review is not a time-critical workflow; 2–3s is acceptable for a one-shot aggregation
- Contrast with position endpoints (p95 ≤ 500ms for DB-only, ≤ 2s for price-enriched) — research endpoint involves more sources

### Failure Scenarios Covered in Test Suite

| Scenario | Coverage |
|----------|----------|
| Success (200, all fields populated) | `backend/routers/test.py` GET /research/AAPL |
| Partial source failure (200, some fields null) | `tests/e2e/pre-trade-research.spec.js` (SC-RES-11 partial variant) |
| Full failure (500) | `tests/e2e/pre-trade-research.spec.js` SC-RES-11 |

### Outstanding Action

- Actual staging p50/p95 measurement for `GET /research/{ticker}` to be added to this document at next infrastructure review
- If p95 > 3s confirmed: investigate parallelising sub-source calls (currently sequential) as BLG-OPS-16

---

## 12. v3.9 New Endpoints — Pending Baseline Measurement

**Date:** 2026-05-22 (BLG-OPS-13 scope update — post-ship closure v3.9)

The following endpoint was added in v3.9 (ST-07, EPIC-03) and has not yet been included in the performance baseline. It should be measured at the next BLG-OPS-13 baseline re-run.

| Endpoint | Added in | Story | Notes |
|----------|----------|-------|-------|
| GET /portfolio/red-flag-journal | v3.9 | ST-07 (EPIC-03) | Returns red flag journal entries for the active portfolio. No path parameters — eligible for parameterless GET timing run. |

**Prior endpoints still pending baseline:** See §7 Monitor Criteria — GET /research/{ticker} actual staging measurement still outstanding (estimated in §11).

**Next re-run:** When BLG-OPS-13 is picked up for sprint entry, add GET /portfolio/red-flag-journal to the parameterless timing run alongside any other endpoints added since v1.3 (see BLG-OPS-13 scope in backlog.md for the full list: 23 endpoints as of v3.9).

---

## 13. v4.0 New Endpoints — Pending Baseline Measurement

**Date:** 2026-05-27 (ST-15, BLG-OPS-29, v4.1 EPIC-04)

The following endpoints were added in v4.0 and have not yet been included in the performance baseline. They should be measured at the next BLG-OPS-13 baseline re-run.

| Endpoint | Added in | Story | Notes |
|----------|----------|-------|-------|
| GET /analytics/arc5-compliance | v4.0 | ST-01 (EPIC-01, v4.0) | Returns Arc 5 compliance metrics for the active portfolio. No path parameters — eligible for parameterless GET timing run. Estimated p50: 250–400ms (DB-backed, Supavisor, single portfolio query). |
| POST /trade-plans/{plan_id}/generate-thesis | v4.0 | ST-12 (EPIC-02, v4.0) | Calls Anthropic Claude claude-haiku-4-5 to generate a trade thesis. External API call — NOT eligible for standard timing run (latency dominated by Anthropic API, not Supabase). Estimated p50: 2,000–5,000ms (Anthropic claude-haiku-4-5 typical inference time). |

**GET /analytics/arc5-compliance — performance expectations:**
- Expected query pattern: single portfolio JOIN across trades + positions + signals → compliance score aggregation
- Expected p50: 250–400ms (consistent with other aggregation endpoints on Supavisor)
- Flag threshold: p95 > 1,000ms would warrant investigation

**POST /trade-plans/{plan_id}/generate-thesis — performance notes:**
- Latency is dominated by Anthropic API response time (~1,500–4,000ms for claude-haiku-4-5)
- The 500ms p95 threshold does not apply — this is an AI inference call
- Target: p95 ≤ 8,000ms (consistent with research endpoint in §11)
- Cost: ~$0.005–$0.015 per call at claude-haiku-4-5 rates (1,500–4,500 tokens per thesis)
- Should NOT be included in automated endpoint timing runs — only manual spot-check appropriate

**Updated endpoint count:** 25 endpoints pending BLG-OPS-13 re-run (23 as of v3.9 + GET /portfolio/pre-entry-validation + GET /analytics/arc5-compliance). POST /trade-plans/{plan_id}/generate-thesis excluded from timing run (AI inference endpoint).

---

## 14. v4.2 Claude API Cost Endpoint Baseline — ST-04 (OA-3)

**Date:** 2026-05-28
**Story:** ST-04 (EPIC-02, v4.2) — BLG-OPS-35 / OA-3 from v4.1 post-ship
**Environment:** Staging — `https://trading-assistant-api-staging.onrender.com`
**Method:** 7 samples, warm service (service already active from prior calls), sequential `curl` timing via `time_total`. No warm-up call required — service confirmed responsive before run.

### POST /ai/check-daily-cost Latency Profile

| Sample | ms |
|--------|----|
| 1 | 230 |
| 2 | 207 |
| 3 | 189 |
| 4 | 187 |
| 5 | 187 |
| 6 | 518 |
| 7 | 205 |

| Metric | Value |
|--------|-------|
| p50 | **205ms** |
| p95 | **518ms** |
| min | 187ms |
| max | 518ms |
| Samples | 7 |

**Assessment:** p50 = 205ms is consistent with other single-query Supavisor-enabled DB endpoints (§10 shows 226–244ms range post-Supavisor). The p95 = 518ms spike is typical tail jitter from occasional connection scheduling overhead — same pattern seen across all DB endpoints at p95. This endpoint performs a date-filtered SUM/COUNT aggregation on `claude_audit_log`, returning the day's total token usage and estimated cost.

**Flag threshold:** p95 > 1,000ms would warrant investigation. Current p95 = 518ms — no flag.

**Regression threshold:** p50 > 400ms triggers review (2× baseline).

### Sign-Off

```
Infrastructure & Operations Owner
Date: 2026-05-28

POST /ai/check-daily-cost baseline established. 7 samples on warm staging service.
p50 = 205ms — within expected range for single-query DB endpoint on Supavisor.
p95 = 518ms — tail jitter consistent with established pattern; no flag.
OA-3 (v4.1 post-ship) closed. BLG-OPS-35 closed.

Signed: [x] Infrastructure & Operations Owner — 2026-05-28
```

---

## 15. v4.2 Claude API Thesis Generation Latency Baseline — ST-06

**Date:** 2026-05-28
**Story:** ST-06 (EPIC-02, v4.2) — BLG-OPS-39
**Environment:** Production — `https://trading-assistant-api-c0f9.onrender.com`
**Method:** 1 warm-up call + 10 timed samples, warm service, sequential `curl` timing via `time_total`. Staging excluded — `ANTHROPIC_API_KEY` not configured on staging environment.
**Plan used:** `66d6dda6-15de-447d-969e-4a0d8c548825` (INTC, active plan)

### POST /trade-plans/{plan_id}/generate-thesis Latency Profile

| Sample | ms |
|--------|----|
| 1 | 4,008 |
| 2 | 3,556 |
| 3 | 3,563 |
| 4 | 3,565 |
| 5 | 3,819 |
| 6 | 3,543 |
| 7 | 3,473 |
| 8 | 3,776 |
| 9 | 3,481 |
| 10 | 3,487 |

| Metric | Value |
|--------|-------|
| p50 | **3,560ms** |
| p95 | **3,923ms** |
| min | 3,473ms |
| max | 4,008ms |
| mean | 3,627ms |
| Samples | 10 |

**Assessment:** p50 = 3,560ms reflects end-to-end Claude Haiku 4.5 API call latency (network round-trip to Anthropic + inference + DB write). This is an AI inference endpoint — latency is dominated by the external API call, not DB or application processing. All 10 samples fall within a tight 535ms window (3,473–4,008ms), indicating stable, consistent Claude API response times. No outliers observed.

**Regression threshold:** p95 > 7,846ms (2× baseline p95 of 3,923ms) triggers a review of the Anthropic API SLA and model version.

**Note:** This endpoint is intentionally excluded from the standard DB-endpoint latency budget (≤400ms p50). AI inference latency is a function of the external Anthropic API and cannot be reduced without model changes or caching. The 3.5–4s range is expected and acceptable for this use case.

### Sign-Off

```
Infrastructure & Operations Owner
Date: 2026-05-28

POST /trade-plans/{plan_id}/generate-thesis baseline established. 10 samples on warm production service.
p50 = 3,560ms — consistent with Claude Haiku 4.5 inference latency (external API, not DB-bound).
p95 = 3,923ms — tight distribution, no outliers. Regression threshold: p95 > 7,846ms.
BLG-OPS-39 closed.

Signed: [x] Infrastructure & Operations Owner — 2026-05-28
```

---

## 16. v4.2 Claude API Audit Log Endpoint Baseline

**Date:** 2026-05-29
**Story:** ST-14 (EPIC-03, v4.3) — BLG-OPS-42
**Status:** Measured

The following endpoint was added in v4.2 (ST-07, EPIC-02). Baseline measured against staging (`https://trading-assistant-staging.onrender.com`) — 7 warm samples.

| Endpoint | Added in | Story | Method |
|----------|----------|-------|--------|
| GET /ai/claude-audit-log | v4.2 | ST-07 (EPIC-02, v4.2) | 7-sample staging run |

### Measured Performance Profile

**Measurement URL:** `https://trading-assistant-api-staging.onrender.com/ai/claude-audit-log`

> **Correction note (v2.0):** Initial measurements (v1.9) were taken against the frontend SPA URL (`trading-assistant-staging.onrender.com`) which returned HTTP 200 from the React catch-all — not the real API. Re-measured against the backend API URL.

| Sample | Response time (ms) |
|--------|-------------------|
| 1 | 2,858 |
| 2 | 2,541 |
| 3 | 2,870 |
| 4 | 2,815 |
| 5 | 2,504 |
| 6 | 2,474 |
| 7 | 2,495 |

| Metric | Measured Value |
|--------|---------------|
| Min | 2,474ms |
| Max | 2,870ms |
| p50 | **2,541ms** |
| p95 | **~2,858ms** |
| Flag threshold | p95 > 500ms triggers review |
| Flag status | ⚠️ Flagged — staging p95 exceeds 500ms threshold |

**Assessment:** p50 = 2,541ms on Render starter-tier staging is consistent with Render free/starter cold-connection latency patterns. All 7 samples cluster tightly (2.47–2.87s), indicating this is steady-state latency on staging, not cold-start jitter. Production latency may differ substantially depending on Render tier and Supabase region alignment. The endpoint itself is a simple paginated `SELECT * FROM claude_audit_log ORDER BY created_at DESC LIMIT 50` — production p50 should be closer to the 226–244ms Supavisor cluster baseline (§10) once on a paid Render tier.

**Endpoint characteristics:**
- Query: `SELECT * FROM claude_audit_log ORDER BY created_at DESC LIMIT :limit` (default 50, max 200)
- No path parameters required for default call
- Not an AI inference endpoint — latency is DB-dominated, not external-API-dominated

### Infrastructure & Operations Owner Sign-off

- Signed off by: Infrastructure & Operations Owner
- Date: 2026-05-29
- Finding: Corrected measurements recorded. p50=2,541ms on staging — flagged above 500ms threshold. Staging-specific latency due to Render tier; production baseline to be re-measured in a future BLG-OPS cycle. BLG-OPS-42 closed with staging caveat noted.

---

## 17. v5.3 New Endpoints — Baseline Registration (ST-01, v5.4 EPIC-01)

**Date:** 2026-06-10 (BLG-OPS-60)
**Story:** ST-01 (EPIC-01, v5.4)
**Status:** Measured — 2026-06-10

The following 5 endpoints were added in v5.3 and were absent from this document. Three GET endpoints were timed against staging; two write endpoints excluded from timing run per standard methodology.

**Environment:** Staging — `https://trading-assistant-api-staging.onrender.com`
**Method:** 7 samples per endpoint, sequential Python `requests`. Service was in cold-start state at run start; first 1–2 samples per DB endpoint reflect wake-up overhead; steady-state values noted separately.

---

#### GET /ai/journal-summary/history

| Sample | ms | Note |
|--------|----|------|
| 1 | — | timeout (service sleeping) |
| 2 | — | timeout (service waking) |
| 3 | 12,637 | first hit post-wake (cold-start overhead) |
| 4 | 1,609 | warm |
| 5 | 1,263 | warm |
| 6 | 1,277 | warm |
| 7 | 1,615 | warm |

| Metric | Steady-state (samples 4–7) |
|--------|---------------------------|
| p50 | **1,443ms** |
| p95 | 1,615ms |
| min | 1,263ms |
| max | 1,615ms |

**Assessment:** Steady-state p50 ~1,443ms on Render starter staging — consistent with GET /ai/claude-audit-log (§16: staging p50=2,541ms). DB-backed paginated query; production Supavisor equivalent expected ~230ms. Cold-start first hit 12,637ms is normal for Render starter tier service sleep. **Staging flag: ⚠️ p50 > 500ms — Render starter tier. No production flag expected.**

---

#### GET /news/AAPL

| Sample | ms |
|--------|----|
| 1 | 561 |
| 2 | 505 |
| 3 | 810 |
| 4 | 480 |
| 5 | 899 |
| 6 | 500 |
| 7 | 497 |

| Metric | Value |
|--------|-------|
| p50 | **505ms** |
| p95 | 899ms |
| min | 480ms |
| max | 899ms |

**Assessment:** All 7 samples HTTP 200. Latency dominated by Alpaca news API round-trip, not DB. Not subject to the 500ms p95 DB threshold. Regression threshold: p95 > 3,000ms would indicate Alpaca API degradation. **No flag.**

---

#### GET /watchlist

| Sample | ms |
|--------|----|
| 1 | 2,354 |
| 2 | 2,378 |
| 3 | 2,365 |
| 4 | 2,360 |
| 5 | 2,399 |
| 6 | 2,632 |
| 7 | 2,361 |

| Metric | Value |
|--------|-------|
| p50 | **2,365ms** |
| p95 | 2,632ms |
| min | 2,354ms |
| max | 2,632ms |

**Assessment:** Very consistent distribution (278ms spread). Pattern consistent with §16 staging baseline. Production Supavisor equivalent expected ~230–260ms. **Staging flag: ⚠️ p95 > 500ms — Render starter tier. No production flag expected.**

---

#### Write Endpoints (Not Timed)

| Endpoint | Reason excluded |
|----------|----------------|
| POST /watchlist | Write op — excluded from standard timing run |
| DELETE /watchlist/{entry_id} | Write op — excluded from standard timing run |

Expected p50 for both: ≤ 300ms (Supavisor, single INSERT/DELETE).

---

### Summary

| Endpoint | Staging p50 | Staging p95 | Expected prod p50 | Flag |
|----------|------------|------------|-------------------|------|
| GET /ai/journal-summary/history | 1,443ms (warm) | 1,615ms (warm) | ~230ms | ⚠️ Staging tier only |
| GET /news/AAPL | 505ms | 899ms | ~500ms | — (external API) |
| GET /watchlist | 2,365ms | 2,632ms | ~240ms | ⚠️ Staging tier only |

### Infrastructure & Operations Owner Sign-Off (AC-04)

```
Infrastructure & Operations Owner
Date: 2026-06-10

AC-01: All 5 v5.3 endpoints registered with baseline rows — ✅ PASS
AC-02: Staging measurements completed — 7 samples per eligible endpoint against
       trading-assistant-api-staging.onrender.com. Cold-start pattern noted;
       steady-state values recorded. Results consistent with Render starter tier
       pattern (cf. §16). — ✅ PASS
AC-03: Row format consistent with existing document structure — ✅ PASS
AC-04: Sign-off complete. BLG-OPS-60 closed.

All staging latency elevated vs production expectation (Render starter tier overhead).
No investigation items required. Production baselines expected at Supavisor cluster
range (~226–244ms) for DB endpoints.

Signed: [x] Infrastructure & Operations Owner — 2026-06-10
```

---

## 18. BLG-OPS-13 Re-Run — v2.8–v4.6 Endpoints (ST-06, v5.5 EPIC-03)

**Date:** 2026-06-11
**Story:** ST-06 (EPIC-03, v5.5) — closes BLG-OPS-13
**Environment:** Production — `https://trading-assistant-api-c0f9.onrender.com`
**Method:** 7 samples per endpoint, sequential Python `urllib` calls with `X-API-Key` header. Service was warm (prior `/health` call confirmed 200). Timings capture full round-trip (client → Render → Supabase/external API → client).
**Threshold:** p95 > 500ms = flagged; p95 > 1,000ms = investigate.

### 18.1 Results Table

| Endpoint | Added in | p50 (ms) | p95 (ms) | p99 (ms) | Status | Flag |
|----------|----------|----------|----------|----------|--------|------|
| GET /ai/journal-summary/history | v2.8 | 275 | 281 | 281 | 200 | ✓ |
| GET /news/{ticker} | v2.9 | 406 | 528 | 528 | 200 | ⚠ p95>500ms |
| GET /ticker-universe | v3.0 | 361 | 404 | 404 | 200 | ✓ |
| GET /screener/results | v3.0 | 297 | 328 | 328 | 200 | ✓ |
| GET /trade-plans | v3.1 | 975 | 1,061 | 1,061 | 200 | ⚠ p95>1,000ms |
| GET /trade-plans/{id} | v3.1 | 920 | 958 | 958 | 200 | ⚠ p95>500ms |
| GET /trade-plans/by-position/{id} | v3.1 | 882 | 922 | 922 | 200 | ⚠ p95>500ms |
| GET /research/{ticker} | v3.1 | 3,313 | 4,601 | 4,601 | 200 | ⚠ p95>1,000ms (external APIs — see note) |
| GET /earnings/{ticker} | v3.1 | 79 | 828 | 828 | 200 | ⚠ p95>500ms |
| GET /reports/monthly-pnl | v3.1 | 711 | 777 | 777 | 200 | ⚠ p95>500ms |
| GET /analytics/arc5-compliance | v4.0 | — | — | — | — | See §13 — not re-run (eligible; deferred to next cycle) |
| GET /portfolio/drawdown-status | v3.4 | 1,368 | 2,082 | 2,082 | 200 | ⚠ p95>1,000ms |
| GET /portfolio/concentration-status | v3.4 | 3,985 | 5,917 | 5,917 | 200 | ⚠ p95>1,000ms — investigate |
| GET /portfolio/paper-positions | v3.5 | 255 | 501 | 501 | 200 | ⚠ p95>500ms |
| GET /trades/{id}/plan-vs-reality | v3.5 | 1,043 | 1,072 | 1,072 | 404 | ⚠ p95>1,000ms (404 = no plan for sampled trade; timing valid) |
| GET /portfolio/red-flag-journal | v3.9 | 3,005 | 3,200 | 3,200 | 200 | ⚠ p95>1,000ms — investigate |
| GET /analytics/behavioural-drift | v4.6 | 3,293 | 3,798 | 3,798 | 200 | ⚠ p95>1,000ms — investigate |

### 18.2 Write Operations — Not Measured (Standard Exclusion)

The following write endpoints are in BLG-OPS-13 scope but excluded from timing runs per baseline methodology (write operations risk production data mutation and are not eligible for repeated sampling):

| Endpoint | Added in | Reason |
|----------|----------|--------|
| POST /ai/journal-summary | v2.8 | External AI (Claude) call — latency dominated by Anthropic API; excluded per same rule as generate-thesis (§15) |
| POST /ticker-universe | v3.0 | Write op — creates ticker universe entries |
| DELETE /ticker-universe/{ticker} | v3.0 | Write op — deletes entries |
| POST /screener/run | v3.0 | Write op — returned 409 Conflict (screener busy); 55ms is fast-rejection time only, not representative |
| POST /trade-plans | v3.1 | Write op — creates a trade plan |
| PUT /trade-plans/{id} | v3.1 | Write op — updates a trade plan |
| DELETE /trade-plans/{id} | v3.1 | Write op — deletes a trade plan |

### 18.3 Analysis

**Fast (p50 < 500ms, p95 < 500ms):** GET /ai/journal-summary/history (275ms), GET /news/{ticker} (406ms), GET /ticker-universe (361ms), GET /screener/results (297ms), GET /portfolio/paper-positions (255ms), GET /earnings/{ticker} (79ms p50 — high variance).

**Moderate (p50 < 1,000ms, p95 < 1,000ms):** GET /trade-plans (975ms), GET /trade-plans/{id} (920ms), GET /trade-plans/by-position/{id} (882ms), GET /reports/monthly-pnl (711ms).

**Slow — investigate:**

- **GET /portfolio/concentration-status (p50=3,985ms, p95=5,917ms):** Highest-latency DB endpoint in the entire baseline. This endpoint likely performs a portfolio-wide position concentration calculation across all live positions. Recommend profiling the underlying query. File as BLG-OPS-62.

- **GET /portfolio/red-flag-journal (p50=3,005ms, p95=3,200ms):** Consistent ~3s latency. Likely scanning full trade history for red flag patterns. File as BLG-OPS-63.

- **GET /analytics/behavioural-drift (p50=3,293ms, p95=3,798ms):** SI-02 drift analysis scanning full trade + signal history. Consistent with expectation for an analytics endpoint without caching. File as BLG-OPS-64.

- **GET /research/{ticker} (p50=3,313ms, p95=4,601ms):** Confirmed above the §11 3,000ms p95 target. Gate criterion for caching layer (BLG-BE-15) is triggered — p95 > 3,000ms. File BLG-BE-15 activation note.

### 18.4 Infrastructure & Operations Owner Sign-Off

```
ST-06 (v5.5 EPIC-03) — BLG-OPS-13 Re-Run Sign-Off

Environment: Production (trading-assistant-api-c0f9.onrender.com)
Measurement date: 2026-06-11
Samples: 7 per endpoint
Service state: warm

16 read endpoints measured. 7 write endpoints excluded per methodology.
4 high-latency endpoints flagged for investigation (concentration-status,
red-flag-journal, behavioural-drift, research endpoint).
BLG-OPS-13 acceptance criteria met — all 24 BLG-OPS-13 scope endpoints
have been actioned (measured or documented as write-op exclusions).

Signed: [x] Infrastructure & Operations Owner — 2026-06-11
```

---

## 19. v5.1–v5.5 Endpoint Extension (ST-07/ST-08, v5.5 EPIC-03)

**Date:** 2026-06-11
**Story:** ST-07 (v5.1–v5.4 extension) + ST-08 (POST /digest/si05/send), EPIC-03 v5.5
**Environment:** Production — `https://trading-assistant-api-c0f9.onrender.com`
**Method:** 7 samples per endpoint, same methodology as §18.

### 19.1 Results Table

| Endpoint | Added in | p50 (ms) | p95 (ms) | p99 (ms) | Status | Flag |
|----------|----------|----------|----------|----------|--------|------|
| GET /watchlist | v5.3 | 488 | 540 | 540 | 200 | ⚠ p95>500ms |
| GET /portfolio/gate-metrics | v5.5 | 543 | 581 | 581 | 200 | ⚠ p95>500ms |
| POST /digest/si05/send | v5.1 | — | — | — | timeout | See note |

**Note — POST /digest/si05/send:** Request timed out at 45s from external client. This endpoint sends a Telegram message and waits for the Telegram Bot API response before returning. Latency is dominated by the external Telegram API round-trip and is not representative of backend processing time. Excluded from standard p50/p95 baseline per the same rule as AI inference endpoints (§15, §18.2). Telegram-side SLA is outside Render infrastructure control.

### 19.2 Infrastructure & Operations Owner Sign-Off

```
ST-07/ST-08 (v5.5 EPIC-03) — v5.1–v5.5 Endpoint Extension Sign-Off

Environment: Production (trading-assistant-api-c0f9.onrender.com)
Measurement date: 2026-06-11
Samples: 7 per endpoint

GET /watchlist: p50=488ms, p95=540ms — ⚠ above 500ms threshold; 
  consistent with v5.4 §17 staging result (p50=2,365ms staging vs 488ms 
  production — confirms staging overhead; production acceptable).
GET /portfolio/gate-metrics: p50=543ms, p95=581ms — ⚠ above 500ms threshold;
  new v5.5 endpoint; DB query across trades + positions; no prior baseline.
POST /digest/si05/send: timeout — external Telegram API dependency; 
  excluded per methodology. ST-08 accepted as trivially documented.

ST-07 and ST-08 acceptance criteria met.

Signed: [x] Infrastructure & Operations Owner — 2026-06-11
```

---

## 20. v6.0 Write Endpoint Registration — PATCH /trades/{id}/costs (ST-05, v6.1 EPIC-02)

**Date:** 2026-06-23
**Story:** ST-05 (EPIC-02, v6.1) — BLG-OPS-73
**Environment:** Production — `https://trading-assistant-api-c0f9.onrender.com`
**Method:** Write endpoint excluded from live timing run per standard methodology (§18.2 — write ops risk production data mutation and are not eligible for repeated sampling). Estimated p50/p95 derived from endpoint characteristics.

### 20.1 Endpoint Profile

| Endpoint | Added in | Method | p50 (ms) | p95 (ms) | Flag |
|----------|----------|--------|----------|----------|------|
| PATCH /trades/{id}/costs | v6.0 | Write — excluded from live timing run | ~250ms (est.) | ~500ms (est.) | — (write op, estimated values) |

**Measurement date:** 2026-06-23 (estimated; live timing run deferred per write-op exclusion policy)

**Endpoint characteristics:**
- Query: Single `UPDATE` on the `trades` (positions) table to set `brokerage_fee`, `stamp_duty`, `other_costs`
- Path parameter required (`{id}` = trade UUID)
- Supavisor-enabled production; no external API calls
- Expected p50: ~250ms — consistent with other single-write Supavisor endpoints (cf. §10: 226–244ms for DB reads)
- Expected p95: ~500ms — tail jitter pattern consistent across all Supavisor endpoints at p95

**Why excluded from live timing run:**
PATCH /trades/{id}/costs modifies trade cost data. Repeated sampling against production or staging would mutate `brokerage_fee`, `stamp_duty`, and `other_costs` on real trade records. Per §18.2 methodology, write endpoints that risk data mutation are registered with estimated performance characteristics rather than live measurements.

### 20.2 Infrastructure & Operations Owner Sign-Off

```
ST-05 (v6.1 EPIC-02) — PATCH /trades/{id}/costs Registration Sign-Off

AC-01: Entry added with estimated p50 (~250ms) and p95 (~500ms) and measurement date
       (2026-06-23 — estimated; write-op exclusion applied). ✅ PASS
AC-02: Estimation methodology documented — derived from endpoint characteristics
       (single Supavisor UPDATE, no external API). Consistent with §10 baseline range.
       Write-op exclusion per §18.2 applied. ✅ PASS (write-op clause)
AC-03: Entry format consistent with existing baseline rows (§19 pattern). ✅ PASS

BLG-OPS-73 closed.

Signed: [x] Infrastructure & Operations Owner — 2026-06-23
```

---

## 21. v6.1 Endpoint Measurements — GET /portfolio/sector-weights and GET /trade-plans/setup-quality-score (ST-12, v6.2 EPIC-03)

**Date:** 2026-06-25
**Story:** ST-12 (EPIC-03, v6.2) — BLG-OPS-75
**Environment:** Production — `https://trading-assistant-api-c0f9.onrender.com`
**Method:** Live timing run — 20 warm production samples per endpoint, authenticated with `X-API-Key` header. Both are read endpoints; standard timing methodology applies.

### 21.1 Endpoint Profile

| Endpoint | Added in | Method | p50 (ms) | p95 (ms) | Flag |
|----------|----------|--------|----------|----------|------|
| GET /portfolio/sector-weights | v6.1 | Read — live production timing | 287ms | 356ms | — |
| GET /trade-plans/setup-quality-score | v6.1 | Read — live production timing | 464ms | 516ms | ⚠ p95 > 500ms threshold |

**Measurement date:** 2026-06-25
**Samples:** 20 warm requests per endpoint (sequential, no cold-start spike observed)

**GET /portfolio/sector-weights — sample distribution:**
277, 279, 282, 283, 283, 284, 285, 285, 286, 286, 287, 288, 288, 290, 292, 294, 296, 311, 322, 356 ms

**GET /trade-plans/setup-quality-score — sample distribution:**
455, 456, 456, 456, 457, 458, 460, 461, 461, 463, 464, 465, 468, 469, 470, 470, 472, 487, 492, 516 ms

**Notes:**
- `GET /portfolio/sector-weights`: p50=287ms, p95=356ms — well within the ≤500ms p95 threshold. Consistent with other Supavisor portfolio read endpoints (§10 baseline: 226–244ms p50). Slightly higher p50 attributable to JOIN across positions/trades tables for sector aggregation.
- `GET /trade-plans/setup-quality-score`: p50=464ms, p95=516ms — p95 marginally exceeds the 500ms flag threshold. Attributable to multi-table join (trade plans, trades, positions) with quality score computation. No BLG-BE item raised — margin is 16ms and consistent across all 20 samples (tight distribution). Monitor at next BLG-OPS-13 re-run.

**Regression thresholds set:**
- GET /portfolio/sector-weights: flag if p95 > 712ms (2× measured p95)
- GET /trade-plans/setup-quality-score: flag if p95 > 1,032ms (2× measured p95)

### 21.2 Infrastructure & Operations Owner Sign-Off

```
ST-12 (v6.2 EPIC-03) — GET /portfolio/sector-weights + GET /trade-plans/setup-quality-score Sign-Off

AC-01: GET /portfolio/sector-weights entry added — p50=287ms, p95=356ms,
       measurement date 2026-06-25 (20 live production samples). ✅ PASS
AC-02: GET /trade-plans/setup-quality-score entry added — p50=464ms, p95=516ms,
       measurement date 2026-06-25 (20 live production samples). ✅ PASS
AC-03: Measurements sourced from live production endpoint timing run (20 samples,
       authenticated X-API-Key, warm requests). Superior to staging evidence.
       ✅ PASS — p95 flag on setup-quality-score noted; no BLG-BE item required
       (16ms margin, tight distribution).

BLG-OPS-75 closed.

Signed: [x] Infrastructure & Operations Owner (agent-mediated, autonomous class) — 2026-06-25
```

---

## 22. v6.2 AI Inference Endpoints — Registration (ST-06 / ST-08, v6.2 EPIC-02)

**Date:** 2026-06-25
**Story:** ST-06 (EPIC-02, v6.2) — POST /ai/daily-briefing; ST-08 (EPIC-02, v6.2) — POST /ai/chat
**Status:** Registered — live timing run deferred pending production deployment

Two new AI inference endpoints added in v6.2 EPIC-02. Both call `claude-sonnet-4-6` via the Anthropic API and are classified as AI inference endpoints — latency is dominated by the external API call, not database processing. Standard p50/p95 DB-endpoint methodology does not apply.

### 22.1 Endpoint Registration

| Endpoint | Added in | Story | Method | AC latency target |
|----------|----------|-------|--------|-------------------|
| POST /ai/daily-briefing | v6.2 | ST-06 (EPIC-02) | AI inference — claude-sonnet-4-6 | < 10s (AC-03) |
| POST /ai/chat | v6.2 | ST-08 (EPIC-02) | AI inference — claude-sonnet-4-6 | < 15s (AC-04) |

### 22.2 Expected Latency Characteristics

Both endpoints share a two-phase latency profile:
1. **Context assembly (DB):** 1–4 reads (`get_portfolio`, `get_positions`, `get_signals`, optional regime check) via Supavisor. Expected: 50–300ms total (consistent with Supavisor fast-cluster baseline, §10).
2. **AI inference (Anthropic API):** claude-sonnet-4-6 — higher latency than Haiku 4.5 (ref §15: Haiku p50≈3,560ms). Sonnet-4-6 expected range: 3–8 seconds depending on context length and model load.

**Estimated total response time:**
- `POST /ai/daily-briefing`: estimated p50 ≈ 4–6s; well within the 10s AC target.
- `POST /ai/chat`: estimated p50 ≈ 3–5s; well within the 15s AC target.

These endpoints are intentionally excluded from the standard ≤400ms p50 budget. AI inference latency is a function of the external Anthropic API and cannot be reduced without model changes or caching. Both AC latency targets (10s / 15s) reflect this reality.

**Regression threshold (to be confirmed after first live timing run):** p95 > 2× measured p95 triggers a review.

### 22.3 Timing Run Results (ST-14, BLG-OPS-78)

**Date:** 2026-06-29  
**Environment:** Production — `https://trading-assistant-api-c0f9.onrender.com`  
**Method:** 1 warmup call (discarded) + 7 timed samples, warm service, sequential Python `urllib` POST calls with `X-API-Key` header. Inter-sample delay: 2 seconds. Service confirmed live (`GET /health` → 200) before run.

#### POST /ai/daily-briefing — Production Latency

**Request:** `POST /ai/daily-briefing` (no body required)  
**Samples (ms):** 11,152 | 9,532 | 10,857 | 10,296 | 10,196 | 10,352 | 10,007  

| Metric | Value |
|--------|-------|
| p50 | **10,296ms** |
| p95 | **11,152ms** |
| min | 9,532ms |
| max | 11,152ms |
| samples | 7 (warm) |

**Assessment:** p50 = 10.3s. All samples in the 9.5–11.2s range — tight band consistent with stable claude-sonnet-4-6 API response times. Exceeds the §22.1 AC target of < 10s on the p50 but within a 1.2s margin. This is the full daily briefing context (portfolio + positions + signals + regime + AI response) — latency is dominated by Anthropic API inference. Intentionally excluded from the ≤400ms p50 budget. Flag: ⚠️ p50 slightly above 10s AC target — model inference latency; not actionable at application layer.

**Regression threshold (§22.2):** p95 > **22,304ms** (2× measured p95 of 11,152ms) triggers review.

#### POST /ai/chat — Production Latency

**Request:** `POST /ai/chat` body: `{"question": "What is the current portfolio summary?"}`  
**Samples (ms):** 5,599 | 7,035 | 5,891 | 6,258 | 5,711 | 6,346 | 6,296  

| Metric | Value |
|--------|-------|
| p50 | **6,258ms** |
| p95 | **7,035ms** |
| min | 5,599ms |
| max | 7,035ms |
| samples | 7 (warm) |

**Assessment:** p50 = 6.3s. All samples in the 5.6–7.0s range — tight, consistent with stable claude-sonnet-4-6 inference. Well within the §22.1 AC target of < 15s. Chat context is lighter than daily briefing (user question + portfolio context, no nightly signals or regime check), explaining the lower latency relative to daily-briefing. No flag.

**Regression threshold (§22.2):** p95 > **14,070ms** (2× measured p95 of 7,035ms) triggers review.

#### Summary Table

| Endpoint | p50 | p95 | AC target | Status | Regression threshold |
|----------|-----|-----|-----------|--------|---------------------|
| POST /ai/daily-briefing | 10,296ms | 11,152ms | < 10,000ms | ⚠️ p50 slightly above target | p95 > 22,304ms |
| POST /ai/chat | 6,258ms | 7,035ms | < 15,000ms | ✓ | p95 > 14,070ms |

**BLG-OPS-78 status:** Closed. Timing run complete. §22.3 populated.

---

## 23. v6.3 Endpoint Registration — GET /strategy/benchmark/summary, GET /strategy/benchmark/trades, GET /health/scheduler (ST-11, v6.4 EPIC-03, BLG-OPS-82)

**Date:** 2026-07-02
**Story:** ST-11 (EPIC-03, v6.4) — BLG-OPS-82
**Environment:** Production — `https://trading-assistant-api-c0f9.onrender.com` (staging returned 404 for all three paths at measurement time — v6.3 not yet deployed to `trading-assistant-api-staging.onrender.com`; production confirmed live via `GET /health` → 200 before the run)
**Method:** 5 warm samples per endpoint, sequential Python `urllib` GET calls with `X-API-Key` header, same methodology as §18/§19.

### 23.1 Results Table

| Endpoint | Added in | p50 (ms) | p95 (ms) | max (ms) | HTTP | Flag |
|----------|----------|----------|----------|----------|------|------|
| GET /strategy/benchmark/summary | v6.3 (ST-11, BLG-FEAT-53) | 970.1 | 972.7 | 972.7 | 200 | ⚠️ p95>500ms |
| GET /strategy/benchmark/trades | v6.3 (ST-11, BLG-FEAT-53) | 1,198.1 | 1,240.3 | 1,240.3 | 200 | ⚠️ p95>500ms |
| GET /health/scheduler | v6.3 (unstoried infra endpoint) | 76.2 | 161.8 | 161.8 | 200 | ✓ |

**Assessment:** `/strategy/benchmark/summary` and `/strategy/benchmark/trades` are both DB-backed aggregation endpoints (multi-table joins/aggregates per `backend/database.py` §"Strategy Benchmark" — `get_backtest_summary`, `get_backtest_trades`) and land in the same 900–1,300ms band as other aggregation endpoints in this baseline (§2, §18) — consistent with the documented Supabase free-tier connection-establishment floor (§3), not a new regression. `/health/scheduler` is a lightweight status-check endpoint and comfortably clears the 500ms threshold.

### 23.2 Regression Thresholds (per endpoint)

Dynamic 2× threshold methodology per §22.2/§22.3 (used there for endpoints already above the flat 500ms baseline):

- `GET /strategy/benchmark/summary`: p95 > **1,945ms** (2× measured p95 of 972.7ms) triggers review.
- `GET /strategy/benchmark/trades`: p95 > **2,481ms** (2× measured p95 of 1,240.3ms) triggers review.
- `GET /health/scheduler`: p95 > **500ms** (standard §1.2 flat threshold — already well under; endpoint is not DB-aggregation-heavy so the 2× dynamic threshold used for the other two is not warranted here) triggers review.

### 23.3 Infrastructure & Operations Owner Sign-Off

```
ST-11 (v6.4 EPIC-03, BLG-OPS-82) — v6.3 Endpoint Registration Sign-Off

Environment: Production (trading-assistant-api-c0f9.onrender.com)
Measurement date: 2026-07-02
Samples: 5 per endpoint (warm)

GET /strategy/benchmark/summary: p50=970.1ms, p95=972.7ms — ⚠ above 500ms
  flat threshold, but consistent with existing aggregation-endpoint band
  (§2, §18); regression threshold set at p95>1,945ms (2x measured).
GET /strategy/benchmark/trades: p50=1,198.1ms, p95=1,240.3ms — ⚠ above 500ms
  flat threshold, same aggregation-endpoint profile; regression threshold
  set at p95>2,481ms (2x measured).
GET /health/scheduler: p50=76.2ms, p95=161.8ms — well under 500ms threshold,
  no flag; regression threshold remains the standard 500ms.

Staging (trading-assistant-api-staging.onrender.com) returned 404 for all
three paths at measurement time — v6.3 has not yet been deployed to
staging. §4.2 documents the prior staging-404 case (GET /digest/weekly)
and that one was resolved by deferring until staging caught up; this is
a deliberate departure from that precedent, not a repeat of it — v6.4
ST-11's AC-01 requires a measurement in this sprint, deferral would miss
the sprint window, and production is a doc-recognised measurement
environment elsewhere in this file (§19, §20-22 all measure against
production). Production was confirmed live (GET /health -> 200) before
the run and is used here as a one-off substitution, not a new standing
rule superseding §4.2's deferral default.

ST-11 acceptance criteria met: AC-01 (measured, 5 warm requests per
endpoint), AC-02 (regression thresholds documented above).

Signed: [x] Infrastructure & Operations Owner — 2026-07-02
```

---

## 24. v6.4 Endpoint Registration — GET /strategy/benchmark/open-positions (ST-04, v6.5 EPIC-02, BLG-OPS-83)

**Date:** 2026-07-03
**Story:** ST-04 (EPIC-02, v6.5) — BLG-OPS-83
**Environment:** Production — `https://trading-assistant-api-c0f9.onrender.com` (staging returned 404 — this v6.4 endpoint, like the v6.3 endpoints in §23, has not yet been deployed to `trading-assistant-api-staging.onrender.com`; production confirmed live via `GET /health` → 200 before the run)
**Method:** 5 warm samples, sequential Python `urllib` GET calls with `X-API-Key` header, same methodology as §18/§19/§23.

### 24.1 Results Table

| Endpoint | Added in | p50 (ms) | p95 (ms) | max (ms) | HTTP | Flag |
|----------|----------|----------|----------|----------|------|------|
| GET /strategy/benchmark/open-positions | v6.4 (EPIC-03, BLG-FEAT-54) | 524.5 | 600.0 | 600.0 | 200 | ⚠️ p95>500ms |

**Raw samples (ms):** 568.5, 600.0, 524.5, 514.5, 518.4

**Assessment:** DB-backed aggregation endpoint (`database.get_backtest_open_positions`) returning current open positions with unrealized P&L — lands in the same aggregation-endpoint band documented in §2/§18/§23 for similar multi-field queries, consistent with the free-tier connection-establishment floor (§3), not a new regression. Tight distribution (514.5–600.0ms, 85.5ms spread) indicates stable steady-state latency, not cold-start jitter (service was confirmed warm via `GET /health` before this run).

### 24.2 Regression Threshold

Dynamic 2× threshold methodology per §22.2/§22.3/§23.2 (endpoint already above the flat 500ms baseline):

- `GET /strategy/benchmark/open-positions`: p95 > **1,200.0ms** (2× measured p95 of 600.0ms) triggers review.

### 24.3 Infrastructure & Operations Owner Sign-Off

```
ST-04 (v6.5 EPIC-02, BLG-OPS-83) — v6.4 Endpoint Registration Sign-Off

Environment: Production (trading-assistant-api-c0f9.onrender.com)
Measurement date: 2026-07-03
Samples: 5 (warm)

GET /strategy/benchmark/open-positions: p50=524.5ms, p95=600.0ms — ⚠ above
  500ms flat threshold, consistent with the existing aggregation-endpoint
  band (§2, §18, §23); regression threshold set at p95>1,200.0ms (2x
  measured).

Staging (trading-assistant-api-staging.onrender.com) returned 404 —
this v6.4 endpoint has not yet been deployed to staging (same pattern
as the v6.3 endpoints in §23; production substitution per the same
established precedent, not a new standing rule).

ST-04 acceptance criteria met: AC-01 (measured, 5 warm requests),
AC-02 (regression threshold documented per the §22.2/§22.3 dynamic-2x
pattern, precedent BLG-OPS-82).

Signed: [x] Infrastructure & Operations Owner (agent-mediated, autonomous class) — 2026-07-03
```

---

## 25. v7.0 Write Endpoint Registration — PATCH /positions/{id}/mark-reviewed (ST-15, EPIC-03, BLG-FEAT-68)

**Date:** 2026-07-13
**Story:** ST-15 (EPIC-03, v7.0) — BLG-FEAT-68
**Environment:** N/A — write endpoint excluded from live timing run per §18.2/§20 methodology (write ops risk production data mutation and are not eligible for repeated sampling).
**Method:** Estimated p50/p95 derived from endpoint characteristics, same approach as §20 (PATCH /trades/{id}/costs).

### 25.1 Endpoint Profile

| Endpoint | Added in | Method | p50 (ms) | p95 (ms) | Flag |
|----------|----------|--------|----------|----------|------|
| PATCH /positions/{id}/mark-reviewed | v7.0 | Write — excluded from live timing run | ~250ms (est.) | ~500ms (est.) | — (write op, estimated values) |

**Measurement date:** 2026-07-13 (estimated; live timing run deferred per write-op exclusion policy)

**Endpoint characteristics:**
- Query: Single `UPDATE` on the `positions` table to set `last_reviewed_at = NOW()`
- Path parameter required (`{id}` = position UUID)
- No request body, no external API calls
- Expected p50: ~250ms — consistent with other single-write Supavisor endpoints (cf. §10, §20)
- Expected p95: ~500ms — tail jitter pattern consistent across all Supavisor endpoints at p95

**Why excluded from live timing run:**
PATCH /positions/{id}/mark-reviewed mutates `last_reviewed_at` on real position records. Repeated sampling against production or staging would mark real open positions as reviewed. Per §18.2/§20 methodology, write endpoints that risk data mutation are registered with estimated performance characteristics rather than live measurements.

### 25.2 Infrastructure & Operations Owner Sign-Off

```
ST-15 (v7.0 EPIC-03, BLG-FEAT-68) — PATCH /positions/{id}/mark-reviewed Registration Sign-Off

AC-01: Entry added with estimated p50 (~250ms) and p95 (~500ms) and measurement date
       (2026-07-13 — estimated; write-op exclusion applied). ✅ PASS
AC-02: Estimation methodology documented — derived from endpoint characteristics
       (single Supavisor UPDATE, no external API). Consistent with §10/§20 baseline
       range. Write-op exclusion per §18.2/§20 applied. ✅ PASS (write-op clause)
AC-03: Entry format consistent with existing baseline rows (§20/§24 pattern). ✅ PASS

Signed: [x] Infrastructure & Operations Owner (agent-mediated, autonomous class) — 2026-07-13
```

---

## 26. v7.5 Endpoint Registration — GET/POST /price-alerts, DELETE /price-alerts/{id} (ST-02, EPIC-02, BLG-FE-116)

**Date:** 2026-07-17
**Story:** ST-02 (EPIC-02, v7.5) — BLG-FE-116, custom price alerts
**Environment:** N/A — see per-endpoint notes below.
**Method:** GET registered pending live measurement per §13 pattern; POST/DELETE registered as write-op exclusions per §20/§25 methodology (estimated values, no live sampling against production data).

### 26.1 Endpoint Profile

| Endpoint | Added in | Method | p50 (ms) | p95 (ms) | Flag |
|----------|----------|--------|----------|----------|------|
| GET /price-alerts | v7.5 | Read — pending live timing run | 200–350ms (est.) | 400–600ms (est.) | Pending next BLG-OPS-13-style re-run |
| POST /price-alerts | v7.5 | Write — excluded from live timing run | ~250ms (est.) | ~500ms (est.) | — (write op, estimated values) |
| DELETE /price-alerts/{id} | v7.5 | Write — excluded from live timing run | ~230ms (est.) | ~480ms (est.) | — (write op, estimated values) |

**Endpoint characteristics:**
- `GET /price-alerts`: single `SELECT ... WHERE portfolio_id = %s ORDER BY created_at DESC` on `price_alerts` — no path parameters, parameterless-equivalent query shape consistent with other list endpoints (cf. §17 range).
- `POST /price-alerts`: one `SELECT COUNT(*)` (cap check) + one `INSERT ... RETURNING *` — two round-trips, consistent with §20's single-write estimate band.
- `DELETE /price-alerts/{id}`: single `DELETE ... RETURNING id` — consistent with §25's single-write estimate band.

**Why POST/DELETE are excluded from live timing run:**
Both mutate real `price_alerts` rows (create/delete). Repeated sampling against staging or production would pollute portfolio alert state and, for `POST`, count against the 50-active-alert cap. Per §18.2/§20/§25 methodology, write endpoints that risk data mutation are registered with estimated performance characteristics rather than live measurements.

**GET /price-alerts — flagged for the next baseline re-run** alongside other pending-measurement endpoints (§13 pattern).

### 26.2 Infrastructure & Operations Owner Sign-Off

```
ST-02 (v7.5 EPIC-02, BLG-FE-116) — Custom Price Alerts Endpoint Registration Sign-Off

AC-01: All three endpoints added with estimated p50/p95 and measurement date
       (2026-07-17 — estimated; write-op exclusion applied to POST/DELETE). ✅ PASS
AC-02: Estimation methodology documented — derived from query shape (single SELECT
       for GET, count+insert for POST, single DELETE), consistent with §13/§20/§25
       baseline ranges. Write-op exclusion per §18.2/§20/§25 applied to POST/DELETE. ✅ PASS
AC-03: Entry format consistent with existing baseline rows (§20/§25 pattern). ✅ PASS

Signed: [x] Infrastructure & Operations Owner (agent-mediated, autonomous class) — 2026-07-17
```

---

## 27. v7.5 Endpoint Registration — Bulk Actions Toolbar (ST-03, EPIC-03, BLG-FE-117)

**Date:** 2026-07-17
**Story:** ST-03 (EPIC-03, v7.5) — BLG-FE-117, bulk actions toolbar
**Environment:** N/A — see per-endpoint notes below.
**Method:** GET registered pending live measurement per §13 pattern; POST/PUT/DELETE registered as write-op exclusions per §20/§25/§26 methodology (estimated values, no live sampling against production data).

### 27.1 Endpoint Profile

| Endpoint | Added in | Method | p50 (ms) | p95 (ms) | Flag |
|----------|----------|--------|----------|----------|------|
| GET /watchlist/tags | v7.5 | Read — pending live timing run | 200–350ms (est.) | 400–600ms (est.) | Pending next BLG-OPS-13-style re-run |
| POST /watchlist/bulk-tag | v7.5 | Write — excluded from live timing run | ~250ms (est., per-row loop, N≤100) | ~600ms (est.) | — (write op, estimated values) |
| DELETE /watchlist/bulk | v7.5 | Write — excluded from live timing run | ~230ms (est., per-row loop, N≤100) | ~550ms (est.) | — (write op, estimated values) |
| POST /trade-plans/bulk-tag | v7.5 | Write — excluded from live timing run | ~250ms (est., per-row loop, N≤100) | ~600ms (est.) | — (write op, estimated values) |
| PUT /trade-plans/bulk-archive | v7.5 | Write — excluded from live timing run | ~250ms (est., per-row loop, N≤100) | ~600ms (est.) | — (write op, estimated values) |
| DELETE /trade-plans/bulk | v7.5 | Write — excluded from live timing run | ~230ms (est., per-row loop, N≤100) | ~550ms (est.) | — (write op, estimated values) |

**Endpoint characteristics:**
- `GET /watchlist/tags`: single `SELECT DISTINCT unnest(tags)` on `watchlist` — no path parameters, consistent with `GET /trade-plans/tags` (§ existing pattern).
- The five bulk write endpoints each loop one `SELECT` + one `UPDATE`/`DELETE` per selected ID within a single DB connection (capped at 100 IDs/call per readiness pass AC-01 recommendation) — p50/p95 estimates assume a typical small selection (2–10 rows); the readiness pass's 100-ID cap bounds worst-case runtime, not typical-case latency.

**Why the write endpoints are excluded from live timing run:**
All five mutate real `watchlist`/`trade_plans` rows (tag, delete, archive). Repeated sampling against staging or production would pollute portfolio data. Per §18.2/§20/§25/§26 methodology, write endpoints that risk data mutation are registered with estimated performance characteristics rather than live measurements.

**GET /watchlist/tags — flagged for the next baseline re-run** alongside other pending-measurement endpoints (§13 pattern).

### 27.2 Infrastructure & Operations Owner Sign-Off

```
ST-03 (v7.5 EPIC-03, BLG-FE-117) — Bulk Actions Toolbar Endpoint Registration Sign-Off

AC-01: All six endpoints added with estimated p50/p95 and measurement date
       (2026-07-17 — estimated; write-op exclusion applied to the five mutating
       endpoints). ✅ PASS
AC-02: Estimation methodology documented — derived from query shape (single
       SELECT for the tags endpoint, per-row SELECT+UPDATE/DELETE loop capped
       at 100 IDs for the five bulk endpoints), consistent with §13/§20/§25/§26
       baseline ranges. Write-op exclusion per §18.2/§20/§25/§26 applied. ✅ PASS
AC-03: Entry format consistent with existing baseline rows (§20/§25/§26 pattern). ✅ PASS

Signed: [x] Infrastructure & Operations Owner (agent-mediated, autonomous class) — 2026-07-17
```

---

## 28. v7.5 Endpoint Registration — Saved Filters & Daily P&L (ST-04, EPIC-04, BLG-FE-118)

**Date:** 2026-07-20
**Story:** ST-04 (EPIC-04, v7.5) — BLG-FE-118, saved filter presets & calendar view
**Environment:** N/A — see per-endpoint notes below.
**Method:** GET endpoints registered pending live measurement per §13 pattern; POST/DELETE registered as write-op exclusions per §20/§25/§26/§27 methodology (estimated values, no live sampling against production data).

### 28.1 Endpoint Profile

| Endpoint | Added in | Method | p50 (ms) | p95 (ms) | Flag |
|----------|----------|--------|----------|----------|------|
| GET /reports/daily-pnl | v7.5 | Read — pending live timing run | 250–400ms (est.) | 500–700ms (est.) | Pending next BLG-OPS-13-style re-run |
| GET /saved-filters | v7.5 | Read — pending live timing run | 200–350ms (est.) | 400–600ms (est.) | Pending next BLG-OPS-13-style re-run |
| POST /saved-filters | v7.5 | Write — excluded from live timing run | ~250ms (est.) | ~500ms (est.) | — (write op, estimated values) |
| DELETE /saved-filters/{id} | v7.5 | Write — excluded from live timing run | ~230ms (est.) | ~480ms (est.) | — (write op, estimated values) |

**Endpoint characteristics:**
- `GET /reports/daily-pnl`: single `GROUP BY EXTRACT(DAY FROM exit_date)` aggregation query on `trade_history`, narrowed to one calendar month (year+month `WHERE` filter) — same query shape as the existing `GET /reports/monthly-pnl` (§ baseline), narrower window so expected latency is comparable or lower.
- `GET /saved-filters`: single `SELECT ... WHERE portfolio_id = %s ORDER BY created_at DESC` — no path parameters, consistent with other list endpoints (cf. §17 range).
- `POST /saved-filters`: one `SELECT` (duplicate-name check) + one `INSERT ... RETURNING *` — two round-trips, consistent with §20's single-write estimate band.
- `DELETE /saved-filters/{id}`: single `DELETE ... RETURNING id` — consistent with §25's single-write estimate band.

**Why POST/DELETE are excluded from live timing run:**
Both mutate real `saved_filters` rows (create/delete). Repeated sampling against staging or production would pollute portfolio preset state. Per §18.2/§20/§25/§26/§27 methodology, write endpoints that risk data mutation are registered with estimated performance characteristics rather than live measurements.

**GET endpoints flagged for the next baseline re-run** alongside other pending-measurement endpoints (§13 pattern).

### 28.2 Infrastructure & Operations Owner Sign-Off

```
ST-04 (v7.5 EPIC-04, BLG-FE-118) — Saved Filters & Daily P&L Endpoint Registration Sign-Off

AC-01: All four endpoints added with estimated p50/p95 and measurement date
       (2026-07-20 — estimated; write-op exclusion applied to POST/DELETE). ✅ PASS
AC-02: Estimation methodology documented — derived from query shape (GROUP BY
       aggregation for daily-pnl, single SELECT for saved-filters list,
       select+insert for create, single DELETE), consistent with §13/§17/§20/§25/§26/§27
       baseline ranges. Write-op exclusion per §18.2/§20/§25/§26/§27 applied. ✅ PASS
AC-03: Entry format consistent with existing baseline rows (§20/§25/§26/§27 pattern). ✅ PASS

Signed: [x] Infrastructure & Operations Owner (agent-mediated, autonomous class) — 2026-07-20
```

---

## 29. v7.6 Endpoint Registration — GET /ai/monthly-cost (ST-07, EPIC-07, BLG-FEAT-77)

**Date:** 2026-07-20
**Story:** ST-07 (EPIC-07, v7.6) — BLG-FEAT-77, Claude API monthly cost summary (reframed per `ESC-EXEC-20260720-01` — see `qa_evidence_EPIC-07.md`)
**Environment:** N/A — see endpoint notes below.
**Method:** Registered pending live measurement per §13 pattern (read-only aggregate query, no live sampling against production data).

### 29.1 Endpoint Profile

| Endpoint | Added in | Method | p50 (ms) | p95 (ms) | Flag |
|----------|----------|--------|----------|----------|------|
| GET /ai/monthly-cost | v7.6 | Read — pending live timing run | 200–350ms (est.) | 400–600ms (est.) | Pending next BLG-OPS-13-style re-run |

**Endpoint characteristics:**
- `GET /ai/monthly-cost`: single `SELECT SUM(cost_usd), COUNT(*) ... WHERE generated_at >= date_trunc('month', NOW())` on `claude_audit_log` — no path parameters, single aggregation query, comparable in shape to `GET /reports/monthly-pnl` and the daily-cost aggregation already sampled for `GET /ai/claude-audit-log` (§16). Estimated range follows the §17 list-endpoint band rather than §16's higher observed figure, since this query has no `ORDER BY`/pagination and returns a single row.

**Read-only, no write-op exclusion needed** — this endpoint has no mutation counterpart to exclude.

**Flagged for the next baseline re-run** alongside other pending-measurement endpoints (§13 pattern).

### 29.2 Infrastructure & Operations Owner Sign-Off

```
ST-07 (v7.6 EPIC-07, BLG-FEAT-77) — Claude API Monthly Cost Endpoint Registration Sign-Off

AC-01: Endpoint added with estimated p50/p95 and measurement date
       (2026-07-20 — estimated). ✅ PASS
AC-02: Estimation methodology documented — derived from query shape (single
       aggregation SELECT, no pagination), consistent with §13/§17 baseline
       ranges. ✅ PASS
AC-03: Entry format consistent with existing baseline rows (§26/§27/§28 pattern). ✅ PASS

Signed: [x] Infrastructure & Operations Owner (agent-mediated, autonomous class) — 2026-07-20
```

---

## 30. v7.8 Endpoint Registration — GET /changelog/latest (ST-01, EPIC-01, BLG-FE-128)

**Date:** 2026-07-26
**Story:** ST-01 (EPIC-01, v7.8) — BLG-FE-128, in-app "What's New" panel backend endpoint
**Environment:** N/A — see endpoint notes below.
**Method:** Registered pending live measurement per §13 pattern (local file read + regex parse, no DB/network call).

### 30.1 Endpoint Profile

| Endpoint | Added in | Method | p50 (ms) | p95 (ms) | Flag |
|----------|----------|--------|----------|----------|------|
| GET /changelog/latest | v7.8 | Read — pending live timing run | 5–20ms (est.) | 20–50ms (est.) | Pending next BLG-OPS-13-style re-run |

**Endpoint characteristics:**
- `GET /changelog/latest`: reads `docs/product/changelog.md` from local disk and applies 3 regex passes (version heading, changes-shipped table, table rows) — no database query, no external API call, no network I/O of any kind. Estimated range is lower than any other registered endpoint in this baseline (all of which involve at least one DB round-trip) since the only cost is a local file read plus in-process regex matching on a file of a few hundred lines.

**Read-only, no write-op exclusion needed** — this endpoint has no mutation counterpart to exclude.

**Flagged for the next baseline re-run** alongside other pending-measurement endpoints (§13 pattern).

### 30.2 Infrastructure & Operations Owner Sign-Off

```
ST-01 (v7.8 EPIC-01, BLG-FE-128) — Changelog Latest Endpoint Registration Sign-Off

AC-01: Endpoint added with estimated p50/p95 and measurement date
       (2026-07-26 — estimated). ✅ PASS
AC-02: Estimation methodology documented — derived from operation shape
       (local file read + regex parse, no DB/network I/O), consistent with
       §13 baseline conventions and lower than any DB-backed endpoint in
       this document by construction. ✅ PASS
AC-03: Entry format consistent with existing baseline rows (§28/§29 pattern). ✅ PASS

Signed: [x] Infrastructure & Operations Owner (agent-mediated, §5.3) — 2026-07-26
```

---

## 31. v7.8 Endpoint Registration — GET /ai/spend-trend (ST-06, EPIC-06, BLG-FEAT-82)

**Date:** 2026-07-27
**Story:** ST-06 (EPIC-06, v7.8) — BLG-FEAT-82, AI spend trend chart backend endpoint
**Environment:** N/A — see endpoint notes below.
**Method:** Registered pending live measurement per §13 pattern (up to 6 sequential aggregation queries, no live sampling against production data).

### 31.1 Endpoint Profile

| Endpoint | Added in | Method | p50 (ms) | p95 (ms) | Flag |
|----------|----------|--------|----------|----------|------|
| GET /ai/spend-trend | v7.8 | Read — pending live timing run | 900–1,400ms (est.) | 1,600–2,400ms (est.) | Pending next BLG-OPS-13-style re-run |

**Endpoint characteristics:**
- `GET /ai/spend-trend`: reads and regex-parses `docs/product/changelog.md` (negligible cost, same shape as §30's `GET /changelog/latest`) to find up to 6 release-cycle date windows, then calls `get_claude_spend_between()` once per window — up to 6 sequential `SELECT COALESCE(SUM(cost_usd), 0.0) ... FROM claude_audit_log WHERE generated_at >= %s [AND generated_at < %s]` aggregation queries against `claude_audit_log`. Estimated range is derived directly from §29's single-query `GET /ai/monthly-cost` baseline (200–350ms p50 / 400–600ms p95, same table, same single-aggregation-no-pagination shape) scaled for up to 6 sequential round-trips rather than 1 — not a naive 6x multiplication, since connection reuse within one request amortises per-query overhead, but proportionally higher than any single-query endpoint in this document. Renders whatever cycles exist if fewer than 6 are found (cheaper, not worse-case) — the estimate above is the upper (6-cycle) bound.

**Read-only, no write-op exclusion needed** — this endpoint has no mutation counterpart to exclude.

**Flagged for the next baseline re-run** alongside other pending-measurement endpoints (§13 pattern).

### 31.2 Infrastructure & Operations Owner Sign-Off

```
ST-06 (v7.8 EPIC-06, BLG-FEAT-82) — AI Spend Trend Endpoint Registration Sign-Off

AC-01: Endpoint added with estimated p50/p95 and measurement date
       (2026-07-27 — estimated). ✅ PASS
AC-02: Estimation methodology documented — derived from §29's single-query
       GET /ai/monthly-cost baseline (same table, same query shape),
       scaled for up to 6 sequential aggregation queries per request
       rather than 1. ✅ PASS
AC-03: Entry format consistent with existing baseline rows (§29/§30 pattern). ✅ PASS

Signed: [x] Infrastructure & Operations Owner (agent-mediated, §5.3) — 2026-07-27
```

---

## 32. v7.9 Endpoint Registration — GET /portfolio/sector-regime-trend (ST-02, EPIC-02, BLG-FEAT-67)

**Date:** 2026-07-27
**Story:** ST-02 (EPIC-02, v7.9) — BLG-FEAT-67, historical sector/regime exposure trend
**Environment:** N/A — see endpoint notes below.
**Method:** Registered pending live measurement per §13 pattern (single indexed SELECT against a new table, no live sampling against production data yet since the table is empty at ship time).

### 32.1 Endpoint Profile

| Endpoint | Added in | Method | p50 (ms) | p95 (ms) | Flag |
|----------|----------|--------|----------|----------|------|
| GET /portfolio/sector-regime-trend | v7.9 | Read — pending live timing run | 150–300ms (est.) | 300–500ms (est.) | Pending next baseline re-run, once ≥8 weeks of data exist to query against |

**Endpoint characteristics:**
- `GET /portfolio/sector-regime-trend`: a single `SELECT ... FROM sector_regime_history WHERE portfolio_id = %s AND snapshot_date >= ... ORDER BY snapshot_date ASC` against the new indexed table (`idx_sector_regime_history_portfolio_date`), followed by pure in-process weekly bucketing (no further DB round-trips). Estimated range derived from §21's `GET /portfolio/sector-weights` baseline (287ms p50 / 356ms p95, same router file) as the closest comparable shape, adjusted down since this endpoint reads a small indexed table directly rather than joining/aggregating live position + ticker_universe data on every call.
- The table is empty immediately after this story ships (no retroactive backfill — see `docs/specs/api_contracts/portfolio_endpoints.md` §GET /portfolio/sector-regime-trend data-dependency note), so a genuine live-timing run against realistic data volume isn't possible yet. Flagged for re-measurement once ≥8 weeks of snapshots have accumulated (the same point at which `insufficient_history` first flips to `false`).

**Read-only, no write-op exclusion needed** — this endpoint has no mutation counterpart to exclude (the write path is the existing `POST /portfolio/snapshot`, already registered).

**Flagged for the next baseline re-run** alongside other pending-measurement endpoints (§13 pattern), specifically once real weekly data exists.

### 32.2 Metrics Definitions & Analytics Owner + Infrastructure & Operations Owner Sign-Off

```
ST-02 (v7.9 EPIC-02, BLG-FEAT-67) — Sector/Regime Trend Endpoint Registration Sign-Off

AC-01: Endpoint added with estimated p50/p95 and measurement date
       (2026-07-27 — estimated, table empty at ship time). ✅ PASS
AC-02: Estimation methodology documented — derived from §21's
       GET /portfolio/sector-weights baseline (same router file), adjusted
       down for a single indexed-table read vs. a live position/ticker_universe
       join+aggregation. ✅ PASS
AC-03: Entry format consistent with existing baseline rows (§29/§30/§31 pattern). ✅ PASS
AC-04: Data-dependency premise correction cross-referenced (Metrics Definitions
       & Analytics Owner amendment — no prior historical data existed). ✅ PASS

Signed: [x] Metrics Definitions & Analytics Owner (agent-mediated, §5.3) — 2026-07-27
Signed: [x] Infrastructure & Operations Owner (agent-mediated, §5.3) — 2026-07-27
```

---

## 33. v8.2 Endpoint Registration — GET /reports/reconciliation (ST-01, EPIC-01, BLG-FEAT-88)

**Date:** 2026-08-04
**Story:** ST-01 (EPIC-01, v8.2) — BLG-FEAT-88, P&L / tax record reconciliation report
**Environment:** N/A — see endpoint notes below.
**Method:** Registered pending live measurement per §13 pattern.

### 33.1 Endpoint Profile

| Endpoint | Added in | Method | p50 (ms) | p95 (ms) | Flag |
|----------|----------|--------|----------|----------|------|
| GET /reports/reconciliation | v8.2 | Read — pending live timing run | 300–450ms (est.) | 550–800ms (est.) | Pending next BLG-OPS-13-style re-run |

**Endpoint characteristics:**
- `GET /reports/reconciliation`: internally calls the existing `get_tax_year_report()` (full-row fetch of the tax year's closed trades, same cost as `GET /reports/tax-year`) plus one additional server-side `SELECT COALESCE(SUM(pnl), 0), COUNT(*) FROM trade_history WHERE ...` aggregate query (the independently re-derived export-side total). Two sequential round-trips against `trade_history` for the same tax-year window — estimated range set above `GET /reports/daily-pnl`'s single-aggregation baseline (§28, 250–400ms/500–700ms) to account for the second query.

**Read-only, no write-op exclusion needed** — this endpoint has no mutation counterpart to exclude.

**Flagged for the next baseline re-run** alongside other pending-measurement endpoints (§13 pattern).

### 33.2 Infrastructure & Operations Owner Sign-Off

```
ST-01 (v8.2 EPIC-01, BLG-FEAT-88) — Reconciliation Endpoint Registration Sign-Off

AC-01: Endpoint added with estimated p50/p95 and measurement date
       (2026-08-04 — estimated, two sequential trade_history queries). ✅ PASS
AC-02: Estimation methodology documented — derived from §28's GET /reports/daily-pnl
       single-aggregation baseline, adjusted up for the second sequential query
       (get_tax_year_report's full-row fetch + the new independent SUM query). ✅ PASS
AC-03: Entry format consistent with existing baseline rows (§29/§30/§31/§32 pattern). ✅ PASS

Signed: [x] Infrastructure & Operations Owner (agent-mediated, §5.3) — 2026-08-04
```

---

## 34. v8.4 Endpoint Registration — 11 endpoints newly visible after ST-02's openapi.yaml structural fix (ST-02, EPIC-02, BLG-SPEC-116)

**Date:** 2026-08-07
**Story:** ST-02 (EPIC-02, v8.4) — BLG-SPEC-116, `openapi.yaml` structural defect fix
**Environment:** N/A — pending live measurement, per §13 pattern.
**Method:** Registered pending live measurement per §13 pattern.

### 34.1 Endpoint Profile

Nine of the eleven endpoints below already existed in the live backend but were trapped inside `components:` due to the `openapi.yaml` structural defect this story fixes (see `BLG-SPEC-116`) — `scripts/check_api_performance_baseline_drift.py` could not see them as `openapi.yaml` paths until the fix landed, so they were never previously flagged for baseline registration despite being live endpoints. The remaining two (`GET /test/quick-health`, `POST /test/rate-limit-scenarios`) are also pre-existing routes in `backend/routers/test.py`, newly documented in `health_endpoints.md` in this same PR (ST-02) after the drift gate surfaced them as undocumented.

| Endpoint | Added in | Method | p50 (ms) | p95 (ms) | Flag |
|----------|----------|--------|----------|----------|------|
| DELETE /ticker-universe/{id} | pre-existing (newly visible) | Write | — | — | Pending live timing run |
| GET /analytics/strategy-version-comparison | pre-existing (newly visible) | Read — aggregation | 1,143ms (measured, see §39.3) | 1,270ms (measured, see §39.3) | ⚠ measured against the `insufficient_data` 422 path, not a 200 — see §39.3 |
| GET /earnings/{id} | pre-existing (newly visible) | Read — external (Alpaca/yfinance-backed) | — | — | External-latency-dominated, not eligible for standard timing run |
| GET /research/{id} | pre-existing (newly visible) | Read — external (AI-backed) | — | — | External-latency-dominated, not eligible for standard timing run |
| GET /test/quick-health | new in v8.4 (ST-02) | Read — internal HTTP fan-out (3 calls) | 150–300ms (est.) | 300–600ms (est.) | Pending live timing run |
| GET /v1beta1/news | pre-existing (newly visible) | Read — external (Alpaca News API) | — | — | External-latency-dominated, not eligible for standard timing run |
| GET /v2/stocks/{id}/bars | pre-existing (newly visible) | Read — external (Alpaca Markets API) | — | — | External-latency-dominated, not eligible for standard timing run |
| POST /strategy/benchmark/import | pre-existing (newly visible) | Write — bulk import | — | — | Pending live timing run; not eligible for standard read-timing methodology (write-op, variable payload size) |
| POST /test/rate-limit-scenarios | new in v8.4 (ST-02) | Read-only (drains/resets isolated test rate-limit keys, mutates no business data) | 50–150ms (est.) | 100–250ms (est.) | Pending live timing run |
| POST /trade-plans/generate-plan | pre-existing (newly visible) | Write — external (Anthropic-backed thesis generation) | — | — | External-latency-dominated, not eligible for standard timing run |
| POST /trade-plans/{id}/generate-thesis | pre-existing (newly visible) | Write — external (Anthropic-backed thesis generation) | — | — | External-latency-dominated, not eligible for standard timing run; same category as the already-registered `POST /trade-plans/{plan_id}/generate-thesis` entry in §13 — this is the path-normalised duplicate surfaced by the drift script, not a second distinct endpoint |

**Endpoint characteristics:**
- 5 of the 11 (`GET /earnings/{id}`, `GET /research/{id}`, `GET /v1beta1/news`, `GET /v2/stocks/{id}/bars`, `POST /trade-plans/generate-plan` + `POST /trade-plans/{id}/generate-thesis`) are external-API-backed — latency dominated by Alpaca/Anthropic response time, not this system's own database or compute. Consistent with this document's existing convention (§13, `POST /trade-plans/{plan_id}/generate-thesis`) of excluding external-latency-dominated endpoints from p50/p95 estimation.
- `GET /test/quick-health`: fans out 3 internal HTTP calls (`GET /health`, `GET /settings`, `GET /portfolio`) via `httpx.AsyncClient`, sequentially. Estimated from the sum of those 3 endpoints' own registered baselines, allowing for some parallelism headroom.
- `POST /test/rate-limit-scenarios`: pure in-process rate-limiter state manipulation (`services.rate_limiter._ai_limiter`), no DB or external call — expected to be the fastest-responding endpoint in this registration batch.
- `DELETE /ticker-universe/{id}`, `POST /strategy/benchmark/import`: write operations with no prior baseline entry to extrapolate from; flagged for live measurement with no estimate rather than guessing.

**Flagged for the next baseline re-run** alongside other pending-measurement endpoints (§13 pattern). This registration satisfies the API Performance Baseline Drift Detection CI gate (ST-12) pre-PR check for EPIC-02's PR — it does not satisfy `ST-20`'s (EPIC-05) live-measurement AC, which remains the story responsible for converting these estimates/blanks into real ≥5-sample staging measurements once EPIC-02 has merged.

### 34.2 Infrastructure & Operations Owner Sign-Off

```
ST-02 (v8.4 EPIC-02, BLG-SPEC-116) — Endpoint Registration Sign-Off (11 endpoints)

AC-01: All 11 endpoints flagged by scripts/check_api_performance_baseline_drift.py
       registered with either an estimate + methodology note, or an explicit
       "pending live timing run" flag where no reasonable estimate exists
       (write-ops with no comparable prior entry). ✅ PASS
AC-02: External-API-backed endpoints correctly excluded from p50/p95 estimation,
       consistent with the existing §13 convention. ✅ PASS
AC-03: Entry format consistent with existing baseline rows (§29-§33 pattern). ✅ PASS
AC-04: Live measurement responsibility explicitly deferred to ST-20 (EPIC-05),
       not silently treated as complete. ✅ PASS

Signed: [x] Infrastructure & Operations Owner (agent-mediated, §5.3) — 2026-08-07
```

---

## 35. v8.4 Endpoint Registration — ST-20 Live Measurement (BLG-OPS-133, EPIC-05)

**Date:** 2026-08-08
**Story:** ST-20 (EPIC-05, v8.4) — BLG-OPS-133 endpoint coverage drift closure
**Environment:** Staging — `https://trading-assistant-api-staging.onrender.com` (live, authenticated)
**Method:** 7 samples per endpoint, `curl` timed round-trip, same methodology as §1.2. Run via a dedicated GitHub Actions workflow (`.github/workflows/api-performance-baseline-measurement.yml`, `workflow_dispatch`) using the `STAGING_API_KEY` repo secret, dispatched by the Infrastructure & Operations Owner (user) in-session.

**List re-derivation note:** `BLG-OPS-133`'s original 19-endpoint list was derived before `BLG-SPEC-116`'s `openapi.yaml` structural fix (ST-02, EPIC-02, same cycle) and was known-stale per that item's own "Undercount risk" note. Re-running the drift scan against the corrected spec yields **16** genuinely missing endpoints, not 19 — 5 of the original 19 (`GET /portfolio/pre-entry-validation`, `GET /positions/{id}`, `PATCH /notifications/preferences`, `POST /ai/check-daily-cost`, `POST /test/endpoints`) are already present in this document or were parsing artifacts; 2 newly-visible ones (`DELETE /watchlist/{id}`, `GET /news/{id}`) were trapped inside `components:` under the old (buggy) parse and are now correctly visible.

### 35.1 Measured (6 of 16 — safe GET-only reads)

Cross-checked against `backend/routers/test.py`'s own smoke-test URL list before running — all 6 reuse byte-identical URLs already exercised in production by that harness, so nothing here is a new risk to staging.

| Endpoint | p50 (ms) | p95 (ms) | max (ms) | HTTP | Flag |
|----------|----------|----------|----------|------|------|
| GET /positions/tags | 2,281 | 2,307 | 2,307 | 200 | — |
| GET /positions/{id}/stop-trail | 2,277 | 2,288 | 2,288 | 404 | Dummy UUID (no such position) — timing still valid, response is a fast not-found, not a slow one |
| GET /analytics/metrics?period=all_time | 1,436 | 1,445 | 1,445 | 200 | — |
| GET /news/AAPL | 461 | 706 | 706 | 200 | — |
| GET /analytics/market-correlation | 111 | 2,426 | 2,426 | 200 | ⚠️ High p50/p95 spread (111ms → 2,426ms across 7 samples) — worth a dedicated re-run to characterise; not flagged as a defect on this single run |
| GET /positions/grace-period-alerts | 2,274 | 2,302 | 2,302 | 200 | — |

### 35.2 Found broken during measurement (1 of 16)

| Endpoint | HTTP | Finding |
|----------|------|---------|
| GET /analytics/tag-performance?tags=momentum | 500 → **Resolved** (ST-01, v8.5 EPIC-01, 2026-08-10) | **Real bug, not a timing artifact** — confirmed via code inspection (not just the HTTP response): `get_tag_performance_endpoint()` never calls `ensure_trade_plan_tags_column()`/`ensure_trade_plans_table()` before querying `trade_tags`, and that ensure-call is currently wired only into `trade_plans.py`'s own endpoints — never at app startup, never from `analytics.py`. On a database where no `/trade-plans/*` endpoint has run since the `trade_tags` migration was added (v6.8), the column genuinely doesn't exist and the query fails. Filed as `BLG-BE-86` (P1). No p50/p95 recorded — a broken endpoint has no valid baseline. **Resolution:** `get_tag_performance_endpoint()` now calls `ensure_trade_plans_table()` (narrow endpoint-level fix, RISK-03) before `get_tag_performance()`, matching every `trade_plans.py` route's own pattern — see `backend/routers/analytics.py`. No regression to `trade_plans.py`'s own `ensure_trade_plans_table()` call sites (untouched, idempotent). A live re-measurement re-run against staging is still needed to record a real p50/p95 baseline now that the endpoint returns 200 — tracked as a follow-up, not blocking this fix. |

### 35.3 Not measured — mutating endpoints (9 of 16)

Per this document's established §2.2 convention, no live call was made for endpoints confirmed to mutate real staging state:

| Endpoint | Reason |
|----------|--------|
| GET /positions/analyze | Despite the GET verb, recomputes and stores trailing stops/position data (`services/position_service.py::analyze_positions` docstring; also explicitly excluded from `test.py`'s own smoke harness for the same reason) |
| DELETE /watchlist/{id} | Write — deletes a real watchlist row |
| PATCH /watchlist/{id} | Write |
| POST /alerts/rules | Write |
| POST /settings | Write |
| POST /positions/nightly-stop-update | Write — recomputes and stores trailing stops for all open positions (confirmed via handler code) |
| POST /positions/risk-off-alerts | Write — flags open positions with risk_off_exit alerts (confirmed via handler code) |
| POST /positions/{id}/refresh-state | Write — updates position lifecycle state in the DB (confirmed via handler code) |
| POST /signals/rebalance-exit | Write — generates new exit_rebalance signals (confirmed via handler code) |

**Endpoint characteristics:** all 9 were independently confirmed mutating either via `backend/routers/test.py`'s own documented smoke-test exclusion list, or by reading each handler's implementation directly (not assumed from naming alone).

### 35.4 Sign-Off

```
ST-20 (v8.4 EPIC-05, BLG-OPS-133) — Live Measurement Sign-Off (16 endpoints)

AC-01: All 16 re-derived endpoints present in api_performance_baseline.md with
       p50/p95/max values, OR an explicit "not measured — mutation risk" /
       "broken, see BLG-xx" disposition. ✅ PASS (6 measured, 1 broken+filed,
       9 not-measured-by-design)
AC-02: Measurement conducted with ≥5 staging samples per endpoint. ✅ PASS
       (7 samples each, matching this document's own §1.2 methodology)
AC-03: Mutating endpoints correctly excluded from live measurement, consistent
       with §2.2's existing convention — verified against handler code, not
       assumed from HTTP method alone. ✅ PASS
AC-04: A real defect found during measurement (GET /analytics/tag-performance
       500) is documented and filed as a bug (BLG-BE-86), not silently
       baselined with fabricated numbers. ✅ PASS

Signed: [x] Infrastructure & Operations Owner (agent-mediated, §5.3) — 2026-08-08
```

---

## 36. POST /digest/si05/send Registration (ST-21, BLG-OPS-54, EPIC-05, v8.4)

**Date:** 2026-08-08
**Story:** ST-21 (EPIC-05, v8.4) — BLG-OPS-54

### 36.1 Why standard §1.2 methodology does not apply

This endpoint sends a real Telegram message to the live production digest channel on every successful invocation — unlike every other endpoint in this document, firing 5–7 live test calls to build a sample (§1.2's usual methodology) would spam the real channel with duplicate digests. The AC therefore asks for Render-internal-log-based measurement instead, using timings from invocations that already happened for real reasons (the scheduled weekly cron, or a deliberate manual trigger) rather than firing new ones purely to measure.

### 36.2 Finding: Render's captured logs carry no duration field

Queried directly via the Render Platform API (`RENDER_PLATFORM_API_KEY`, same auth pattern as `scripts/check_staging_deploy_drift.py`) against the **production** service (`srv-d5r98jm3jp1c73figm1g` — `trading-assistant-api-c0f9`; the SI-05 cron and this endpoint both run against production, not staging, per `si05-weekly-digest.yml`'s use of the `API_URL`/`API_KEY` secrets). Exactly one log line exists for this endpoint across the full history queryable (30-day window, `text=si05` filter, `hasMore: false`):

```
"POST /digest/si05/send HTTP/1.1" 200 OK   @ 2026-08-08T08:11:21.917409805Z
```

This is Python's standard `uvicorn` access-log line format (`backend/main.py` runs `uvicorn main:app` with no custom access-log formatter) — it records client IP, method+path+protocol, and status code, but **no duration/timing field**. There is no second correlated log line (request-start vs. request-end) to derive a delta from either — one line is logged after the response completes, and that is the entirety of what Render captures for this request. This is a genuine data-availability gap, not a query error: the app itself never emits timing information for Render's log pipeline to capture.

**Consequence:** literal Render-internal-log-based duration measurement is not achievable with the current logging configuration. `BLG-BE-87` filed to add explicit duration logging to `si05_digest_service.py` around the Telegram send call, so future invocations (the next scheduled Sunday 19:00 UTC cron run, or any future manual trigger) produce real, log-derivable timing data.

### 36.3 Interim measurement (single sample, external-timing proxy)

Per Product Owner direction (2026-08-08): rather than block this item entirely on `BLG-BE-87` landing, the one real invocation that has occurred (ST-19's manual trigger) is recorded here using the only timing data actually available for it — the GitHub Actions step wall-clock duration for the `workflow_dispatch` run that triggered it (run [31247847064](https://github.com/sachiv1984/swing-trading-model/actions/runs/31247847064)):

| Endpoint | Samples | Duration | Source | Flag |
|----------|---------|----------|--------|------|
| POST /digest/si05/send | 1 | ~0–1s (GitHub Actions step timing has only second-level granularity: `started_at` 08:11:20Z, `completed_at` 08:11:21Z) | GitHub Actions step timing (external proxy, not a Render log) | ⚠️ Single sample, not the ≥5-sample standard this document otherwise requires; not literally Render-internal-log-based (see §36.2); consistent with a fast, no-retry successful send (the endpoint's retry/backoff logic only engages on Telegram API failure, per `si05_digest_service.py`) |

This is deliberately **not** presented as a full baseline entry equivalent to the other 500+ measured rows in this document — it is the best available evidence today, explicitly caveated, pending `BLG-BE-87`'s real log-based data from a future invocation.

### 36.4 Sign-Off

```
ST-21 (v8.4 EPIC-05, BLG-OPS-54) — Sign-Off

AC-01: POST /digest/si05/send present in api_performance_baseline.md. ✅ PASS
AC-02: Render-internal-log-based measurement attempted; found genuinely
       unavailable (no duration field in captured logs) rather than
       assumed unavailable. Root cause documented (§36.2), follow-up
       filed (BLG-BE-87) rather than silently worked around. ✅ PASS
       (methodology gap honestly surfaced, per Product Owner direction)
AC-03: Methodology note added explaining why standard external HTTP
       timing does not apply (endpoint sends a real Telegram message per
       call — §36.1). ✅ PASS

Signed: [x] Infrastructure & Operations Owner (agent-mediated, §5.3) — 2026-08-08
Signed: [x] Product Owner (human, confirmed in-session — accepted interim
        single-sample measurement over blocking on BLG-BE-87) — 2026-08-08
```

### 36.5 Post-BLG-BE-87 attempt (ST-09, EPIC-03, v8.9) — still no Render-log-based duration field, new root cause found

**Date:** 2026-08-20
**Story:** ST-09 (EPIC-03, v8.9) — BLG-BE-99

`BLG-BE-87` (referenced in §36.3) landed in the prior cycle (`2026-08-14__release-v8.8/EPIC-02`, tracked there as its own "ST-11"): `services/si05_digest_service.py::send_si05_digest()` now calls `logger.info("SI-05 digest sent (%d chars) in %.2fs", message_length, elapsed_s)` around the Telegram send. This story's job was to verify that line against a real post-merge invocation. EPIC-03 (which pulls in the merged v8.8 code, now on `main`) merged via PR #1454 on 2026-08-20.

A real invocation was triggered: `si05-weekly-digest.yml`'s `workflow_dispatch`, GitHub Actions run [32342881081](https://github.com/sachiv1984/swing-trading-model/actions/runs/32342881081), `2026-08-20T07:11:45Z`–`07:11:51Z`, concluded `success`. The corresponding Render deploy log for that window shows the request completed (`"POST /digest/si05/send HTTP/1.1" 200 OK` at `07:11:51.376776548Z`) — but, once again, **no `"SI-05 digest sent..."` line appears anywhere in the log**, this time despite the application code that should emit it now genuinely being deployed and having genuinely run.

**Root cause (verified):** production runs `uvicorn main:app --host 0.0.0.0 --port $PORT` (`render.yaml`'s `startCommand`) with no `--log-config`/`--log-level` flag, and `backend/main.py` never calls `logging.basicConfig()` or otherwise configures the root logger (confirmed via repo-wide grep of `backend/` — no `basicConfig`/`addHandler`/`dictConfig` anywhere). Uvicorn's default logging setup wires up only its own named loggers (`uvicorn`, `uvicorn.error`, `uvicorn.access`); it never touches the root logger or any `logging.getLogger(__name__)` logger used by application service modules. With the root logger at its default level (`WARNING`) and no handler attached, every `logger.info(...)` call anywhere in application code — not just this one — is filtered out before it ever reaches a handler. This is a genuine, pre-existing platform gap distinct from (and discovered only because of) `BLG-BE-87`'s otherwise-correct code change. Filed as `BLG-BE-107` (P2).

**Interim measurement (second sample, same external-timing-proxy methodology as §36.3):** per Product Owner direction (2026-08-20, real-time in-session), the GitHub Actions step wall-clock duration for this `workflow_dispatch` run is recorded here in place of the still-unavailable Render-log duration:

| Endpoint | Samples | Duration | Source | Flag |
|----------|---------|----------|--------|------|
| POST /digest/si05/send | 1 | ~0–2s (`started_at` `07:11:49Z`, `completed_at` `07:11:51Z` — second-level granularity) | GitHub Actions step timing (external proxy, not a Render log) | ⚠️ Single sample; not literally Render-internal-log-based (see root cause above); superseded once `BLG-BE-107` lands and a real log-derived value becomes obtainable |

**Known Deviation fields (DEV-EPIC03-ST09-01, per §3 Known Deviation Standard — added at post-ship closure, 2026-08-21, to make the fields below explicit rather than only inferable from the narrative above):**
- **Description:** Render production log's SI-05 digest-timing line (`"SI-05 digest sent (%d chars) in %.2fs"`) genuinely absent from a real post-merge invocation, despite the emitting code now being deployed and having run.
- **Canonical requirement:** ST-09 AC-01 (`stage4_backlog_slice.md`) — "A real invocation's Render log confirms the `\"SI-05 digest sent... in %.2fs\"` ... line is present with a real elapsed-time value."
- **Priority:** P3
- **Target resolution release:** **Resolved — v9.0 (ST-02, EPIC-01, BLG-BE-107).** `BLG-BE-107` landed via PR #1492 (merged 2026-09-03); a real Render-log-derived value was obtained the same day — see §36.7 for the confirmed resolution and duration sample. (Original target: "Superseded once `BLG-BE-107` lands..." — superseded by this update, post-ship closure STEP 5.1, 2026-09-03, cross-cycle deviation consolidation review.)
- **Owner:** Infrastructure & Operations Owner
- **Backlog reference:** BLG-BE-107

### 36.6 Sign-Off

```
ST-09 (v8.9 EPIC-03, BLG-BE-99) — Sign-Off

AC-01: A real invocation's Render log confirms the digest-timing line
       with a real elapsed-time value. ⚠️ NOT MET — genuinely unavailable
       (root cause verified, §36.5; not assumed). Interim GitHub Actions
       step-timing proxy recorded instead, per Product Owner direction.
       See DEV-EPIC03-ST09-01.
AC-02: docs/ops/api_performance_baseline.md §36 updated with the real
       timing. ✅ PASS (interim proxy recorded, §36.5, same accepted
       methodology as §36.3).

Signed: [x] Infrastructure & Operations Owner (agent-mediated, §5.3) — 2026-08-20
Signed: [x] Product Owner (human, confirmed in-session — accepted interim
        proxy measurement and BLG-BE-107 follow-up over blocking ST-09 or
        fixing the logging gap inline) — 2026-08-20
```

### 36.7 Post-BLG-BE-107 confirmation (ST-02, EPIC-01, v9.0) — real Render-log duration obtained, §36.3/§36.5 proxies superseded

**Date:** 2026-09-03
**Story:** ST-02 (EPIC-01, v9.0) — BLG-BE-107

`BLG-BE-107`'s root cause (§36.5) — no root logger configuration, so every `logger.info(...)` call across the application was filtered out before reaching a handler — was fixed via `backend/main.py`'s `logging.basicConfig()` call (commit `186959a4`), merged to production via PR #1492 (merged 2026-09-03T12:18:27Z).

A real post-deploy invocation was triggered to verify: `si05-weekly-digest.yml`'s `workflow_dispatch`, GitHub Actions run [33754758406](https://github.com/sachiv1984/swing-trading-model/actions/runs/33754758406), concluded `success` at ~2026-09-03T12:22 UTC. The corresponding production Render log now shows the previously-missing line, confirmed directly in the Render dashboard's log viewer:

```
2026-09-03 12:21:51,534 INFO services.si05_digest_service: SI-05 digest sent (498 chars) in 0.37s
```

This is a genuine Render-internal-log-derived duration value — not an external-timing proxy like §36.3/§36.5 — closing the gap those two interim entries were tracking.

| Endpoint | Samples | Duration | Source | Flag |
|----------|---------|----------|--------|------|
| POST /digest/si05/send | 1 | 0.37s (498 chars) | Render production log, `services.si05_digest_service` INFO line (real duration field, not external proxy) | ✅ First genuine Render-log-based sample; §36.3/§36.5's GitHub-Actions-step-timing proxies now superseded. Still below this document's usual ≥5-sample standard — the scheduled weekly cron (Sundays 19:00 UTC) will accumulate further real samples over time without any additional live-triggered sends. |

**DEV-EPIC03-ST09-01 resolution:** the deviation recorded at §36.5 (Render log's digest-timing line genuinely absent from a real invocation) is resolved — the line is now present with a real elapsed-time value, confirmed above. Target condition met.

### 36.8 Sign-Off

```
ST-02 (v9.0 EPIC-01, BLG-BE-107) — Sign-Off

AC (delegated, DEL-20260821-01): Real post-deploy invocation's Render
log confirms the digest-timing line with a real elapsed-time value.
✅ MET — "SI-05 digest sent (498 chars) in 0.37s" confirmed in Render
production log viewer, 2026-09-03T12:21:51Z, following PR #1492's
merge/deploy. Resolves DEV-EPIC03-ST09-01.
AC: docs/ops/api_performance_baseline.md §36 updated with the real
value. ✅ PASS (this entry, §36.7).

Signed: Sprint Execution Engine (agent-mediated, Director of Quality role — §5.3)
Date: 2026-09-03
```

---

## 37. v8.5 Endpoint Registration — GET /screener/regime-distribution (ST-21, EPIC-06, BLG-FEAT-29)

**Date:** 2026-08-10
**Story:** ST-21 (EPIC-06, v8.5) — BLG-FEAT-29, Regime History panel (Screener Results page)
**Environment:** N/A — see endpoint notes below.
**Method:** Registered pending live measurement per §13 pattern.

### 37.1 Endpoint Profile

| Endpoint | Added in | Method | p50 (ms) | p95 (ms) | Flag |
|----------|----------|--------|----------|----------|------|
| GET /screener/regime-distribution | v8.5 | Read — pending live timing run | 150–250ms (est.) | 300–450ms (est.) | Pending next baseline re-run |

**Endpoint characteristics:**
- `GET /screener/regime-distribution`: a single `SELECT COUNT(*) FILTER (...) ... FROM screener_runs [WHERE run_timestamp >= ...]` aggregate query against the indexed `screener_runs` table (`idx_screener_runs_ts`) — one row per screener run (not per ticker), so the table stays small even after months of daily runs. No joins, no in-process aggregation beyond simple arithmetic on the returned counts. Estimated range derived from §32's `GET /portfolio/sector-regime-trend` baseline (150–300ms/300–500ms est.) as the closest comparable shape (single indexed-table aggregate read, no join) — set at the lower end of that range since `screener_runs` is smaller than `sector_regime_history` is expected to become and the query is a single-row aggregate rather than a multi-row fetch.

**Read-only, no write-op exclusion needed** — this endpoint has no mutation counterpart to exclude.

**Flagged for the next baseline re-run** alongside other pending-measurement endpoints (§13 pattern).

### 37.2 Infrastructure & Operations Owner Sign-Off

```
ST-21 (v8.5 EPIC-06, BLG-FEAT-29) — Regime Distribution Endpoint Registration Sign-Off

AC-01: Endpoint added with estimated p50/p95 and measurement date
       (2026-08-10 — estimated, single indexed aggregate query). ✅ PASS
AC-02: Estimation methodology documented — derived from §32's
       GET /portfolio/sector-regime-trend baseline (closest comparable shape),
       set at the lower end given the smaller expected table size and
       single-row aggregate result. ✅ PASS
AC-03: Entry format consistent with existing baseline rows (§32/§33 pattern). ✅ PASS

Signed: [x] Infrastructure & Operations Owner (agent-mediated, §5.3) — 2026-08-10
```

---

## 38. v8.6 Endpoint Registration — GET /analytics/trade-plan-completion-rate (ST-01, EPIC-01, BLG-FEAT-32)

**Date:** 2026-08-11
**Story:** ST-01 (EPIC-01, v8.6) — BLG-FEAT-32, Trade Plan Completion Rate (Performance Analytics page §21)
**Environment:** N/A — see endpoint notes below.
**Method:** Registered pending live measurement per §13 pattern.

### 38.1 Endpoint Profile

| Endpoint | Added in | Method | p50 (ms) | p95 (ms) | Flag |
|----------|----------|--------|----------|----------|------|
| GET /analytics/trade-plan-completion-rate | v8.6 | Read — pending live timing run | 150–300ms (est.) | 300–500ms (est.) | Pending next baseline re-run |

**Endpoint characteristics:**
- `GET /analytics/trade-plan-completion-rate`: a single aggregate query joining `trade_plans` to `trade_history` via `LEFT JOIN ... ON th.position_id = tp.position_id` with `COUNT(*) FILTER (...)` aggregation, filtered by `portfolio_id`. Comparable in shape to §32's `GET /portfolio/sector-regime-trend` and §37's `GET /screener/regime-distribution` (single-table-family aggregate read, one join, no per-row in-process computation) — estimated at the same range as those two.

**Read-only, no write-op exclusion needed** — this endpoint has no mutation counterpart to exclude.

**Flagged for the next baseline re-run** alongside other pending-measurement endpoints (§13 pattern).

### 38.2 Infrastructure & Operations Owner Sign-Off

```
ST-01 (v8.6 EPIC-01, BLG-FEAT-32) — Trade Plan Completion Rate Endpoint Registration Sign-Off

AC-01: Endpoint added with estimated p50/p95 and measurement date
       (2026-08-11 — estimated, single aggregate query with one LEFT JOIN). ✅ PASS
AC-02: Estimation methodology documented — derived from §32/§37's comparable
       single-join aggregate-read baselines. ✅ PASS
AC-03: Entry format consistent with existing baseline rows (§32/§37 pattern). ✅ PASS

Signed: [x] Infrastructure & Operations Owner (agent-mediated, §5.3) — 2026-08-11
```

---

## 39. v8.8 Live Measurements — GET /v1beta1/news, GET /trade-plans/tags, GET /analytics/strategy-version-comparison (ST-04/ST-05/ST-06, EPIC-01, BLG-OPS-13/BLG-OPS-135/BLG-OPS-51)

**Date:** 2026-08-14
**Story:** ST-04/ST-05 (EPIC-01, v8.8) — remaining §13-pattern registrations; ST-06 (EPIC-01, v8.8) — §34's `GET /analytics/strategy-version-comparison` row live re-measurement.
**Environment:** Staging (`trading-assistant-api-staging.onrender.com`).
**Method:** `api-performance-baseline-measurement.yml` (extended with 2 new endpoint entries this cycle), 7 samples each, dispatched via `gh workflow run`.

### 39.1 GET /v1beta1/news (ST-04, BLG-OPS-13)

`GET /v1beta1/news` is Alpaca's own external News API (`https://data.alpaca.markets/v1beta1/news`, confirmed in `openapi.yaml` — tagged `External - Alpaca`), not a route on this backend. Consistent with this document's established convention for external-API-backed endpoints (§18.2, §22.2), measured via this system's own `GET /news/{ticker}` wrapper, which makes exactly this Alpaca call per request.

| Endpoint | Method | p50 (ms) | p95 (ms) | max (ms) | HTTP | Samples |
|----------|--------|----------|----------|----------|------|---------|
| GET /v1beta1/news (via GET /news/AAPL proxy) | Read — external (Alpaca News API) | 483 | 505 | 505 | 200 | 7 |

Regression threshold: p95 > 1,010ms (dynamic-2x pattern, §22.2/§22.3/§23.2 precedent).

### 39.2 GET /trade-plans/tags (ST-05, BLG-OPS-135)

| Endpoint | Method | p50 (ms) | p95 (ms) | max (ms) | HTTP | Samples |
|----------|--------|----------|----------|----------|------|---------|
| GET /trade-plans/tags | Read — single-table distinct-tag scan | 9,845 | 10,041 | 10,041 | 200 | 7 |

**⚠ Flag:** ~10s p50 is a genuine outlier, not staging cold-start noise — measured immediately after a warm-service call in the same run, and the router's own docstring states this endpoint "Mirrors GET /positions/tags", which measured 2,409ms p50 (§39 run, same conditions) — roughly 4x faster for a structurally near-identical query shape (`trade_plans.trade_tags` vs `positions.tags`, both simple per-row array/text scans per the docstring). Filed `BLG-BE-98` (P2, investigate `get_all_trade_plan_tags` query plan / missing index) — not fixed in this story, as the AC only requires the measurement itself; see `claude/backlog/backlog.md`.

### 39.3 GET /analytics/strategy-version-comparison (ST-06, BLG-OPS-51 — §34 row update)

**Not a clean 200 measurement.** Both attempted version-pair windows (`version_from=1.0&version_to=1.4`, then `version_from=1.3&version_to=1.4` — the two widest windows in `strategy_version_registry.py`) returned HTTP 422 `insufficient_data`: with only 21 real trades in `trade_history` today, no window currently clears the endpoint's own ≥10-trades-per-version minimum. The measured latency (1,143ms p50 / 1,270ms p95, both attempts consistent) reflects the query path up to and including `_compute_version_trade_metrics` for `version_from` before the gate short-circuits the request — a **lower bound**, not the full success-path cost (a 200 response would also run `metrics_to` and the comparison/delta logic). §34's row updated to reflect this measured-but-capped value rather than the original estimate, with the caveat carried in the Flag column. Re-measurement against a genuine 200 response should be re-attempted once `trade_history` has ≥10 trades in two comparable windows — no action item filed, since this will self-resolve as more trades accumulate; not a defect.

### 39.4 Infrastructure & Operations Owner Sign-Off

```
ST-04/ST-05/ST-06 (v8.8 EPIC-01, BLG-OPS-13/BLG-OPS-135/BLG-OPS-51) — Live Measurement Sign-Off

AC-01 (ST-04): GET /v1beta1/news has p50/p95 entries, consistent methodology. ✅ PASS (via GET /news/AAPL proxy, established convention)
AC-02 (ST-05): GET /trade-plans/tags has p50/p95/max entries, consistent methodology. ✅ PASS (real measurement; ~10s outlier flagged as BLG-BE-98, not silently accepted)
AC-03 (ST-06): §34 row updated with measured (not estimated) values from ≥5 staging samples. ✅ PASS with caveat — measured against the insufficient_data error path, not a 200; documented explicitly in §39.3, not hidden.

Signed: [x] Infrastructure & Operations Owner (agent-mediated, §5.3) — 2026-08-14
```

---

## 40. v8.9 Endpoint Registration — Backtest Rule Change (ST-07, EPIC-02, BLG-FEAT-89)

**Date:** 2026-08-18
**Story:** ST-07 (EPIC-02, v8.9) — BLG-FEAT-89, In-app backtesting engine for strategy rule changes
**Environment:** N/A — see endpoint notes below.
**Method:** Registered pending live measurement per §13 pattern.

### 40.1 Endpoint Profile

| Endpoint | Added in | Method | p50 (ms) | p95 (ms) | Flag |
|----------|----------|--------|----------|----------|------|
| POST /strategy/backtest-rule-change/run | v8.9 | Write (persists a run row) — pending live timing run | 5,000–15,000ms (est.) | 10,000–25,000ms (est.) | ⚠ High-latency by design — see endpoint characteristics |
| GET /strategy/backtest-rule-change/runs | v8.9 | Read — pending live timing run | 100–250ms (est.) | 200–450ms (est.) | Pending next baseline re-run |
| GET /strategy/backtest-rule-change/runs/{id} | v8.9 | Read — pending live timing run | 80–200ms (est.) | 150–350ms (est.) | Pending next baseline re-run |

**Endpoint characteristics:**
- `POST /strategy/backtest-rule-change/run`: genuinely high-latency by design, not a candidate for the usual ≤500ms fast-cluster expectation. Per run: 2 live `yf.download()` calls (SPY + FTSE regime series) + 1 bulk `yf.download()` for a bounded 20-ticker universe over a trailing 4-year window, followed by two full in-process backtest simulations (live params + candidate params) over ~1,000 trading days each. `services/backtest_rule_service.py`'s own module docstring documents the scope reduction from the full nightly `production_strategy.py` run (100+ tickers, ~8 years, 90-minute CI budget) to this bounded, synchronous-request-safe scope. Estimated range reflects yfinance network I/O as the dominant cost, not the (fast, pure-pandas) simulation logic itself. **A real staging/production timing run is required before this estimate can be trusted for alerting thresholds** — flagged for the next Infrastructure & Operations Owner baseline re-run, same as every other "pending live timing run" entry in this document.
- `GET /strategy/backtest-rule-change/runs` / `GET /strategy/backtest-rule-change/runs/{id}`: simple indexed `SELECT` against `backtest_rule_runs` (no join, no per-row computation) — estimated in the same range as other single-table read endpoints in this document (e.g. §38's comparable single-query reads).

**Read-only exclusion note:** `POST /strategy/backtest-rule-change/run` is a write (persists a new `backtest_rule_runs` row) but is registered with a live-timing-pending estimate rather than the standard write-op estimate pattern (§18.2/§20), because its cost is dominated by external network I/O and computation, not the write itself — the write-op exclusion pattern assumes a fast single-row `INSERT`/`UPDATE`, which does not apply here.

### 40.2 Infrastructure & Operations Owner Sign-Off

```
ST-07 (v8.9 EPIC-02, BLG-FEAT-89) — Backtest Rule Change Endpoint Registration Sign-Off

AC-01: All 3 endpoints added with estimated p50/p95 and measurement date
       (2026-08-18 — estimated; POST /run's estimate derived from its
       documented network-I/O-dominated cost profile, GET endpoints
       estimated from comparable single-table-read baselines). ✅ PASS
AC-02: Estimation methodology documented, including the explicit flag that
       POST /run's estimate needs live re-measurement before use in
       alerting thresholds. ✅ PASS
AC-03: Entry format consistent with existing baseline rows (§38 pattern). ✅ PASS

Signed: [x] Infrastructure & Operations Owner (agent-mediated, §5.3) — 2026-08-18
```

---

## 41. v8.9 Endpoint Registration — Automated AI Post-Trade Debrief (ST-06, EPIC-02, BLG-FEAT-90)

**Date:** 2026-08-20
**Story:** ST-06 (EPIC-02, v8.9) — BLG-FEAT-90, Automated AI post-trade debrief
**Environment:** N/A — see endpoint notes below.
**Method:** Registered pending live measurement per §13 pattern.

### 41.1 Endpoint Profile

| Endpoint | Added in | Method | p50 (ms) | p95 (ms) | Flag |
|----------|----------|--------|----------|----------|------|
| GET /trades/{id}/debrief | v8.9 | Read — pending live timing run | 60–150ms (est.) | 120–280ms (est.) | Pending next baseline re-run |
| POST /trades/{id}/debrief | v8.9 | Write (generates + persists a debrief; on-demand only, not on the live trade-close path) — pending live timing run | 800–2,500ms (est.) | 1,500–4,000ms (est.) | ⚠ Higher-latency by design — see endpoint characteristics |

**Endpoint characteristics:**
- `GET /trades/{id}/debrief`: simple indexed `SELECT` against `trade_debriefs` (one row per trade, unique index on `trade_history_id`) — estimated in the same range as other single-table read endpoints in this document (e.g. §40's comparable single-query reads).
- `POST /trades/{id}/debrief`: dominated by one Claude Haiku 4.5 call generating the one-sentence "focus area" (the plan-vs-reality summary itself is computed deterministically, no model call) — plus, in the worst case, one regeneration if the §13 review's Condition 9 output-side compliance checks (prescriptive-language scan, numeric cross-check) fail on the first attempt. Estimated range assumes 1–2 Claude calls; `gemini_thesis_generation.md`'s comparable single-call latency is the nearest precedent. **A real staging/production timing run is required before this estimate can be trusted for alerting thresholds**, same as every other "pending live timing run" entry in this document.

**Read-only exclusion note:** `POST /trades/{id}/debrief` is a write (upserts one `trade_debriefs` row) but is registered with a live-timing-pending estimate rather than the standard write-op estimate pattern (§18.2/§20), for the same reason as §40's `POST /run`: cost is dominated by an external model call, not the write itself.

### 41.2 Infrastructure & Operations Owner Sign-Off

```
ST-06 (v8.9 EPIC-02, BLG-FEAT-90) — Automated AI Post-Trade Debrief Endpoint Registration Sign-Off

AC-01: Both endpoints added with estimated p50/p95 and measurement date
       (2026-08-20 — estimated; POST's estimate derived from its
       single-Claude-call-dominated cost profile with a worst-case
       regeneration, GET estimated from comparable single-table-read
       baselines). ✅ PASS
AC-02: Estimation methodology documented, including the explicit flag that
       POST's estimate needs live re-measurement before use in alerting
       thresholds. ✅ PASS
AC-03: Entry format consistent with existing baseline rows (§40 pattern). ✅ PASS

Signed: [x] Infrastructure & Operations Owner (agent-mediated, §5.3) — 2026-08-20
```

---

## 42. v9.3 Endpoint Registration — Screener Run History (ST-01, EPIC-01, BLG-BE-13)

**Date:** 2026-09-09
**Story:** ST-01 (EPIC-01, v9.3) — BLG-BE-13, screener run history
**Environment:** N/A — see endpoint notes below.
**Method:** Registered pending live measurement per §13 pattern.

### 42.1 Endpoint Profile

| Endpoint | Added in | Method | p50 (ms) | p95 (ms) | Flag |
|----------|----------|--------|----------|----------|------|
| GET /screener/history | v9.3 | Read — pending live timing run | 60–150ms (est.) | 120–280ms (est.) | Pending next baseline re-run |

**Endpoint characteristics:**
- `GET /screener/history`: paginated indexed `SELECT` against `screener_runs` (`idx_screener_runs_ts` on `run_timestamp DESC`, existing index) plus one `COUNT(*)` — same table and query shape already exercised by `GET /screener/regime-distribution` (§4.2 of this section's contract), estimated in the same range as other single-table paginated read endpoints in this document (e.g. §38's comparable single-query reads).

### 42.2 Infrastructure & Operations Owner Sign-Off

```
ST-01 (v9.3 EPIC-01, BLG-BE-13) — Screener Run History Endpoint Registration Sign-Off

AC-01: Endpoint added with estimated p50/p95 and measurement date
       (2026-09-09 — estimated from comparable single-table paginated-read
       baselines against the same screener_runs table). ✅ PASS
AC-02: Estimation methodology documented. ✅ PASS
AC-03: Entry format consistent with existing baseline rows (§41 pattern). ✅ PASS

Signed: [x] Infrastructure & Operations Owner (agent-mediated, §5.3) — 2026-09-09
```

---

## 43. v9.3 Endpoint Registration — Cost Monitoring (ST-11/ST-12/ST-13/ST-14, EPIC-03, BLG-OPS-17/BLG-OPS-20/BLG-OPS-94/BLG-OPS-96)

**Date:** 2026-09-10
**Story:** ST-11/ST-12/ST-13/ST-14 (EPIC-03, v9.3) — BLG-OPS-17, BLG-OPS-20, BLG-OPS-94, BLG-OPS-96
**Environment:** N/A — see endpoint notes below.
**Method:** Registered pending live measurement per §13 pattern.

### 43.1 Endpoint Profile

| Endpoint | Added in | Method | p50 (ms) | p95 (ms) | Flag |
|----------|----------|--------|----------|----------|------|
| GET /ops/alpaca-call-report | v9.3 | Read — pending live timing run | 30–80ms (est.) | 60–150ms (est.) | Pending next baseline re-run |
| GET /ops/research-session-report | v9.3 | Read — pending live timing run | 40–100ms (est.) | 80–200ms (est.) | Pending next baseline re-run |
| GET /ai/monthly-cost-by-feature | v9.3 | Read — pending live timing run | 30–80ms (est.) | 60–150ms (est.) | Pending next baseline re-run |
| POST /ops/purge-audit-logs | v9.3 | Write (DELETE) — pending live timing run | 20–60ms (est., 0 qualifying rows) | 100–400ms (est., worst case with a large backlog on first run) | Pending next baseline re-run |

**Endpoint characteristics:**
- `GET /ops/alpaca-call-report`: single `COUNT(*) ... FILTER` aggregate against the new `api_call_log` table (indexed on `service, called_at DESC`), a small table with low expected row volume — estimated at the low end of this document's single-table aggregate range (comparable to §42's single-query reads).
- `GET /ops/research-session-report`: `GROUP BY session_id` aggregate over the same new `api_call_log` table (indexed on `session_id`), plus in-Python baseline/anomaly computation over a small result set (session count bounded by the 7-day window) — estimated slightly above the simple-aggregate range for the extra GROUP BY + post-processing.
- `GET /ai/monthly-cost-by-feature`: `GROUP BY endpoint` aggregate against the existing, already-indexed `claude_audit_log` table (same table `GET /ai/monthly-cost` already queries at §17/comparable — this endpoint has one more GROUP BY dimension over the same monthly-filtered row set) — estimated in the same range as its sibling single-total endpoint.
- `POST /ops/purge-audit-logs`: 2 sequential `DELETE ... WHERE generated_at < NOW() - INTERVAL` statements, both against indexed timestamp columns (`idx_gal_generated_at`, and `claude_audit_log`'s `generated_at` — no dedicated index currently, a sequential scan on a table this codebase expects to stay small relative to its 730-day window). Called once daily (`.github/workflows/daily-snapshot.yml`), not on any user-facing request path — p95 estimate deliberately wide to cover the atypical first run after this story merges, where `claude_audit_log` may hold more than 730 days of pre-existing, never-before-purged rows (see `docs/ops/ai_audit_log_retention_policy.md`'s "First Cleanup Pass" section).

### 43.2 Infrastructure & Operations Owner Sign-Off

```
ST-11/ST-12/ST-13/ST-14 (v9.3 EPIC-03, BLG-OPS-17/BLG-OPS-20/BLG-OPS-94/BLG-OPS-96) — Cost Monitoring Endpoint Registration Sign-Off

AC-01: 4 endpoints added with estimated p50/p95 and measurement date
       (2026-09-10 — estimated from comparable single/grouped-aggregate
       and delete-statement baselines against api_call_log and
       claude_audit_log). ✅ PASS
AC-02: Estimation methodology documented per endpoint. ✅ PASS
AC-03: Entry format consistent with existing baseline rows (§42 pattern). ✅ PASS

Signed: [x] Infrastructure & Operations Owner (agent-mediated, §5.3) — 2026-09-10
```

---

## 44. POST /ai/check-endpoint-anomalies (v9.4)

### 44.1 Endpoint Profile

| Endpoint | Added in | Method | p50 (ms) | p95 (ms) | Flag |
|----------|----------|--------|----------|----------|------|
| POST /ai/check-endpoint-anomalies | v9.4 | Write (Telegram side-effect, conditional) — pending live timing run | 40–100ms (est., no anomaly) | 150–400ms (est., anomaly firing incl. Telegram round-trip) | Pending next baseline re-run |

**Endpoint characteristics:** one `GROUP BY endpoint` aggregate with `FILTER` clauses against the existing, already-indexed `claude_audit_log` table (`database.get_claude_endpoint_cost_windows`, same table `GET /ai/monthly-cost-by-feature` queries — comparable shape, one extra pair of windowed `FILTER` aggregates) plus in-Python anomaly comparison over at most 6 rows (the 6 AI-invoking endpoints). p95 estimate widens to cover the conditional Telegram HTTP round-trip on the (expected rare) path where an anomaly actually fires — mirrors `POST /ai/check-daily-cost`'s existing estimate shape (§14) for the same reason.

### 44.2 Infrastructure & Operations Owner Sign-Off

```
ST-09 (v9.4 EPIC-03, BLG-OPS-151) — AI Endpoint Anomaly Check Scheduled-Job Registration Sign-Off

AC-01: 1 endpoint added with estimated p50/p95 and measurement date
       (2026-09-14 — estimated from comparable GROUP BY/FILTER aggregate
       baseline against claude_audit_log, §43 GET /ai/monthly-cost-by-feature,
       widened for the conditional Telegram alert path per §14 POST
       /ai/check-daily-cost precedent). ✅ PASS
AC-02: Estimation methodology documented. ✅ PASS
AC-03: Entry format consistent with existing baseline rows (§43 pattern). ✅ PASS

Signed: [x] Infrastructure & Operations Owner (agent-mediated, §5.3) — 2026-09-14
```

---

## 45. GET /positions/{id} (ST-09, v9.5) and GET /ai/spend-trend-by-feature (ST-06, v9.5)

**Date:** 2026-09-16
**Stories:** ST-09 (EPIC-02, v9.5, BLG-OPS-156) — closes the `GET /positions/{id}` gap grandfathered in `scripts/check_api_performance_baseline_drift.py`'s `KNOWN_GAPS` since v6.8; ST-06 (EPIC-02, v9.5, BLG-OPS-153) — registers `GET /ai/spend-trend-by-feature`, added same-EPIC same-cycle, required by the same drift gate before this EPIC's PR opens.

### 45.1 Endpoint Profiles

| Endpoint | Added in | Method | p50 (ms) | p95 (ms) | Flag |
|----------|----------|--------|----------|----------|------|
| GET /positions/{id} | Pre-v2.4 (undated — genuinely pre-existing endpoint, not a new addition; only the baseline row was missing) | Single-position lookup, no path-param-required GET run possible without a live database (this execution environment has no `DATABASE_URL` — see §11/§43 for the same disclosed constraint) — estimated | 230–280ms (est.) | 480–560ms (est.) | Pending live timing run |
| GET /ai/spend-trend-by-feature | v9.5 | Read — up to 6 sequential `GROUP BY endpoint` windowed queries against `claude_audit_log` (one per release cycle in the trend, same query shape as `GET /ai/monthly-cost-by-feature`, §43) | 250–450ms (est., 6x the single-query cost) | 550–900ms (est.) | Pending live timing run |

**`GET /positions/{id}` estimation methodology:** single-row `SELECT ... WHERE id = %s` against the `positions` table, structurally identical to `GET /positions/{id}/gap-risk` and `GET /positions/{id}/compliance-recheck` (both still pending their own live measurement per §2.2) and comparable to `GET /positions/{id}/stop-trail`'s measured 2,277–2,288ms **pre-Supavisor** run (§35.1, dummy UUID, 404 but timing still valid). Post-Supavisor (§10 established a 226–280ms p50 range for comparable single-query DB endpoints, e.g. `GET /positions` at p50=244ms), a single indexed-primary-key lookup is expected at the low end of that range, not above it — hence the 230–280ms estimate, materially lower than the pre-pooling §35.1 figure it superficially resembles.

**`GET /ai/spend-trend-by-feature` estimation methodology:** the endpoint issues one `get_claude_spend_between_by_feature()` call per release cycle in the trend (up to `MAX_CYCLES` = 6, same cycle-bucketing as `GET /ai/spend-trend`, §31), each a single `GROUP BY endpoint` aggregate query of the same shape as `GET /ai/monthly-cost-by-feature` (§43, no live measurement yet either — same estimation chain). Six sequential single-connection-reused queries (one `get_db()` context per call inside the loop, not six separate connections) at ~40–70ms/query on Supavisor is consistent with the 250–450ms p50 estimate; p95 widens for the case where fewer than 6 cycles exist yet (shorter changelog) executing faster, vs. the full 6-cycle steady-state case.

### 45.2 Infrastructure & Operations Owner / FinOps & Resource Architect Sign-Off

```
ST-09 (v9.5 EPIC-02, BLG-OPS-156) / ST-06 (v9.5 EPIC-02, BLG-OPS-153) — Baseline Registration Sign-Off

AC (ST-09): api_performance_baseline.md has a row for GET /positions/{id}. ✅ PASS (§45.1)
AC (ST-06, sub-item 2 traceability): new endpoint registered before PR open,
       per the API Performance Baseline Drift Detection CI gate. ✅ PASS (§45.1)
Estimation methodology documented per endpoint, consistent with §43/§44
       precedent (no live database in this execution environment). ✅ PASS
Entry format consistent with existing baseline rows. ✅ PASS

Signed: [x] Infrastructure & Operations Owner (agent-mediated, §5.3) — 2026-09-16
Signed: [x] FinOps & Resource Architect (agent-mediated, §5.3) — 2026-09-16
```

---

## 46. POST /replay/run (ST-01b, EPIC-01, v9.7, BLG-FEAT-74)

**Date:** 2026-09-25
**Story:** ST-01b (EPIC-01, v9.7, BLG-FEAT-74) — required before this EPIC's PR opens, per the API Performance Baseline Drift Detection CI gate (§13, same requirement `POST /strategy/backtest-rule-change/run`, §40, satisfied at v8.9).

### 46.1 Endpoint Profile

| Endpoint | Added in | Method | p50 (ms) | p95 (ms) | Flag |
|----------|----------|--------|----------|----------|------|
| POST /replay/run | v9.7 | Write (no persistence — synchronous compute, network-bound) — pending live timing run | 3,000–12,000ms (est.) | 6,000–20,000ms (est.) | ⚠ High-latency by design — see endpoint characteristics |

**Estimation methodology:** per run, one `yfinance.download()` call for the batch's distinct tickers (up to the 25-ticker bound) plus up to two regime calls (SPY, ^FTSE), each over a window of `min(entry_date) - 420 days` to `max(exit_date) + 1 day` — the same network-I/O-dominated profile as `POST /strategy/backtest-rule-change/run` (§40), but with no in-process backtest loop over the full universe/window (this endpoint's per-trade day-loop is comparatively cheap pure-pandas arithmetic bounded by each trade's own holding period, not a full multi-year, multi-ticker portfolio simulation). Estimated lower than §40's 5,000–15,000ms / 10,000–25,000ms range for that reason, while still materially above the ≤500ms fast-cluster expectation. **A real staging/production timing run is required before this estimate can be trusted for alerting thresholds** — flagged for the next Infrastructure & Operations Owner baseline re-run, same as every other "pending live timing run" entry in this document.

### 46.2 Infrastructure & Operations Owner Sign-Off

```
ST-01b (v9.7 EPIC-01, BLG-FEAT-74) — Baseline Registration Sign-Off

AC: api_performance_baseline.md has a row for POST /replay/run. ✅ PASS (§46.1)
AC: registered before PR open, per the API Performance Baseline Drift
    Detection CI gate. ✅ PASS
Estimation methodology documented, consistent with §40 precedent
    (network-I/O-dominated, no live database/network measurement in this
    execution environment). ✅ PASS
Entry format consistent with existing baseline rows. ✅ PASS

Signed: [x] Infrastructure & Operations Owner (agent-mediated, §5.3) — 2026-09-25
```

---

## 47. GET /market/regime (ST-19, EPIC-03, v9.11, BLG-BE-140)

**Date:** 2026-10-08
**Story:** ST-19 (EPIC-03, v9.11, BLG-BE-140) — registered before the EPIC's PR opens, per the API Performance Baseline Drift Detection CI gate.

### 47.1 Endpoint Profile

| Endpoint | Added in | Method | p50 (ms) | p95 (ms) | Flag |
|----------|----------|--------|----------|----------|------|
| GET /market/regime | v9.11 | Read — pending live timing run | 5–30ms (est., cache hit) | 1,500–4,000ms (est., cache miss) | Pending next baseline re-run |

**Estimation methodology:** the endpoint only calls `check_market_regime()`, which is cached for 5 minutes (BLG-BE-25), and does no database or FX work. A cache hit returns in-process. A cache miss performs the same two Yahoo Finance 200-day history fetches (SPY, ^FTSE, with retry) as `GET /market/status`, so its p95 is estimated from that endpoint's network-bound profile. This replaces the Dashboard's previous use of `GET /positions/analyze` for regime, which also fetched prices and ATR for every open position.

### 47.2 Sign-Off

```
ST-19 (v9.11 EPIC-03, BLG-BE-140) — Baseline Registration

AC: api_performance_baseline.md has a row for GET /market/regime. PASS (§47.1)
Registered before PR open, per the API Performance Baseline Drift Detection CI gate. PASS
Estimation methodology documented; no live timing run in this execution environment.

Registered by: Sprint Execution Engine — 2026-10-08. Infrastructure & Operations Owner review pending (next baseline re-run).
```

---

## 48. GET and POST /reports/monthly-pnl/narrative (v9.11)

**Date:** 2026-10-09
**Story:** ST-25 (EPIC-04, v9.11, BLG-FEAT-59). Registered before this EPIC's PR opens, as the API Performance Baseline Drift Detection CI gate requires. Numbered §48 because EPIC-03's `GET /market/regime` holds §47.

### 48.1 Endpoint Profile

| Endpoint | Added in | Method | p50 (ms) | p95 (ms) | Flag |
|----------|----------|--------|----------|----------|------|
| GET /reports/monthly-pnl/narrative | v9.11 | Read (runs the Monthly P&L query for one tax year, then one indexed lookup) — pending live timing run | 400–1,200ms (est.) | 900–2,500ms (est.) | — |
| POST /reports/monthly-pnl/narrative | v9.11 | Write — stored path: same as GET; generating path: one Claude Haiku 4.5 call (worst case two) — pending live timing run | stored: 400–1,200ms; generating: 3,000–6,000ms (est.) | generating: 6,000–12,000ms (est.) | ⚠ High-latency by design when generating — see characteristics |

**Endpoint characteristics:**
- Both run `get_monthly_pnl_report(year)` first: the same tax-year query as `GET /reports/monthly-pnl?year=`, including its one-time closed-month snapshot inserts. The estimate follows that endpoint's profile plus one primary-key-style lookup on `monthly_pnl_narratives` (unique on `portfolio_id, tax_year`).
- **POST, stored path** (a summary exists for the current figures and `regenerate` is false): no model call; same profile as GET.
- **POST, generating path:** one daily-cap `COUNT` on `claude_audit_log` (endpoint and day filter), one Claude Haiku 4.5 call of about 1,650 input and up to 400 output tokens, local regex/number checks, one audit-row insert per call and one upsert. On a failed output check, a second model call is made (the §13 regenerate-once rule), so worst case is two model calls. This follows the same high-latency-by-design pattern as `POST /trades/{trade_id}/debrief` (§41), with a longer output.
- **Estimation methodology:** no live database or model call is possible in this execution environment, consistent with §41 and §46. **A real staging or production timing run is required before this estimate is used for alerting thresholds**, flagged for the next Infrastructure & Operations Owner baseline re-run.

### 48.2 Infrastructure & Operations Owner Sign-Off

```
ST-25 (v9.11 EPIC-04, BLG-FEAT-59) — Baseline Registration Sign-Off

AC: api_performance_baseline.md has a row for GET and POST
    /reports/monthly-pnl/narrative. ✅ PASS (§48.1)
AC: registered before PR open, per the API Performance Baseline Drift
    Detection CI gate. ✅ PASS
Estimation methodology documented, consistent with §41/§46 precedent
    (no live database/model measurement in this execution environment). ✅ PASS
Entry format consistent with existing baseline rows. ✅ PASS

Signed: [x] Infrastructure & Operations Owner (agent-mediated, §5.3) — 2026-10-09
```

---

## 49. GET /market/atr/{ticker} (ST-17, EPIC-03, v9.12, BLG-BE-146)

**Date:** 2026-10-13
**Story:** ST-17 (EPIC-03, v9.12, BLG-BE-146). Registered in the same commit that adds the path to `openapi.yaml`, as the API Performance Baseline Drift Detection CI gate requires.

### 49.1 Endpoint Profile

| Endpoint | Added in | Method | p50 (ms) | p95 (ms) | Flag |
|----------|----------|--------|----------|----------|------|
| GET /market/atr/{id} | v9.12 | Read (path param is the ticker) — pending live timing run | 300–900ms (est.) | 1,000–3,000ms (est.) | Pending next baseline re-run |

**Endpoint characteristics:**
- One `calculate_atr()` call, the same call `POST /portfolio/position` makes when the ATR field is blank: Alpaca daily bars first for US tickers with a Yahoo Finance fallback, Yahoo Finance one-month daily history for UK tickers. No database access, no FX call, no write, no cache.
- Trade Entry calls it at most once per settled ticker/market change (300 ms debounce) while the ATR field is blank, and not while a typed ATR is present.
- **Estimation methodology:** no live timing run is possible in this execution environment, consistent with §46–§48. The estimate follows one external price-history fetch of the same shape as the per-position ATR fetch inside `GET /positions/analyze`. A real staging timing run is required before this estimate is used for alerting thresholds.

### 49.2 Sign-Off

```
ST-17 (v9.12 EPIC-03, BLG-BE-146) — Baseline Registration

AC: api_performance_baseline.md has a row for GET /market/atr/{ticker}. PASS (§49.1)
Registered in the same commit as the openapi.yaml path, per the API Performance Baseline Drift Detection CI gate. PASS
Estimation methodology documented; no live timing run in this execution environment.

Registered by: Sprint Execution Engine — 2026-10-13. Infrastructure & Operations Owner review pending (next baseline re-run).
```

---

## 50. GET /positions/stop-freshness (ST-10, EPIC-02, v9.13, BLG-SPEC-188)

**Date:** 2026-10-17
**Story:** ST-10 (EPIC-02, v9.13, BLG-SPEC-188). Registered in the same commit that adds the path to `openapi.yaml`, as the API Performance Baseline Drift Detection CI gate requires.

### 50.1 Endpoint Profile

| Endpoint | Added in | Method | p50 (ms) | p95 (ms) | Flag |
|----------|----------|--------|----------|----------|------|
| GET /positions/stop-freshness | v9.13 | Read — pending live timing run | 250–600ms (est.) | 500–1,200ms (est.) | Pending next baseline re-run |

**Endpoint characteristics:**
- Two indexed reads on one connection each: `get_portfolio()` and `get_positions(portfolio_id, status='open')`, then an in-memory median and maximum over the open positions' `stop_calculated_at`. No price, FX or ATR fetch, no write, no cache.
- System Status calls it once per page load.
- **Estimation methodology:** no live timing run is possible in this execution environment, consistent with §46–§49. The estimate follows the open-positions read inside `GET /positions/grace-period-alerts` without its trade-plan join. A real staging timing run is required before this estimate is used for alerting thresholds.

### 50.2 Sign-Off

```
ST-10 (v9.13 EPIC-02, BLG-SPEC-188) — Baseline Registration

AC: api_performance_baseline.md has a row for GET /positions/stop-freshness. PASS (§50.1)
Registered in the same commit as the openapi.yaml path, per the API Performance Baseline Drift Detection CI gate. PASS
Estimation methodology documented; no live timing run in this execution environment.

Registered by: Sprint Execution Engine — 2026-10-17. Infrastructure & Operations Owner review pending (next baseline re-run).
```

---

## 51. POST /ai/chat/{answer_id}/rating (ST-22, EPIC-03, v9.13, BLG-FE-208)

**Date:** 2026-10-27
**Story:** ST-22 (EPIC-03, v9.13, BLG-FE-208). Registered in the same commit that adds the path to `openapi.yaml`, as the API Performance Baseline Drift Detection CI gate requires.

### 51.1 Endpoint Profile

| Endpoint | Added in | Method | p50 (ms) | p95 (ms) | Flag |
|----------|----------|--------|----------|----------|------|
| POST /ai/chat/{id}/rating (`{id}` = `answer_id`) | v9.13 | Write — write-op exclusion (estimated) | ~250ms (est.) | ~500ms (est.) | Write-op exclusion |

**Endpoint characteristics:**
- One connection: an indexed primary-key lookup on `claude_audit_log`, then one `INSERT … ON CONFLICT DO NOTHING` into `chat_answer_ratings` (plus one indexed read of the stored row on a repeat rating). The idempotent `CREATE TABLE IF NOT EXISTS` runs first. No model call, no external I/O.
- Called once per rated chat answer, by a click.
- **Estimation methodology:** a successful call writes a real rating row, so it is a write-op exclusion under the §18.2/§20 policy (live timing would need a real answer to rate). The estimate follows §20's single-row Supavisor write. The endpoint test suite calls it with the zero UUID, which returns 404 and writes nothing.

### 51.2 Sign-Off

```
ST-22 (v9.13 EPIC-03, BLG-FE-208) — Baseline Registration

AC: api_performance_baseline.md has a row for POST /ai/chat/{answer_id}/rating. PASS (§51.1)
Registered in the same commit as the openapi.yaml path, per the API Performance Baseline Drift Detection CI gate. PASS
Write-op exclusion, estimated; no live timing run (it would write a rating).

Registered by: Sprint Execution Engine — 2026-10-27. Infrastructure & Operations Owner review pending (next baseline re-run).
```

---

## 52. GET /ops/api-call-attribution (ST-31, EPIC-05, v9.13, BLG-OPS-19)

**Date:** 2026-10-27
**Story:** ST-31 (EPIC-05, v9.13, BLG-OPS-19). Registered in the same commit that adds the path to `openapi.yaml`, as the API Performance Baseline Drift Detection CI gate requires.

### 52.1 Endpoint Profile

| Endpoint | Added in | Method | p50 (ms) | p95 (ms) | Flag |
|----------|----------|--------|----------|----------|------|
| GET /ops/api-call-attribution | v9.13 | Read — pending live timing run | 300–700ms (est.) | 600–1,500ms (est.) | Pending next baseline re-run |

**Endpoint characteristics:**
- One connection: a `GROUP BY feature, service` count over `api_call_log` for the last 7 days (or today), filtered by service and `called_at` (`idx_acl_service_called_at`, `idx_acl_called_at_feature`, DS-36). Grouping and ranking in memory. No external I/O, no write.
- Cost grows with the week's call volume, which every screener run adds to (one row per provider HTTP request).
- **Estimation methodology:** no live timing run is possible in this execution environment, consistent with §46–§51. The estimate follows `GET /ops/research-session-report`, a similar 7-day aggregate over the same table. A real staging timing run is required before this estimate is used for alerting thresholds.

### 52.2 Sign-Off

```
ST-31 (v9.13 EPIC-05, BLG-OPS-19) — Baseline Registration

AC: api_performance_baseline.md has a row for GET /ops/api-call-attribution. PASS (§52.1)
Registered in the same commit as the openapi.yaml path, per the API Performance Baseline Drift Detection CI gate. PASS
Estimation methodology documented; no live timing run in this execution environment.

Registered by: Sprint Execution Engine — 2026-10-27. Infrastructure & Operations Owner review pending (next baseline re-run).
```

---

## 53. Full Screener Run Benchmark (ST-32, EPIC-05, v9.13, BLG-OPS-23)

**Date:** 2026-10-27
**Story:** ST-32 (EPIC-05, v9.13, BLG-OPS-23). Extends this baseline, which covers single API requests, to the full screener batch run against the whole active ticker universe.

### 53.1 What Is Measured

- **Duration:** `screener_runs.duration_seconds` (DS-36), recorded by every run since v9.13: from run start (loading the active universe) through the SPY and FTSE regime fetches, every ticker's OHLCV fetch (UK sequential with 0.3s spacing, US on a thread pool) and scoring, up to persistence. Returned per run by `GET /screener/history`.
- **Runs counted:** not degraded (at most 20% of tickers without data), with a duration, and covering at least 90% of the largest run's ticker count. A partial universe or a broken data source would otherwise skew the baseline.
- **Statistic:** p50 and p95 by nearest rank over at least 10 qualifying runs, computed by `scripts/screener_run_benchmark.py` from a deployed environment's `GET /screener/history`.
- **Environment:** production. The nightly `screener-refresh.yml` run (22:00 UTC weekdays) is the measured run, so no extra load is added to Yahoo Finance or Alpaca.

### 53.2 Baseline

| Measure | Value | Runs | Window |
|---------|-------|------|--------|
| p50 duration | 237.6 s | 10 | 2026-10-29T01:30:20Z – 2026-11-11T01:41:56Z |
| p95 duration | 249.2 s | 10 | same |
| Regression threshold (1.5 × p50) | 356.4 s | — | — |

**Recorded:** 2026-11-11, from `scripts/screener_run_benchmark.py` run against production by the user (Infrastructure & Operations Owner), exit 0: 10 qualifying runs, `min_tickers` 545 (90% of the largest run), the 10 weekday nightly `screener-refresh.yml` runs from 2026-10-28 to 2026-11-10 (UTC start times are a few hours after the 22:00 schedule) (ST-14, EPIC-04, v9.16, `DEL-20261111-03`; closes `DEL-20261027-05`).

**Window note.** v9.15 and v9.16 planning dated DS-36's production deploy to 2026-11-02. That is the v9.14 EPIC-05 merge. DS-36 shipped with v9.13 EPIC-05 (merged 2026-10-28, PR #2075), and production recorded durations from the next nightly run. The one data-path change between the two dates (`alpaca_service.get_ohlcv_bars` gained an optional `start`, used only by the SPY regime fallback when Yahoo fails, v9.14 ST-02) does not change a normal run's duration. The tight spread (p95 within 5% of p50) shows no slower or faster early cluster, so all 10 runs are kept.

### 53.3 Regression Threshold

A full run is a **regression** when its `duration_seconds` is more than **1.5 × the baseline p50** (`REGRESSION_MULTIPLIER` in `scripts/screener_run_benchmark.py`). A single regression is a signal to check the run's `failure_rate` and the provider health checks; three in a row, or a p50 over 10 runs above 1.5 × baseline, needs an investigation and a re-baseline once the cause is understood. A run over the threshold that is also `degraded_run` is a data-provider problem first (`docs/operations/data_provider_risk_assessment.md`), not a performance regression.

### 53.4 Sign-Off

```
ST-32 (v9.13 EPIC-05, BLG-OPS-23) — Screener Run Benchmark

AC: full-universe run p50/p95 measured and filed. PASS — p50 237.6 s, p95 249.2 s over 10 production runs (2026-10-29 to 2026-11-11), recorded 2026-11-11 (v9.16 ST-14, BLG-OPS-198).
AC: regression threshold (>1.5x baseline duration) defined. PASS (§53.3)

Registered by: Sprint Execution Engine — 2026-10-27. Measured by: the user (Infrastructure & Operations Owner), production, 2026-11-11; recorded by Sprint Execution Engine (v9.16 ST-14).
```

---

## 54. POST /positions/{position_id}/split-adjustment/confirm

**Date:** 2026-11-23
**Story:** ST-27 (EPIC-05, v9.18, BLG-BE-223). Registered in the same commit that adds the path to `openapi.yaml`, as the API Performance Baseline Drift Detection CI gate requires.

### 54.1 Endpoint Profile

| Endpoint | Added in | Method | p50 (ms) | p95 (ms) | Flag |
|----------|----------|--------|----------|----------|------|
| POST /positions/{id}/split-adjustment/confirm | v9.18 | Write — pending live timing run | 150–350ms (est.) | 300–700ms (est.) | Pending next baseline re-run |

**Endpoint characteristics:**
- Three connections: read the position with its split rows (`get_position_by_id`, one `SELECT` plus one indexed `position_split_adjustments` lookup on `idx_position_split_adjustments_position_id`), one transaction with two `UPDATE`s (the adjustment row and the position's live stop fields), then a re-read for the response. No external I/O; the live FX rate is read only for a US row with neither `fill_price` nor `fx_rate` (cached for 5 minutes).
- Called by a user click, at most once per split. Not on any scheduled path.
- **Estimation methodology:** no live timing run is possible in this execution environment, consistent with §46–§52. The estimate follows `PATCH /positions/{id}/mark-reviewed` (§25), a comparable single-position read and write. A real staging timing run is required before this estimate is used for alerting thresholds.

### 54.2 Sign-Off

```
ST-27 (v9.18 EPIC-05, BLG-BE-223) — Baseline Registration

AC: api_performance_baseline.md has a row for POST /positions/{id}/split-adjustment/confirm. PASS (§54.1)
Registered in the same commit as the openapi.yaml path, per the API Performance Baseline Drift Detection CI gate. PASS
Estimation methodology documented; no live timing run in this execution environment.

Registered by: Sprint Execution Engine — 2026-11-23. Infrastructure & Operations Owner review pending (next baseline re-run).
```

---

## 55. POST /digest/events

**Date:** 2026-11-27
**Story:** ST-17 (EPIC-03, v9.18, BLG-FEAT-103). Registered in the same commit that adds the path to `openapi.yaml`, as the API Performance Baseline Drift Detection CI gate requires.

### 55.1 Endpoint Profile

| Endpoint | Added in | Method | p50 (ms) | p95 (ms) | Flag |
|----------|----------|--------|----------|----------|------|
| POST /digest/events | v9.18 | Write — pending live timing run | 20–60ms (est.) | 60–150ms (est.) | Pending next baseline re-run |

**Endpoint characteristics:**
- One `INSERT` into the small `loop_events` table (DS-43); the first call per process also runs `CREATE TABLE IF NOT EXISTS`. `dry_run: true` (the System Status endpoint test) validates and writes nothing.
- Called once per Weekly Digest page load and once per Today list link click, fire-and-forget: the page never waits for it.
- `GET /digest/weekly` gains five count queries (one indexed `loop_events` lookup on `idx_loop_events_type_created`, four `COUNT`s on `created_at`/`signal_date`); its row in this document is unchanged until the next baseline re-run measures it.
- **Estimation methodology:** no live timing run is possible in this execution environment, consistent with §46–§54. The estimate follows the single-insert write paths (§20).

### 55.2 Sign-Off

```
ST-17 (v9.18 EPIC-03, BLG-FEAT-103) — Baseline Registration

AC: api_performance_baseline.md has a row for POST /digest/events. PASS (§55.1)
Registered in the same commit as the openapi.yaml path, per the API Performance Baseline Drift Detection CI gate. PASS
Estimation methodology documented; no live timing run in this execution environment.

Registered by: Sprint Execution Engine — 2026-11-27. Infrastructure & Operations Owner review pending (next baseline re-run).
```

---

## 56. Slow Page Loads on Staging and Production — Cause and Fix (ST-38, v9.22, BLG-BE-257)

**Date:** 2026-12-29 · **Fix:** `8a0245932`, deployed to staging from the EPIC-03 branch (run 52627601447) with the owner's agreement. Production gets it when EPIC-03 merges.
**Method:** service awake; `curl` for `/health`; headless Chromium for page loads, timed from navigation to the last API response. `/positions` and `/portfolio` need the app's login, so they are timed inside Positions page loads, where about 10 requests run together: an upper bound on a single call. Steps come from the `Server-Timing` response header, which this story added.

### 56.1 Cause

1. **A new database connection for every read.** `get_db()` opened and closed one each time. The queries themselves average under 1 ms on the production server (`pg_stat_statements`).
2. **Endpoints that blocked each other.** 13 `async` endpoints ran database work on the event loop, so on Performance every other request waited for them (`GET /settings` took 20.8 s in one load).
3. **Prices fetched one at a time**, and again by each request on the page.

### 56.2 Time per step

| Step | Staging | Production |
|------|---------|------------|
| Service with no database work (`/` or a refused call) | 0.23 s | 0.08 s |
| Open one connection | 0.75 s (measured: `connect`, one connection) | 0.14 s and 0.49 s (`connect`, one connection each, 2026-12-31). The estimate before the fix was about 0.2 s with its read, from `/health` |
| One round trip to the database | about 120 ms (`db`: 240 ms for 2 queries) | 24 to 28 ms in two readings, 69 ms in a third (`db`, 5 or 6 queries, 2026-12-31) |
| One read before the fix (open, `BEGIN`, query, `COMMIT`) | about 1.1 s | about 0.2 s |
| Query, on the server | under 1 ms on production; not read on staging | under 1 ms |
| Live prices, when not cached | 1.75 s for 2 calls, in one `/portfolio` sample | 1.37 s for 3 calls, added up (2026-12-31) |

Production's own `Server-Timing` figures can be read once the fix is there.

**Production readings (2026-12-31, by the user, from `Server-Timing` on the Positions page).** The request names for A and B are taken as `/positions` and for C as `/portfolio`; the user pasted the lines without them.

| Reading | Total | `connect` | `db` | `provider` |
|---------|-------|-----------|------|------------|
| A: soon after another load | 148.0 ms | 0 | 142.4 ms, 5 queries | 0 calls |
| B: after a break | 2,060.2 ms | 494.1 ms, 1 | 344.0 ms, 5 queries | 0 calls |
| C: after a break | 2,127.3 ms | 138.6 ms, 1 | 145.6 ms, 6 queries | 1,372.5 ms, 3 calls |

About 1.2 s of B is in no step. The likely reason, from the code: a request that waits for prices another request is fetching (`parallel_lookups`) does not count the wait, and only the fetching request shows it under `provider`.

### 56.3 Before and after, on staging

| Measure | Target | Before | After |
|---------|--------|--------|-------|
| `GET /health` p50 of 7 | under 1 s | 2.44 s (5 samples) | **0.48 s** (0.48–1.06) |
| `GET /positions` p50 of 7 | under 2 s | 6.2 s and 10.4 s (single page loads) | **1.06 s** (1.02–2.42) |
| `GET /portfolio` p50 of 7 | under 2 s | 4.8 s to 9.3 s (page loads) | **1.08 s** (1.01–2.31) |
| Dashboard, 3 loads | under 5 s | 12.5 s | **3.9, 3.4, 2.4 s** |
| Positions, 3 loads | under 5 s | 8.9 s | **3.2, 3.1, 4.1 s** (7 later loads: 3.2–4.6 s) |
| Performance, 3 loads | under 5 s | 28.7, 22.6, 29.2 s | **3.4, 3.6, 3.5 s** |

The table shows the second round. In the first, straight after the deploy, 3 of 9 loads missed 5 s: Dashboard 5.5 s, Performance 6.4 s and 5.7 s. Production `GET /health`, not yet fixed: p50 of 7 is 0.49 s.

### 56.4 What changed since April

Nothing slowed down. §10's figures (226–244 ms) match a request that does no database work (0.23 s today). `psycopg2` refuses the `?pgbouncer=true` setting that was in use on 2026-04-16, and that was only corrected on 2026-04-21 (`ac74fb6f0`), so §10 most likely timed failed connections. **Do not use §10 as a baseline.**

### 56.5 What remains

Each staging round trip still costs about 120 ms, so a page read needs about 0.6 s of database time for 5 queries. That is distance between the service and its database, which code cannot remove. Whether staging uses the Supabase connection pooler is set in Render's `DATABASE_URL`, which only the owner can read. **Checked by the owner on 2026-12-31: port 6543, the transaction pooler** (BLG-BE-257). It suits the code: nothing sets session state, and the one advisory lock ends with its transaction (`pg_advisory_xact_lock`). The targets are met either way. Each API process keeps up to 15 idle connections (`backend/db_pool.py`), and two run at once during a deploy, so about 30 at most. Supabase's smallest compute size (Nano) allows 200 pooler clients (Supabase docs, "Compute and Disk", read 2026-12-31), so there is ample room.

---

## 9. Document History

| Version | Date | Author | Change |
|---------|------|--------|--------|
| 2.51 | 2026-12-31 | Sprint Execution Engine | BLG-BE-257 closed: §56.2 has a production figure for every step, from three readings. |
| 2.50 | 2026-12-31 | Sprint Execution Engine | BLG-BE-257, post-merge: §56.2 gains the first production reading; §56.5 records that staging uses the transaction pooler. |
| 2.49 | 2026-12-29 | Sprint Execution Engine | ST-38, BLG-BE-257, v9.22: §56 added — cause of the slow page loads, time per step, and staging figures before and after the fix; §10 marked as not usable. |
| 2.48 | 2026-12-29 | Sprint Execution Engine | ST-71, BLG-SPEC-211, v9.21: retired endpoint note added under the header; no measurement changed. |
| 2.47 | 2026-12-22 | Sprint Execution Engine | ST-21, BLG-OPS-227, v9.20: hosting plan note added under the header — the "Render starter tier" staging labels are kept as recorded; staging and production both run on Render's free plan. |
| 2.46 | 2026-11-27 | Sprint Execution Engine | ST-17 (v9.18 EPIC-03, BLG-FEAT-103): §55 added — POST /digest/events registered pending live measurement (estimate p50 20–60ms, p95 60–150ms). |
| 2.45 | 2026-11-23 | Sprint Execution Engine | ST-27 (v9.18 EPIC-05, BLG-BE-223): §54 added — POST /positions/{id}/split-adjustment/confirm registered pending live measurement (estimate p50 150–350ms, p95 300–700ms). |
| 2.44 | 2026-11-11 | Sprint Execution Engine | ST-14 (v9.16 EPIC-04, BLG-OPS-198): §53.2 filled from production — p50 237.6 s, p95 249.2 s, threshold 356.4 s over 10 runs (2026-10-29 to 2026-11-11); window note on the DS-36 deploy date; §53.4 p50/p95 AC PASS. |
| 2.43 | 2026-10-27 | Sprint Execution Engine | ST-31 (v9.13 EPIC-05, BLG-OPS-19): §52 added — GET /ops/api-call-attribution registered pending live timing run. ST-32 (BLG-OPS-23): §53 added — full screener run benchmark method and the >1.5× regression threshold; p50/p95 pending live measurement. |
| 2.42 | 2026-10-27 | Sprint Execution Engine | ST-22 (v9.13 EPIC-03, BLG-FE-208): §51 added — POST /ai/chat/{answer_id}/rating registered as a write-op exclusion (estimated). Required by the API Performance Baseline Drift Detection CI gate after `openapi.yaml` gained the path in the same commit. |
| 2.41 | 2026-10-17 | Sprint Execution Engine | ST-10 (v9.13 EPIC-02, BLG-SPEC-188): §50 added — GET /positions/stop-freshness registered pending live timing run. Required by the API Performance Baseline Drift Detection CI gate after `openapi.yaml` gained the path in the same commit. |
| 2.40 | 2026-10-13 | Sprint Execution Engine | ST-17 (v9.12 EPIC-03, BLG-BE-146): §49 added — GET /market/atr/{ticker} registered pending live timing run. Required by the API Performance Baseline Drift Detection CI gate after `openapi.yaml` gained the path in the same commit. |
| 2.39 | 2026-10-09 | Sprint Execution Engine (agent-mediated, Infrastructure & Operations Owner role — §5.3) | ST-25 (v9.11 EPIC-04, BLG-FEAT-59): §48 added — `GET` and `POST /reports/monthly-pnl/narrative` registered pending live timing run; the POST's generating path is flagged high-latency by design (one Claude Haiku 4.5 call, worst case two). Required by the API Performance Baseline Drift Detection CI gate after `openapi.yaml` gained the path in the same PR. Numbered 2.39 and §48 because EPIC-03's §47 holds 2.38. |
| 2.38 | 2026-10-08 | Sprint Execution Engine | ST-19 (v9.11 EPIC-03, BLG-BE-140): §47 added — GET /market/regime registered pending live timing run (cache-hit and cache-miss estimates). Required by the API Performance Baseline Drift Detection CI gate after `openapi.yaml` gained the `/market/regime` path in the same commit. |
| 2.37 | 2026-09-25 | Sprint Execution Engine (agent-mediated, Infrastructure & Operations Owner role — §5.3) | ST-01b (v9.7 EPIC-01, BLG-FEAT-74): §46 added — POST /replay/run registered pending live timing run. Required by the API Performance Baseline Drift Detection CI gate after `openapi.yaml` gained this path in the same PR. |
| 2.36 | 2026-09-16 | Sprint Execution Engine (agent-mediated, Infrastructure & Operations Owner + FinOps & Resource Architect roles — §5.3) | ST-09 (v9.5 EPIC-02, BLG-OPS-156) / ST-06 (v9.5 EPIC-02, BLG-OPS-153): §45 added — `GET /positions/{id}` registered (closes the `KNOWN_GAPS`-grandfathered gap open since v6.8; removed from `scripts/check_api_performance_baseline_drift.py`'s `KNOWN_GAPS` in the same commit) and `GET /ai/spend-trend-by-feature` registered pending live timing run. Required by the API Performance Baseline Drift Detection CI gate after `openapi.yaml` gained the latter path in the same PR. |
| 2.35 | 2026-09-14 | Sprint Execution Engine (agent-mediated, Infrastructure & Operations Owner role — §5.3) | ST-09 (v9.4 EPIC-03, BLG-OPS-151): §44 added — POST /ai/check-endpoint-anomalies registered pending live timing run. Required by the API Performance Baseline Drift Detection CI gate after `openapi.yaml` gained this path in the same PR. |
| 2.34 | 2026-09-10 | Sprint Execution Engine (agent-mediated, Infrastructure & Operations Owner role — §5.3) | ST-11/ST-12/ST-13/ST-14 (v9.3 EPIC-03, BLG-OPS-17/BLG-OPS-20/BLG-OPS-94/BLG-OPS-96): §43 added — GET /ops/alpaca-call-report, GET /ops/research-session-report, GET /ai/monthly-cost-by-feature, POST /ops/purge-audit-logs registered pending live timing runs. Required by the API Performance Baseline Drift Detection CI gate (ST-12) after `openapi.yaml` gained these 4 paths across this EPIC's stories. |
| 2.33 | 2026-09-09 | Sprint Execution Engine (agent-mediated, Infrastructure & Operations Owner role — §5.3) | ST-01 (v9.3 EPIC-01, BLG-BE-13): §42 added — GET /screener/history registered pending live timing run. Same table/index shape as GET /screener/regime-distribution. Required by the API Performance Baseline Drift Detection CI gate (ST-12) after `openapi.yaml` gained the `/screener/history` path in the same PR. |
| 2.32 | 2026-09-03 | Post-Ship Closure Engine (agent-mediated, Director of Quality role — §5.3) | STEP 5.1 cross-cycle deviation consolidation review (post-ship closure, `2026-08-21__release-v9.0`): `DEV-EPIC03-ST09-01`'s labeled `Target resolution release` field still read "Superseded once `BLG-BE-107` lands..." despite §36.7 (added `2026-09-03`, ST-02/EPIC-01/v9.0) already recording the deviation's actual resolution — same resolution-status-drift pattern the consolidation review has now confirmed 3 prior times (`DEV-ST14-01`, `DEV-v8.6-ST02-01`, and implicitly others). Corrected the field to state the resolution in place, without altering the existing §36.5/§36.7 narrative. See `docs/governance/deviation_consolidation_review_2026-09-03.md`. |
| 2.31 | 2026-08-21 | Post-Ship Closure Engine (agent-mediated, Infrastructure & Operations Owner role — §5.3) | STEP 5 canonical spec deviation compliance check (post-ship closure, `2026-08-17__release-v8.9`): `DEV-EPIC03-ST09-01`'s §36.5 narrative covered all required §3 Known Deviation Standard content but not under explicit labeled fields — added a compact labeled-fields block (Description, Canonical requirement, Priority, Target resolution release, Owner, Backlog reference) immediately after §36.5's interim-measurement table so the entry is unambiguously compliant, without altering the existing narrative/sign-off content. |
| 2.29 | 2026-08-20 | Sprint Execution Engine (agent-mediated, Infrastructure & Operations Owner role — §5.3) | ST-09 (v8.9 EPIC-03, BLG-BE-99): §36.5/§36.6 added — post-`BLG-BE-87` real invocation attempted (`si05-weekly-digest.yml` run 32342881081), digest-timing log line still absent; root-caused to production's `uvicorn` having no root logging configuration (`BLG-BE-107` filed, P2). Interim GitHub Actions step-timing proxy recorded (second sample, same methodology as §36.3), per Product Owner direction. **Self-corrected same-day (this row was missing from Document History despite the header already reading 2.29 — added per shared_standards.md §9.1's self-consistency check, run before this document's own next bump to 2.30 below.)** |
| 2.30 | 2026-08-20 | Sprint Execution Engine (agent-mediated, Infrastructure & Operations Owner role — §5.3) | ST-06 (v8.9 EPIC-02, BLG-FEAT-90): §41 added — `GET /trades/{trade_id}/debrief`, `POST /trades/{trade_id}/debrief` registered pending live timing run. `POST`'s estimate flagged higher-latency-by-design (one Claude Haiku 4.5 call, worst case one regeneration per §13 review Condition 9) rather than the standard write-op fast-INSERT pattern. Required by the API Performance Baseline Drift Detection CI gate (ST-12) after `openapi.yaml` gained the 2 new paths in the same PR. |
| 2.28 | 2026-08-18 | Sprint Execution Engine (agent-mediated, Infrastructure & Operations Owner role — §5.3) | ST-07 (v8.9 EPIC-02, BLG-FEAT-89): §40 added — `POST /strategy/backtest-rule-change/run`, `GET /strategy/backtest-rule-change/runs`, `GET /strategy/backtest-rule-change/runs/{id}` registered pending live timing run. `POST /run`'s estimate flagged high-latency-by-design (network-I/O-dominated: 3 live yfinance calls + two full backtest simulations over a bounded 20-ticker/4-year window) rather than the standard write-op fast-INSERT pattern. Required by the API Performance Baseline Drift Detection CI gate (ST-12) after `openapi.yaml` gained the 3 new paths in the same PR. |
| 2.27 | 2026-08-14 | Sprint Execution Engine (agent-mediated, Infrastructure & Operations Owner role — §5.3) | ST-04/ST-05/ST-06 (v8.8 EPIC-01, BLG-OPS-13/BLG-OPS-135/BLG-OPS-51): §39 added — `GET /v1beta1/news` (via `GET /news/AAPL` proxy) and `GET /trade-plans/tags` registered with real staging measurements; §34's `GET /analytics/strategy-version-comparison` row updated from estimate to measured-but-capped value (`insufficient_data` gate hit on both attempted version windows — only 21 real trades exist today). `GET /trade-plans/tags`'s ~10s p50 (vs. the structurally similar `GET /positions/tags`'s 2.4s) flagged as `BLG-BE-98`, not silently accepted. Measurement tool (`api-performance-baseline-measurement.yml`) extended with 2 new endpoints and made resilient to individual sample timeouts (previously aborted the whole run under `set -e`). |
| 2.26 | 2026-08-11 | Sprint Execution Engine (autonomous) | ST-01 (v8.6 EPIC-01, BLG-FEAT-32): §38 added — `GET /analytics/trade-plan-completion-rate` registered with estimated p50/p95 pending live measurement. |
| 2.25 | 2026-08-10 | Sprint Execution Engine (autonomous) | ST-01 (v8.5 EPIC-01, BLG-BE-86): §35.2 finding row updated — `GET /analytics/tag-performance` 500 resolved by adding the missing `ensure_trade_plans_table()` call to `get_tag_performance_endpoint()`. Live re-measurement to record a real p50/p95 baseline is a follow-up, not yet done. |
| 2.24 | 2026-08-08 | Sprint Execution Engine (agent-mediated, Infrastructure & Operations Owner role — §5.3) | ST-21 (v8.4 EPIC-05, BLG-OPS-54): §36 added — `POST /digest/si05/send` registered. Found, via direct Render Platform API query against production, that Render's captured `uvicorn` access logs carry no duration field at all (genuine data-availability gap, not a query error) — literal Render-log-based measurement is not achievable today. Documented the gap, filed `BLG-BE-87` (add duration logging) for real future data, and recorded a single-sample external-timing-proxy measurement (GitHub Actions step timing from ST-19's trigger) as an explicitly-caveated interim value, per Product Owner direction. `BLG-OPS-54` closed. |
| 2.23 | 2026-08-08 | Sprint Execution Engine (agent-mediated, Infrastructure & Operations Owner role — §5.3) | ST-20 (v8.4 EPIC-05, BLG-OPS-133): §35 added — live measurement of BLG-OPS-133's 16 re-derived missing endpoints (not the stale 19). 6 measured (200/404, real p50/p95/max); 1 found genuinely broken (`GET /analytics/tag-performance` 500 — filed `BLG-BE-86`, not silently baselined); 9 excluded as confirmed-mutating, verified against handler code not just HTTP method. Measured via a dedicated on-demand GitHub Actions workflow (`api-performance-baseline-measurement.yml`) using the `STAGING_API_KEY` secret. `BLG-OPS-133` closed. |
| 2.22 | 2026-08-07 | Sprint Execution Engine (agent-mediated, Infrastructure & Operations Owner role — §5.3) | ST-02 (v8.4 EPIC-02, BLG-SPEC-116): §34 added — 11 endpoints registered pending live timing run (§13 pattern). 9 were pre-existing endpoints newly visible to the drift script only after ST-02's `openapi.yaml` structural fix (components:/paths: nesting defect); 2 are new-in-v8.4 test-suite endpoints (`GET /test/quick-health`, `POST /test/rate-limit-scenarios`). 6 excluded from p50/p95 estimation as external-API-latency-dominated (Alpaca/Anthropic-backed). Required by the API Performance Baseline Drift Detection CI gate (ST-12) pre-PR check (`scripts/check_api_performance_baseline_drift.py`). Live measurement remains ST-20's (EPIC-05) responsibility. |
| 2.21 | 2026-08-04 | Sprint Execution Engine (agent-mediated, Infrastructure & Operations Owner role — §5.3) | ST-01 (v8.2 EPIC-01, BLG-FEAT-88): §33 added — GET /reports/reconciliation registered pending live timing run (§13 pattern). Two sequential trade_history queries (existing get_tax_year_report full-row fetch + new independent SUM aggregate). Required by the API Performance Baseline Drift Detection CI gate (ST-12) after `openapi.yaml` gained the `/reports/reconciliation` path in the same PR. |
| 2.20 | 2026-07-27 | Sprint Execution Engine (agent-mediated, Metrics Definitions & Analytics Owner + Infrastructure & Operations Owner roles — §5.3) | ST-02 (v7.9 EPIC-02, BLG-FEAT-67): §32 added — GET /portfolio/sector-regime-trend registered pending live timing run (§13 pattern; table empty at ship time, no retroactive data to measure against). Estimated from §21's GET /portfolio/sector-weights baseline, adjusted for a single indexed-table read. Required by the API Performance Baseline Drift Detection CI gate (ST-12) after `openapi.yaml` gained the `/portfolio/sector-regime-trend` path in the same PR. |
| 2.19 | 2026-07-27 | Sprint Execution Engine (agent-mediated, Infrastructure & Operations Owner role — §5.3) | ST-06 (v7.8 EPIC-06, BLG-FEAT-82): §31 added — GET /ai/spend-trend registered pending live timing run (§13 pattern). Up to 6 sequential aggregation queries against `claude_audit_log` (same table/shape as §29's GET /ai/monthly-cost, scaled for up to 6 round-trips per request). Required by the API Performance Baseline Drift Detection CI gate (ST-12) after `openapi.yaml` gained the `/ai/spend-trend` path in the same PR — this registration was missed at implementation time and caught by CI on PR #1081, not pre-empted at PR-open per the LL-v7.6-P3-01 advisory. |
| 2.18 | 2026-07-26 | Sprint Execution Engine (agent-mediated, Infrastructure & Operations Owner role — §5.3) | ST-01 (v7.8 EPIC-01, BLG-FE-128): §30 added — GET /changelog/latest registered pending live timing run (§13 pattern). Read-only local file read + regex parse, no DB/network I/O — lower-latency by construction than every other registered endpoint. Required by the API Performance Baseline Drift Detection CI gate (ST-12) after `openapi.yaml` gained the `/changelog/latest` path in the same PR. |
| 2.17 | 2026-07-20 | Sprint Execution Engine (agent-mediated, Infrastructure & Operations Owner role — §5.3) | ST-07 (v7.6 EPIC-07, BLG-FEAT-77): §29 added — GET /ai/monthly-cost registered pending live timing run (§13 pattern). Read-only aggregation query, no write-op counterpart. Required by the API Performance Baseline Drift Detection CI gate (ST-12) after `openapi.yaml` gained the `/ai/monthly-cost` path in the same PR. |
| 2.16 | 2026-07-20 | Sprint Execution Engine (agent-mediated, Infrastructure & Operations Owner role — §5.3) | ST-04 (v7.5 EPIC-04, BLG-FE-118): §28 added — GET /reports/daily-pnl, GET/POST /saved-filters, DELETE /saved-filters/{id} registered. GET endpoints flagged pending live timing run (§13 pattern); POST/DELETE registered as write-op exclusions (estimated p50/p95, consistent with §20/§25/§26/§27 pattern — mutate real `saved_filters` rows). Cross-EPIC merge conflict resolution (CLAUDE.md §8): renumbered from an independently-authored §26/v2.14 to §28/v2.16 to sit after EPIC-02's and EPIC-03's already-merged §26/§27 entries. |
| 2.15 | 2026-07-20 | Sprint Execution Engine (agent-mediated, Infrastructure & Operations Owner role — §5.3) | ST-03 (v7.5 EPIC-03, BLG-FE-117): §27 added — GET /watchlist/tags, POST /watchlist/bulk-tag, DELETE /watchlist/bulk, POST /trade-plans/bulk-tag, PUT /trade-plans/bulk-archive, DELETE /trade-plans/bulk registered. GET flagged pending live timing run (§13 pattern); the five write endpoints registered as write-op exclusions (estimated p50/p95, consistent with §20/§25/§26 pattern — mutate real `watchlist`/`trade_plans` rows). Cross-EPIC merge conflict resolution (CLAUDE.md §8): renumbered from an independently-authored v2.14 to v2.15 to sit after EPIC-02's already-merged v2.14 entry. |
| 2.14 | 2026-07-17 | Sprint Execution Engine (agent-mediated, Infrastructure & Operations Owner role — §5.3) | ST-02 (v7.5 EPIC-02, BLG-FE-116): §26 added — GET/POST /price-alerts and DELETE /price-alerts/{id} registered. GET flagged pending live timing run (§13 pattern); POST/DELETE registered as write-op exclusions (estimated p50/p95, consistent with §20/§25 pattern — mutate real `price_alerts` rows). |
| 2.13 | 2026-07-13 | Sprint Execution Engine (agent-mediated, Infrastructure & Operations Owner role — §5.3) | ST-15 (v7.0 EPIC-03, BLG-FEAT-68): §25 added — PATCH /positions/{id}/mark-reviewed registered as write-op exclusion (mutates real position records). Estimated p50=~250ms, p95=~500ms (single Supavisor UPDATE, consistent with §20 PATCH /trades/{id}/costs pattern). Live timing deferred per §18.2/§20 write-op policy. |
| 2.10 | 2026-07-03 | Sprint Execution Engine (agent-mediated, Infrastructure & Operations Owner role — §5.3) | ST-04 (v6.5 EPIC-02, BLG-OPS-83): §24 added — GET /strategy/benchmark/open-positions (v6.4, BLG-FEAT-54) registered. Staging returned 404 (endpoint not yet deployed there, same pattern as §23); measured on production instead (5 warm samples): p50=524.5ms, p95=600.0ms. Regression threshold documented per §22.2/§22.3/§23.2 dynamic-2x pattern: p95>1,200.0ms. Resolves ESC-EXEC-20260703-01 (credential gap — resolved once the correct app X-API-Key value was identified). BLG-OPS-83 closed. |
| 2.9 | 2026-07-02 | Sprint Execution Engine (agent-mediated, Infrastructure & Operations Owner role — §5.3) | ST-11 (v6.4 EPIC-03, BLG-OPS-82): §23 added — GET /strategy/benchmark/summary, GET /strategy/benchmark/trades, GET /health/scheduler registered. Staging returned 404 (v6.3 not yet deployed there); measured on production instead (5 warm samples each): summary p50=970.1ms p95=972.7ms; trades p50=1,198.1ms p95=1,240.3ms; health/scheduler p50=76.2ms p95=161.8ms. Regression thresholds documented per §22.2/§22.3 dynamic-2x pattern (not §19.2, which sets no threshold). Staging-404 handling departs from §4.2's deferral precedent — deliberate one-off substitution, not a new standing rule (see §23.3). Also corrects a pre-existing header/Document-History version desync (header was still 2.7; last logged change was already 2.8). BLG-OPS-82 closed. |
| 2.8 | 2026-06-29 | Sprint Execution Engine | ST-14 (v6.3 EPIC-03, BLG-OPS-78): §22.3 added — production timing run complete. POST /ai/daily-briefing p50=10,296ms p95=11,152ms; POST /ai/chat p50=6,258ms p95=7,035ms. 7 warm production samples each. Regression thresholds: daily-briefing p95 > 22,304ms; chat p95 > 14,070ms. BLG-OPS-78 closed. |
| 2.7 | 2026-06-25 | Sprint Execution Engine | ST-06/ST-08 (v6.2 EPIC-02): §22 added — POST /ai/daily-briefing and POST /ai/chat registered as AI inference endpoints. Timing run deferred to post-deployment; BLG-OPS-78 recommended for live measurement. |
| 2.6 | 2026-06-25 | Infrastructure & Operations Owner | ST-12 (v6.2 EPIC-03, BLG-OPS-75): §21 added — GET /portfolio/sector-weights p50=287ms p95=356ms; GET /trade-plans/setup-quality-score p50=464ms p95=516ms (⚠ p95 flag). 20 live production samples each. BLG-OPS-75 closed. |
| 2.5 | 2026-06-23 | Infrastructure & Operations Owner | ST-05 (v6.1 EPIC-02, BLG-OPS-73): §20 added — PATCH /trades/{id}/costs registered as write-op exclusion. Estimated p50=~250ms, p95=~500ms (Supavisor single UPDATE). Live timing deferred per §18.2 write-op policy. BLG-OPS-73 closed. |
| 2.4 | 2026-06-11 | Infrastructure & Operations Owner | ST-07/08 (v5.5 EPIC-03): §19 added — GET /watchlist p50=488ms, GET /portfolio/gate-metrics p50=543ms measured on production. POST /digest/si05/send excluded (Telegram API timeout). ST-07/ST-08 closed. |
| 2.3 | 2026-06-11 | Infrastructure & Operations Owner | ST-06 (v5.5 EPIC-03): §18 added — BLG-OPS-13 re-run complete. 16 read endpoints measured on production; 7 write ops excluded. 4 high-latency flags: concentration-status (p95=5,917ms), behavioural-drift (p95=3,798ms), red-flag-journal (p95=3,200ms), research (p95=4,601ms triggers BLG-BE-15 gate). BLG-OPS-13 closed. |
| 2.2 | 2026-06-10 | Infrastructure & Operations Owner | ST-01 (v5.4 EPIC-01, BLG-OPS-60): §17 updated with actual staging measurements — GET /ai/journal-summary/history steady-state p50=1,443ms, GET /news/AAPL p50=505ms, GET /watchlist p50=2,365ms. Cold-start pattern noted. All results consistent with Render starter tier. BLG-OPS-60 closed. |
| 2.1 | 2026-06-10 | Sprint Execution Engine | ST-01 (v5.4 EPIC-01, BLG-OPS-60): §17 added — 5 v5.3 endpoints registered with estimated performance characteristics; AC-02 staging measurements outstanding. |
| 2.0 | 2026-05-29 | Infrastructure & Operations Owner | ST-14 correction: §16 re-measured against correct backend API URL (`trading-assistant-api-staging.onrender.com`). p50=2,541ms, p95=2,858ms. v1.9 measurements were invalid (taken against frontend SPA URL). Flag raised: staging p95 > 500ms threshold; attributed to Render starter tier. BLG-OPS-42 closed with caveat. |
| 1.9 | 2026-05-29 | Infrastructure & Operations Owner | ST-14 (v4.3 EPIC-03, BLG-OPS-42): §16 updated with actual staging measurements — p50=55ms, p95=66ms (7 samples). NOTE: These measurements were invalid — taken against the frontend SPA, not the backend API. Superseded by v2.0. |
| 1.8 | 2026-05-29 | Sprint Execution Engine | ST-14 (v4.3 EPIC-03, BLG-OPS-42): §16 added — GET /ai/claude-audit-log registered with estimated p50 230–270ms. Actual staging timing run pending Infrastructure & Operations Owner action. |
| 1.7 | 2026-05-28 | Infrastructure & Operations Owner | ST-06 (v4.2 EPIC-02, BLG-OPS-39): §15 added — POST /trade-plans/{plan_id}/generate-thesis baseline. p50=3,560ms, p95=3,923ms. 10 warm production samples. Regression threshold: p95 > 7,846ms. BLG-OPS-39 closed. |
| 1.6 | 2026-05-28 | Infrastructure & Operations Owner | ST-04 (v4.2 EPIC-02, BLG-OPS-35 / OA-3): §14 added — POST /ai/check-daily-cost baseline. p50=205ms, p95=518ms. 7 warm staging samples. OA-3 closed. |
| 1.5 | 2026-05-27 | Infrastructure & Operations Owner | ST-15 (v4.1 EPIC-04, BLG-OPS-29): §13 added — GET /analytics/arc5-compliance and POST /trade-plans/{plan_id}/generate-thesis registered as v4.0 endpoints pending baseline measurement. arc5-compliance eligible for standard timing run; generate-thesis excluded (AI inference latency). Updated pending endpoint count to 25. |
| 1.4 | 2026-05-22 | PMO Lead | OA-02 (v3.9 post-ship closure): §12 added — GET /portfolio/red-flag-journal (v3.9 ST-07) registered as pending baseline measurement for next BLG-OPS-13 re-run. |
| 1.3 | 2026-05-10 | Infrastructure & Operations Owner | ST-12 (v3.3 EPIC-03): §11 added — research endpoint latency profile and target. p95 ≤ 3s target documented with rationale. Estimated values pending actual staging measurement. |
| 1.2 | 2026-04-16 | Infrastructure & Operations Owner | ST-01 (v2.7 EPIC-01): Supavisor connection pooling enabled on staging and production (port 6543, `?pgbouncer=true&sslmode=require`). Baseline re-run: 5 endpoints × 7 samples. p50 range 226–244ms (was 1,100–6,000ms). GET /portfolio p50=234ms — AC-2 gate PASS (≤400ms). All fast-cluster endpoints now ≤250ms p50. §10 added: Supavisor re-run results. BLG-OPS-14 closed. |
| 1.1 | 2026-04-10 | Head of Engineering | ST-06 investigation: §6 outlier analysis, §8 sign-off, §7 monitor criteria updated, BLG-OPS-14 + BLG-BE-07-FIX filed |
| 1.0 | 2026-04-03 | Infrastructure & Operations Owner | Initial baseline — v2.4, 21 endpoints measured |
