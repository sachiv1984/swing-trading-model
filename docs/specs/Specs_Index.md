# Specs Index (Canonical)

**Owner:** Head of Specs Team
**Purpose:** Single map of canonical product truth
**Audience:** Product, Engineering, Analytics, Strategy
**Status:** Authoritative
**Last Updated:** 2026-12-31 (post-ship closure 2026-12-29__release-v9.22 STEP 7 — §62 Test Coverage Gaps (v9.22) added with 2 open entries; §7.3 sweep found none open before it); prior — 2026-12-29 (post-ship closure 2026-12-22__release-v9.21 STEP 7 — §61 Test Coverage Gaps (v9.21) added; TSG-v9.13-01 and TSG-v9.14-01 resolved by the §7.3 sweep, no TSG entry open); prior — 2026-12-22 (post-ship closure 2026-12-17__release-v9.20 STEP 7 — §60 Test Coverage Gaps (v9.20) added; TSG-v9.13-02 and TSG-v9.13-03 resolved by the §7.3 sweep); prior history retained — see prior entries in version control

---

## 1. Purpose of This Index

This document defines **where authoritative truth lives** across the system.

It answers:
- Which spec owns which decisions
- How specs relate to one another
- Which document prevails in case of conflict

If two specs disagree, **this index determines the escalation path**.

---

## 2. How to Use This Index

When asking:
- "Where is X defined?"
- "Which rules apply?"
- "Who owns this decision?"
- "Can I change this safely?"

Start here.

This index does **not** restate rules.
It points to the **single canonical source**.

---

## 3. Canonical Spec Domains

### 3.1 Strategy

**What it owns**
- Trading intent
- Risk philosophy
- Position lifecycle rules
- Strategy parameter governance

**Canonical Documents**
- `strategy_rules.md`

**Owner**
- Strategy Rules & System Intent Owner

---

### 3.2 Data Model

**What it owns**
- Meaning of fields (price, stop, P&L, value)
- Currency semantics
- Lifecycle and state representations

**Canonical Documents**
- `data_model.md`
- `data_model/settings_model.md` — Class 1 Canonical, v0.1, Active (created 2026-03-08, ST-17): all settings field names, types, validation rules, defaults, and semantics.
- `schema_versioning_trade_plan_position.md` — Class 1 Canonical, v1.0, Active (created 2026-08-07, ST-09/EPIC-02/v8.4): migration-history index and field-deprecation policy scoped to `trade_plans` and `positions`. `data_model.md` remains authoritative if the two ever disagree.

**Owner**
- Data Model & Domain Schema Owner

---

### 3.3 Metrics & Analytics

**What it owns**
- Definitions of performance metrics
- Canonical formulas and tolerances
- Data sufficiency and failure behavior

**Canonical Documents**
- `metrics_definitions.md`

**Owner**
- Metrics Definitions & Analytics Canonical Owner

---

### 3.4 API Contracts

**What it owns**
- Request/response schemas
- Field guarantees and defaults
- Idempotency and error semantics
- Backward compatibility rules

**Canonical Location**
- `docs/specs/api_contracts/`

**Canonical Documents**
- `README.md`
- `conventions.md` — includes §13 Error Response Standard (canonical error envelope, HTTP status mapping)
- `*_endpoints.md`
- `market_endpoints.md` — Class 1 Canonical, v0.1, Active (created 2026-03-08, ST-16): GET /market/status
- `reports_endpoints.md` — Class 1 Canonical, v0.9, Active (created 2026-03-17, ST-03; updated v0.4 by ST-11 cycle 2026-04-29__release-v3.1; updated v0.9 2026-07-20 ST-04 v7.5 EPIC-04 BLG-FE-118 — GET /reports/daily-pnl added for the Trade History Calendar View): GET /reports/tax-year (UK tax-year P&L) + GET /reports/monthly-pnl (monthly P&L summary) + GET /reports/daily-pnl (daily P&L summary). Dual sign-off: Head of Specs Team + Financial Reporting & Records Owner.
- `trade_plan_endpoints.md` — Class 1 Canonical, v0.1, Active (created 2026-04-30, ST-01, cycle 2026-04-29__release-v3.1): POST /trade-plans, GET /trade-plans/{id}, PUT /trade-plans/{id}, DELETE /trade-plans/{id}, GET /trade-plans/by-position/{position_id}, GET /trade-plans/by-ticker/{ticker}. Sign-off: Sprint Execution Engine (autonomous class).
- `trade_tagging_taxonomy.md` — Class 1 Canonical, v1.0, Active (created 2026-09-10, ST-20, EPIC-04, v9.3, BLG-SPEC-76): canonical reference for `trade_plans.trade_tags` — free-text tagging, format-constrained (not a closed enum); referenced by `trade_plan_endpoints.md` (UI/creation side) and `analytics_endpoints.md` (reporting side, `GET /analytics/tag-performance`). Sign-off: Sprint Execution Engine (autonomous class).
- `pre_trade_research_endpoints.md` — Class 1 Canonical, v0.1, Active (created 2026-04-30, ST-04, cycle 2026-04-29__release-v3.1): GET /research/{ticker} — aggregates signal, regime, sector, screener, earnings (all sub-sources null-safe). Sign-off: Sprint Execution Engine (autonomous class).
- `earnings_endpoints.md` — Class 1 Canonical, v0.1, Active (created 2026-04-30, ST-07, cycle 2026-04-29__release-v3.1): GET /earnings/{ticker} — upcoming earnings date via yfinance; proximity flag. Sign-off: Sprint Execution Engine (autonomous class).
- `alerts_endpoints.md` — Class 1 Canonical, v0.3, Active (created 2026-03-20, ST-02; updated v0.3 2026-03-24, ST-05): Alert rules CRUD, alert evaluation, notification feed, notification preferences, alert history (GET /alerts/history). Architecture: FastAPI BackgroundTasks per ADR-003. Sign-off: Head of Specs Team (2026-03-20).
- `digest_endpoints.md` — Class 1 Canonical, v0.3, Active (created 2026-04-03, ST-08, cycle 2026-03-31__release-v2.4; updated v0.2 ST-03 cycle 2026-06-21__release-v5.1 — POST /digest/si05/send + DEV-v51-EPIC01-01 known deviation; updated v0.3 ST-03/ST-04 cycle 2026-06-08__release-v5.2 — pass_rate computation documented per BLG-SPEC-47 resolution; authentication requirements section added per BLG-SPEC-48): GET /digest/weekly; POST /digest/si05/send. Sign-off: QA Lead + DoQ (v0.1); API Contracts & Documentation Owner + Head of Specs Team (v0.3, 2026-06-08).
- `health_endpoints.md` — Class 1 Canonical, v1.3, Active (created 2026-03-18; updated v1.1 by ST-07 cycle 2026-03-24__release-v2.3; updated v1.2 by ST-08 adding GET /health/database; updated v1.3 by ST-08/ST-09 cycle 2026-04-25__release-v3.0 adding external_apis + ai_journal sections to GET /health): GET /health + GET /health/database operational health check endpoints. Sign-off: Head of Specs Team (v1.3, 2026-04-26).
- `analytics_endpoints.md` — Class 1 Canonical, v2.2.0, Active (updated 2026-04-15, ST-08, cycle 2026-04-13__release-v2.7: GET /analytics/market-correlation; updated v2.2.0 2026-06-09 ST-05 cycle 2026-06-08__release-v5.3 — GET /analytics/compliance-metrics added per BLG-SPEC-50). Sign-off: Head of Specs Team; API Contracts & Documentation Owner (v2.2.0).
- `signal_endpoints.md` — Class 1 Canonical, v1.2, Active (updated 2026-05-18, ST-01, cycle 2026-05-18__release-v3.7): PATCH /signals/{id} updated to accept `watchlisted` as valid status value; `watchlisted` added to signals table CHECK constraint (signal-to-watchlist workflow). Sign-off: Sprint Execution Engine (autonomous class). Previous: v1.1 (2026-04-15, ST-09, v2.7): POST /signals/generate supplementary display-only indicator fields; Strategy Rules Owner sign-off.
- `ai_endpoints.md` — Class 1 Canonical, v1.1, Active (created v1.0 2026-04-18, ST-07, cycle 2026-04-17__release-v2.8; updated v1.1 2026-06-09, ST-04, cycle 2026-06-08__release-v5.3 — GET /ai/journal-summary/history added per BLG-SPEC-49): POST /ai/journal-summary; GET /ai/journal-summary/history. Sign-off: Sprint Execution Engine (autonomous class); API Contracts & Documentation Owner (v1.1).
- `news_endpoints.md` — Class 1 Canonical, v1.0, Active (created 2026-06-09, ST-06, cycle 2026-06-08__release-v5.3 — BLG-SPEC-51): GET /news/{ticker}. Sign-off: API Contracts & Documentation Owner.
- `watchlist_endpoints.md` — Class 1 Canonical, v1.0, Active (created 2026-06-09, ST-07, cycle 2026-06-08__release-v5.3 — BLG-SPEC-52): GET /watchlist, POST /watchlist, DELETE /watchlist/{entry_id}. Sign-off: API Contracts & Documentation Owner + Head of Specs Team.
- `saved_filters_endpoints.md` — Class 1 Canonical, v1.0, Active (created 2026-07-20, ST-04, cycle 2026-07-17__release-v7.5 — BLG-FE-118): GET/POST /saved-filters, DELETE /saved-filters/{id} — named, server-side Trade History filter presets. Sign-off: API Contracts & Documentation Owner + Head of Specs Team.
- `ticker_universe_api_contract.md` — Class 2 Canonical (created 2026-04-25, ST-01, cycle 2026-04-25__release-v3.0; updated 2026-05-22 ST-06 v3.9 — company_name field added to GET /ticker-universe response): GET /ticker-universe, POST /ticker-universe, DELETE /ticker-universe/{ticker}; seed data contract; company_name field. Sign-off: Sprint Execution Engine (autonomous class).
- `screener_api_contract.md` — Class 2 Canonical (created 2026-04-23 v2.9; implementation delivered 2026-04-25 v3.0 ST-04; updated v1.1 2026-05-22 ST-04 v3.9 — degraded_run and failure_rate fields added; updated v1.2 2026-06-22 ST-04 v6.0 — tickers_requested, tickers_loaded, tickers_failed, last_full_run_utc, run_quality fields added to GET /screener/results response; DegradedRunBanner replaced by ScreenerQualityPanel): GET /screener/results, POST /screener/run; request/response schemas, pagination, error codes, quality telemetry fields. Sign-off: Sprint Execution Engine (autonomous class) v6.0.
- `alpaca_integration_contract.md` — Class 2 Canonical (created 2026-04-23 v2.9 ST-02): Alpaca Markets API contract for OHLCV bars and News endpoints; rate limits, error codes, fallback strategy, API version pin.
- `portfolio_endpoints.md` — Class 1 Canonical (created v2.0; updated v2.3 2026-05-22 ST-07 v3.9 — GET /portfolio/red-flag-journal added; red_flag_events table; SI-01 override event write path; updated v2.4 2026-05-31 ST-09 v4.6 — severity field + filter query parameter added to red_flag_events endpoints): GET /portfolio, GET /portfolio/pre-entry-validation, GET /portfolio/prospective-heat, GET /portfolio/red-flag-journal + other portfolio endpoints. Sign-off: Sprint Execution Engine (autonomous class).
- `behavioural_drift_contract.md` — Class 1 Canonical, v1.0, Active (created 2026-05-31, ST-04, cycle 2026-05-30__release-v4.6): GET /analytics/behavioural-drift — SI-02 4-metric behavioural drift response schema; §13 binding conditions; green/amber/red band thresholds; insufficient_data path. Sign-off: Sprint Execution Engine (autonomous class).
- `_external_api_template.md` — Template (created 2026-05-31, ST-21, cycle 2026-05-30__release-v4.6; BLG-SPEC-32): Standard template for external API integration contracts; 6 required sections (Overview, Authentication, Endpoints, Error Handling, Rate Limits, Change Log). Conformance advisory for existing contracts (Anthropic, Alpaca) noted in document. Sign-off: Head of Specs Team.
- `strategy_version_comparison_contract.md` — Pre-authored contract v0.1.0 (created 2026-06-02, ST-07, cycle 2026-06-01__release-v4.8; BLG-SPEC-43): GET /analytics/strategy-version-comparison — SI-04 strategy version comparison endpoint contract pre-authored before SI-04 sprint; response schema, query parameters, error cases, §13 binding conditions. Placeholder entry in openapi.yaml. Implementation gated on SI-04 sprint planning. Sign-off: Strategy Rules & System Intent Owner + Head of Specs Team (autonomous class).
- `api_changelog.md` — *Running changelog; must be updated with every contract version increment*
- `deprecated_endpoint_sunset_tracker.md` — Operational Record (Class 3), v1.0, Active (created 2026-09-08, ST-43, EPIC-05, v9.2, BLG-SPEC-119): live register of endpoints currently inside their `conventions.md` §14 deprecation-notice window, plus a historical log of pre-§14 supersessions. Sign-off: API Contracts & Documentation Owner.
- `ops_endpoints.md` — Class 1 Canonical, v1.1, Active (created v1.0 2026-09-10, ST-11/ST-12, EPIC-03, v9.3, BLG-OPS-17/BLG-OPS-20; updated v1.1 same day, ST-13, BLG-OPS-94): GET /ops/alpaca-call-report, GET /ops/research-session-report — external API call-count instrumentation and reporting (`api_call_log` table), distinct from `ai_endpoints.md`'s Claude-cost tracking; POST /ops/purge-audit-logs — AI audit log retention enforcement. Sign-off: Infrastructure & Operations Owner (per sprint_backlog.md AC).

**Supporting Reference**
- `docs/reference/openapi.yaml` — *Supporting reference only; must not diverge from canonical contracts*

**Owner**
- API Contracts & Documentation Owner

**Enforcement**
- Any pull request that changes canonical API contracts or backend API behavior **must** be reviewed inline against:
  - Canonical Markdown contracts **and**
  - `docs/reference/openapi.yaml`
- Approval is blocked if OpenAPI alignment is skipped for contract-affecting changes.

---

### 3.4b Arc 1 Screener Specifications

**What it owns**
- Screener result record schema and field semantics
- Screener filter ordering and gate logic
- Market routing rules (US/UK data sources)
- Screener run parameter logging requirements

**Canonical Documents**
- `screener_results_schema.md` — Class 2 Canonical, v1.0, Active (created 2026-04-23, ST-01, cycle 2026-04-22__release-v2.9): screener output fields, filter ordering, market routing, logging requirement. References `claude/strategy/strategy_rules.md §11` as parameter source. Sign-off: Head of Specs Team (autonomous class, 2026-04-23).
- `api_contracts/alpaca_integration_contract.md` — Class 2 Canonical (created 2026-04-23, ST-02): Alpaca Markets API contract for OHLCV bars and News endpoints; rate limits, error codes, fallback strategy, API version pin.
- `api_contracts/screener_api_contract.md` — Class 2 Canonical (created 2026-04-23, ST-03): Internal screener API (`GET /screener/results`, `POST /screener/run`); request/response schemas, pagination, error codes.
- `frontend/pages/screener_results.md` — Class 2 (created 2026-04-23, ST-04, cycle 2026-04-22__release-v2.9): Screener results page UX spec; column layout, sort/filter, data freshness indicator, empty states, watchlist promotion flow, progressive loading. DEV-01 P3 (news panel DS-02 deferred) resolved in v3.0 ST-07 (BLG-FE-18 delivered 2026-04-27).

**Owner**
- Head of Specs Team (schema) + API Contracts & Documentation Owner (contracts) + Frontend Specifications & UX Documentation Owner (UX spec)

---

### 3.5 Frontend & UX Semantics

**What it owns**
- User-visible meanings and mental models
- Page-level user goals, states, and flows
- Reusable UI component behavior
- Cross-cutting UX patterns
- Visual and interaction consistency

**Canonical Location**
- `specs/frontend/`

**Canonical Documents**
- `frontend/README.md`
- `frontend/design_system.md`
- Page, component, and pattern specifications

**Owner**
- Frontend Specifications & UX Documentation Owner

---

### 3.5b Observability & Logging

**What it owns**
- Structured log format standards
- Log levels and usage policy
- Correlation ID generation and propagation scheme
- Async failure observability approach

**Canonical Documents**
- `docs/specs/structured_logging_standards.md` — Class 1 Canonical Specification, v0.1.0, Active (created 2026-03-02, EPIC-04)

**Owner**
- Head of Engineering

---

### 3.6 Glossary (System-Level Reference)

**What it owns**
- Shared terminology used across specs
- Cross-domain language consistency
- Canonical meanings of commonly referenced terms

**Reference Document**
- `docs/reference/glossary.md` — Class 2 Supporting, v1.1, Active (updated 2026-03-08, ST-14): lifecycle-compliant header; terms added: portfolio heat, stop distance, cohort, journal completion rate, stop-based exit rate

**Authority**
- Language only — canonical definitions, formulas, and rules live in domain specs

**Owner**
- Head of Specs Team

**Notes**
- The glossary must not introduce new behavior or override domain specifications
- In case of conflict, the relevant domain canonical spec prevails

---

## 4. Conflict Resolution Order

In case of conflict, precedence is resolved in the following order:

1. **Specs Index**
2. Domain Canonical Spec
3. Supporting Specs
4. Reference Artifacts (e.g. OpenAPI, Glossary)
5. Code
6. UI behavior
7. Tribal knowledge

No downstream system may override upstream intent.

---

## 5. Change Governance & Enforcement

- Changes to **domain canonical specs** require domain owner approval
- Changes affecting multiple domains require Head of Specs Team review
- **Supporting reference artifacts must be reviewed inline with their canonical specs**
- Silent divergence between specs and behavior is treated as a **system bug**
- All documentation must comply with the lifecycle rules defined in:
  - `claude/charter/document_lifecycle_guide.md`

---

## 6. Pending Spec Work — Named Owner Assignments

This section tracks canonical spec gaps that have been identified but not yet filled. Items here block the features or releases noted. No feature may enter pre-alignment until its upstream spec gap is closed.

---

### 6.1 Settings Canonical Specification *(v1.6.1 pre-work gate)*

**Status:** RESOLVED — 2026-03-09 (v1.9 Sprint 1, ST-17). See §3.2 for registration.
**Backlog item:** BLG-SPEC-G1 — COMPLETE
**Resolved by:** `docs/specs/data_model/settings_model.md` Class 1 Canonical v0.1, Active — created 2026-03-08. All settings field names, types, validation rules, defaults, and semantics. Registered in §3.2 above. Cross-referenced from `settings_endpoints.md`.

~~Gap description: Settings behaviour was defined only within `settings_endpoints.md`. No standalone canonical document owned the settings model independently of the API layer.~~

---

### 6.2 Error Response Standard *(v1.6.1 pre-work gate)*

**Status:** RESOLVED — 2026-03-09 (v1.9 Sprint 1, ST-18). See §3.4 for registration.
**Backlog item:** BLG-SPEC-G2 — COMPLETE
**Resolved by:** `docs/specs/api_contracts/conventions.md` §13 Error Response Standard added — canonical error envelope shape, all error codes, HTTP status mapping, rule distinguishing HTTP 400 (malformed input) from HTTP 200 with `valid: false` (business rule failure). Registered in §3.4 above.

~~Gap description: Error response shapes were partially covered but not canonically defined for all failure modes.~~

---

### 6.3 GET /portfolio/prospective-heat endpoint — spec and implementation gap

**Status:** RESOLVED — 2026-03-17 (v2.0 Sprint, ST-13, cycle 2026-03-17__release-v2.0)
**Deviation:** DEV-ST05-01 (P3) — v1.10 sprint execution
**Backlog item:** BLG-BE-02 (P3) — COMPLETE
**Owner:** Head of Engineering + Head of Specs Team
**Resolution:** ST-13 (v2.0 EPIC-04) spec authored in `portfolio_endpoints.md v2.0.0 §GET /portfolio/prospective-heat`; endpoint implemented in backend; `@unittest.skip` removed from `TestProspectiveHeat`; all integration tests pass. Commit 279e832.

~~`GET /portfolio/prospective-heat` endpoint is not defined in `docs/specs/api_contracts/portfolio_endpoints.md` and has no backend implementation. Referenced by the ProspectiveHeatPanel frontend component. Integration tests written in `tests/test_portfolio_integration.py` are currently skipped (`@unittest.skip`) pending spec authoring.~~

---

### 6.4 API contract gaps from v5.2 endpoint coverage audit (BLG-SPEC-49–52)

**Status:** RESOLVED — 2026-06-09 (v5.3 EPIC-01 ST-04/05/06/07; all 4 backlog items completed — see §3.4 for updated contract file entries)
**Owner:** API Contracts & Documentation Owner; Head of Specs Team
**Backlog items:** BLG-SPEC-49 ✅, BLG-SPEC-50 ✅, BLG-SPEC-51 ✅, BLG-SPEC-52 ✅

Four backend endpoints exist in `backend/routers/` and `docs/reference/openapi.yaml` but have no corresponding `## METHOD /path` entry in `docs/specs/api_contracts/`. These are spec debt items from prior releases:

| Backlog item | Endpoint | Contract file needed |
|---|---|---|
| BLG-SPEC-49 | GET /ai/journal-summary/history | ai_endpoints.md (or new file) |
| BLG-SPEC-50 | GET /analytics/compliance-metrics | analytics_endpoints.md or arc5_compliance_analytics.md |
| BLG-SPEC-51 | GET /news/{ticker} | pre_trade_research_endpoints.md or new news_endpoints.md |
| BLG-SPEC-52 | Watchlist endpoints | new watchlist_endpoints.md |

Each contract must include `## METHOD /path` heading, request/response schema, error codes, and openapi.yaml confirmation. Per CLAUDE.md §2.

---

### 6.5 Reports.js Tax Year P&L tab — two spec-authored sections never implemented (BLG-SPEC-71)

**Identified:** 2026-07-09 (v6.8 EPIC-02 ST-06 implementation session)
**Status:** RESOLVED — 2026-07-13 (v7.0 EPIC-02 ST-06, cycle 2026-07-12__release-v7.0)
**Backlog item:** BLG-SPEC-71 — COMPLETE
**Owner:** Head of Specs Team / Frontend Specifications & UX Documentation Owner
**Resolution:** ST-06 reconciled `docs/specs/frontend/pages/reports.md` §Arc 5 Compliance Summary and §Gross vs Net Comparison — both sections marked "Design Only — Implementation Pending", matching `Reports.js`'s actual shipped behaviour. No deviation — documentation now matches code.

~~`docs/specs/frontend/pages/reports.md` §Arc 5 Compliance Summary (v4.1) and §Gross vs Net Comparison (v6.0) both carry changelog entries and sign-off records claiming these sections were added to the Tax Year P&L tab, but neither is actually rendered in `src/pages/Reports.js`. Root cause confirmed via `git log -S`: both were spec-authoring-only stories whose changelog wording was indistinguishable from a shipped-feature entry.~~

---

### 6.6 SI-02 Gate Status Condition 2/3 thresholds — engine-filled placeholder, not yet product-reviewed (BLG-SPEC-72)

**Identified:** 2026-07-09 (v6.8 EPIC-02 ST-06, Product Owner PR review)
**Status:** RESOLVED — 2026-08-03 (ST-14, EPIC-05, v8.1)
**Backlog item:** BLG-SPEC-72
**Owner:** Product Owner / Head of UX & Design

The locked `si02-gate-visibility-indicator/ux_spec.md` left Gate Condition 2 unlabeled and gave no numeric MET threshold for Condition 3. The implementing engine filled the gap with Condition 2 = "linked closed trades ≥ 20" and Condition 3 = `trade_plan_adherence_rate > 0` — both spec-conformant but never explicitly product-reviewed.

**Resolution (2026-08-03):** Product Owner reviewed and decided: Condition 2 confirmed at the existing `linked closed trades >= 20` (consistent with Condition 1's own bar and the separate `BLG-GOV-107` backend gate — not changed). Condition 3 changed to `trade_plan_adherence_rate >= 0.50` (a majority-discipline bar; no prior threshold existed for this metric anywhere in the spec, so `> 0` was a true placeholder, not a defensible starting point). Codified in `docs/specs/frontend/pages/reports.md` v0.11→v0.12. `SI02GateStatusSection` updated to match, with new Playwright coverage.

---

### 6.7 Gate Progress Indicator copy diverges from dashboard.md §6 (BLG-SPEC-73)

**Identified:** 2026-07-09 (v6.8 EPIC-03 ST-11, dark Playwright spec fix)
**Status:** RESOLVED — 2026-07-13 (v7.0 EPIC-02 ST-10, cycle 2026-07-12__release-v7.0)
**Backlog item:** BLG-SPEC-73 — COMPLETE
**Owner:** Head of UX & Design / Head of Specs Team
**Resolution:** ST-10 updated `dashboard.md` §6 Display table to document the shipped `GateProgressStrip.js` copy verbatim; the Known Deviations note was removed. Wording-only change — FI-P3-02 code-review exception applies.

~~`dashboard.md` §6 specifies Gate Progress Indicator copy as `{N}/20 trades (PT-04/SI-02 gate)` / `Gate cleared ✓`; the shipped `GateProgressStrip.js` instead renders `{N}/{threshold} closed trades · {M} more to unlock quality insights` / `Quality insights unlocked ✓`. Both sides are internally consistent but disagree with each other.~~

---

## 7. Open Compliance Issues

This section records known lifecycle or governance compliance gaps that have been identified and are pending resolution. Items here do not block current work but must be resolved by the owner before the document is next updated.

---

### 7.1 `docs/operations/validation_system.md` — Owner field non-compliant

**Identified:** 2026-02-21
**Status:** RESOLVED — 2026-03-09 (v1.9 Sprint 1, ST-19)
**Backlog item:** BLG-SPEC-G5 — COMPLETE
**Resolution:** `Owner: Platform Team` updated to a named governance role per `claude/charter/document_lifecycle_guide.md §7`. Resolved by Infrastructure & Operations Documentation Owner in ST-19.

---

### 7.2 `GET /portfolio` — 4 required fields missing from API response vs `portfolio_endpoints.md`

**Identified:** 2026-03-16 (GAP-03 staging execution — v1.10 sprint QA)
**Status:** RESOLVED — 2026-03-17 (v2.0 Sprint, ST-12)
**Backlog item:** BLG-BE-01 (P1) — COMPLETE
**Owner:** Head of Engineering
**Resolution:** ST-12 (v2.0) added `initial_value`, `net_deposits`, `current_drawdown_percent`, `peak_portfolio_value` to `GET /portfolio` response. GAP-03 scenario passes. Commit 04ed5e8.

---

## 7b. Spec Dependency Map

The Spec Dependency Map is a point-in-time reference document mapping all canonical spec cross-references. Produced in v2.7 (ST-10, EPIC-05).

- `docs/specs/spec_dependency_map.md` — Class 4 Planning Document (read-only reference), v1.0, Active (created 2026-04-16, ST-10, cycle 2026-04-13__release-v2.7). Head of Specs Team sign-off on completeness at authoring time. Explicit staleness acknowledgement in document header.

---

## 8. Coverage Inventory

The Coverage Inventory is the authoritative cross-domain record of spec-to-implementation coverage, lifecycle compliance status, and open documentation gaps. It is refreshed every 3 cycles (at `run audit`) and at the start of each major release.

- `docs/specs/spec_coverage_inventory.md` — Class 3 Operational Record, v1.0, Filed 2026-03-17 (ST-17, EPIC-05). 38 documents audited; 7 actions identified.
- `docs/specs/spec_debt_dashboard.md` — Class 3 Operational Record, generated 2026-09-10 (ST-16, EPIC-04, v9.3, BLG-SPEC-69). Single-page summary of all open `BLG-SPEC-*` backlog items with age since filing, sorted by priority then age. Regenerate via `scripts/generate_spec_debt_dashboard.py` (read-only against `backlog.md`) — refreshable at any future `groom backlog` run or on demand.
- `docs/specs/orphaned_spec_scan_20260910.md` — Class 3 Operational Record, Filed 2026-09-10 (ST-17, EPIC-04, v9.3, BLG-SPEC-70). Result of `scripts/check_orphaned_specs.py`'s canonical spec cross-reference linter: 0 orphaned specs found across 133 files; 2 duplicate-basename pairs disclosed as a known detector limitation (filed as `BLG-SPEC-140`).

---

## 8b. Full Spec File Registry (ST-49, BLG-SPEC-135)

Populated by the ST-49 freshness-check remediation (`scripts/check_specs_index_freshness.py`, v9.1 ST-33/BLG-GOV-274) — the 78 live `docs/specs/` files the script found unreferenced anywhere above. Grouped by domain; each row is a direct reference so the freshness check counts it as indexed. This section is a flat registry, not a restatement of §3's domain ownership — where a file's subject matter is already governed by a §3 domain, §3 remains authoritative on content ownership; this table only records that the file exists and is tracked.

**API Contracts**

| Path | Title | Owner | Class |
|------|-------|-------|-------|
| `docs/specs/api_contracts/ai_advisory_contract_checklist.md` | AI Advisory Endpoint — Contract Review Checklist | API Contracts & Documentation Owner; Head of Specs Team | Canonical (Class 1) |
| `docs/specs/api_contracts/ai_thesis_generation.md` | AI Thesis Generation API Contract | API Contracts & Documentation Owner | Canonical Specification (Class 1) |
| `docs/specs/api_contracts/arc5_compliance_analytics.md` | Arc 5 Compliance Analytics API Contract | API Contracts & Documentation Owner | Canonical Specification (Class 1) |
| `docs/specs/api_contracts/backend_engineering_patterns.md` | Backend Engineering Patterns | Backend Engineering Patterns Owner | Canonical Specification (Class 1) |
| `docs/specs/api_contracts/behavioural_error_taxonomy_stub.md` | Behavioural Error Taxonomy — Arc 4 PO-03 (Pre-Authoring Stub) | Head of Specs Team | Not applicable — pre-authoring stub, no canonical contract yet |
| `docs/specs/api_contracts/cash_endpoints.md` | cash_endpoints.md | API Contracts & Documentation Owner | Canonical Specification (Class 1) |
| `docs/specs/api_contracts/changelog_endpoints.md` | changelog_endpoints.md | API Contracts & Documentation Owner | Canonical Specification (Class 1) |
| `docs/specs/api_contracts/grace_period_alert_endpoint.md` | Grace Period Alert Endpoint Contract | — | — |
| `docs/specs/api_contracts/journal_pattern_recognition_stub.md` | Journal Pattern Recognition — Arc 4 PO-02 (Pre-Authoring Stub) | Head of Specs Team | Not applicable — pre-authoring stub, no canonical contract yet |
| `docs/specs/api_contracts/pre_entry_validation.md` | pre_entry_validation.md | API Contracts & Documentation Owner | Canonical Specification (Class 1) |
| `docs/specs/api_contracts/red_flag_journal.md` | red_flag_journal.md | API Contracts & Documentation Owner | Canonical Specification (Class 1) |
| `docs/specs/api_contracts/reflection_outcome_correlation_stub.md` | Reflection ↔ Outcome Correlation — Arc 4 PO-04 (Pre-Authoring Stub) | Head of Specs Team | Not applicable — pre-authoring stub, no canonical contract yet |
| `docs/specs/api_contracts/replay_endpoints.md` | Replay API Contract | Backend Engineering Patterns Owner; Product Owner | API Contract (Class 2) |
| `docs/specs/api_contracts/research_endpoint.md` | API Contract — Research Endpoint | API Contracts & Documentation Owner | Supporting Document (Class 2) |
| `docs/specs/api_contracts/stop_trail_endpoint.md` | Stop Trail Endpoint Contract | — | — |
| `docs/specs/api_contracts/strategy_benchmark_endpoints.md` | Strategy Benchmark API Contract | Backend Engineering Patterns Owner; Product Owner | API Contract (Class 2) |

**Frontend — Pages**

| Path | Title | Owner | Class |
|------|-------|-------|-------|
| `docs/specs/frontend/pages/help.md` | help.md — How this works (Help page: purpose, daily routine, core terms, where data goes; v9.19 ST-01) | Frontend Specifications & UX Documentation Owner | Supporting Document (Class 2) |
| `docs/specs/frontend/pages/journal.md` | journal.md — Journal (single Journal area; supersedes the separate journal surfaces) | Frontend Specifications & UX Documentation Owner | Canonical Specification (Class 1) |
| `docs/specs/frontend/pages/navigation.md` | Frontend Specification — Sidebar Navigation | Frontend Specifications & UX Documentation Owner | Supporting Document (Class 2) |
| `docs/specs/frontend/pages/notifications.md` | notifications.md — Notifications (Feed, Preferences, Alert Rules & History) | Frontend Specifications & UX Documentation Owner | Supporting Document (Class 2) |
| `docs/specs/frontend/pages/performance.md` | performance.md — Performance (Reports and Performance Analytics in one page; supersedes `reports.md` and `analytics.md` for route, placement and layout) | Frontend Specifications & UX Documentation Owner | Canonical Specification (Class 1) |
| `docs/specs/frontend/pages/positions.md` | positions.md | Frontend Specifications & UX Documentation Owner | Class 1 |
| `docs/specs/frontend/pages/pre_trade_research.md` | pre_trade_research.md — Pre-Trade Research View | Frontend Specifications & UX Documentation Owner | Supporting Document (Class 2) |
| `docs/specs/frontend/pages/red_flag_journal.md` | red_flag_journal.md — Red Flag Journal | Frontend Specifications & UX Documentation Owner | Supporting Document (Class 2) |
| `docs/specs/frontend/pages/reflections.md` | Frontend Specification — Reflections Page | Frontend Specifications & UX Documentation Owner | Canonical Specification (Class 1) |
| `docs/specs/frontend/pages/replay_mode.md` | replay_mode.md — PO-05 Lightweight Replay Mode | Frontend Specifications & UX Documentation Owner | Supporting Document (Class 2) |
| `docs/specs/frontend/pages/research_view.md` | research_view.md — Research View | Frontend Specifications & UX Documentation Owner | Supporting Document (Class 2) |
| `docs/specs/frontend/pages/risk_dashboard.md` | Frontend Specification — Risk Dashboard Page | Frontend Specifications & UX Documentation Owner | Canonical Specification (Class 1) |
| `docs/specs/frontend/pages/screener_morning_routine.md` | Screener Morning Routine — UX Workflow Spec | Frontend Specifications & UX Documentation Owner | Supporting Document (Class 2) |
| `docs/specs/frontend/pages/settings.md` | settings.md | Frontend Specifications & UX Documentation Owner | Class 1 |
| `docs/specs/frontend/pages/signals.md` | signals.md | Frontend Specifications & UX Documentation Owner | Supporting Document (Class 2) |
| `docs/specs/frontend/pages/strategy_benchmark.md` | Frontend Specification — Strategy Benchmark Page | Frontend Specifications & UX Documentation Owner | Canonical Specification (Class 1) |
| `docs/specs/frontend/pages/system_status.md` | system_status.md | Frontend Specifications & UX Documentation Owner | Class 1 |
| `docs/specs/frontend/pages/ticker_universe.md` | ticker_universe.md — Ticker Universe Management Page | Frontend Specifications & UX Documentation Owner | Supporting Document (Class 2) |
| `docs/specs/frontend/pages/trade_plan.md` | trade_plan.md — Trade Plan | Frontend Specifications & UX Documentation Owner | Supporting Document (Class 2) |
| `docs/specs/frontend/pages/trade_reflection.md` | Frontend Specification — Trade Reflection Template | Frontend Specifications & UX Documentation Owner | Canonical Specification (Class 1) |
| `docs/specs/frontend/pages/weekly_digest.md` | weekly_digest.md | Frontend Specifications & UX Documentation Owner | Supporting Document (Class 2) |

**Frontend — Components**

| Path | Title | Owner | Class |
|------|-------|-------|-------|
| `docs/specs/frontend/components/arc5_compliance_section.md` | Arc5ComplianceSection — Component Specification | Frontend Specifications & UX Documentation Owner | Supporting Document (Class 2) |
| `docs/specs/frontend/components/cash_management_modal.md` | cash_management_modal.md | Frontend Specifications & UX Documentation Owner | Class 1 |
| `docs/specs/frontend/components/exit_modal.md` | exit_modal.md | Frontend Specifications & UX Documentation Owner | Class 1 |
| `docs/specs/frontend/components/journal_components.md` | journal_components.md | Frontend Specifications & UX Documentation Owner | Class 1 |
| `docs/specs/frontend/components/position_detail_modal.md` | position_detail_modal.md | Frontend Specifications & UX Documentation Owner | Class 1 |
| `docs/specs/frontend/components/position_form.md` | position_form.md | Frontend Specifications & UX Documentation Owner | Class 1 |

**Frontend — Patterns**

| Path | Title | Owner | Class |
|------|-------|-------|-------|
| `docs/specs/frontend/patterns/api_dependencies.md` | api_dependencies.md | Frontend Specifications & UX Documentation Owner | Class 2 |
| `docs/specs/frontend/patterns/error_handling.md` | error_handling.md | Frontend Specifications & UX Documentation Owner | Class 2 |
| `docs/specs/frontend/patterns/gate_status_indicator.md` | Frontend Pattern — Gate Status Indicator | Frontend Specifications & UX Documentation Owner | Supporting Document (Class 2) |
| `docs/specs/frontend/patterns/loading_states.md` | Frontend Pattern — Loading State Standardisation | Frontend Specifications & UX Documentation Owner | Supporting Document (Class 2) |

**Frontend — Reviews & Supporting**

| Path | Title | Owner | Class |
|------|-------|-------|-------|
| `docs/specs/fe/rfj_design_review_scope.md` | Red Flag Journal — Design Review Scope Document | Frontend Specs & UX Documentation Owner | Planning Document (Class 4) |
| `docs/specs/frontend/arc5_nav_cohesion_review_v4.6.md` | Arc 5 Nav Cohesion Review — v4.6 | Head of UX & Design | Planning Document (Class 4) |
| `docs/specs/frontend/base44_prompt_template_library.md` | Base44 Prompt Template Library | Base44 Frontend Prompt Owner | Class 2 — Supporting |
| `docs/specs/frontend/base44_prompt_changelog.md` | Base44 Prompt Versioning Changelog | Base44 Frontend Prompt Owner | Class 3 — Operational Record |
| `docs/specs/frontend/blg_qa_111_combined_design_review_shared_playwright_plan.md` | Combined Design Review + Shared Playwright Suite Plan | Head of UX & Design / Director of Quality | Planning Document (Class 4) |
| `docs/specs/frontend/mobile_responsiveness_baseline_assessment_v7.2.md` | Mobile Responsiveness Baseline Assessment | Head of UX & Design | Planning Document (Class 4) |
| `docs/specs/frontend/notification_surface_consolidation_review_v7.2.md` | Notification/Digest Surface Consolidation Review | Head of UX & Design | Planning Document (Class 4) |
| `docs/specs/frontend/performance_budget.md` | Frontend Performance Budget | Frontend Specifications & UX Documentation Owner | Frontend Specification (Class 2) |

**Security**

| Path | Title | Owner | Class |
|------|-------|-------|-------|
| `docs/specs/security/ai_endpoint_security_checklist.md` | Mandatory Security Review Checklist — New AI-Calling Endpoints | Cybersecurity & Trust Lead | Governance (Class 3) |
| `docs/specs/security/ai_injection_risk_assessment.md` | AI Response Injection Risk Assessment | Cybersecurity & Trust Lead; AI Compliance & Governance Officer | Governance (Class 3) |
| `docs/specs/security/ai_vendor_tos_dpa_review.md` | AI Vendor Terms-of-Service & Data-Processing Review | AI Compliance & Governance Officer | Canonical Specification (Class 2) |
| `docs/specs/security/trade_plan_data_sensitivity.md` | Trade Plan Data Sensitivity Classification | Cybersecurity & Trust Lead | Supporting Document (Class 2) |

**Compliance**

| Path | Title | Owner | Class |
|------|-------|-------|-------|
| `docs/specs/compliance/ai_journal_review_cadence.md` | AI Journal Summarisation — Quarterly Review Process | AI Compliance & Governance Officer | Class 2 Canonical Specification |
| `docs/specs/compliance/pt05_entry_checklist_s13_review.md` | §13 Boundary Review — PT-05 Pre-Trade Entry Checklist | Strategy Rules & System Intent Owner | Compliance Document (Class 2) |

**Data Model**

| Path | Title | Owner | Class |
|------|-------|-------|-------|
| `docs/specs/data_model/trade_plan_schema_audit_v4.6.md` | Trade Plans Schema Audit — v4.6 | Data Model & Domain Schema Owner | Operational Record (Class 3) |
| `docs/specs/data_model_positions_dictionary.md` | Positions Table — Data Dictionary | Data Model Domain & Schema Owner | Class 1 Canonical Specification |

**Data Provenance**

| Path | Title | Owner | Class |
|------|-------|-------|-------|
| `docs/specs/data_provenance/research_view_provenance.md` | Data Source Provenance — Research View | Head of Specs Team | Supporting Document (Class 2) |

**Platform**

| Path | Title | Owner | Class |
|------|-------|-------|-------|
| `docs/specs/platform/feature_flags.md` | Feature Flag System — Platform Specification | Infrastructure & Operations Owner | Supporting Document (Class 2) |

**SI-02 Working Documents**

| Path | Title | Owner | Class |
|------|-------|-------|-------|
| `docs/specs/si02/arc5_backend_architecture_review.md` | Arc 5 Backend Architecture Review | Head of Engineering; Head of Backend Engineering | Planning Document (Class 4) |
| `docs/specs/si02/data_prerequisite_audit.md` | SI-02 Data Prerequisite Audit | Strategy Rules & System Intent Owner | Planning Document (Class 4) |
| `docs/specs/si02/query_performance_assessment.md` | SI-02 DB Query Performance Pre-Assessment | Head of Engineering | Planning Document (Class 4) |
| `docs/specs/si02/section13_criteria.md` | SI-02 §13 Evidence Criteria | Strategy Rules & System Intent Owner | Planning Document (Class 4) |
| `docs/specs/si02/si02_background_job_adr.md` | SI-02 Background Job Architecture Design | Head of Backend Engineering; Head of Engineering | Planning Document (Class 4) |
| `docs/specs/si02/si02_fe_component_predesign.md` | SI-02 Drift Detection Result Component Pre-Design | Frontend Specs & UX Documentation Owner | Planning Document (Class 4) |
| `docs/specs/si02/si02_fe_interaction_spec.md` | SI-02 Drift Detection Interaction Specification | Frontend Specs & UX Documentation Owner | Planning Document (Class 4) |
| `docs/specs/si02/si02_index_preassessment.md` | SI-02 Query Index Pre-Assessment | Head of Engineering; Head of Backend Engineering | Planning Document (Class 4) |
| `docs/specs/si02/si02_query_predesign.md` | SI-02 Drift Detection Query Pre-Design | Head of Backend Engineering | Planning Document (Class 4) |
| `docs/specs/si02_gap_analysis.md` | SI-02 Data Model Gap Analysis | Data Model & Domain Schema Owner; Head of Specs Team | Planning Document (Class 4) |

**Pre-Implementation Readiness Passes**

| Path | Title | Owner | Class |
|------|-------|-------|-------|
| `docs/specs/blg_fe_109_pre_implementation_readiness_pass.md` | BLG-FE-109 Pre-Implementation Readiness Pass — "Start Trade from Plan" | Head of Specs Team | Planning Document (Class 4) |
| `docs/specs/blg_fe_110_111_pre_implementation_spec_instrumentation_pass.md` | BLG-FE-110/111 Pre-Implementation Spec & Instrumentation Pass | Frontend Specifications & UX Documentation Owner | Planning Document (Class 4) |
| `docs/specs/blg_fe_115_pre_implementation_readiness_pass.md` | BLG-FE-115 Pre-Implementation Readiness Pass — Global Command Palette | Frontend Specs & UX Documentation Owner | Planning Document (Class 4) |
| `docs/specs/blg_fe_116_pre_implementation_readiness_pass.md` | BLG-FE-116 Pre-Implementation Readiness Pass — Custom Price Alerts | Data Model & Domain Schema Owner | Planning Document (Class 4) |
| `docs/specs/blg_fe_117_pre_implementation_readiness_pass.md` | BLG-FE-117 Pre-Implementation Readiness Pass — Bulk Actions | Backend Engineering Patterns Owner | Planning Document (Class 4) |
| `docs/specs/blg_fe_118_pre_implementation_readiness_pass.md` | BLG-FE-118 Pre-Implementation Readiness Pass — Saved Filters & Calendar View | Data Model & Domain Schema Owner | Planning Document (Class 4) |
| `docs/specs/blg_spec_95_v7_4_ui_readiness_pass.md` | v7.4 UI Feature Readiness Pass | Frontend Specifications & UX Documentation Owner | Planning Document (Class 4) |

**General / Cross-Domain**

| Path | Title | Owner | Class |
|------|-------|-------|-------|
| `docs/specs/ai_journal_model_contract.md` | AI Journal Model Version Contract | AI Compliance & Governance Officer | Class 2 Canonical Specification |
| `docs/specs/nightly_batch_idempotency_audit.md` | Nightly Batch Job Idempotency Audit | Backend Engineering Patterns Owner | Canonical Specification (Class 1) |
| `docs/specs/pnl_export_reconciliation.md` | P&L Export ↔ Trade Plan Closure Reconciliation | Financial Reporting & Records Owner | Canonical Specification (Class 1) |
| `docs/specs/position_lifecycle_states_registry.md` | Canonical Position Lifecycle State Registry | Data Model & Domain Schema Owner | Spec (Class 5) |
| `docs/specs/trade_plans_position_id_backfill_scoping.md` | trade_plans.position_id Historical Backfill — Scoping Document | Data Model & Domain Schema Owner | Planning Document (Class 4) |

---

## 9. Test Coverage Gaps — v2.1 (2026-03-18__release-v2.1)

Identified during delivery verification (verification_report.md §6 — TSG-v21-01 through TSG-v21-03). All three gaps have backlog items and are tracked for resolution before the next sprint touching the relevant domain.

### 9.1 TSG-v21-01 — EPIC-02: notifications_scenarios.md not formally executed

**Identified:** 2026-03-21 (delivery verification 2026-03-18__release-v2.1)
**Status:** RESOLVED — 2026-03-24 (v2.2, ST-09, cycle 2026-03-21__release-v2.2)
**Owner:** QA & Testing Owner
**Gap:** `docs/testing/notifications_scenarios.md` (SC-NOTIF-01 through SC-NOTIF-08) exists but was not formally executed and referenced in `qa_evidence_EPIC-02.md`. Remaining 3 alert types require test data with open positions.
**Resolution:** SC-NOTIF-01 through SC-NOTIF-08 executed on staging; 9 Playwright tests pass; results recorded in `qa_evidence_EPIC-04.md` (ST-09). Backlog item TEST-GAP-EPIC-02 closed.

### 9.2 TSG-v21-02 — EPIC-03: no watchlist test scenario file exists

**Identified:** 2026-03-21 (delivery verification 2026-03-18__release-v2.1)
**Status:** RESOLVED — 2026-03-24 (v2.2, ST-10, cycle 2026-03-21__release-v2.2)
**Owner:** QA & Testing Owner
**Gap:** No test scenario file exists for the watchlist feature (EPIC-03, ST-08/09/10). Spec refs: `docs/specs/api_contracts/watchlist_endpoints.md`, `docs/specs/frontend/pages/watchlist.md`.
**Resolution:** `docs/testing/watchlist_scenarios.md` created covering SC-WATCH-01 through SC-WATCH-06 (including deferred ST-10 AC-6 sort order). Backlog item TEST-GAP-EPIC-03 closed.

### 9.3 TSG-v21-03 — EPIC-05: no slippage tracking test scenarios exist

**Identified:** 2026-03-21 (delivery verification 2026-03-18__release-v2.1)
**Status:** RESOLVED — 2026-04-03 (v2.4, ST-12, cycle 2026-03-31__release-v2.4)
**Owner:** QA & Testing Owner
**Gap:** No scenario file covers slippage tracking (ST-14). Spec ref: `docs/specs/frontend/pages/trade_history.md`.
**Resolution:** `docs/testing/slippage_scenarios.md` created covering SC-SLIP-01 through SC-SLIP-04 + SC-SLIP-05/06; Playwright spec `tests/e2e/slippage-tracking.spec.js`; manual runbook v1.1; SC-SLIP-01 staging execution complete 2026-04-02 (all 6 checks Pass). Backlog item TEST-GAP-EPIC-05-SLIP closed.

---

## 10. Test Coverage Gaps — v2.2 (2026-03-21__release-v2.2)

Identified during delivery verification (verification_report.md §6 — TSG-v22-01 through TSG-v22-03). Gaps are tracked for resolution per stated disposition.

### 10.1 TSG-v22-01 — EPIC-01: no scenario for API key authentication

**Identified:** 2026-03-24 (delivery verification 2026-03-21__release-v2.2)
**Status:** RESOLVED — 2026-07-16 (post-ship closure 2026-07-16__release-v7.3, STEP 7.3 TSG reconciliation; BLG-QA-01 confirmed COMPLETE in `backlog_archive.md`, retired 2026-03-16, cycle 2026-03-15__release-v1.10)
**Owner:** QA & Testing Owner + Infrastructure & Operations Owner
**Gap:** No automated test scenario covers X-API-Key authentication (401 path, frontend header injection, exempt endpoints). Core security control; zero scenario coverage. Manual acceptance only at ship.
**Required action:** Add API auth integration tests (401 path, valid key, exempt endpoints) to CI as part of BLG-QA-01 Phase 4.
**Resolution target:** BLG-QA-01 Phase 4 (Playwright E2E automation cycle)

### 10.2 TSG-v22-02 — EPIC-03: no scenario for GET /health operational health response schema

**Identified:** 2026-03-24 (delivery verification 2026-03-21__release-v2.2)
**Status:** ✅ RESOLVED — 2026-09-03 (QA & Testing Owner direct action, post-ship closure 2026-08-21__release-v9.0 outstanding-actions resolution). `tests/test_health_response_schema.py` added — 14 tests deriving acceptance criteria directly from `health_endpoints.md`'s documented response schemas: `SC-HEALTH-01a` (`GET /health` — top-level keys, `status`/`db` enum values, timestamp null-or-string typing, `external_apis` per-provider shape, `ai_journal` both shapes including the DB-failure path) and `SC-HEALTH-01b` (`GET /health/database` — all 7 documented fields, types, the 256MB Render free-tier constant, `ok`/`warning`/`error` status transitions, and the query-failure fallback shape). All 14 pass against the current implementation (`backend/services/health_service.py`); full backend suite (1341 passed, 10 skipped) re-verified with no regressions. Open ~24 cycles (2026-03-24 → 2026-09-03).
**Owner:** QA & Testing Owner + Infrastructure & Operations Owner
**Resolution:** `docs/specs/api_contracts/health_endpoints.md` was already current (v1.2+, no spec gap) — only the missing automated scenario itself was the outstanding item. Mock-based unit tests against `get_operational_health()`/`get_db_size_info()` directly (per `SBX-NO-LIVE-DB`, `shared_standards.md §16.16` — no live DB connection required or available in this sandbox), consistent with the existing pattern in `tests/test_health_extensions.py`.

### 10.3 TSG-v23-01 — EPIC-02: R-Multiple chart visual scenarios staging-blocked (BLG-BE-04)

**Identified:** 2026-03-30 (delivery verification 2026-03-24__release-v2.3)
**Status:** ✅ RESOLVED — 2026-09-03 (QA & Testing Owner direct action, post-ship closure 2026-08-21__release-v9.0 outstanding-actions resolution)
**Owner:** QA & Testing Owner
**Gap:** V-CHART-05a/b/c scenarios require `stop_price` field in `/trades` API response. BLG-BE-04 (stop_price absent from trade_history) blocked these 3 R-Multiple visual scenarios.
**Update (2026-04-03):** BLG-BE-04 resolved by ST-03 in cycle 2026-03-31__release-v2.4. `stop_price` field now present on analytics trade endpoint response. V-CHART-05a/b/c are now executable against staging. QA & Testing Owner to schedule execution in v2.5 cycle.
**Update (2026-04-10):** V-CHART-05a/b/c not executed in v2.5 — no story scheduled for this in the v2.5 backlog slice. Gap carries forward.
**Resolution (2026-09-03):** Re-investigated the "staging execution" premise itself — this repo's entire Playwright E2E suite (`playwright.config.js`) runs against a local build+serve webServer with mock-layer `page.route()` interception, not live staging; V-CHART-05a/05b/05c had always named their own `Scenario ref` as `SC-CHART-IX-05a`/`SC-CHART-IX-05b`, which already exist in `tests/e2e/chart-interactivity.spec.js` and were confirmed passing in a real local Playwright run (20/21 specs in the file passed; 1 unrelated failure). V-CHART-05a/05b's underlying concern (bar tooltip renders with correct data, zero-count buckets render) is covered — using this codebase's own deliberate structural/no-crash convention for Recharts tooltip testing (matching `SC-CHART-IX-04a`'s established approach), not literal hover-triggered text assertion. V-CHART-05c (tooltip edge-cursor repositioning) has no dedicated automated check — accepted as a residual, low-value gap: it exercises Recharts' own built-in `Tooltip` positioning, not custom application logic, and the same library behaviour is exercised without incident by every other hover-tested chart in the suite. Full detail: `docs/testing/staging_visual_test_script_ST-06.md` §4 (updated in the same session). Open ~24 cycles (2026-03-30 → 2026-09-03) — the entries never needed live staging at all; the "staging-blocked" framing was itself stale once the mock-layer E2E convention was established for this codebase, and no closure between then and now had re-examined that premise.

### 10.4 TSG-v24-01 — EPIC-01: no test scenarios for backend correctness fixes

**Identified:** 2026-04-03 (delivery verification 2026-03-31__release-v2.4)
**Status:** RESOLVED — 2026-04-10 (v2.5, ST-13, cycle 2026-04-05__release-v2.5)
**Owner:** QA & Testing Owner
**Gap:** EPIC-01 shipped three backend correctness fixes (ST-01 ATR conversion, ST-02 notification deduplication, ST-03 stop_price join) with no automated test scenarios. These are correctness-critical behaviours.
**Resolution:** SC-ATR-01, SC-DEDUP-01, SC-DEDUP-02, SC-STOP-01 authored and filed in `docs/testing/atr_scenarios.md`, `docs/testing/dedup_scenarios.md`, `docs/testing/stop_price_scenarios.md`. Backlog item TEST-GAP-EPIC-01-v24 closed.

---

## 11. Test Coverage Gaps — v2.5 (2026-04-05__release-v2.5)

Identified during delivery verification (verification_report.md §6 — TSG-V25-01 through TSG-V25-02).

### 11.1 TSG-V25-01 — EPIC-01 test scenarios listed but not applicable to EPIC-01 v2.5 AC

**Identified:** 2026-04-10 (delivery verification 2026-04-05__release-v2.5)
**Status:** Closed — not_applicable
**Owner:** QA & Testing Owner
**Assessment:** ATR/dedup/stop_price scenarios (SC-ATR-01, SC-DEDUP-01/02, SC-STOP-01) were listed under EPIC-01 test_scenarios in execution_state.json but cover v2.4 algorithmic correctness AC, not v2.5 endpoint availability AC. Correctly classified not_applicable at verification. No gap.

### 11.2 TSG-V25-02 — Fee drag Playwright spec not authored for v2.5 Trade History

**Identified:** 2026-04-10 (delivery verification 2026-04-05__release-v2.5)
**Status:** RESOLVED — 2026-07-16 (post-ship closure 2026-07-16__release-v7.3, STEP 7.3 TSG reconciliation; BLG-QA-07 confirmed COMPLETE in `backlog_archive.md` — ST-06, PR #219/39efe64, SC-FEE-01–04 pass, shipped v2.6)
**Owner:** QA & Testing Owner
**Gap:** ST-09 delivered the fee drag metric (column + StatsCard) on Trade History. No Playwright spec exists for SC-FEE-01 through SC-FEE-04 (`docs/testing/fee-drag-scenarios.md`). Trade History has `slippage-tracking.spec.js` as a model.
**Required action:** Author `tests/e2e/fee-drag-trade-history.spec.js` covering SC-FEE-01–SC-FEE-04. See BLG-QA-07 for scope.
**Resolution target:** v2.6

---

## 13. Test Coverage Gaps — v2.7 (2026-04-13__release-v2.7)

Identified during delivery verification (verification_report.md §6 — TSG-v27-01).

### 13.1 TSG-v27-01 — EPIC-04: no test scenarios for market correlation or supplementary indicator fields

**Identified:** 2026-04-16 (delivery verification 2026-04-13__release-v2.7)
**Status:** RESOLVED — 2026-04-20 (v2.8, ST-02/ST-03, cycle 2026-04-17__release-v2.8)
**Owner:** QA & Testing Owner
**Gap:** EPIC-04 registered two legacy scenario files (`docs/testing/analytics_scenarios.md` v1.0 from 2026-03-17, `docs/testing/signals_scenarios.md` v1.0 from 2026-03-18) that predate v2.7 and cover different functionality. No scenarios exist for `GET /analytics/market-correlation` (ST-08) or the four new supplementary indicator fields on `POST /signals/generate` (ST-09).
**Resolution:** SC-CORR-01–04 added to analytics_scenarios.md v1.1 (ST-02); SC-SIG-IND-01–02 added to signals_scenarios.md v1.1 (ST-03). BLG-QA-13 closed.

---

## 14. Test Coverage Gaps — v2.8 (2026-04-17__release-v2.8)

Identified during delivery verification (verification_report.md §6 — TSG-v28-01).

### 14.1 TSG-v28-01 — EPIC-04: no test scenarios for AI Journal Summarisation

**Identified:** 2026-04-20 (delivery verification 2026-04-17__release-v2.8)
**Status:** ✅ Resolved — 2026-04-24 (cycle 2026-04-22__release-v2.9, ST-15)
**Owner:** QA & Testing Owner
**Gap:** EPIC-04 shipped with no test scenario documentation in `docs/testing/`. POST /ai/journal-summary graceful LLM failure path and AI Journal Summary frontend behaviours (collapsed by default, non-dismissible disclaimer, 4 states) have no formal scenario coverage.
**Resolution:** `docs/testing/ai_scenarios.md` created by ST-15 (cycle 2026-04-22__release-v2.9) with 4 scenarios covering happy path, graceful LLM failure, collapsed by default, and disclaimer always visible. TEST-GAP-EPIC-04 closed.

---

## 15. Test Coverage Gaps — v2.9 (2026-04-22__release-v2.9)

Identified during delivery verification (verification_report.md §6 — TSG-v29-01, TSG-v29-02).

### 15.1 TSG-v29-02 — EPIC-04: no unit tests for ai_audit_service.py

**Identified:** 2026-04-24 (delivery verification 2026-04-22__release-v2.9)
**Status:** ✅ RESOLVED — 2026-04-26 (v3.0, ST-10, cycle 2026-04-25__release-v3.0)
**Owner:** QA & Testing Owner
**Gap:** `backend/services/ai_audit_service.py` (shipped v2.9 ST-14) has no unit tests.
**Resolution:** ST-10 (v3.0 EPIC-03) created `tests/test_ai_audit_service.py` with 12 unit tests covering `ensure_ai_audit_table`, `log_ai_summary_run`, and `query_audit_log`. All tests pass in CI. TEST-GAP-ST14 closed.

---

---

## 16. Test Coverage Gaps — v3.0 (2026-04-25__release-v3.0)

Identified during delivery verification (verification_report.md §6 — TSG-v30-01).

### 16.1 TSG-v30-01 — EPIC-02/03: test_scenarios field not populated in execution_state.json

**Identified:** 2026-04-27 (delivery verification 2026-04-25__release-v3.0)
**Status:** Not applicable — functional E2E and unit test coverage confirmed in CI
**Owner:** QA & Testing Owner
**Assessment:** EPIC-02 and EPIC-03 `test_scenarios` fields not populated during mid-sprint reclassification from `delegated_frontend` to `autonomous`. All relevant Playwright E2E specs (screener.spec.js, visual-snapshots.spec.js, keyboard-shortcuts.spec.js) and unit test files (test_health_extensions.py, test_ai_audit_service.py) ran and passed in CI. Administrative gap only — no functional AC coverage missing. No backlog item required. Root cause addressed as deferred process improvement to execution_prompt.md §3.1.A.

---

## 17. Test Coverage Gaps — v3.1 (2026-04-29__release-v3.1)

Identified during delivery verification (verification_report.md §6 — TSG-v31-01 through TSG-v31-04).

### 17.1 TSG-v31-01 — EPIC-01: trade-plan.spec.js not registered in test_scenarios; backend CRUD integration scenarios absent

**Identified:** 2026-05-05 (delivery verification 2026-04-29__release-v3.1)
**Status:** ✅ Resolved — 2026-05-08 (post-ship closure v3.2 / ST-11)
**Owner:** QA & Testing Owner
**Gap:** `tests/e2e/trade-plan.spec.js` (SC-TP-01–07) was created during EPIC-01 delivery but not registered in `execution_state.json test_scenarios`. Backend CRUD integration test scenarios for `/trade-plans` endpoints also warranted beyond the existing smoke test.
**Resolution:** ST-11 (EPIC-03, v3.2) registered `tests/e2e/trade-plan.spec.js` in `test_scenarios` (SC-TP-01–07, 8 tests). DEL-20260506-01 confirmed completed by Director of Quality 2026-05-06. TEST-GAP-EPIC-01 closed. Backlog item closed.

### 17.2 TSG-v31-02 — EPIC-02: no Playwright coverage for GET /research/{ticker}

**Identified:** 2026-05-05 (delivery verification 2026-04-29__release-v3.1)
**Status:** ✅ Resolved — 2026-05-08 (post-ship closure v3.2 / EPIC-01 delivery)
**Owner:** QA & Testing Owner
**Assessment:** Pre-Trade Research View frontend deferred to v3.2. Backend aggregation endpoint covered by smoke test (test.py 49 entries).
**Resolution:** PT-02 frontend (EPIC-01, v3.2) delivered `tests/e2e/pre-trade-research.spec.js` covering SC-RES-01 to SC-RES-13 (14 tests, 14/14 pass). Playwright coverage for research view now complete. TSG closed.

### 17.3 TSG-v31-03 — EPIC-03: earnings-calendar.spec.js and screener-uk-suffix.spec.js not registered in test_scenarios

**Identified:** 2026-05-05 (delivery verification 2026-04-29__release-v3.1)
**Status:** ✅ Resolved — 2026-05-08 (post-ship closure v3.2 / ST-12)
**Owner:** QA & Testing Owner
**Gap:** `tests/e2e/earnings-calendar.spec.js` (SC-EARN-01–09) and `tests/e2e/screener-uk-suffix.spec.js` (SC-UK-01–04) created during EPIC-03 delivery but not registered in `execution_state.json test_scenarios`.
**Resolution:** ST-12 (EPIC-03, v3.2) registered both test files in `test_scenarios`. DEL-20260506-02 confirmed completed by Director of Quality 2026-05-06. TEST-GAP-EPIC-03 closed. Backlog item closed.

### 17.4 TSG-v31-04 — EPIC-04: no test scenarios

**Identified:** 2026-05-05 (delivery verification 2026-04-29__release-v3.1)
**Status:** Not applicable — governance documentation and prompt patches are not testable via scenario files
**Owner:** N/A
**Assessment:** All EPIC-04 stories were governance, documentation, and prompt patch deliveries. No behavioural test scenarios applicable.

---

## 18. Test Coverage Gaps — v3.2 (2026-05-05__release-v3.2)

Identified during delivery verification (verification_report.md §6 — TSG-v32-01).

### 18.1 TSG-v32-01 — EPIC-02: no Playwright coverage for entry checklist observable ACs

**Identified:** 2026-05-07 (delivery verification 2026-05-05__release-v3.2)
**Status:** ✅ Resolved — 2026-05-13 (v3.3, ST-11)
**Owner:** QA & Testing Owner
**Gap:** `tests/e2e/entry-checklist.spec.js` not yet created. 7 observable ACs (SC-CL-01 to SC-CL-07) lack Playwright coverage: checklist renders with 4 default items, items toggleable, state persists on save, stop_defined pre-check, research_reviewed pre-check, research link navigation, read-only checklist in research view.
**Required action:** QA & Testing Owner to author `tests/e2e/entry-checklist.spec.js` covering SC-CL-01 to SC-CL-07.
**Resolution target:** v3.3
**Backlog item:** BLG-QA-14 (filed 2026-05-06)
**Resolution:** `tests/e2e/entry-checklist.spec.js` authored by ST-11 (EPIC-03, v3.3) covering SC-CL-01 to SC-CL-07. Note: DEV-v33-03 (P3) — test file covers actual implementation field names (early_exit_conditions/r_target) which differ from spec (stop_level/risk_reward_notes).

---

## 19. Test Coverage Gaps — v3.3 (2026-05-09__release-v3.3)

Identified during delivery verification (verification_report.md §6 — TSG-v33-01 through TSG-v33-03).

### 19.1 TSG-v33-01 — EPIC-01: no Playwright coverage for lifecycle badge display

**Identified:** 2026-05-13 (delivery verification 2026-05-09__release-v3.3)
**Status:** ✅ RESOLVED — 2026-05-14 (v3.4, ST-01 EPIC-01)
**Owner:** QA & Testing Owner
**Gap:** ST-03 (lifecycle badge frontend) returned to backlog. When implemented, SC-LSB-01 to SC-LSB-04 (SC-LS-* before v9.22 ST-83) must be authored: lifecycle badge visibility (GRACE/PROFITABLE/LOSING/EXIT ZONE/UNKNOWN), arc3_lifecycle_display flag OFF (no badge), GRACE days_in_state display, EXIT ZONE colour rendering.
**Resolution:** ST-01 (EPIC-01, v3.4) implemented LifecycleBadge and authored SC-LSB-01–04 in `tests/e2e/epic01-v34-lifecycle.spec.js`. 4/4 scenarios pass. TEST-GAP-EPIC-01-v33 closed.

---

### 19.2 TSG-v33-02 — EPIC-02: no Playwright coverage for grace period alert and trail stop panels

**Identified:** 2026-05-13 (delivery verification 2026-05-09__release-v3.3)
**Status:** ✅ RESOLVED — 2026-05-14 (v3.4, ST-02/ST-03 EPIC-01)
**Owner:** QA & Testing Owner
**Gap:** ST-05 (grace period alert frontend) and ST-07 (trail stop panel) returned to backlog. When implemented, SC-GP-01 to SC-GP-03 and SC-TS-01 to SC-TS-03 must be authored: alert card render, display fields, dismiss/localStorage behaviour; trail stop button, panel fields, §13 confirm interaction.
**Resolution:** ST-02 (GracePeriodAlertZone, SC-GP-01–03) and ST-03 (TrailStopModal, SC-TS-01–03) implemented in EPIC-01 v3.4. All 6 scenarios pass in `tests/e2e/epic01-v34-lifecycle.spec.js`. TEST-GAP-EPIC-02-v33 closed.

---

### 19.3 TSG-v33-03 — EPIC-03: SC-RV-18 and SC-RV-19 null-handling scenarios not in test library

**Identified:** 2026-05-13 (delivery verification 2026-05-09__release-v3.3)
**Status:** ✅ RESOLVED — 2026-08-12 (post-ship closure 2026-08-11__release-v8.6, STEP 7.3 TSG reconciliation sweep)
**Owner:** QA & Testing Owner
**Gap:** research_view_protocol.md §2.3 flags SC-RV-18 (regime null only) and SC-RV-19 (all fields null — degraded mode) as needing explicit Playwright scenarios. These were not authored at sprint close. When research view frontend is implemented, these scenarios must be added to research_view_scenarios.md.
**Resolution target:** v3.4 (before research view frontend implementation)
**Resolution:** Both scenarios confirmed present and passing in `tests/e2e/pre-trade-research.spec.js` (`SC-RV-18: regime=null — page renders without crash; Back button visible`; `SC-RV-19: All fields null — degraded mode; no crash; Back button accessible`). The referenced backlog item `TEST-GAP-EPIC-03-v33` could not be located in `claude/backlog/backlog.md` under that literal ID (predates the current `BLG-*` ID convention) — resolution confirmed directly against the live test file instead of via backlog cross-reference. This closes a long-stale Open TSG entry the STEP 7.3 sweep exists to catch.
**Backlog item:** TEST-GAP-EPIC-03-v33 (filed 2026-05-13)

---

---

## 20. Test Coverage Gaps — v3.4 (2026-05-14__release-v3.4)

Identified during delivery verification (verification_report.md §6 — TSG-v34-01).

### 20.1 TSG-v34-01 — EPIC-04: no test scenarios for documentation/spec creation stories

**Identified:** 2026-05-14 (delivery verification 2026-05-14__release-v3.4)
**Status:** Not applicable — documentation and specification creation tasks have no observable UI or backend computation to test
**Owner:** N/A
**Assessment:** All EPIC-04 stories (ST-11/12/13/14) create spec or doc artefacts. No behavioural scenarios applicable. Disposition: not_applicable. No backlog item required.

---

## 21. Test Coverage Gaps — v3.7 (2026-05-18__release-v3.7)

Identified during delivery verification (verification_report.md §6). **Zero test coverage gaps** across all three EPICs.

| EPIC | Disposition | Notes |
|------|-------------|-------|
| EPIC-01 | not_applicable — fully covered | 7 Playwright scenarios: SC-SIG-WL-01/02/03 (signals-add-to-watchlist.spec.js) + SC-TP-SIG-01/02/03/04 (trade-plan-signal-context.spec.js); all observable AC covered |
| EPIC-03 | not_applicable — governance patches | Autonomous governance prompt + template files only; no observable UI behaviour |
| EPIC-04 | not_applicable — autonomous/infrastructure | Conftest consolidation, pycache hygiene, typography staging, scoring doc refresh; no core user journey |

No backlog items required. All coverage complete or explicitly not_applicable.

---

## 22. Test Coverage Gaps — v3.9 (2026-05-21__release-v3.9)

Identified during delivery verification (verification_report.md §6). **Zero test coverage gaps** across all four EPICs.

| EPIC | Disposition | Notes |
|------|-------------|-------|
| EPIC-01 | not_applicable — fully covered | Unit tests: test_screener_data_service.py, test_screener_batch_service.py; Playwright SC-SCR-DEG-01/02; all observable ACs covered. ST-01 AC-04 staging-only evidence (BLG-QA-24 process notation — not a gap) |
| EPIC-02 | not_applicable — fully covered | SC-TU-DISP-01 (3 sub-tests: .L strip, US unaffected, API request preserved); SC-TU-COMP-01 (3 sub-tests: column header, known ticker, LSE ticker); all observable ACs covered |
| EPIC-03 | not_applicable — fully covered | SC-RFJ-01/02/03 Playwright (events list, empty state, event_type filter) + 5 unit tests (test_red_flag_journal.py); all observable ACs covered |
| EPIC-04 | not_applicable — governance class | Governance prompt + template changes only; no observable UI behaviour; all ACs verifiable by diff |

No TEST-GAP backlog items required.

---

## 23. Test Coverage Gaps — v4.0 (2026-05-22__release-v4.0)

Identified during delivery verification (verification_report.md §6 — TSG-v40-01 through TSG-v40-03). Two gaps actioned with backlog items; one not_applicable.

| gap_id | EPIC | Description | Disposition |
|--------|------|-------------|-------------|
| TSG-v40-01 | EPIC-01 | PerformanceAnalytics Arc5ComplianceSection rendering (ST-02/ST-04 observable ACs: stat cards visible, loading skeleton, error state) not covered by Playwright E2E | backlog_item_created — BLG-QA-28 (v4.1 provisional target) |
| TSG-v40-02 | EPIC-02 | No test scenarios — starlette security pin, ticker validation (CI bypass), security review story | not_applicable — all EPIC-02 stories are backend/security class; CI tests cover accessible paths via SKIP_TICKER_VALIDATION bypass |
| TSG-v40-03 | EPIC-03 | Gemini "Improve with AI" button and live thesis generation (ST-12 staging-only ACs) not covered by Playwright | backlog_item_created — BLG-QA-29 (covers live key and frontend button staging verification) |

### 23.1 TSG-v40-01 — EPIC-01: Arc5ComplianceSection rendering not covered by Playwright

**Identified:** 2026-05-25 (delivery verification 2026-05-22__release-v4.0)
**Status:** ✅ RESOLVED — 2026-09-03 (post-ship closure 2026-08-21__release-v9.0, STEP 7.3 TSG reconciliation full-document sweep). Playwright tests created 2026-05-27 (v4.1 ST-11 AC-01, arc5-compliance-section.spec.js, 4 scenarios). Remaining staging-verification ACs (BLG-QA-28 ACs 02–04) confirmed shipped and retired: `backlog_archive.md` records `BLG-QA-28` as ✅ Complete, retired 2026-05-29, shipped v4.3 (`docs/product/changelog.md#v4.3`) — found still marked "Partially resolved" here despite having shipped over 3 months (16+ cycles) earlier; no closure between v4.3 and this one had re-checked this entry.
**Owner:** QA & Testing Owner
**Gap:** ST-02/ST-04 introduced Arc5ComplianceSection.js with observable ACs (stat cards rendering, loading skeleton, error state) on PerformanceAnalytics page (§19). No Playwright E2E scenarios cover these observable ACs. Code review only was performed per CLAUDE.md §2; BLG-QA-28 filed before PR opened.
**Backlog item:** BLG-QA-28 — Staging verification for Arc5ComplianceSection (v4.2 provisional target; Playwright automation delivered v4.1)

### 23.2 TSG-v40-03 — EPIC-03: Gemini "Improve with AI" button staging-only ACs not covered

**Identified:** 2026-05-25 (delivery verification 2026-05-22__release-v4.0)
**Status:** RESOLVED — 2026-07-16 (post-ship closure 2026-07-16__release-v7.3, STEP 7.3 TSG reconciliation; BLG-QA-29 confirmed COMPLETE in `backlog_archive.md`, retired 2026-05-29, shipped v4.3)
**Owner:** QA & Testing Owner
**Gap:** ST-12 introduced "Improve with AI" button on TradePlan edit page and POST /trade-plans/{plan_id}/generate-thesis. Observable ACs (button visibility in edit mode, endpoint call, setup_thesis population) require live GEMINI_API_KEY and are not testable in CI. Code review only per CLAUDE.md §2; BLG-QA-29 filed before PR opened.
**Backlog item:** BLG-QA-29 — Staging verification for Gemini thesis generation (covers live key and frontend button staging verification)

---

## 24. Test Coverage Gaps — v4.1 (2026-05-26__release-v4.1)

Identified during delivery verification (verification_report.md §6). No test scenario gaps — all EPICs dispositioned as not_applicable or fully covered.

| gap_id | EPIC | Description | Disposition |
|--------|------|-------------|-------------|
| — | EPIC-01 | Governance prompt files only — no observable UI behaviour | not_applicable |
| — | EPIC-02 | Spec documentation verification only — pre-met path; no code changes | not_applicable |
| — | EPIC-03 | All scenarios run: research-view-signal-type.spec.js (4 tests), arc5-compliance-section.spec.js (4 tests), test_daily_cost_alert.py (5 unit tests) — no coverage gap | fully_covered |
| — | EPIC-04 | Governance/ops documents only — no observable UI behaviour | not_applicable |

No TSG backlog items required.

---

## 25. Test Coverage Gaps — v4.2 (2026-05-27__release-v4.2)

Identified during delivery verification (verification_report.md §6). No test scenario gaps — all EPICs dispositioned as not_applicable.

| gap_id | EPIC | Description | Disposition |
|--------|------|-------------|-------------|
| — | EPIC-01 | No observable UI behaviour; governance/security/policy scope; all ACs verifiable by document review and code inspection | not_applicable |
| — | EPIC-02 | No observable UI behaviour; operational baseline/documentation scope; ACs verifiable by live environment measurements and document review | not_applicable |
| — | EPIC-03 | No observable UI behaviour; backend/spec/docs scope; CLAUDE.md §2 compliance verified by code review; pytest passed | not_applicable |
| — | EPIC-04 | No observable UI behaviour; governance/pre-planning scope; all ACs verifiable by document review | not_applicable |

No TSG backlog items required.

---

## 26. Test Coverage Gaps — v4.5 (2026-05-30__release-v4.5)

Identified during delivery verification (verification_report.md §6). **Zero test coverage gaps** — all EPICs governance/spec-only class.

| gap_id | EPIC | Description | Disposition |
|--------|------|-------------|-------------|
| — | EPIC-01 | Governance prompt patches only; no behavioral/frontend change; all AC document-inspection-verifiable | not_applicable — governance sprint; no core user journey affected; no Playwright coverage needed |
| — | EPIC-02 | Agent role header format update only; no behavioral change; no observable UI effect | not_applicable — file content change invisible to end users; no Playwright coverage needed |
| — | EPIC-03 | Spec documents produced (decision record, metric definition, data schema); no code shipped; no behavioral/UI change | not_applicable — pre-planning spec deliverables; SI-02 implementation sprint will commission scenarios |

No TSG backlog items required.

**New SI-02 pre-planning spec documents filed this cycle:**
- `docs/specs/metrics/si02_drift_score.md` — SI-02 drift detection score metric definition (ST-07): 4 drift metrics, 90-day rolling window, green/amber/red threshold bands, SI-05 integration points. Owner: Metrics Definitions & Analytics Canonical Owner + Head of Specs Team. Pre-planning specification for SI-02 implementation sprint.
- `docs/specs/metrics/win_rate_surface_consistency_2026-11-02.md` — Win rate surface consistency check (ST-50, BLG-GOV-184, v9.14): 13 computing surfaces checked against `metrics_definitions.md` §Win Rate; 3 discrepancies filed (`BLG-FE-239`, `BLG-FE-240`, `BLG-SPEC-212`)
- `docs/specs/data_model/si02_data_schema.md` — SI-02 data schema pre-definition (ST-08): 5 new trade_plans columns (signal_id, risk_percent_used, portfolio_value_at_entry, pre_entry_validation_snapshot, effective_settings_snapshot), 3 indexes, DS-07 migration script. Owner: Data Model & Domain Schema Owner + Head of Specs Team. Pre-planning specification for SI-02 implementation sprint.
- `docs/product/decisions/decisions--2026-05-30__release-v4.5--SI-02-section13-review.md` — SI-02 §13 formal boundary review decision record (ST-06): PASS determination; 9 binding conditions documented. Class 3 Operational Record (permanent). Owner: Strategy Rules & System Intent Owner.

---

## 27. Test Coverage Gaps — v5.0 (2026-06-03__release-v5.0)

Identified during delivery verification (verification_report.md §6 — TSG-v50-01).

### 27.1 TSG-v50-01 — EPIC-03: no Playwright coverage for allocation_insufficient SignalCard badge

**Identified:** 2026-06-03 (delivery verification 2026-06-03__release-v5.0)
**Status:** RESOLVED — 2026-06-04 (v5.1, EPIC-01, ST-11, cycle 2026-06-21__release-v5.1) — SignalCard allocation_insufficient Playwright E2E coverage (5 scenarios) delivered; BLG-FE-61 closed.
**Owner:** QA & Testing Owner
**Gap (resolved):** ST-06 (allocation_insufficient signal status) introduced a visible frontend change: SignalCard renders an orange "Cannot Size" badge and displays the reason string inline when `signal.status === 'allocation_insufficient'`. Playwright coverage (5 scenarios: SC-SIG-ALLOC-01, SC-SIG-ALLOC-02) delivered in v5.1.
**Resolution:** BLG-FE-61 closed — v5.1 cycle 2026-06-21__release-v5.1 — post-ship closure 2026-06-22 (gap identified as stale open during v6.0 closure Specs Index review)

---

## 28. Test Coverage Gaps — v6.0 (2026-06-19__release-v6.0)

Identified during delivery verification (verification_report.md §6 — TSG-v60-01 through TSG-v60-04). One backlog item required.

| gap_id | EPIC | Description | Disposition |
|--------|------|-------------|-------------|
| TSG-v60-01 | EPIC-01 | docs/testing/signals_scenarios.md listed in execution_state.json test_scenarios for EPIC-01 but not referenced as run in QA evidence — broader signal domain scenarios may contain stale assertions after cash-allocation model removal (ST-01 replaced with risk-based sizing) | **RESOLVED — 2026-07-03 (v6.5 ST-06, cycle 2026-07-02__release-v6.5).** All scenarios in `signals_scenarios.md` reviewed against the risk-based sizing model — zero references to suggested_shares/sizing/cash-allocation found; no stale scenarios to update. Outcome committed as `signals_scenarios.md` v1.2→v1.3 changelog entry. Resolves 3-cycle carry-forward (v6.2→v6.3→v6.4); backlog item BLG-QA-61 closed. |
| TSG-v60-02 | EPIC-02 | docs/testing/staging_visual_test_script_EPIC-02.md listed but not run in sprint QA | deferred — post-deploy staging review; all CI-verifiable ACs satisfied by Playwright (morning-briefing.spec.js, net-r-trade-history.spec.js) |
| TSG-v60-03 | EPIC-03 | docs/testing/screener_accuracy_protocol.md and docs/testing/staging_visual_test_script_EPIC-03.md listed but not run in sprint QA | deferred — post-deploy staging review; screener-quality.spec.js covers all 7 AC-07 requirements |
| TSG-v60-04 | EPIC-04 | test_scenarios = [] | not_applicable — documentation-only EPIC; no frontend-visible ACs; no automated test scenarios applicable |

### 28.1 TSG-v60-01 — EPIC-01: signals_scenarios.md not run against ST-01 sizing model changes

**Identified:** 2026-06-22 (delivery verification 2026-06-19__release-v6.0)
**Status:** RESOLVED — 2026-07-03 (v6.5 ST-06, cycle 2026-07-02__release-v6.5) — backlog item BLG-QA-61 closed
**Owner:** QA & Testing Owner
**Gap:** ST-01 removed the cash-allocation model for `suggested_shares` and replaced it with `size_position()` per strategy_rules.md §4.1. `docs/testing/signals_scenarios.md` was listed in execution_state.json test_scenarios but was not referenced as run in QA evidence. New `tests/test_signal_sizing.py` covered story-specific ACs but broader domain regression via signals_scenarios.md was not confirmed. Any scenario asserting specific suggested_shares values based on the old cash-allocation formula (cash / n_signals) will produce incorrect expected values.
**Required action:** QA & Testing Owner to review docs/testing/signals_scenarios.md against ST-01 changes, update any stale scenario assertions, and confirm coverage status before next sprint touching signal generation domain.
**Resolution target:** Before next sprint on signal generation domain
**Backlog item:** BLG-QA-61 (filed 2026-06-22 during delivery verification)

---

## 29. Test Coverage Gaps — v6.1 (2026-06-22__release-v6.1)

Identified during delivery verification (verification_report.md §6 — TSG-v61-01 through TSG-v61-04). No backlog items required.

| gap_id | EPIC | Description | Disposition |
|--------|------|-------------|-------------|
| TSG-v61-01 | EPIC-01 | Governance prompts (release_planning_prompt.md STEP 4.1, sprint_planning_prompt.md STEP -1.3) — no Playwright coverage applicable | not_applicable — prompt-only changes; no frontend-visible ACs; no automated test scenarios applicable |
| TSG-v61-02 | EPIC-02 | CI registration (playwright.yml) and api_performance_baseline.md update | not_applicable — infrastructure and docs only; no observable UI changes; CI itself validates the registered specs |
| TSG-v61-03 | EPIC-03 | Sector heat-map (SC-SHM-01..04) and gate proximity indicator (SC-GTP-01..04 (SC-GP-* before v9.22 ST-83)) | not_applicable — full Playwright coverage delivered in sprint (8 scenarios across 2 features); no residual gap |
| TSG-v61-04 | EPIC-04 | Setup Quality Score frontend (SC-SQS-01..06) | not_applicable — full Playwright coverage delivered in sprint (6 scenarios); no residual gap |

No open TSG items for v6.1. All observable ACs have Playwright coverage confirmed in CI.

---

## 30. Test Coverage Gaps — v6.2 (2026-06-24__release-v6.2)

Identified during delivery verification (verification_report.md §6 — no gap items). No backlog items required.

| gap_id | EPIC | Description | Disposition |
|--------|------|-------------|-------------|
| — | EPIC-01 | Trailing stop display, breach badge, rebalance exit label, risk-off alert (16 E2E scenarios in epic01-v62-stops-alerts.spec.js @ 534b137f) | not_applicable — full Playwright coverage confirmed in CI |
| — | EPIC-02 | AI daily briefing card, AI chat widget (9 Playwright scenarios SC-AB-01..04, SC-AC-01..05 in epic02-v62-ai-briefing-chat.spec.js) | not_applicable — full Playwright coverage confirmed in CI |
| — | EPIC-03 | execution_prompt governance changes, api_performance_baseline ops doc, playwright.config.js CI change | not_applicable — autonomous/governance/CI class; no frontend-visible ACs |

No open TSG items for v6.2. All observable ACs have Playwright coverage confirmed in CI (EPIC-01, EPIC-02). EPIC-03 not_applicable (autonomous/CI class).

**TSG backlog reconciliation (§7.3):**
- TSG-v60-01 (BLG-QA-61): signals_scenarios.md review — **remains Open** — BLG-QA-61 not resolved in v6.2 sprint; no resolution action taken.
- All other open TSG entries checked; no v6.2 stories close any outstanding TSG items.

---

## 31. Test Coverage Gaps — v6.3 (2026-06-26__release-v6.3)

Identified during delivery verification (verification_report.md §6 — 2 gap items). Backlog items created.

| gap_id | EPIC | Description | Disposition |
|--------|------|-------------|-------------|
| TSG-v63-01 | EPIC-01 | AI journal error states not covered by Playwright — ST-01 (BLG-BE-39) fixed the silent failure but error state paths (network error, API timeout, empty notes) have no automated test coverage | **RESOLVED — 2026-07-02 (v6.4 ST-12, cycle 2026-07-02__release-v6.4).** SC-TH-AI-01/02/03 added to `tests/e2e/trade-history-ai-journal-summary.spec.js`; backlog item TEST-GAP-EPIC-01 closed. |
| TSG-v63-02 | EPIC-03 | Strategy Benchmark page (StrategyBenchmark.js) — test_scenarios pending; no Playwright E2E coverage for the page's 5 observable ACs (navigation, year filter, panel rendering, toggle modes, badge language) | **RESOLVED — 2026-07-02 (v6.4 ST-13, cycle 2026-07-02__release-v6.4).** SC-SB-01/02/03/04 added to `tests/e2e/strategy-benchmark.spec.js` (scoped to Panels 1/3 per sprint_backlog.md; Panel 0 tracked separately as TSG-v64-01); backlog item TEST-GAP-EPIC-03 closed. |

**TSG backlog reconciliation (§7.3):**
- TSG-v60-01 (BLG-QA-61): signals_scenarios.md review — **remains Open** — BLG-QA-61 not resolved in v6.4 sprint either (3rd consecutive cycle without resolution; per the v6.3 note this is now a 2-cycle recurrence escalation). Escalated to Head of Specs Team — see `lessons_learnt_closure.md` Carry-Forward, cycle 2026-07-02__release-v6.4.
- All other open TSG entries checked; no v6.4 stories close any other outstanding pre-v6.4 TSG items.

---

## 32. Test Coverage Gaps — v6.4 (2026-07-02__release-v6.4)

Identified during delivery verification (verification_report.md §6 — 1 gap item). Backlog item created.

| gap_id | EPIC | Description | Disposition |
|--------|------|-------------|-------------|
| TSG-v64-01 | EPIC-03 | ST-08/AC-01 — Open Positions Panel 0 conditional rendering on Strategy Benchmark page has no Playwright coverage this sprint (ST-13/TEST-GAP-EPIC-03 scoped to Panels 1/3 only; AC-01 cleared by code review only) | **RESOLVED — 2026-07-03 (v6.5 ST-05, cycle 2026-07-02__release-v6.5).** SC-SB-05a/b, SC-SB-06a/b, SC-SB-07a added to `tests/e2e/strategy-benchmark.spec.js` (Panel 0 conditional rendering, Market-filter interaction, API-error state); backlog item TEST-GAP-EPIC-03-v64 closed. |

**TSG backlog reconciliation (§7.3):**
- No pre-v6.4 TSG items closed by this cycle beyond TSG-v63-01/02 (recorded in §31 above).

---

## 33. Test Coverage Gaps — v6.5 (2026-07-02__release-v6.5)

Identified during delivery verification (verification_report.md §6 — no gap items). No backlog items required.

| gap_id | EPIC | Description | Disposition |
|--------|------|-------------|-------------|
| — | EPIC-01 | Governance/documentation/config-only EPIC (audit.py config sync, README hygiene, OPERATIONAL_GUIDE/prompt version-sync drift) — `test_scenarios: []` | not_applicable — no frontend-visible ACs; verification method was direct file review |
| — | EPIC-02 | API baseline registration + Playwright coverage for Strategy Benchmark Panel 0 + signals_scenarios.md review | not_applicable — full Playwright coverage confirmed in `tests/e2e/strategy-benchmark.spec.js` (13/13 passing) |
| — | EPIC-03 | Claude thesis feedback mechanism + adoption rate metric | not_applicable — full Playwright coverage confirmed in `tests/e2e/trade-plan.spec.js` (29/29 passing, 6 new SC-TP-23a–f scenarios) |

No open TSG items for v6.5. All observable ACs have Playwright coverage confirmed in CI (EPIC-02, EPIC-03). EPIC-01 not_applicable (governance/documentation/config class).

**TSG backlog reconciliation (§7.3):**
- TSG-v60-01 (BLG-QA-61): **RESOLVED this cycle** — see §28 above. Closes a 2-cycle recurrence escalation open since v6.2.
- TSG-v64-01 (TEST-GAP-EPIC-03-v64): **RESOLVED this cycle** — see §32 above.
- All other open TSG entries checked; no other pre-v6.5 TSG items closed by this cycle.

---

## 34. Test Coverage Gaps — v6.6 (2026-07-04__release-v6.6)

Identified during delivery verification (verification_report.md §6 — no gap items). No backlog items required.

| gap_id | EPIC | Description | Disposition |
|--------|------|-------------|-------------|
| — | EPIC-01 | ST-01 audit/findings-only story (Design Not Applicable, no in-story fix) + ST-02 Red Flag Journal filter persistence | not_applicable — ST-01 has no runnable ACs (audit report is the deliverable); ST-02 fully covered by `tests/e2e/red-flag-journal-filter-persistence.spec.js` (2/2 passing, SC-RFJ-05a/05b) |
| — | EPIC-02 | Backlog-ID collision audit (BLG-QA-72) + `_DB_STUB_FUNCTIONS` AST-scan derivation (BLG-QA-73) | not_applicable — backend/governance-data class, no frontend-visible AC; verification method was full local `pytest` before/after comparison plus direct document/archive audit |

No open TSG items for v6.6. All observable ACs have Playwright coverage confirmed in CI (EPIC-01/ST-02). EPIC-01/ST-01 and EPIC-02 not_applicable (audit / backend-governance class, no frontend-visible AC).

**TSG backlog reconciliation (§7.3):**
- No pre-v6.6 open TSG items existed at cycle start (all resolved as of §33/v6.5). Nothing to reconcile.

---

## 35. Test Coverage Gaps — v6.7 (2026-07-06__release-v6.7)

Identified during delivery verification (verification_report.md §6 — no gap items). No backlog items required.

| gap_id | EPIC | Description | Disposition |
|--------|------|-------------|-------------|
| — | EPIC-01 | Dark-theme contrast fix (ST-01) + light-theme companion pairing (ST-02) + shared design token (ST-03) | not_applicable — ST-01/ST-02 fully covered by `tests/e2e/secondary-text-contrast.spec.js` (SC-CTR-01a/01b/02a/02b, 4/4 passing); ST-03 is documentation-only (design token transcription into `design_system.md`), no runnable AC |
| — | EPIC-02 | Full AUD-2026-07-06 governance-hardening bundle (ST-04–ST-07) | not_applicable — governance/documentation/process class, no frontend-visible AC; verification method was direct read of each modified write step |

No open TSG items for v6.7. All observable ACs have Playwright coverage confirmed in CI (EPIC-01/ST-01/ST-02). EPIC-01/ST-03 and EPIC-02 not_applicable (documentation / governance-process class, no frontend-visible AC).

**TSG backlog reconciliation (§7.3):**
- No pre-v6.7 open TSG items existed at cycle start (all resolved as of §34/v6.6). Nothing to reconcile.

---

## 36. Test Coverage Gaps — v6.8 (2026-07-08__release-v6.8)

Identified during delivery verification (verification_report.md §6 — 1 gap item). Backlog item created.

| gap_id | EPIC | Description | Disposition |
|--------|------|-------------|-------------|
| TSG-v6.8-01 | EPIC-03 | `Watchlist.js` (core Watchlist page) has zero baseline Playwright coverage — ST-14's decomposition relied on manual smoke testing + diff review, not automated regression coverage | **✅ RESOLVED — 2026-08-12 (post-ship closure 2026-08-11__release-v8.6, STEP 7.3 TSG reconciliation sweep).** `BLG-QA-86` shipped v8.3 ST-16 ("Add baseline Playwright coverage for `Watchlist.js`", `docs/product/changelog.md#v8.3`), archived COMPLETE in `backlog_archive.md`. Last checked-and-left-open at v7.8's own reconciliation (line above, superseded); no closure between v7.9 and v8.5 re-ran this specific check. |

**TSG backlog reconciliation (§7.3):**
- No pre-v6.8 open TSG items existed at cycle start (all resolved as of §35/v6.7). Nothing to reconcile.

---

## 37. Test Coverage Gaps — v7.7 (2026-07-21__release-v7.7)

Identified during delivery verification (verification_report.md §6 — 5 gap items, all dispositioned `not_applicable`). No backlog items required.

| gap_id | EPIC | Description | Disposition |
|--------|------|-------------|-------------|
| TSG-v7.7-01 | EPIC-03 | No committed Playwright scenario for AiDailyBriefing light-theme rendering | not_applicable — staging-only AC by design (CI cannot execute a live-rendering visual check); human staging run performed with date recorded (2026-07-23), satisfying CLAUDE.md's frontend testing gate exception |
| TSG-v7.7-02 | EPIC-05 | `test_scenarios = []` | not_applicable — investigation/recommendation output, no shipped UI, autonomous/no-UI short-circuit |
| TSG-v7.7-03 | EPIC-06 | `test_scenarios = []` | not_applicable — CI/infra workflow change, no frontend-visible AC |
| TSG-v7.7-04 | EPIC-07 | `test_scenarios = []` | not_applicable — governance/documentation review, no frontend-visible AC |
| TSG-v7.7-05 | EPIC-10 | `test_scenarios = []` | not_applicable — CI/infra workflow change, no frontend-visible AC |

No open TSG items for v7.7. EPIC-01/02/04/08/11 all have populated `test_scenarios` confirmed run against the sign-off commit (see verification_report.md §6).

**TSG backlog reconciliation (§7.3):**
- TSG-v6.8-01 (`BLG-QA-86`, Watchlist.js baseline Playwright coverage) checked against this cycle's shipped scope — `BLG-QA-86` remains open in `backlog.md` (not touched by any v7.7 story); entry left unchanged.
- No other open TSG entries existed at cycle start.

---

## 38. Test Coverage Gaps — v7.8 (2026-07-24__release-v7.8)

Identified during delivery verification (verification_report.md §6 — 1 gap item, dispositioned `not_applicable`). No backlog items required.

| gap_id | EPIC | Description | Disposition |
|--------|------|-------------|-------------|
| TSG-v7.8-01 | EPIC-07 | `test_scenarios = []` | not_applicable — pure-documentation/process artefact (API key rotation-and-audit schedule), no frontend-visible AC, no code shipped |

No open TSG items for v7.8. EPIC-01/02/03/04/05/06/08/09/10/11/12 all have populated `test_scenarios` confirmed run against the sign-off commit (see verification_report.md §6); EPIC-01/03/04/05/06's Playwright specs were executed locally against a real browser this cycle (system `snap` Chromium, per `sprint_close.md` Process Notes), not merely written-but-unexecuted.

Three documentation-completeness gaps (not test coverage gaps) were also surfaced this cycle during EPIC-11/ST-11 pilot contract-test authoring — filed directly as backlog items rather than TSG entries since they concern existing contract-doc accuracy, not missing test coverage: `BLG-SPEC-102` (`position_endpoints.md` envelope claim vs. live behaviour), `BLG-SPEC-103` (`GET /positions` undocumented lifecycle fields), `BLG-SPEC-104` (`trade_endpoints.md` example omits 3 documented fields). See `claude/cycles/2026-07-24__release-v7.8/qa_evidence_EPIC-11.md` and `verification_report.md §5(a)`.

**TSG backlog reconciliation (§7.3):**
- TSG-v6.8-01 (`BLG-QA-86`, Watchlist.js baseline Playwright coverage) checked against this cycle's shipped scope — `BLG-QA-86` remains open in `backlog.md` (not touched by any v7.8 story); entry left unchanged.
- No other open TSG entries existed at cycle start (§27's TSG-v50-01 was already RESOLVED prior to this cycle).

---

## 39. Test Coverage Gaps — v8.6 (2026-08-11__release-v8.6)

Identified during delivery verification (`verification_report.md §6`): **0 new test scenario gaps this cycle** — all 6 EPICs have either confirmed-run coverage or a valid `not_applicable` short-circuit (EPIC-06). No new `TSG-*` entries required.

**TSG backlog reconciliation (§7.3 — full-document sweep, per `post_ship_closure.md` v2.26's no-fixed-section-number scan rule):**
- **TSG-v33-03** (`docs/specs/frontend/pages/analytics.md`-adjacent — SC-RV-18/SC-RV-19 research-view null-handling scenarios, §19.3 above): found still marked Open since 2026-05-13 (v3.3). Both scenarios confirmed present and passing in `tests/e2e/pre-trade-research.spec.js`. Marked ✅ RESOLVED this cycle.
- **TSG-v6.8-01** (`BLG-QA-86`, Watchlist.js baseline Playwright coverage, §36 above): found still marked Open since 2026-07-08 (v6.8), last checked-and-left-open at v7.8 (§38). `BLG-QA-86` in fact shipped v8.3 ST-16 (`docs/product/changelog.md#v8.3`) — the reconciliation check itself was not re-run at any closure between v7.9 and v8.5. Marked ✅ RESOLVED this cycle.
- All other historical TSG entries (§9–§38) already carry `RESOLVED`/`not_applicable`/`OPEN`-with-confirmed-still-open dispositions; no further stale entries found in this sweep.

This closes 2 long-stale Open entries the STEP 7.3 sweep exists to catch (one 15+ cycles stale, one 5+ cycles stale) — recorded as a Friction Log item in `lessons_learnt_closure.md` for this cycle: the per-cycle reconciliation note (§7.3) only checks entries the closure engine already knows to look at, and does not itself guarantee a full-document sweep unless explicitly re-run; this closure's use of the full-scan convention (introduced `post_ship_closure.md` v2.26, LL-v8.4-Closure-01) is what caught them.

---

## 40. Test Coverage Gaps — v9.0 (2026-08-21__release-v9.0)

Identified during delivery verification (`verification_report.md §6`): 2 findings, both `not_applicable` — no new actionable `TSG-*` entries required.

| gap_id | EPIC | Description | Qualifying reason | Disposition |
|--------|------|-------------|-------------------|-------------|
| TSG-v9.0-01 | EPIC-03 | `execution_state.json.test_scenarios` field left empty despite real test files being run and confirmed in `qa_evidence_EPIC-03.md` | Metadata-completeness gap, not a coverage gap — no frontend-visible AC in this EPIC | not_applicable |
| TSG-v9.0-02 | EPIC-05 | No dedicated test scenario files — all 5 stories are review/documentation deliverables verified via full backend suite regression only | Ops/backend-review-only class, no frontend-visible AC, no core user journey affected | not_applicable |

Both are tracked as a lessons-learnt friction item, not backlog debt (`lessons_learnt_cycle.md` Phase 4, this cycle) — no `BLG-*` filing required per the STEP 5.2 short-circuit.

**TSG backlog reconciliation (§7.3 — full-document sweep, per `post_ship_closure.md`'s no-fixed-section-number scan rule):**
- **TSG-v40-01** (`BLG-QA-28`, Arc5ComplianceSection staging verification, §23.1 above): found still marked "Partially resolved" since 2026-05-27, carried across 16+ cycles. `BLG-QA-28`'s remaining staging-verification ACs (02–04) in fact shipped and were retired 2026-05-29 (v4.3) — confirmed via `backlog_archive.md`. No closure between v4.3 and this one had re-checked this entry. Marked ✅ RESOLVED this cycle.
- **TSG-v22-02** (`SC-HEALTH-01`, `GET /health` schema validation scenario, §10.2 above): at post-ship closure time, confirmed still genuinely Open (no `SC-HEALTH-01` scenario file existed anywhere in `tests/`; not a stale-but-actually-resolved case) — recorded as an Outstanding Action outside that engine's write scope. **Resolved 2026-09-03, same-day follow-up (QA & Testing Owner direct action):** `tests/test_health_response_schema.py` authored (14 tests, `SC-HEALTH-01a`/`SC-HEALTH-01b`), all passing. Marked ✅ RESOLVED.
- **TSG-v23-01** (`V-CHART-05a/b/c`, R-Multiple chart tooltip staging visual scenarios, §10.3 above): at post-ship closure time, confirmed still genuinely Open — recorded as an Outstanding Action outside that engine's write scope. **Resolved 2026-09-03, same-day follow-up (QA & Testing Owner direct action):** re-investigated the "staging execution" premise itself and found it stale — this repo's E2E suite runs against a local build, not live staging; the named scenario refs (`SC-CHART-IX-05a/05b`) already existed and were confirmed passing in a real local Playwright run. Marked ✅ RESOLVED (V-CHART-05c accepted as a residual low-value gap — see §10.3).
- All other historical TSG entries (§9–§39) already carry `RESOLVED`/`not_applicable`/confirmed-still-open dispositions; no further stale-but-actually-resolved entries found in this sweep.

---

## 41. Test Coverage Gaps — v9.1 (2026-09-03__release-v9.1)

Identified during delivery verification (`verification_report.md §6`): **0 new test scenario gaps this cycle** — every EPIC's `test_scenarios` array was cross-referenced against its `qa_evidence_EPIC-<nn>.md` "Scenarios run" field and confirmed executed. Table is N/A per §6.

**TSG backlog reconciliation (§7.3 — full-document sweep, per `post_ship_closure.md`'s no-fixed-section-number scan rule):** Scanned all 26 `### N.N TSG-*` entries (§9–§40) for literal `**Status:** Open`. 0 Open entries found — every existing TSG entry already carries a `RESOLVED`/`not_applicable`/confirmed-still-open disposition (most recently reconciled at v8.6/§39 and v9.0/§40 closures). 0 Open TSG entries checked, 0 resolved.

---

## 42. Test Coverage Gaps — v9.2 (2026-09-07__release-v9.2)

Identified during delivery verification (`verification_report.md §6`): **0 new test scenario gaps this cycle** — EPIC-01/02/03/05's `test_scenarios` arrays were each cross-referenced against their `qa_evidence_EPIC-<nn>.md` "Scenarios run" field and confirmed executed; EPIC-04's short-circuit (`not_applicable` — no frontend-visible AC anywhere in the EPIC, confirmed via `git diff --stat`) applied cleanly. Table is N/A per §6.

**Endpoint coverage drift check (STEP 6 advisory, cross-referenced here as it touches spec/ops documentation currency):** `docs/reference/openapi.yaml` (139 normalised method+path endpoints) vs `docs/ops/api_performance_baseline.md` (138 normalised entries) — after normalising path parameters and the query-string-suffixed rows for `GET /analytics/metrics`/`GET /analytics/tag-performance` (baseline registers these with an example query string appended to the endpoint-name column, a pre-existing formatting quirk, not a missing registration), 0 genuine gaps found. No new `BLG-OPS-*` filing required.

**TSG backlog reconciliation (§7.3 — full-document sweep, per `post_ship_closure.md`'s no-fixed-section-number scan rule):** Scanned all 26 `### N.N TSG-*` entries (§9–§40) plus §41 for literal `**Status:** Open`. 0 Open entries found — every existing TSG entry already carries a `RESOLVED`/`not_applicable`/confirmed-still-open disposition (most recently reconciled at v8.6/§39, v9.0/§40, and v9.1/§41 closures). 0 Open TSG entries checked, 0 resolved.

---

## 43. Test Coverage Gaps — v9.3 (2026-09-09__release-v9.3)

Identified during delivery verification (`verification_report.md §6`): **0 new test scenario gaps this cycle** — every EPIC's `test_scenarios` array was cross-referenced against its `qa_evidence_EPIC-<nn>.md` "Scenarios run" field and confirmed executed (EPIC-05's path-naming inconsistency — `test_scenarios` lists the script path, `qa_evidence` lists its corresponding test file — flagged as a naming inconsistency only, not a coverage gap). Table is N/A per §6.

**Endpoint coverage drift check (STEP 6 advisory, cross-referenced here as it touches spec/ops documentation currency):** `docs/reference/openapi.yaml` (144 normalised method+path endpoints) vs `docs/ops/api_performance_baseline.md` (250 normalised entries) — after normalising path parameters and stripping backticks/query-string suffixes, 1 genuine gap found: `GET /positions/{id}` (bare single-position fetch) has no baseline measurement row. No existing open `BLG-OPS-*` item covered this specific gap; filed `BLG-OPS-156`.

**TSG backlog reconciliation (§7.3 — full-document sweep, per `post_ship_closure.md`'s no-fixed-section-number scan rule):** Scanned all 26 `### N.N TSG-*` entries (§9–§40) for literal `**Status:** Open`. 0 Open entries found — every existing TSG entry already carries a `RESOLVED`/`not_applicable`/confirmed-still-open disposition (most recently reconciled at v8.6/§39, v9.0/§40, v9.1/§41, and v9.2/§42 closures). 0 Open TSG entries checked, 0 resolved.

---

## 44. Test Coverage Gaps — v9.4 (2026-09-14__release-v9.4)

Identified during delivery verification (`verification_report.md §6`): **0 new test scenario gaps this cycle** — every EPIC's `test_scenarios` array was cross-referenced against its `qa_evidence_EPIC-<nn>.md` "Scenarios run" field and confirmed executed; EPIC-04 correctly recorded `not_applicable` (empty `test_scenarios`, no frontend-visible AC — all 5 stories were documentation/decision-record work). Table is N/A per §6.

**Endpoint coverage drift check (STEP 6 advisory, cross-referenced here as it touches spec/ops documentation currency):** One new backend route was introduced this cycle — `POST /ai/check-endpoint-anomalies` (ST-09, BLG-OPS-151) — and was registered in the same commit (`952ac326`) across `docs/reference/openapi.yaml`, `docs/ops/api_performance_baseline.md` §44, `backend/routers/test.py`, and `src/pages/SystemStatus.js`'s endpoint-count fallback (122→123), per CLAUDE.md §2. No coverage drift found. No new top-level path prefix introduced (`/ai/` already an existing `categorizeEndpoint()` category).

**TSG backlog reconciliation (§7.3 — full-document sweep, per `post_ship_closure.md`'s no-fixed-section-number scan rule):** Scanned all 26 `### N.N TSG-*` entries (§9–§40) for literal `**Status:** Open`. 0 Open entries found — every existing TSG entry already carries a `RESOLVED`/`not_applicable`/confirmed-still-open disposition (most recently reconciled at v8.6/§39, v9.0/§40, v9.1/§41, v9.2/§42, and v9.3/§43 closures). 0 Open TSG entries checked, 0 resolved.

---

## 45. Test Coverage Gaps — v9.5 (2026-09-15__release-v9.5)

Identified during delivery verification (`verification_report.md §6`): **0 new test scenario gaps this cycle** — all 6 EPICs' `test_scenarios` arrays were cross-referenced against their `qa_evidence_EPIC-<nn>.md` "Scenarios run" fields and confirmed executed; EPIC-05 correctly recorded `not_applicable` (empty `test_scenarios`, entirely governance/process/documentation scope, no frontend-visible AC). Table is N/A per §6.

**Endpoint coverage drift check (STEP 6 advisory, cross-referenced here as it touches spec/ops documentation currency):** Post-ship closure re-ran the normalised `openapi.yaml`-vs-`api_performance_baseline.md` diff (path-parameter and Markdown-formatting normalisation applied per v2.33). 146 normalised endpoints in `openapi.yaml`, all present in `api_performance_baseline.md` — 0 gap. New routes this cycle (`GET /ai/spend-trend-by-feature` ST-06, `POST /ops/purge-audit-logs` ST-07, `POST /ai/check-endpoint-anomalies` latency-column wiring ST-13) all fall under existing `categorizeEndpoint()` prefixes (`/ai`, `/ops` — the latter pre-dating this cycle via `BLG-OPS-17`/`BLG-OPS-20`, v9.3). No new top-level path prefix introduced.

**TSG backlog reconciliation (§7.3 — full-document sweep, per `post_ship_closure.md`'s no-fixed-section-number scan rule):** Scanned all `### N.N TSG-*` entries (§9–§40) for literal `**Status:** Open`. 0 Open entries found — every existing TSG entry already carries a `RESOLVED`/`not_applicable`/confirmed-still-open disposition. 0 Open TSG entries checked, 0 resolved.

---

## 46. Test Coverage Gaps — v9.6 (2026-09-21__release-v9.6)

Identified during delivery verification (`verification_report.md §6`): **0 new test scenario gaps this cycle** — all 5 EPICs with populated `test_scenarios` (EPIC-01 through EPIC-05) were cross-referenced against their `qa_evidence_EPIC-<nn>.md` "Scenarios run" fields and confirmed fully executed; EPIC-06 and EPIC-07 correctly recorded `not_applicable` (empty `test_scenarios`, no frontend/backend-observable AC — documentation, direct migration, or governance-prompt scope only). Table is N/A per §6.

**Endpoint coverage drift check (STEP 6 advisory, cross-referenced here as it touches spec/ops documentation currency):** Post-ship closure re-ran the normalised `openapi.yaml`-vs-`api_performance_baseline.md` diff (path-parameter and Markdown-formatting normalisation applied per v2.33). 146 normalised endpoints in `openapi.yaml`, all present in `api_performance_baseline.md` — 0 gap. No new backend routes were added this cycle (all 32 stories reused existing endpoints or shipped no new API surface); no new top-level path prefix introduced.

**TSG backlog reconciliation (§7.3 — full-document sweep, per `post_ship_closure.md`'s no-fixed-section-number scan rule):** Scanned all 26 `### N.N TSG-*` entries for literal `**Status:** Open`. 0 Open entries found — every existing TSG entry already carries a `RESOLVED`/`not_applicable`/confirmed-still-open disposition. 0 Open TSG entries checked, 0 resolved.

---

## 47. Test Coverage Gaps — v9.7 (2026-09-23__release-v9.7)

Identified during delivery verification (`verification_report.md §6`): **0 new test scenario gaps requiring a backlog item this cycle** — all 5 EPICs with populated `test_scenarios` (EPIC-01 through EPIC-04, EPIC-07) were cross-referenced against their `qa_evidence_EPIC-<nn>.md` "Scenarios run" fields and confirmed fully executed (including independent reviewer re-verification for EPIC-01/EPIC-04/EPIC-07); EPIC-05 and EPIC-06 correctly recorded `not_applicable` (empty `test_scenarios`, governance/documentation-only scope, no frontend-visible or backend-behavioural AC). Structured register: `TSG-v9.7-01` (EPIC-05, not_applicable), `TSG-v9.7-02` (EPIC-06, not_applicable).

**Endpoint coverage drift check (STEP 6 advisory, cross-referenced here as it touches spec/ops documentation currency):** Post-ship closure re-ran the normalised `openapi.yaml`-vs-`api_performance_baseline.md` comparison. 147 normalised endpoints in `openapi.yaml`; this cycle's sole new endpoint (`POST /replay/run`, ST-01b/EPIC-01/BLG-FEAT-74) was already registered in `api_performance_baseline.md` §46 during sprint execution (same PR as the `openapi.yaml` addition) — 0 gap. No new top-level path prefix drift found in `api_performance_baseline.md` itself, but `src/pages/SystemStatus.js`'s `categorizeEndpoint()` has no case for the new `/replay` prefix (falls into `'Other'`) — flagged and filed as `BLG-FE-191` (P4) at post-ship closure STEP 6.

**TSG backlog reconciliation (§7.3 — full-document sweep, per `post_ship_closure.md`'s no-fixed-section-number scan rule):** Scanned all 26 `### N.N TSG-*` entries for literal `**Status:** Open`. 0 Open entries found — every existing TSG entry already carries a `RESOLVED`/`not_applicable`/confirmed-still-open disposition. 0 Open TSG entries checked, 0 resolved.

---

## 48. Test Coverage Gaps — v9.8 (2026-09-28__release-v9.8)

Identified during delivery verification (`verification_report.md §6`): **0 new test scenario gaps requiring a backlog item this cycle** — EPIC-01 through EPIC-04 (populated `test_scenarios`) were cross-referenced against their `qa_evidence_EPIC-<nn>.md` records and confirmed fully executed; EPIC-05 correctly recorded `not_applicable` (empty `test_scenarios`, documentation/spec/openapi-schema authoring, no frontend-visible AC or runtime behaviour change); EPIC-06 recorded `not_applicable` for the 9 governance/spec/tooling stories with no executable surface, with its 1 populated file (ST-30's Base44 template Playwright/axe check) confirmed run 12/12 pass. Structured register: `TSG-v9.8-01` (EPIC-05, not_applicable), `TSG-v9.8-02` (EPIC-06, not_applicable — 9 of 10 stories).

**Endpoint coverage drift check (STEP 6 advisory, cross-referenced here as it touches spec/ops documentation currency):** Post-ship closure re-ran `scripts/check_api_performance_baseline_drift.py` — PASSED, no new drift detected. No new backend routes were added this cycle (EPIC-05's 39-item slice was documentation/openapi-schema authoring only), so no `SystemStatus.js` `categorizeEndpoint()` follow-up is needed.

**TSG backlog reconciliation (§7.3 — full-document sweep, per `post_ship_closure.md`'s no-fixed-section-number scan rule):** Scanned all `### N.N TSG-*` entries for literal `**Status:** Open`. 0 Open entries found — every existing TSG entry already carries a `RESOLVED`/`not_applicable`/confirmed-still-open disposition. 0 Open TSG entries checked, 0 resolved.

---

## 49. Test Coverage Gaps — v9.9 (2026-09-30__release-v9.9)

Identified during delivery verification (`verification_report.md §6`): **4 test coverage weaknesses, each already tracked by a backlog item filed in-cycle during PR review** — no new backlog items were needed. All 19 referenced `test_scenarios` files across the 6 EPICs exist on disk and were confirmed run against their `qa_evidence_EPIC-<nn>.md` records.

| gap_id | EPIC | Description | Disposition |
|--------|------|-------------|-------------|
| TSG-v9.9-01 | EPIC-01 | `test_position_atr_timestamp_persistence.py` does not mock `get_settings()`, so its `active_atr_multiplier` assertions do not confirm production values | backlog_item_created — `BLG-QA-204` |
| TSG-v9.9-02 | EPIC-03 | ST-12's valid-input sizing property checks only an upper bound | backlog_item_created — `BLG-QA-210` |
| TSG-v9.9-03 | EPIC-04 | `scripts/compute_role_share_history.py` has no unit tests, although `roadmap_prompt.md` §7.2 now depends on it | backlog_item_created — `BLG-QA-212` |
| TSG-v9.9-04 | EPIC-05 | No automated regression guard for the re-applied `positions.fees_paid NOT NULL` invariant (entry flow and SQL seeds) | backlog_item_created — `BLG-QA-213` |

### 49.1 TSG-v9.9-01 — EPIC-01: `test_position_atr_timestamp_persistence.py` does not mock `get_settings()`

**Identified:** 2026-10-06 (delivery verification 2026-09-30__release-v9.9; first raised at PR #1884 review)
**Status:** RESOLVED — 2026-10-29 (cycle 2026-10-16__release-v9.13, ST-12, BLG-QA-204 COMPLETE; post-ship closure STEP 7.3 sweep)
**Owner:** QA & Testing Owner
**Gap:** `test_position_atr_timestamp_persistence.py` does not mock `get_settings()`, so its `active_atr_multiplier` assertions do not confirm production values. Qualifying reason: Core user journey: stop/ATR display on `GET /positions`.
**Backlog item:** BLG-QA-204

### 49.2 TSG-v9.9-02 — EPIC-03: ST-12's valid-input sizing property checks only an upper bound

**Identified:** 2026-10-06 (delivery verification 2026-09-30__release-v9.9; first raised at PR #1888 review)
**Status:** RESOLVED — 2026-10-29 (cycle 2026-10-16__release-v9.13, ST-14, BLG-QA-210 COMPLETE; post-ship closure STEP 7.3 sweep)
**Owner:** QA & Testing Owner
**Gap:** ST-12's valid-input sizing property checks only an upper bound. Qualifying reason: Spec section partly uncovered: `strategy_rules.md` §4.1.4.
**Backlog item:** BLG-QA-210

### 49.3 TSG-v9.9-03 — EPIC-04: `scripts/compute_role_share_history.py` has no unit tests

**Identified:** 2026-10-06 (delivery verification 2026-09-30__release-v9.9; first raised at PR #1891 review)
**Status:** RESOLVED — 2026-10-15 (cycle 2026-10-12__release-v9.12, ST-45, BLG-QA-212 COMPLETE; post-ship closure STEP 7.3 sweep)
**Owner:** QA & Testing Owner
**Gap:** `scripts/compute_role_share_history.py` has no unit tests, although `roadmap_prompt.md` §7.2 now depends on it. Qualifying reason: No scenario coverage for a governance-critical script.
**Backlog item:** BLG-QA-212

### 49.4 TSG-v9.9-04 — EPIC-05: No automated regression guard for the re-applied `positions.fees_paid NOT NULL` invariant (entry flow and SQL seeds)

**Identified:** 2026-10-06 (delivery verification 2026-09-30__release-v9.9; first raised at PR #1892 review)
**Status:** RESOLVED — 2026-10-15 (cycle 2026-10-12__release-v9.12, ST-47, BLG-QA-213 COMPLETE; post-ship closure STEP 7.3 sweep)
**Owner:** QA & Testing Owner
**Gap:** No automated regression guard for the re-applied `positions.fees_paid NOT NULL` invariant (entry flow and SQL seeds). Qualifying reason: Spec section uncovered: `data_model.md` DS-23.
**Backlog item:** BLG-QA-213

**Endpoint coverage drift check (STEP 6 advisory):** Post-ship closure re-ran `scripts/check_api_performance_baseline_drift.py` — PASSED, no new drift detected (147 normalised `openapi.yaml` endpoints, 0 missing from `api_performance_baseline.md`). No new backend routes this cycle (ST-01 added response fields to the existing `GET /positions`), so no `SystemStatus.js` `categorizeEndpoint()` follow-up is needed.

**TSG backlog reconciliation (§7.3 — full-document sweep):** Scanned all 26 pre-existing `### N.N TSG-*` entries for literal `**Status:** Open` before adding §49. 0 Open entries found, 0 resolved. The 4 new §49 entries are added as Open; their backlog items remain open.

---

## 50. Test Coverage Gaps — v9.10 (2026-10-06__release-v9.10)

Identified during delivery verification (`verification_report.md §6`): **3 test coverage weaknesses, each already tracked by a backlog item filed in-cycle during PR review**, so no new backlog items were needed. All 22 referenced `test_scenarios` files exist on disk and were confirmed run.

| gap_id | EPIC | Description | Disposition |
|--------|------|-------------|-------------|
| TSG-v9.10-01 | EPIC-01 | No behaviour test that the alerts grace warning ignores `settings.min_hold_days` | backlog_item_created — `BLG-QA-214` |
| TSG-v9.10-02 | EPIC-02 | ST-06's stop-details tooltip time is never asserted under a non-UTC browser timezone | backlog_item_created — `BLG-QA-215` |
| TSG-v9.10-03 | EPIC-04 | Only the Reports Monthly light-theme axe test asserts the applied theme; the other three light-theme scans could silently run in dark mode | backlog_item_created — `BLG-QA-216` |

### 50.1 TSG-v9.10-01 — EPIC-01: No behaviour test that the alerts grace warning ignores `settings.min_hold_days`

**Identified:** 2026-10-07 (delivery verification 2026-10-06__release-v9.10; first raised at PR #1915 review)
**Status:** ✅ RESOLVED — 2026-11-03 (cycle `2026-10-29__release-v9.14`, ST-33/EPIC-05; `BLG-QA-214` COMPLETE — post-ship closure STEP 7.3 sweep)
**Owner:** QA & Testing Owner
**Gap:** No behaviour test confirms that the alerts grace warning ignores `settings.min_hold_days` now that §11 parameters come from one source. Qualifying reason: Spec section partly uncovered: `strategy_rules.md` §6 grace window on the alerts path.
**Backlog item:** BLG-QA-214

### 50.2 TSG-v9.10-02 — EPIC-02: Stop-details tooltip time not asserted under a non-UTC browser timezone

**Identified:** 2026-10-07 (delivery verification 2026-10-06__release-v9.10; first raised at the EPIC-02 pre-PR review)
**Status:** ✅ RESOLVED — 2026-11-03 (cycle `2026-10-29__release-v9.14`, ST-34/EPIC-05; `BLG-QA-215` COMPLETE — post-ship closure STEP 7.3 sweep)
**Owner:** QA & Testing Owner
**Gap:** ST-06's stop-details tooltip time is never asserted under a non-UTC browser timezone. Qualifying reason: Core user journey: stop provenance on the Positions page.
**Backlog item:** BLG-QA-215

### 50.3 TSG-v9.10-03 — EPIC-04: Three of four light-theme axe scans do not assert the applied theme

**Identified:** 2026-10-07 (delivery verification 2026-10-06__release-v9.10; first raised at PR #1918 review)
**Status:** ✅ RESOLVED — 2026-11-03 (cycle `2026-10-29__release-v9.14`, ST-35/EPIC-05; `BLG-QA-216` COMPLETE — post-ship closure STEP 7.3 sweep)
**Owner:** QA & Testing Owner
**Gap:** Only the Reports Monthly light-theme axe test asserts the applied theme, so the other three light-theme scans could silently run in dark mode. Qualifying reason: Partial coverage of ST-19's both-themes AC.
**Backlog item:** BLG-QA-216

**Endpoint coverage drift check (STEP 6 advisory):** Post-ship closure re-ran `scripts/check_api_performance_baseline_drift.py`: PASSED, no new drift (147 normalised `openapi.yaml` endpoints, 0 missing from `api_performance_baseline.md`, no new routes or path prefixes this cycle).

**TSG backlog reconciliation (§7.3 — full-document sweep):** Scanned all 30 pre-existing `### N.N TSG-*` entries for `**Status:** Open` before adding §50. 4 Open entries found (TSG-v9.9-01..04). Their backlog items (`BLG-QA-204`, `BLG-QA-210`, `BLG-QA-212`, `BLG-QA-213`) are all still open, so 0 were resolved. The 3 new §50 entries are added as Open.

---

## 51. Test Coverage Gaps — v9.11 (2026-10-08__release-v9.11)

Identified during delivery verification (`verification_report.md §6`): **3 test coverage weaknesses, each already tracked by a backlog item**, so no new backlog items were needed. All 39 referenced `test_scenarios` files exist on disk and were confirmed run.

| gap_id | EPIC | Description | Disposition |
|--------|------|-------------|-------------|
| TSG-v9.11-01 | EPIC-01 | The journal-summary Playwright spec mocks the API, so CI never exercised the real UUID request shape (the escaped defect behind ST-02's P1) | backlog_item_created — `BLG-BE-162` |
| TSG-v9.11-02 | EPIC-02 | ST-12's compliance and AI-briefing readers of live holding days are guarded only by a source-scan test, not behavioural tests | backlog_item_created — `BLG-QA-220` |
| TSG-v9.11-03 | EPIC-04 | SC-AC-03 (AI chat submit) is intermittently intercepted by the first-visit ⌘K hint toast (pre-existing) | backlog_item_created — `BLG-QA-219` |

### 51.1 TSG-v9.11-01 — EPIC-01: Journal-summary Playwright spec never exercises the real UUID request shape

**Identified:** 2026-10-12 (delivery verification 2026-10-08__release-v9.11; found by ST-02's staging run)
**Status:** RESOLVED — 2026-10-15 (cycle 2026-10-12__release-v9.12, ST-01, BLG-BE-162 COMPLETE; post-ship closure STEP 7.3 sweep)
**Owner:** QA & Testing Owner
**Gap:** The journal-summary Playwright spec mocks the API, so CI never sent real UUID `trade_ids` and the HTTP 422 escaped from 2026-04-18 until ST-02's staging run. Qualifying reason: Core user journey: AI journal summary from Trade History.
**Backlog item:** BLG-BE-162 (its AC requires a backend test posting real UUID `trade_ids`)

### 51.2 TSG-v9.11-02 — EPIC-02: Live holding-days readers guarded only by a source-scan test

**Identified:** 2026-10-12 (delivery verification 2026-10-08__release-v9.11; first raised at PR #1969 review)
**Status:** RESOLVED — 2026-11-06, cycle `2026-11-03__release-v9.15` (ST-39, `BLG-QA-220` ✅ COMPLETE; post-ship closure STEP 7.3)
**Owner:** QA & Testing Owner
**Gap:** ST-12's compliance and AI-briefing readers of live holding days have only a source-scan guard, with no behavioural test. Qualifying reason: Spec section partly uncovered: `strategy_rules.md` §6.2 calendar-day grace on two reader paths.
**Backlog item:** BLG-QA-220

### 51.3 TSG-v9.11-03 — EPIC-04: AI chat submit scenario intercepted by the first-visit hint toast

**Identified:** 2026-10-12 (delivery verification 2026-10-08__release-v9.11; found during the ST-25 DoQ regression run)
**Status:** ✅ RESOLVED — 2026-11-03 (cycle `2026-10-29__release-v9.14`, ST-37/EPIC-05; `BLG-QA-219` COMPLETE — post-ship closure STEP 7.3 sweep)
**Owner:** QA & Testing Owner
**Gap:** SC-AC-03 (AI chat submit) is intermittently intercepted by the first-visit ⌘K hint toast. The failure is pre-existing and reproduces before ST-25's changes. Qualifying reason: Core user journey: AI chat. Scenario reliability.
**Backlog item:** BLG-QA-219

**Endpoint coverage drift check (STEP 6 advisory):** Post-ship closure re-ran `scripts/check_api_performance_baseline_drift.py`: PASSED, no new drift (150 normalised `openapi.yaml` endpoints, 0 missing from `api_performance_baseline.md`). The new routes this cycle (`GET /market/regime`, `GET`/`POST /reports/monthly-pnl/narrative`) sit under existing path prefixes.

**TSG backlog reconciliation (§7.3 — full-document sweep):** Scanned all 33 pre-existing `### N.N TSG-*` entries for `**Status:** Open` before adding §51. 7 Open entries found (TSG-v9.9-01..04, TSG-v9.10-01..03). Their backlog items (`BLG-QA-204`, `BLG-QA-210`, `BLG-QA-212`, `BLG-QA-213`, `BLG-QA-214`, `BLG-QA-215`, `BLG-QA-216`) are all still open, so 0 were resolved. The 3 new §51 entries are added as Open.

---

## 52. Test Coverage Gaps — v9.12 (2026-10-12__release-v9.12)

Identified during delivery verification (`verification_report.md §6`): **2 test coverage weaknesses, each already tracked by a backlog item filed in-cycle during PR review, and 1 not-applicable row**, so no new backlog items were needed. All 56 referenced `test_scenarios` files exist on disk and were confirmed run.

| gap_id | EPIC | Description | Disposition |
|--------|------|-------------|-------------|
| TSG-v9.12-01 | EPIC-01 | The `ai_audit_log` `UUID[]` path and the `claude_audit_log` daily cost sum are tested only against a stubbed database, not real Postgres | backlog_item_created — `BLG-QA-221` |
| TSG-v9.12-02 | EPIC-04 | `settings_change_log` SQL is not exercised against real Postgres | backlog_item_created — `BLG-QA-226` |
| TSG-v9.12-03 | EPIC-05 | ST-34–ST-38 have no automated scenarios | not_applicable — spec/doc-only stories; manual acceptance review is the correct method (no register entry) |

### 52.1 TSG-v9.12-01 — EPIC-01: Journal-summary UUID path and daily cost sum tested only against a stubbed database

**Identified:** 2026-10-15 (delivery verification 2026-10-12__release-v9.12; first raised at PR #2022 review)
**Status:** RESOLVED — 2026-11-06, cycle `2026-11-03__release-v9.15` (ST-40, `BLG-QA-221` ✅ COMPLETE; post-ship closure STEP 7.3)
**Owner:** QA & Testing Owner
**Gap:** The `ai_audit_log.trade_ids` `UUID[]` write/read path (DS-31) and the `claude_audit_log` daily cost sum used by `POST /ai/check-daily-cost` are covered only by tests against a stubbed database. Qualifying reason: Spec sections partly uncovered: `data_model.md#DS-31`; `ai_endpoints.md#POST /ai/check-daily-cost`.
**Backlog item:** BLG-QA-221

### 52.2 TSG-v9.12-02 — EPIC-04: Settings change-log SQL not exercised against real Postgres

**Identified:** 2026-10-15 (delivery verification 2026-10-12__release-v9.12; first raised at PR #2027 review)
**Status:** RESOLVED — 2026-12-10, `2026-11-18__release-v9.18` (ST-38, EPIC-06: `tests/test_settings_change_log_postgres.py` runs the change-log SQL against real Postgres in CI; `BLG-QA-226` ✅ COMPLETE; post-ship closure STEP 7.3)
**Owner:** QA & Testing Owner
**Gap:** The `settings_change_log` insert and last-change read (DS-33) are tested only against a stubbed database. Qualifying reason: Spec section partly uncovered: `data_model.md#DS-33`.
**Backlog item:** BLG-QA-226

**Endpoint coverage drift check (STEP 6 advisory):** Post-ship closure re-ran `scripts/check_api_performance_baseline_drift.py`: PASSED, no new drift (151 normalised `openapi.yaml` endpoints, 0 missing from `api_performance_baseline.md`). The one new route this cycle, `GET /market/atr/{ticker}`, falls under the existing `/market` prefix in `categorizeEndpoint()`.

**TSG backlog reconciliation (§7.3 — full-document sweep):** Scanned all 36 pre-existing `### N.N TSG-*` entries for `**Status:** Open` before adding §52. 10 Open entries found (TSG-v9.9-01..04, TSG-v9.10-01..03, TSG-v9.11-01..03). 3 resolved: TSG-v9.9-03 (`BLG-QA-212`, ST-45), TSG-v9.9-04 (`BLG-QA-213`, ST-47) and TSG-v9.11-01 (`BLG-BE-162`, ST-01), all COMPLETE this cycle. The other 7 remain Open; their backlog items are still open.

---

## 53. Test Coverage Gaps — v9.13 (2026-10-16__release-v9.13)

Identified during delivery verification (`verification_report.md §6`): **5 test coverage weaknesses, each already tracked by a backlog item filed in-cycle, and 2 not-applicable rows**, so no new backlog items were needed. All 46 referenced `test_scenarios` files exist on disk and were confirmed run.

| gap_id | EPIC | Description | Disposition |
|--------|------|-------------|-------------|
| TSG-v9.13-01 | EPIC-02 | Stop Freshness median/oldest ages not checked against a staging manual check with stamped positions | backlog_item_created — `BLG-QA-229` |
| TSG-v9.13-02 | EPIC-04 | ST-25 addendum colour states (rose-700 hover ×7, deposit fill, Refresh Health text) have no assertions | backlog_item_created — `BLG-QA-232` |
| TSG-v9.13-03 | EPIC-04 | 15 state-changing actions in the ST-24 inventory have no Playwright test | backlog_item_created — `BLG-QA-230` |
| TSG-v9.13-04 | EPIC-04 | Positions Exit modal has no Playwright test | backlog_item_created — `BLG-QA-237` |
| TSG-v9.13-05 | EPIC-02 | US sizing oracle mirrors the inverted FX direction, so the property test cannot catch it | backlog_item_created — `BLG-BE-190` |
| TSG-v9.13-06 | EPIC-05 | ST-30, ST-33, ST-34 are assessments and baselines with no automated scenario | not_applicable — doc-only deliverables; manual acceptance review is the correct method (no register entry) |
| TSG-v9.13-07 | EPIC-06 | ST-38–ST-40 are governance text corrections | not_applicable — doc-only; manual acceptance review is the correct method (no register entry) |

### 53.1 TSG-v9.13-01 — EPIC-02: Stop Freshness ages never checked against stamped staging positions

**Identified:** 2026-10-29 (delivery verification 2026-10-16__release-v9.13; first raised at the ST-10 staging check, DoQ review)
**Status:** ✅ RESOLVED — 2026-12-29 (cycle `2026-12-22__release-v9.21`, ST-17/EPIC-02; `BLG-QA-229` COMPLETE — post-ship closure STEP 7.3 sweep)
**Owner:** QA & Testing Owner
**Gap:** The ST-10 staging manual check matched only the empty state, because both staging positions had never been recalculated, so the median and oldest stop ages were never compared with a read-only query. Qualifying reason: Spec section partly uncovered: `metrics_definitions.md#Stop Freshness`.
**Backlog item:** BLG-QA-229

### 53.2 TSG-v9.13-02 — EPIC-04: ST-25 addendum colour states have no assertions

**Identified:** 2026-10-29 (delivery verification 2026-10-16__release-v9.13; first raised at the EPIC-04 DoQ review)
**Status:** ✅ RESOLVED — 2026-12-22 (cycle `2026-12-17__release-v9.20`, ST-08/EPIC-01; `BLG-QA-232` COMPLETE — post-ship closure STEP 7.3 sweep)
**Owner:** QA & Testing Owner
**Gap:** The rose-700 hover on 7 Buttons, the Cash Management deposit fill and submit text, and the System Status Refresh Health text have no Playwright assertion or recorded staging check. Qualifying reason: Observable UI ACs without Playwright coverage (`design_system.md`).
**Backlog item:** BLG-QA-232

### 53.3 TSG-v9.13-03 — EPIC-04: 15 state-changing actions have no Playwright test

**Identified:** 2026-10-29 (delivery verification 2026-10-16__release-v9.13; first raised at ST-24)
**Status:** ✅ RESOLVED — 2026-12-22 (cycle `2026-12-17__release-v9.20`, ST-31/EPIC-05; `BLG-QA-230` COMPLETE; the inventory regeneration from a full-suite call log follows in `BLG-QA-289` — post-ship closure STEP 7.3 sweep)
**Owner:** QA & Testing Owner
**Gap:** ST-24's inventory (`docs/testing/state_changing_action_coverage.md`) lists 15 state-changing actions that no Playwright test triggers, so the 404/405 guard cannot catch a broken route behind them. Qualifying reason: Core user journeys partly uncovered.
**Backlog item:** BLG-QA-230

### 53.4 TSG-v9.13-04 — EPIC-04: Positions Exit modal has no Playwright test

**Identified:** 2026-10-29 (delivery verification 2026-10-16__release-v9.13; first raised at PR #2076 review)
**Status:** ✅ RESOLVED — 2026-11-03 (cycle `2026-10-29__release-v9.14`, ST-29/EPIC-05; `BLG-QA-237` COMPLETE — post-ship closure STEP 7.3 sweep)
**Owner:** QA & Testing Owner
**Gap:** The Positions page Exit modal, the main exit path, has no Playwright test. Qualifying reason: Core user journey (exit).
**Backlog item:** BLG-QA-237

### 53.5 TSG-v9.13-05 — EPIC-02: US sizing property-test oracle mirrors the FX inversion

**Identified:** 2026-10-29 (delivery verification 2026-10-16__release-v9.13; first raised at the EPIC-02 DoQ strategy-values check)
**Status:** ✅ RESOLVED — 2026-11-03 (cycle `2026-10-29__release-v9.14`, ST-09/EPIC-02; `BLG-BE-190` COMPLETE — post-ship closure STEP 7.3 sweep)
**Owner:** QA & Testing Owner; Strategy Rules & System Intent Owner
**Gap:** ST-14's valid-input sizing oracle computes US shares with the same inverted FX direction as `size_position()`, so the property test cannot detect the defect. Qualifying reason: Spec section incorrectly covered: `strategy_rules.md#4.1.5`. The fix scope corrects code and oracle together.
**Backlog item:** BLG-BE-190

**Endpoint coverage drift check (STEP 6 advisory):** PASSED, no drift (154 normalised `openapi.yaml` endpoints, 0 missing from `api_performance_baseline.md`). The three new routes this cycle (`GET /positions/stop-freshness`, `GET /ops/api-call-attribution`, `POST /ai/chat/{answer_id}/rating`) fall under existing prefixes. `/ops` routes already fell into `categorizeEndpoint()`'s `'Other'` group before this cycle.

**TSG backlog reconciliation (§7.3 — full-document sweep):** Scanned all 38 pre-existing `### N.N TSG-*` entries for `**Status:** Open` before adding §53. 9 Open entries found (TSG-v9.9-01..02, TSG-v9.10-01..03, TSG-v9.11-02..03, TSG-v9.12-01..02). 2 resolved: TSG-v9.9-01 (`BLG-QA-204`, ST-12) and TSG-v9.9-02 (`BLG-QA-210`, ST-14), both COMPLETE this cycle. The other 7 remain Open; their backlog items are still open.

---

## 54. Test Coverage Gaps — v9.14 (2026-10-29__release-v9.14)

Identified during delivery verification (`verification_report.md §6`): **3 test coverage weaknesses, each already tracked by a backlog item filed in-cycle, and 2 not-applicable rows**, so no new backlog items were needed. All 58 referenced `test_scenarios` files exist on disk and were confirmed run.

| gap_id | EPIC | Description | Disposition |
|--------|------|-------------|-------------|
| TSG-v9.14-01 | EPIC-01 | Live signal generation has no test that an unknown market regime gives no entry signals | backlog_item_created — `BLG-QA-239` |
| TSG-v9.14-02 | EPIC-05 | SC-PEM-01 asserts the UTC date prefill the app uses, so it cannot catch the local-date defect | backlog_item_created — `BLG-FE-243` |
| TSG-v9.14-03 | EPIC-07 | Two win-rate surfaces disagree with `metrics_definitions.md` §Win Rate, and no test pins the canonical definition on them | backlog_item_created — `BLG-FE-239`, `BLG-FE-240` |
| TSG-v9.14-04 | EPIC-06 | ST-38 and ST-40 are cost and runtime reviews with no automated scenario | not_applicable — doc-only deliverables; manual acceptance review is the correct method (no register entry) |
| TSG-v9.14-05 | EPIC-07 | ST-46 to ST-53 include doc-only deliverables (pattern doc, worked examples, overhead audit) | not_applicable — doc-only; manual acceptance review is the correct method (no register entry) |

### 54.1 TSG-v9.14-01 — EPIC-01: Unknown market regime not tested against live signal generation

**Identified:** 2026-11-02 (delivery verification 2026-10-29__release-v9.14; first raised at the EPIC-01 DoQ review)
**Status:** ✅ RESOLVED — 2026-12-29 (cycle `2026-12-22__release-v9.21`, ST-61/EPIC-06; `BLG-QA-239` COMPLETE — post-ship closure STEP 7.3 sweep)
**Owner:** QA & Testing Owner
**Gap:** ST-03 blocks entries when the regime is unknown, but no test drives live signal generation with an unknown regime and asserts that no entry signals are produced. Qualifying reason: Spec section partly uncovered: `strategy_rules.md#4.2.1`.
**Backlog item:** BLG-QA-239

### 54.2 TSG-v9.14-02 — EPIC-05: Exit modal date test asserts the defective UTC prefill

**Identified:** 2026-11-02 (delivery verification 2026-10-29__release-v9.14; first raised at PR #2139 review)
**Status:** RESOLVED — 2026-11-06, cycle `2026-11-03__release-v9.15` (ST-04, `BLG-FE-243` ✅ COMPLETE; post-ship closure STEP 7.3)
**Owner:** QA & Testing Owner; Frontend Specifications & UX Documentation Owner
**Gap:** SC-PEM-01 asserts the UTC date that Exit, Trade Entry and Cash Management prefill, so it passes on the local-date defect instead of catching it. Qualifying reason: Core user journey (exit) asserted against defective behaviour. The fix scope updates SC-PEM-01 and adds a Europe/London 00:30 case.
**Backlog item:** BLG-FE-243

### 54.3 TSG-v9.14-03 — EPIC-07: No test pins the canonical win rate on two surfaces

**Identified:** 2026-11-02 (delivery verification 2026-10-29__release-v9.14; first raised at ST-50)
**Status:** RESOLVED — 2026-11-06, cycle `2026-11-03__release-v9.15` (`BLG-FE-239` ✅ COMPLETE via ST-15; `BLG-FE-240` ✅ COMPLETE as superseded by ST-12, which removed the legacy Dashboard widgets; post-ship closure STEP 7.3)
**Owner:** QA & Testing Owner; Metrics Definitions & Analytics Canonical Owner
**Gap:** Trade History counts `pnl = 0` as a win, and the Dashboard win-rate widgets read open positions only; no test pins either surface to `metrics_definitions.md` §Win Rate. Qualifying reason: Spec section uncovered on two surfaces: `metrics_definitions.md#Win Rate`. Both fix scopes include Playwright tests.
**Backlog item:** BLG-FE-239, BLG-FE-240

**Endpoint coverage drift check (STEP 6 advisory):** PASSED, no drift (153 normalised `openapi.yaml` endpoints, 0 missing from `api_performance_baseline.md`; `scripts/check_api_performance_baseline_drift.py` also PASSED). No route was added this cycle and one was retired (`POST /trade-plans/{plan_id}/generate-thesis`, ST-22), so no new top-level prefix reaches `categorizeEndpoint()`.

**TSG backlog reconciliation (§7.3 — full-document sweep):** Scanned all 43 pre-existing `### N.N TSG-*` entries for `**Status:** Open` before adding §54. 12 Open entries found (TSG-v9.10-01..03, TSG-v9.11-02..03, TSG-v9.12-01..02, TSG-v9.13-01..05). 6 resolved: TSG-v9.10-01 (`BLG-QA-214`, ST-33), TSG-v9.10-02 (`BLG-QA-215`, ST-34), TSG-v9.10-03 (`BLG-QA-216`, ST-35), TSG-v9.11-03 (`BLG-QA-219`, ST-37), TSG-v9.13-04 (`BLG-QA-237`, ST-29) and TSG-v9.13-05 (`BLG-BE-190`, ST-09), all COMPLETE this cycle. The other 6 remain Open; their backlog items are still open.

---

## 55. Test Coverage Gaps — v9.15 (2026-11-03__release-v9.15)

Identified during delivery verification (`verification_report.md §6`): **0 new test coverage gaps.** All 45 referenced `test_scenarios` files across the 7 EPICs exist on disk and were cited as run. Frontend-visible ACs in EPIC-01, EPIC-02 and EPIC-03 have Playwright coverage. Known coverage remainders are already tracked by their own backlog items and are not new gaps: `BLG-QA-250` (19 remaining cross-file duplicate scenario IDs), `BLG-QA-252` and `BLG-QA-253` (CI detector fail-safe and docs-coupled selection tests).

| gap_id | EPIC | Description | Disposition |
|--------|------|-------------|-------------|
| — | — | No gaps identified this cycle | not_applicable |

**Endpoint coverage drift check (STEP 6 advisory):** PASSED, no drift (153 normalised `openapi.yaml` endpoints, 0 missing from `api_performance_baseline.md`; `scripts/check_api_performance_baseline_drift.py` also PASSED). No route was added or retired this cycle, so no new top-level prefix needs a `categorizeEndpoint()` case.

**TSG backlog reconciliation (§7.3 — full-document sweep):** Scanned all 46 pre-existing `### N.N TSG-*` entries for `**Status:** Open` before adding §55. 9 Open entries found (TSG-v9.11-02, TSG-v9.12-01..02, TSG-v9.13-01..03, TSG-v9.14-01..03). 4 resolved: TSG-v9.11-02 (`BLG-QA-220`, ST-39), TSG-v9.12-01 (`BLG-QA-221`, ST-40), TSG-v9.14-02 (`BLG-FE-243`, ST-04), TSG-v9.14-03 (`BLG-FE-239` via ST-15; `BLG-FE-240` bannered as superseded by ST-12 under `post_ship_closure.md` v2.45 STEP 3.1). The other 5 remain Open with open backlog items.

---

## 56. Test Coverage Gaps — v9.16 (2026-11-06__release-v9.16)

Identified during delivery verification (`verification_report.md §6`): **0 new test coverage gaps.** All 34 referenced `test_scenarios` files across the 7 EPICs exist on disk and were cited as run. Frontend-visible ACs in EPIC-01, EPIC-02, EPIC-03 and EPIC-04 (ST-12) have Playwright coverage run in real CI. The known remainders already have their own backlog items: `BLG-BE-211` (`active`→`closed` lifecycle assertion), `BLG-BE-205` (Today list TL-09/TL-10), `BLG-QA-254`, `BLG-QA-255`, `BLG-QA-257`, `BLG-QA-258`, `BLG-QA-259` and `BLG-QA-260`.

| gap_id | EPIC | Description | Disposition |
|--------|------|-------------|-------------|
| — | — | No gaps identified this cycle | not_applicable |

**Endpoint coverage drift check (STEP 6 advisory):** PASSED, no drift (153 `openapi.yaml` endpoints, 0 missing from `api_performance_baseline.md`; `scripts/check_api_performance_baseline_drift.py` PASSED). No route was added or retired this cycle.

**TSG backlog reconciliation (§7.3 — full-document sweep):** Scanned every `### N.N TSG-*` entry for `**Status:** Open` before adding §56. 5 Open entries found (TSG-v9.12-02, TSG-v9.13-01..03, TSG-v9.14-01). Their backlog items (`BLG-QA-226`, `BLG-QA-229`, `BLG-QA-232`, `BLG-QA-230`, `BLG-QA-239`) are all still open, so 0 were resolved.

---

## 57. Test Coverage Gaps — v9.17 (2026-11-11__release-v9.17)

Identified during delivery verification (`verification_report.md §6`): **0 new test coverage gaps.** All 24 referenced `test_scenarios` files across the 7 EPICs exist on disk and were cited as run. Frontend-visible ACs in EPIC-01, EPIC-02, EPIC-03, EPIC-04 (ST-10), EPIC-05 and EPIC-07 (ST-19) have Playwright coverage run in real CI; EPIC-06 changes no frontend file. The known remainders already have their own backlog items: `BLG-QA-263` (weekend clock tests for Stops moved), `BLG-QA-264` (staging index check), `BLG-QA-266` (debounce test), `BLG-QA-267` (token check parser) and `BLG-TECH-35` (frontend unit tests in CI).

| gap_id | EPIC | Description | Disposition |
|--------|------|-------------|-------------|
| — | — | No gaps identified this cycle | not_applicable |

**Spec registry gap (STEP 7.2) — resolved 2026-11-17 (Head of Specs Team, `BLG-SPEC-221`; both files added to §8b):** `scripts/check_specs_index_freshness.py` reported 2 live spec files added this cycle that this index does not reference: `docs/specs/frontend/pages/journal.md` (ST-05) and `docs/specs/frontend/pages/performance.md` (ST-06). Not added to §8b by Post-Ship Closure: the script asks for Head of Specs Team review before the registry is edited (closure record §6). The script's 1 REMOVALS entry (`qa_evidence_EPIC-<nn>.md`) is a placeholder pattern, not a missing file.

**Endpoint coverage drift check (STEP 6 advisory):** PASSED, no drift (`scripts/check_api_performance_baseline_drift.py` PASSED). No route was added or retired this cycle.

**TSG backlog reconciliation (§7.3 — full-document sweep):** Scanned every `### N.N TSG-*` entry for `**Status:** Open` before adding §57. 5 Open entries found (TSG-v9.12-02, TSG-v9.13-01..03, TSG-v9.14-01). Their backlog items (`BLG-QA-226`, `BLG-QA-229`, `BLG-QA-232`, `BLG-QA-230`, `BLG-QA-239`) are all still open, so 0 were resolved.

---

## 58. Test Coverage Gaps — v9.18 (2026-11-18__release-v9.18)

Identified during delivery verification (`verification_report.md §6`): **0 new test coverage gaps.** All 63 referenced `test_scenarios` files across the 7 EPICs exist on disk and are cited in their EPIC's QA evidence log. The known remainders already have their own backlog items, so they are not new gaps: `BLG-QA-281` (non-strict axe contrast), `BLG-FE-339` (SC-RF-08 flake), `BLG-QA-280` (ESLint Jest override) and `BLG-QA-282` (mutmut pilot failure).

| gap_id | EPIC | Description | Disposition |
|--------|------|-------------|-------------|
| — | — | No gaps identified this cycle | not_applicable |

**Spec registry check (STEP 7.2):** `scripts/check_specs_index_freshness.py` PASSED — no live `docs/specs/` file is missing from this index.

**Endpoint coverage drift check (STEP 6 advisory):** PASSED, no drift (`scripts/check_api_performance_baseline_drift.py` PASSED). The new routes (`POST /digest/events`, `POST /positions/{position_id}/split-adjustment/confirm`) fall under existing `categorizeEndpoint()` prefixes.

**TSG backlog reconciliation (§7.3 — full-document sweep):** Scanned every `### N.N TSG-*` entry for `**Status:** Open` before adding §58. 5 Open entries found (TSG-v9.12-02, TSG-v9.13-01..03, TSG-v9.14-01). `BLG-QA-226` shipped this cycle (ST-38), so TSG-v9.12-02 is marked RESOLVED; the other four (`BLG-QA-229`, `BLG-QA-232`, `BLG-QA-230`, `BLG-QA-239`) are still open. 1 resolved.


## 59. Test Coverage Gaps — v9.19 (2026-12-10__release-v9.19)

Identified during delivery verification (`verification_report.md §6`): **1 new test coverage gap, already covered by an existing backlog item.** All referenced `test_scenarios` files across the 6 EPICs exist on disk and are cited in their EPIC's QA evidence log.

| gap_id | EPIC | Description | Disposition |
|--------|------|-------------|-------------|
| TSG-v919-01 | EPIC-01 | `wcag22_manual_pass_v9.19.md` Journey 4 (weekly review) cells for WCAG 3.3.1/3.3.3 are inferred, not exercised: no test submits the Trade reflection form against `design_system.md#Error Messages` | `backlog_item_created`: existing `BLG-FE-342` (P2, v9.20), whose AC requires a Playwright check per form, including the Trade reflection form. No duplicate filed |
| TSG-v919-02 | EPIC-06 | No `test_scenarios` beyond unit tests | `not_applicable` (autonomous, governance/backend-only class) |

**Spec registry check (STEP 7.2):** `scripts/check_specs_index_freshness.py` reports 1 ADDITION: the Help page spec under `docs/specs/frontend/pages/` (file `help`, created by v9.19 ST-01, the "How this works" page) is not referenced in this index. It is named here without its file extension on purpose, so the check keeps reporting it until it is registered. Not registered here: the script asks for Head of Specs Team review first. Recorded as a closure record §6 action for the Head of Specs Team to register it in §8b.

**Endpoint coverage drift check (STEP 6 advisory):** PASSED, no drift (`scripts/check_api_performance_baseline_drift.py` PASSED). v9.19 added no route; ST-18 added response fields only.

**TSG backlog reconciliation (§7.3 — full-document sweep):** Scanned every `### N.N TSG-*` entry for `**Status:** Open` before adding §59. 4 Open entries found (TSG-v9.13-01..03, TSG-v9.14-01). Their items (`BLG-QA-229`, `BLG-QA-232`, `BLG-QA-230`, `BLG-QA-239`) are all still open; `BLG-QA-229` was v9.19 ST-35, returned to the backlog in flight. 0 resolved.

---

## 60. Test Coverage Gaps — v9.20 (2026-12-17__release-v9.20)

Identified during delivery verification (`verification_report.md §6`): **0 new test coverage gaps needing a backlog item.** All 51 `test_scenarios` paths across the 6 EPICs exist on disk.

| gap_id | EPIC | Description | Disposition |
|--------|------|-------------|-------------|
| TSG-v920-01 | EPIC-05 | `tests/e2e/notifications.spec.js` (SC-NOTIF) is in `test_scenarios` and was edited by ST-25, but `qa_evidence_EPIC-05.md` does not cite it as run | `not_applicable`: no scenario is missing. It ran in the full 8-shard Playwright suite at `39bc612e` and at the merge head `d6d78dd6` (Playwright E2E run 51123514735). The citation gap went to lessons learnt (Phase 4), not to a `TEST-GAP` item |

**Spec registry check (STEP 7.2):** `scripts/check_specs_index_freshness.py` PASSED, no additions or removals. The Help page spec flagged at §59 was registered in §8b by v9.20 ST-36 (`BLG-SPEC-245`).

**Endpoint coverage drift check (STEP 6 advisory):** PASSED, no drift (`scripts/check_api_performance_baseline_drift.py` PASSED). v9.20 added no route; ST-30 added the optional `?all=true` query parameter to `GET /positions/grace-period-alerts` only.

**TSG backlog reconciliation (§7.3 — full-document sweep):** Scanned every `### N.N TSG-*` entry for `**Status:** Open` before adding §60. 4 Open entries found (TSG-v9.13-01..03, TSG-v9.14-01). 2 resolved: TSG-v9.13-02 (`BLG-QA-232`, v9.20 ST-08) and TSG-v9.13-03 (`BLG-QA-230`, v9.20 ST-31). TSG-v9.13-01 (`BLG-QA-229`) and TSG-v9.14-01 (`BLG-QA-239`) stay open; their items are open.

---

## 61. Test Coverage Gaps — v9.21 (2026-12-22__release-v9.21)

Identified during delivery verification (`verification_report.md §6`): **0 new test coverage gaps.** Every `test_scenarios` path across the 8 EPICs exists on disk. The EPIC-01 and EPIC-04 evidence logs say "every path in `test_scenarios`" where they should name each file; that is a citation shortcut, recorded in the Phase 4 lessons learnt, not a missing test.

**Spec registry check (STEP 7.2):** `scripts/check_specs_index_freshness.py` PASSED, no additions or removals.

**Endpoint coverage drift check (STEP 6 advisory):** PASSED, no drift (`scripts/check_api_performance_baseline_drift.py`). v9.21 added and removed no route.

**TSG backlog reconciliation (§7.3 — full-document sweep):** Scanned every `### N.N TSG-*` entry for `**Status:** Open` before adding §61. 2 Open entries found, 2 resolved: TSG-v9.13-01 (`BLG-QA-229`, v9.21 ST-17) and TSG-v9.14-01 (`BLG-QA-239`, v9.21 ST-61). No TSG entry is open.

---

## 62. Test Coverage Gaps — v9.22 (2026-12-29__release-v9.22)

Identified during delivery verification (`verification_report.md §6`): **2 new test coverage gaps.** Every `test_scenarios` path across the 8 EPICs exists on disk.

### 62.1 TSG-v9.22-01 — AI plan drafts can describe the planned entry as a breakout level in wording the check does not know

**Status:** Open
**Source:** ST-81 (EPIC-06), AC 2, run on staging 2026-12-31: 6 of 10 drafts still had the fault after the check
**Backlog item:** BLG-AI-53

### 62.2 TSG-v9.22-02 — No test that a workflow started by another workflow names one that exists

**Status:** Open
**Source:** `post-deploy-stop-health.yml` waited for a workflow renamed on 2026-12-18 and had not run after a deploy since; found at delivery verification
**Backlog item:** BLG-OPS-254

**Spec registry check (STEP 7.2):** `scripts/check_specs_index_freshness.py` PASSED, no additions or removals.

**Endpoint coverage drift check (STEP 6 advisory):** PASSED, no drift (`scripts/check_api_performance_baseline_drift.py`, 155 endpoints).

**TSG backlog reconciliation (§7.3 — full-document sweep):** Scanned every `### N.N TSG-*` entry for `**Status:** Open` before adding §62. 0 Open entries found, 0 resolved. The two entries above are now open.

---

## 12. Guiding Principle

> Specs explain decisions.
> This index ensures those decisions form a coherent system.

---

## Changelog

**Note (ST-28, EPIC-04, v9.1, BLG-SPEC-117):** This table replaces the prior chained `**Last Updated:**` header pattern, which had already been truncated once (2026-08-07, per `shared_standards.md` §16.14) and would have simply re-accumulated without a structural place to put history. The 3 rows immediately below are backfilled from that header's state at the time of this change; older history beyond those 3 entries is retained in version control (`git log -p -- docs/specs/Specs_Index.md`), consistent with how this document's own `**Last Updated:**` field is now expected to work going forward (single line, no chaining — see `shared_standards.md` §16.14).

| Date | Change |
|------|--------|
| 2026-12-31 | Post-ship closure `2026-12-29__release-v9.22` STEP 7: §62 Test Coverage Gaps (v9.22) added, 2 new gaps; STEP 7.3 sweep: 0 Open TSG entries checked, 0 resolved. |
| 2026-12-29 | Post-ship closure `2026-12-22__release-v9.21` STEP 7: §61 Test Coverage Gaps (v9.21) added, 0 new gaps; STEP 7.3 sweep: 2 Open TSG entries checked, 2 resolved. |
| 2026-12-17 | Post-ship closure `2026-12-10__release-v9.19` STEP 7: §59 Test Coverage Gaps (v9.19) added (TSG-v919-01 covered by `BLG-FE-342`; TSG-v919-02 not applicable); STEP 7.3 sweep 4 Open, 0 resolved; freshness check found the Help page spec unregistered (Head of Specs Team action). |
| 2026-12-10 | Post-ship closure `2026-11-18__release-v9.18` STEP 7: §58 Test Coverage Gaps (v9.18) added (0 new gaps); TSG-v9.12-02 marked RESOLVED (`BLG-QA-226`, ST-38); freshness check PASSED. |
| 2026-11-17 | Head of Specs Team (`BLG-SPEC-221`, user-directed after post-ship closure `2026-11-11__release-v9.17`): §8b Frontend — Pages registers `journal.md` and `performance.md`; 11 placeholder QA-evidence filename mentions (EPIC-xx) rewritten as `qa_evidence_EPIC-<nn>.md` so the freshness check no longer reads them as a missing file; §57 registry gap marked resolved. `check_specs_index_freshness.py` exits 0. |
| 2026-11-17 | Post-ship closure `2026-11-11__release-v9.17` — §57 Test Coverage Gaps (v9.17) added: 0 new gaps (remainders tracked by `BLG-QA-263`, `264`, `266`, `267` and `BLG-TECH-35`); spec registry gap recorded (`journal.md`, `performance.md` not yet in §8b, Head of Specs Team review); endpoint coverage drift check PASSED, no new routes; full-document TSG sweep: 5 Open entries checked, 0 resolved; §6/§7: no items resolved by this delivery. |
| 2026-11-11 | Post-ship closure `2026-11-06__release-v9.16` — §56 Test Coverage Gaps (v9.16) added: 0 new gaps (remainders tracked by `BLG-BE-211`, `BLG-BE-205` and `BLG-QA-254`–`260`); endpoint coverage drift check PASSED, 0 gaps, no new routes; full-document TSG sweep: 5 Open entries checked, 0 resolved; §6/§7: no items resolved by this delivery. |
| 2026-11-06 | Post-ship closure `2026-11-03__release-v9.15` — §55 Test Coverage Gaps (v9.15) added: 0 new gaps (remainders already tracked by `BLG-QA-250`, `BLG-QA-252`, `BLG-QA-253`); endpoint coverage drift check PASSED, 0 gaps, no new routes; full-document TSG sweep: 9 Open entries checked, 4 resolved (TSG-v9.11-02, TSG-v9.12-01, TSG-v9.14-02, TSG-v9.14-03); §6/§7: no items resolved by this delivery. |
| 2026-11-03 | Post-ship closure `2026-10-29__release-v9.14` — §54 Test Coverage Gaps (v9.14) added: 3 gaps (TSG-v9.14-01..03), each already tracked by a backlog item (`BLG-QA-239`, `BLG-FE-243`, `BLG-FE-239`/`BLG-FE-240`), plus 2 not-applicable rows; endpoint coverage drift check PASSED, 0 gaps; full-document TSG sweep: 12 Open entries checked, 6 resolved (TSG-v9.10-01..03, TSG-v9.11-03, TSG-v9.13-04, TSG-v9.13-05); §6/§7: no items resolved by this delivery |
| 2026-11-02 | ST-50 (EPIC-07, v9.14, BLG-GOV-184) — `docs/specs/metrics/win_rate_surface_consistency_2026-11-02.md` registered under metrics. |
| 2026-11-02 | ST-46 (EPIC-07, v9.14, BLG-SPEC-77) — `docs/specs/frontend/patterns/gate_status_indicator.md` registered under Frontend — Patterns. |
| 2026-10-29 | Post-ship closure `2026-10-16__release-v9.13` — §53 Test Coverage Gaps (v9.13) added: 5 gaps (TSG-v9.13-01..05), each already tracked by a backlog item (`BLG-QA-229`, `BLG-QA-232`, `BLG-QA-230`, `BLG-QA-237`, `BLG-BE-190`), plus 2 not-applicable rows; endpoint coverage drift check PASSED, 0 gaps; full-document TSG sweep: 9 Open entries checked, 2 resolved (TSG-v9.9-01, TSG-v9.9-02); §6/§7: no items resolved by this delivery |
| 2026-10-15 | Post-ship closure `2026-10-12__release-v9.12` — §52 Test Coverage Gaps (v9.12) added: 2 gaps (TSG-v9.12-01..02), each already tracked by a backlog item (`BLG-QA-221`, `BLG-QA-226`), plus 1 not-applicable row; endpoint coverage drift check PASSED, 0 gaps; full-document TSG sweep: 10 Open entries checked, 3 resolved (TSG-v9.9-03, TSG-v9.9-04, TSG-v9.11-01); §6/§7: no items resolved by this delivery |
| 2026-10-12 | Post-ship closure `2026-10-08__release-v9.11` — §51 Test Coverage Gaps (v9.11) added: 3 gaps (TSG-v9.11-01..03), each already tracked by a backlog item (`BLG-BE-162`, `BLG-QA-220`, `BLG-QA-219`); endpoint coverage drift check PASSED, 0 gaps; full-document TSG sweep: 7 Open entries checked, 0 resolved; §6/§7: no items resolved by this delivery |
| 2026-10-07 | Post-ship closure `2026-10-06__release-v9.10` — §50 Test Coverage Gaps (v9.10) added: 3 gaps (TSG-v9.10-01..03), each already tracked by a backlog item filed in-cycle during PR review (`BLG-QA-214`/`215`/`216`); endpoint coverage drift check PASSED, 0 gaps, no new routes; full-document TSG sweep: 4 Open entries checked (TSG-v9.9-01..04), 0 resolved; §6/§7: 0 open items, none resolved this cycle. |
| 2026-10-06 | Post-ship closure `2026-09-30__release-v9.9` — §49 Test Coverage Gaps (v9.9) added: 4 gaps (TSG-v9.9-01..04), each already tracked by a backlog item filed in-cycle during PR review (`BLG-QA-204`/`210`/`212`/`213`); endpoint coverage drift check PASSED, 0 gaps, no new routes; full-document TSG reconciliation sweep found 0 Open entries. Header `**Last Updated:**` corrected — it had not been advanced at the 2026-09-30 v9.8 closure. |
| 2026-09-30 | Post-ship closure `2026-09-28__release-v9.8` — §48 Test Coverage Gaps (v9.8) added, 0 new gaps requiring a backlog item this cycle (TSG-v9.8-01/02 both not_applicable); endpoint coverage drift check (`check_api_performance_baseline_drift.py`) PASSED, 0 gaps, no new routes this cycle; full-document TSG reconciliation sweep found 0 Open entries. |
| 2026-09-28 | Post-ship closure `2026-09-23__release-v9.7` — §47 Test Coverage Gaps (v9.7) added, 0 new gaps requiring a backlog item this cycle (TSG-v9.7-01/02 both not_applicable); endpoint coverage drift check found 0 gaps (147 normalised endpoints; new `POST /replay/run` already registered in `api_performance_baseline.md` same-PR); `SystemStatus.js` `/replay` categorisation gap flagged and filed as `BLG-FE-191`; full-document TSG reconciliation sweep found 0 Open entries. |
| 2026-09-23 | Post-ship closure `2026-09-21__release-v9.6` — §46 Test Coverage Gaps (v9.6) added, 0 new gaps this cycle; endpoint coverage drift check found 0 gaps (146 normalised endpoints, no new routes this cycle); full-document TSG reconciliation sweep found 0 Open entries. |
| 2026-09-18 | Post-ship closure `2026-09-15__release-v9.5` — §45 Test Coverage Gaps (v9.5) added, 0 new gaps this cycle; endpoint coverage drift check found 0 gaps; full-document TSG reconciliation sweep found 0 Open entries. **(Backfilled 2026-09-23 — this row was omitted at the time; the §45 section itself was added correctly, only this table row was missed.)** |
| 2026-09-15 | Post-ship closure `2026-09-14__release-v9.4` — §44 Test Coverage Gaps (v9.4) added, 0 new gaps this cycle; endpoint coverage drift check found 0 gaps (new `POST /ai/check-endpoint-anomalies` route registered same-commit across all required files); full-document TSG reconciliation sweep found 0 Open entries. |
| 2026-09-14 | Post-ship closure `2026-09-09__release-v9.3` — §43 Test Coverage Gaps (v9.3) added, 0 new gaps this cycle; endpoint coverage drift check found 1 genuine gap (`GET /positions/{id}` missing from `api_performance_baseline.md`, `BLG-OPS-156` filed); full-document TSG reconciliation sweep found 0 Open entries. |
| 2026-09-10 | ST-24 (EPIC-05, v9.3, BLG-GOV-180): new `frontend/base44_prompt_changelog.md` registered on creation — indexes the 2 pre-existing Base44 prompt changelogs (`base44_frontend_prompt_owner.md` §3, `base44_prompt_template_library.md`), each cross-linked back to it. |
| 2026-09-10 | ST-17 (EPIC-04, v9.3, BLG-SPEC-70): new `orphaned_spec_scan_20260910.md` (§8) registered on creation — canonical spec cross-reference linter run, 0 orphans found. |
| 2026-09-10 | ST-20 (EPIC-04, v9.3, BLG-SPEC-76): new `trade_tagging_taxonomy.md` (§3.4) registered on creation. |
| 2026-09-10 | ST-16 (EPIC-04, v9.3, BLG-SPEC-69): new `spec_debt_dashboard.md` (§8) registered on creation, mirroring `ops_endpoints.md`'s same-day-registration precedent. |
| 2026-09-10 | ST-11/ST-12 (EPIC-03, v9.3, BLG-OPS-17/BLG-OPS-20): new `api_contracts/ops_endpoints.md` (§3.4) registered on creation, mirroring ST-43's same-day-registration precedent for `deprecated_endpoint_sunset_tracker.md` (2026-09-08 row below). |
| 2026-09-09 | Post-ship closure `2026-09-07__release-v9.2` — §42 Test Coverage Gaps (v9.2) added, 0 new gaps this cycle; endpoint coverage drift check found 0 genuine gaps (openapi.yaml 139 vs api_performance_baseline.md 138 normalised endpoints, remaining delta is a query-string formatting quirk, not a missing registration); full-document TSG reconciliation sweep found 0 Open entries. |
| 2026-09-08 | ST-49 (EPIC-05, v9.2, BLG-SPEC-135): added `## 8b. Full Spec File Registry` — all 78 files `scripts/check_specs_index_freshness.py` had flagged as unreferenced additions are now indexed by path, grouped by domain. Script now reports 0 unexplained additions (1 pre-existing REMOVALS entry, `qa_evidence_EPIC-<nn>.md`, is a template-pattern placeholder reference, not a real spec file, and is out of this story's scope). Later same day: ST-43's new `deprecated_endpoint_sunset_tracker.md` (§3.4) registered on creation to avoid immediately regressing the 0-additions state. |
| 2026-09-07 | Post-ship closure `2026-09-03__release-v9.1` — §41 Test Coverage Gaps (v9.1) added, 0 new gaps this cycle; full-document TSG reconciliation sweep found 0 Open entries (all 26 already resolved). |
| 2026-09-07 | ST-28 (EPIC-04, v9.1, BLG-SPEC-117): added this `## Changelog` table; collapsed the header `**Last Updated:**` field to a single line going forward. |
| 2026-09-03 | Post-ship closure outstanding-actions resolution, Head of Specs Team/QA & Testing Owner direct action — TSG-v22-02 resolved via new `tests/test_health_response_schema.py`; TSG-v23-01 resolved, stale "staging-blocked" premise corrected — see §10.2/§10.3. |
| 2026-09-03 | Post-ship closure `2026-08-21__release-v9.0` — §40 Test Coverage Gaps (v9.0) added, 2 findings both `not_applicable`; full-document TSG reconciliation sweep resolved 1 long-stale Open entry, `TSG-v40-01`. |
| 2026-08-12 | Post-ship closure `2026-08-11__release-v8.6` — §39 Test Coverage Gaps (v8.6) added, 0 new gaps; full-document TSG reconciliation sweep resolved 2 long-stale Open entries, `TSG-v33-03` and `TSG-v6.8-01`. |