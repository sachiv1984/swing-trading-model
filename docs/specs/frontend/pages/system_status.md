# system_status.md

**Owner:** Frontend Specifications & UX Documentation Owner
**Class:** Class 1
**Status:** Canonical
**Version:** 1.6
**Last Updated:** 2026-12-29 (v9.22 design gate — §Endpoint Test Results: skipped checks counted and shown separately); prior — 2026-12-22 (v9.21 design gate — §Stop Freshness Panel: age format rounds before choosing hours or days and clamps negative ages; the panel follows Refresh Health and Auto-refresh; Retry on the unavailable state; never-recalculated hint; threshold rejected, Product Owner 2026-12-22); prior — 2026-10-29 (v9.14 design gate — ST-28/BLG-FE-217: `/reports` endpoints group under Analytics; the Replay row corrected to the shipped Analytics mapping); prior history retained — see prior entries in version control
**Design Source (v1.6 additions):** docs/design/2026-12-29__release-v9.22/system-status-skipped-checks/decision_record.md
**Design Source (v1.5 stop freshness formats, refresh and states):** docs/design/2026-12-22__release-v9.21/stop-freshness/decision_record.md
**Design Source (v1.3 stop freshness):** docs/design/2026-10-16__release-v9.13/stop-freshness-status/decision_record.md
**Design Source (v1.2 endpoint category labels):** docs/design/2026-09-28__release-v9.8/system-status-replay-categorisation/decision_record.md
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md

## Purpose & User Goals
The System Status page provides users with visibility into the health of the application’s data sources and operational processes.  
Its goal is to increase user confidence by clearly showing whether the system is functioning normally and whether key services (such as data fetching, pricing, analysis, or settings) are operating correctly.

Users should be able to:
- Confirm that the application is connected and working  
- Understand whether any data source is delayed, stale, or unavailable  
- Recognize whether their actions (position entry, exit, cash management) might be impacted  
- Access relevant troubleshooting steps  

---

## Layout Structure

### Header (global)
- App name/logo  
- Navigation  
- Theme toggle  

### Main Content

#### System Health Overview
A high‑level indicator showing:
- Overall system status (e.g., “All Systems Operational”, “Degraded”, “Service Disruption”)  
- Timestamp of last successful check  

#### Individual Service Cards
Each card displays the health of a specific system:

- **Portfolio Service**  
  - Retrieves portfolio summary and historical values  
  - Shows last update time  

- **Positions Service**  
  - Fetches live position data including prices, stops, tags, notes  
  - Indicates if any values are delayed or could not refresh  

- **Trades Service**  
  - Provides closed‑trade history and journal records  
  - Shows whether trade data is complete  

- **Market Data Service**  
  - Provides price updates, ATR values, and FX rates  
  - Indicates when market data is stale  
  - Highlights if risk regime data is out of date  

- **Settings Service**  
  - Manages strategy and fee configurations  
  - Confirms ability to read and write settings  

- **Journal & Tag Service**  
  - Validates that note updates and tag autocomplete are available  

Each card includes:
- Service name  
- Status indicator (e.g., OK, Delayed, Unavailable)  
- Description of any detected issues  
- Last successful update timestamp  

---

## Stop Freshness Panel (v1.3 — ST-10, BLG-SPEC-188)

**Design source:** `docs/design/2026-10-16__release-v9.13/stop-freshness-status/decision_record.md`

A full-width card placed after Component Health Checks and before Endpoint Tests. It reports how recently open-position stops were recalculated (§7.1), using the metric defined in `metrics_definitions.md`. The figures come from the backend, not computed in the browser.

| Element | Display | `data-testid` |
|---------|---------|---------------|
| Heading | "Stop Freshness" | — |
| Median age | "Median stop age" + value | `stop-freshness-median` |
| Maximum age | "Oldest stop" + value + " · {TICKER}"; `title` holds the exact timestamp | `stop-freshness-max` |
| Coverage | "{k} of {n} open positions" (`k` = positions with a `stop_calculated_at`) | `stop-freshness-coverage` |
| Never recalculated | "{m} never recalculated", only when `m > 0` | `stop-freshness-never` |
| As-of | "As of {local time}" (muted) | — |

- **Age format** *(v1.5)*: a null age shows "—". A negative age is clamped to 0. The age is rounded to one decimal first: below 48.0 it shows as hours with one decimal ("18.4 h"). Otherwise it is rounded to whole hours and shown as days and hours ("3 d 6 h"). Examples: 47.94 → "47.9 h"; 47.96 → "2 d 0 h"; −0.4 → "0.0 h"; 77.4 → "3 d 5 h".
- NULL `stop_calculated_at` positions are excluded from the median and maximum and counted as never recalculated.
- **Neutral display:** no status colour or threshold. *(v1.5)* The Product Owner decided on 2026-12-22 not to add one; the rationale is on `metrics_definitions.md` §Stop Freshness's "Threshold: none" line.
- **Refresh** *(v1.5)*: **Refresh Health** also refetches `GET /positions/stop-freshness`. With **Auto-refresh** on, the panel uses the health query's interval (5 s). "As of" comes from each response's `as_of`. During a refetch the figures stay; there is no skeleton.
- **Never-recalculated hint** *(v1.5)*: when `never_recalculated > 0`, a muted line under "{m} never recalculated" (`text-xs text-slate-600 dark:text-slate-400`, `data-testid="stop-freshness-never-hint"`) reads "A stop is first recalculated after the position's grace period ends, by the nightly job or when Positions loads." Hidden at 0.
- **States:** no open positions shows "No open positions." (muted). Source unavailable shows "Stop freshness unavailable." (muted, `stop-freshness-unavailable`), then *(v1.5)* a "Retry" text button (`data-testid="stop-freshness-retry"`) that refetches the panel only. It leaves the rest of the page unaffected. Loading shows a single-line `Skeleton`.
- **Tokens:** card `bg-white dark:bg-slate-800/50 border-slate-200 dark:border-slate-700/50`; values `text-slate-900 dark:text-white`; labels `text-slate-600 dark:text-slate-400` (`design_system.md` §Light-Theme Colour Tokens).

**§13:** display only.

---

## Key Components Used
- Status cards  
- Health indicator icons  
- Timestamp labels  
- Error explanation text blocks  

---

## Endpoint Test Results (v1.6)

**Design source:** `docs/design/2026-12-29__release-v9.22/system-status-skipped-checks/decision_record.md`

*Built by ST-40 (BLG-BE-258).* On the live app, checks that change data are not run. Each such result has `status: "skipped"`, and `summary` gains `skipped`.

- **Summary row:** Total · Passed · Failed · Errors · **Skipped: {n}** (`text-app-muted`, `data-testid="tests-skipped"`, shown when above 0) · Success Rate. Total counts every check. Success Rate = passed ÷ (total − skipped), 1 dp; "—" when every check was skipped.
- **Line under the summary**, when any were skipped (`text-xs text-app-muted`, `tests-skipped-note`): "{n} checks change data, so they are not run on the live app." (1: "1 check changes data, so it is not run on the live app.")
- **Skipped row:** `MinusCircle` icon and neutral slate surface, the endpoint name, "Not run on the live app" where a failure's text goes, and no status code or time.
- **Category badge:** passed ÷ checks run in that category. A category with only skipped checks reads "Skipped".
- **Expected refusals:** a check that expects a refusal (for example 404 for an ID that does not exist) shows as passed, with its status code.

---

## Endpoint Test Category Labels (v1.2 — ST-04, EPIC-01, v9.8, BLG-FE-191)

**Design source:** docs/design/2026-09-28__release-v9.8/system-status-replay-categorisation/decision_record.md

The endpoint test grid (`Tests {N} endpoints`, CLAUDE.md §2) groups each tested endpoint into a category chip via `categorizeEndpoint()` (`SystemStatus.js`), most-specific-pattern-first, falling back to `Other` when nothing matches:

| Category | Match | Icon | Colour |
|----------|-------|------|--------|
| Analytics | `/analytics`, `/replay`, `/reports` *(v1.4 — ST-28, BLG-FE-217)* | `BarChart3` | violet |
| Validation | `/validate` | `Shield` | emerald |
| Alerts | `/alerts`, `/price-alerts` | `Bell` | rose |
| Notifications | `/notifications` | `BellRing` | orange |
| Digest | `/digest` | `Mail` | teal |
| Portfolio | `/position`, `/portfolio` | `Database` | green |
| Trading | `/trades`, `/saved-filters` | `Activity` | cyan |
| Cash Management | `/cash` | `Zap` | amber |
| Market Data | `/signals`, `/market` | `Globe` | indigo |
| Configuration | `/settings` | `Settings` | purple |
| AI | `/ai` | — | (no dedicated icon/colour entry; renders with `Other`'s styling under its own `"AI"` label — pre-existing gap, out of this story's scope) |
| Core | `/health`, exact `GET /`, `/changelog` | `Server` | blue |
| Other | anything else | `HelpCircle` | slate |

**v1.4 (ST-28, BLG-FE-217):** `/reports/*` endpoints group under **Analytics**, matching the app's navigation (`src/Layout.js`: Reports sits in the Analytics group) and the precedent `SystemStatus.js` set for `/replay`. The `/reports` case is checked with the other specific patterns, before Core. No `/reports/*` endpoint appears under Other. The v1.2 table's separate Replay row (`RefreshCw`, pink) is removed: the shipped code maps `/replay` to Analytics (`SystemStatus.js` `categorizeEndpoint()`, comment citing ST-04, v9.8), so the row described a category that was never rendered. Design source: no new record; the v9.8 nav-taxonomy precedent applies.

This section records the current scheme as of v9.8; it does not attempt to reconcile the rest of this page's spec (written for an earlier, higher-level health-card view) with the shipped endpoint-test-grid feature.

---

## States

### Normal Operation
- All service cards show green/healthy state  
- No warnings or delays  
- Dashboard and Positions pages expected to load normally  

### Degraded State
Possible causes:
- Delayed market data  
- Partial failure in position or trade history fetch  
- Tag service unavailable  
- Settings temporarily inaccessible  

User impact:
- Some metrics may appear stale  
- Journal changes may temporarily fail  
- Exit/entry workflows may require retries  

### Outage State
When one or more major services fail:
- Prominent message explaining which service is unavailable  
- Clear guidance on what features are impacted (e.g., “Exiting positions is currently unavailable”)  
- Retry button to attempt reconnection  

---

## Responsive Behavior
- Cards stack vertically on narrow screens  
- Health indicators shift from icon‑left to icon‑top layout on mobile  
- Long service descriptions collapse into expandable accordions for readability  
- Timestamps wrap beneath labels in small viewports  

---

## UX Notes
- Status must be readable at a glance using color, iconography, and concise language  
- Avoid technical jargon; status messages should be user‑friendly  
- Display the most recent update time clearly to reassure users about data freshness  
- When issues occur, present next steps (“Try again”, “Check internet connection”, etc.)  
- Ensure error states never block access to unrelated parts of the application  

---
