**Owner:** Frontend Specifications & UX Documentation Owner
**Class:** Supporting Document (Class 2)
**Status:** Active
**Version:** 1.14
**Last Updated:** 2026-12-31 (v9.23 design gate — UK rows show a dash for earnings; 60-second retry); prior — 2026-12-17 (v9.20 design gate — ST-01/BLG-FE-345: §Keyboard Sorting on the Price, ATR and Signal headers); prior — 2026-11-24 (ST-33, EPIC-06, v9.18, BLG-FE-294 — Known Deviations row: a failed earnings lookup is held 60 s, Product Owner ruling); prior history retained — see prior entries in version control
**Design Source (v1.11 Plan this):** docs/design/2026-11-06__release-v9.16/signal-to-plan-flow/decision_record.md
**Design Source (v1.10 button fills):** docs/design/2026-10-16__release-v9.13/coloured-button-fills/decision_record.md
**Design Source (v1.8 column architecture):** docs/design/2026-09-28__release-v9.8/screener-watchlist-shared-column-definitions/decision_record.md
**Design Source (v1.7 CSV export):** docs/design/2026-09-21__release-v9.6/screener-watchlist-csv-export/decision_record.md
**Design Source (v1.5):** docs/design/2026-09-14__release-v9.4/loading-skeleton-standardisation/decision_record.md
**Design Source (v1.4):** docs/design/2026-08-08__release-v8.5/regime-distribution-panel/decision_record.md
**Design Source (v1.3):** docs/design/2026-06-19__release-v6.0/screener-quality-telemetry/ux_spec.md
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md
**Schema reference:** docs/specs/screener_results_schema.md
**API contract:** docs/specs/api_contracts/screener_api_contract.md
**Strategy reference:** claude/strategy/strategy_rules.md §11

---

# screener_results.md — Screener Results Page

**Purpose:** The Screener Results page surfaces the output of the Arc 1 strategy-rules screener engine (DS-01). It shows which tickers currently pass the user's strategy filters, ranked by momentum signal strength. The page enables the user to review candidates and promote them to the watchlist.

**Implementation status:** DS-02 (page implementation) is deferred to v3.0. This spec is the UX prerequisite for DS-02 — authoritative before implementation begins.

---

## 1. Purpose and User Goals

Users should be able to:

- See which tickers pass their strategy filters right now (regime gate, ATR gate, signal gate)
- Understand why a ticker passes (regime status, ATR, signal score)
- See sector/industry context for concentration awareness
- Check recent news headlines for each candidate (display-only)
- Understand how fresh the results are and trigger a manual refresh
- Promote a candidate to the watchlist for deeper research (DS-07)

---

## 2. Navigation and Route

- Top-level nav item: **"Screener"**
- Route: `/screener`
- Page title: **"Screener"**

---

## 3. API Reference

- `GET /screener/results` — fetch screener result records (paginated); response envelope includes run quality fields: `tickers_requested` (int), `tickers_loaded` (int), `tickers_failed` (string[]), `last_full_run_utc` (ISO 8601), `run_quality` (FULL|DEGRADED|FAILED). Legacy fields `degraded_run` (boolean) and `failure_rate` (float) are deprecated in v6.0 — replaced by the run quality panel (§12)
- `POST /screener/run` — trigger a new screener run
- Canonical contract: `docs/specs/api_contracts/screener_api_contract.md`
- Schema: `docs/specs/screener_results_schema.md`

---

## 4. Column Layout

The screener results are displayed in a table/list with the following columns:

| Column | Field | Description |
|--------|-------|-------------|
| Ticker | `ticker` | Ticker symbol |
| Market | `market` | US or UK |
| Price | `price` | Last close price in `currency` |
| ATR | `atr` | 14-day ATR. Displayed with currency suffix (e.g. `$18.50` or `£0.85`) |
| Regime | `regime_status` | `risk_on` → green chip "Risk On"; `risk_off` → red chip "Risk Off" |
| Signal | `signal_score` | Numeric score 0.0–1.0 displayed as percentage or bar indicator |
| Sector | `sector` | Sector classification text (or em dash `—` if null) |
| Entry Zone | `proximity_to_entry_zone` | Displayed as "Near entry" / "In zone" / "—" based on proximity value |
| Earnings | — | Days until next earnings (badge, cached client-side per ticker/market). Hidden below the `lg` breakpoint. (ST-26, EPIC-05, v9.8, BLG-SPEC-161) *(v1.12, ST-33, BLG-FE-294)* US rows only: UK rows make no earnings lookup (`strategy_rules.md` §4.2.3 is US-only) and show "—" with "US shares only" as tooltip and accessible description *(v1.14, ST-16, BLG-FE-334; they showed nothing before)*. A failed lookup (`data_status: unavailable`) shows "Unknown" (`text-xs text-app-muted`, tooltip "The earnings date could not be fetched. It will be retried.") and is held for 60 seconds, then retried *(v1.14)*; `ok` with no date shows nothing. Design source: `docs/design/2026-11-18__release-v9.18/position-data-states/decision_record.md` §4 |
| News | `news_headline_count` | Headline count badge (e.g. "3") clicking expands inline panel; also hosts the "Add to Watchlist" (see §8) and "Research" (see §11) actions in the same cell — there is no separate Actions column |

**Column ordering is fixed.** The frontend must not reorder columns without a spec update.

**Responsive behaviour:** On mobile viewport (<768px), hide the Sector and Entry Zone columns. Show Ticker, Price, Signal, and a "Details" expand.

---

## 5. Sort and Filter Controls

### 5.0 Regime History Panel (v1.4 — ST-21, BLG-FEAT-29)

A compact panel showing how the market regime has distributed across screener runs over time, distinct from the per-row `Regime` column (§4, which shows only the current run's status). Rendered above the Sort and Filter Controls (§5.1–5.2) — page-level context for interpreting the whole result set, shown before the user scans individual rows.

**Window selector:** Segmented button (same control pattern as the Market filter, §5.2) — **30d / 60d / All**.

**Breakdown display:** a two-segment horizontal percentage bar — green segment = % of screener runs in the selected window with `regime_status = risk_on`, red segment = % with `risk_off`, reusing the same chip colours as the per-row Regime column (§4) so the aggregate reads as the same concept scaled up. A single-line numeric readout beneath the bar, e.g. `"Risk-On 72% · Risk-Off 28% (30d)"`.

**Empty state:** if the selected window contains zero screener runs, render `DataState`'s `empty` branch (`docs/specs/frontend/design_system.md` §Data States) rather than a `0%/0%` bar, which would misleadingly imply data exists and split evenly.

**Data source:** aggregated from existing screener run history (`regime_status` per run) — no new backend concept beyond the aggregate query itself.

Design source: `docs/design/2026-08-08__release-v8.5/regime-distribution-panel/decision_record.md`.

### 5.1 Sort

Default sort: `signal_score` descending. This matches the API's default order.

User-selectable sort columns:
- Signal Score (default, descending)
- Price (ascending or descending)
- ATR (ascending or descending)

Sort state is not persisted across page refreshes.

### 5.2 Filter Controls

| Filter | Type | Options |
|--------|------|---------|
| Market | Segmented button | All / US / UK |
| Regime | Toggle | Show all / Risk-On only |
| Sector | Dropdown multiselect | All sectors + individual sector values from current result set |

Filter state is not persisted across page refreshes.

### 5.3 CSV Export (v1.7 — ST-03 BLG-FEAT-97)

**Design source:** docs/design/2026-09-21__release-v9.6/screener-watchlist-csv-export/decision_record.md

A secondary (outline) **"Download CSV"** button with the download icon — same label and weight as the Reports page's button — at the right end of the filter bar, after the Sector filter. Narrow screens: drops below the filter row, full width.

- **Rows:** exactly the rows currently displayed (after the Market/Regime/Sector filters and the current sort).
- **Columns:** the full §4 column set in display order — Ticker, Market, Price, ATR, Regime, Signal, Sector, Entry Zone, Earnings, News — **excluding the Watchlist/Research actions embedded in the News cell** (§4 — there is no separate Actions column). Viewport-independent: the mobile hiding of Sector/Entry Zone (§4) does not shrink the export. The column list is defined once and consumed by both the table and the CSV builder so the two cannot drift.
- **Header row:** the displayed header labels. **Values** are machine-readable (plain numbers with no currency symbol/grouping/%, chip labels as text — `Risk On`/`Risk Off`; `Signal` as the raw 0.0–1.0 score).
- **Format:** UTF-8, RFC 4180 quoting, no BOM, filename `screener-results-YYYY-MM-DD.csv` (local date). Client-side; nothing persisted. String cells starting with `=`, `+`, `-` or `@` are prefixed with `'` (formula-injection guard); numeric cells are unaffected.
- **States:** disabled with tooltip `"Nothing to export"` when zero rows are displayed (loading, empty, or all filtered out). On failure: Error toast (8s) `"CSV download failed. Please try again."`. No success toast; no "Generating…" state (synchronous).

---

## 6. Data Freshness Indicator

The screener results page must show the user how fresh the data is.

**Freshness badge:**
- Location: top-right of results section, below the page header
- Format: "Last screened: [relative time]" (e.g. "Last screened: 12 minutes ago")
- Derived from: `run_timestamp` field from `GET /screener/results` response
- If no run has completed: show "No screener run yet"

**Manual refresh trigger:**
- A "Refresh" button adjacent to the freshness badge
- Clicking triggers `POST /screener/run`
- While a run is in progress: button shows "Scanning..." with a spinner; button is disabled
- On run completion (poll `GET /screener/results?run_id={run_id}`): results table updates; freshness badge updates
- On error: show inline error message "Screener run failed — try again"

**Polling behaviour:** After triggering `POST /screener/run`, the frontend polls `GET /screener/results?run_id={run_id}` every 5 seconds until the run appears in results. Maximum 60 seconds of polling; show error message on timeout.

---

## 7. Empty States

The screener results page must handle all empty states gracefully:

| Condition | Display |
|-----------|---------|
| No screener runs yet | Full-page empty state: "No screener results yet. Run your first screen." + Scan button (`bg-emerald-700 hover:bg-emerald-800 text-white`, v1.10) |
| All tickers filtered (post-filter) | In-table empty state: "No tickers match your current filters. Adjust filters to see results." |
| No tickers pass strategy gates | Full-page empty state: "No tickers pass your current strategy filters. This may indicate a risk-off market regime." + link to Strategy Settings |
| No Alpaca data available (US tickers) | Inline data-source warning banner: "US market data using Yahoo Finance fallback — Alpaca data temporarily unavailable." Show results using fallback data |
| Stale data (last run >24 hours ago) | Yellow warning badge: "Results may be stale — last screened [time]" + Refresh button |

---

## 8. Watchlist Promotion Confirmation Flow (DS-07 interaction)

When the user clicks "Add to Watchlist" on a screener result row:

1. Show an inline confirmation popover (not a full modal) with:
   - Ticker and price pre-populated
   - Target entry price field (optional, pre-populated with screener price)
   - Notes field (optional)
   - "Add to Watchlist" confirm button
   - "Cancel" dismiss

2. On confirm: call `POST /watchlist` with ticker and optional target/notes

3. On success: row shows "Added ✓" chip; "Add to Watchlist" button becomes disabled for that row in the current session

4. On error: show inline error "Could not add to watchlist — try again"

**Button fill (v1.10 — ST-25, BLG-FE-221; design source `docs/design/2026-10-16__release-v9.13/coloured-button-fills/decision_record.md`):** the "Add to Watchlist" button is `bg-emerald-700 hover:bg-emerald-800 text-white` (5.48:1 / 7.68:1). The shipped `bg-emerald-600` never rendered, because `cn()` let the default `bg-primary` win, and it would measure 3.77:1 with white text if it did.

**One-click scenario:** If the user has previously disabled confirmation (user preference setting, future scope), the confirmation popover is skipped. This preference is not in scope for v2.9 spec — document as a future enhancement.

---

## 9. News Panel (DS-06 Integration)

Each result row has a news headline count badge. Clicking the badge expands an inline news panel for that ticker.

**Expanded news panel:**
- Shows up to 10 recent headlines (from `news_headlines` array)
- Each headline: headline text + publication date (relative time, e.g. "2 hours ago")
- Source name displayed if available (`source` field)
- No sentiment labels, no sentiment scores, no advisory text — display-only per BLG-GOV-16 §13 review
- "Close" link at bottom of panel to collapse

**Empty state:** "No recent news available for [ticker]."

**UK tickers:** No Alpaca news data. Hide the news badge entirely for UK tickers (do not show a 0 badge).

---

## 10. Progressive Loading Pattern (Skeleton UI)

**Canonical pattern (v1.5, ST-25, EPIC-06, v9.4, BLG-FE-174):** implements the Table/List Row Skeleton template (`base44_prompt_template_library.md` §8), backed by the shared `Skeleton` primitive (`src/components/ui/skeleton.js`, `design_system.md` §Shared UI Components → Data States) — not a standalone pattern. `SkeletonRow`/`SkeletonRows` must be composed from the shared primitive rather than a page-local implementation. No change to the visual output below (row count, per-cell shimmer). Design source: `docs/design/2026-09-14__release-v9.4/loading-skeleton-standardisation/decision_record.md`.

**Implementation confirmed (v1.6, ST-25, EPIC-06, v9.4):** `Screener.js`'s `SkeletonRow` now imports and renders `<Skeleton>` (previously a page-local `<div className="... animate-pulse">`), with a `bg-slate-700/50` className override preserving the exact pre-existing colour — the same override convention already used by `DataState.js`'s own skeleton. No visual change; `tests/e2e/screener.spec.js`'s `SC-SCR-09` passes unchanged.

While `GET /screener/results` is loading:

1. Show the column header row with filter/sort controls (non-interactive, greyed out)
2. Show 8 skeleton rows — each row shows animated shimmer for ticker, price, ATR, signal, sector columns
3. Do not show "No results" state until response has been received

On response:
- Replace skeleton rows with real data
- Activate filter/sort controls

---

## 11. Research Navigation (v3.2 — ST-04)

Each ticker row in the screener results table has a **"Research"** action (text link or secondary button) in the News column's cell, adjacent to "Add to Watchlist" (§4 — there is no separate Actions column).

| Attribute | Specification |
|-----------|---------------|
| Label | "Research" |
| Placement | News column's cell, adjacent to "Add to Watchlist" |
| Target | `/research/{ticker}` |
| Context carry | None — ticker in URL path is sufficient |

**Back navigation:** User clicking `← Back` on the research view returns to `/screener` via browser back.

### 11.1 "Plan this" Action

*Added v1.11 (ST-07, BLG-FE-255).*

**Design source:** `docs/design/2026-11-06__release-v9.16/signal-to-plan-flow/decision_record.md` §2.1

| Attribute | Specification |
|-----------|---------------|
| Label | "Plan this", `aria-label="Plan this: {TICKER}"`, `data-testid="screener-plan-this-{ticker}"` |
| Placement | Same action cell, after "Research", in the same small bordered style |
| Shown | Every result row |
| Target | `/TradePlan?ticker={ticker}&market={market}&entry_price={price}`, with `entry_price` omitted when `price` is null. No `signal_id`: the Signal Context panel shows only if a watchlisted signal exists for the ticker (`trade_plan.md` §5a.1). |
| Side effects | None. No plan is created until the user saves. |

**Design source:** `docs/design/2026-05-05__release-v3.2/screener-to-research-navigation/ux_spec.md`

---

## 12. Run Quality Panel (v6.0 — ST-04)

**Design source:** `docs/design/2026-06-19__release-v6.0/screener-quality-telemetry/ux_spec.md`

Supersedes the v3.9 degraded-run banner (`degraded_run: boolean`). Displays a structured quality panel below the page header, above the data freshness indicator (§6) and results table, covering three distinct states driven by `run_quality`.

### FULL State

| Attribute | Specification |
|-----------|---------------|
| Badge | Green — "✓ FULL" |
| Content | Loaded ratio: "{tickers_loaded} / {tickers_requested}" |
| Stale advisory | Amber sub-line "Last full run: {N} hours ago" when `last_full_run_utc` > 24h ago |

### DEGRADED State

| Attribute | Specification |
|-----------|---------------|
| Badge | Amber — "⚠ DEGRADED" |
| Content | Loaded ratio + "Results may be incomplete — {N} tickers failed to load" |
| Expandable | Chevron "Show failed tickers ▾" → expands `tickers_failed` list; collapses on new run |
| Stale advisory | As per FULL state |

### FAILED State

| Attribute | Specification |
|-----------|---------------|
| Badge | Red — "✗ FAILED" |
| Content | "Screener run failed — no results available" |
| Retry | "Retry Run" button (secondary) — fires `POST /screener/run`; spinner while running |

**§13 Compliance:** Display-only quality telemetry. No automated decisions.

**Playwright tests:** SC-SQT-01a (FULL state badge + ratio), SC-SQT-01b (FULL + stale advisory), SC-SQT-01c (DEGRADED badge + ratio + message + toggle), SC-SQT-01d (DEGRADED expand/collapse ticker list), SC-SQT-01e (FAILED badge + retry button), SC-SQT-01f (backward-compat: old response without new fields gracefully handled)

---

## 13. AC Coverage Summary (DS-02 Interaction Patterns)

This spec covers all DS-02 interaction patterns:

| DS-02 / v3.9 Interaction | Spec section |
|--------------------------|-------------|
| Column layout | §4 |
| Sort/filter controls | §5 |
| Data freshness indicator | §6 |
| Manual refresh trigger | §6 |
| Empty states | §7 |
| Watchlist promotion flow | §8 |
| News panel | §9 |
| Skeleton/progressive loading | §10 |
| Research navigation (v3.2) | §11 |
| Run quality panel — FULL/DEGRADED/FAILED states (v6.0) | §12 |
| Column definition architecture (v9.8) | §14 |

---

## 14. Column Definition Architecture (v1.8 — ST-02, EPIC-01, v9.8, BLG-FE-185)

**Design source:** `docs/design/2026-09-28__release-v9.8/screener-watchlist-shared-column-definitions/decision_record.md`

`SCREENER_COLUMNS` (`src/pages/Screener.js`) is the single definition consumed by the table header, each body cell's render logic, and the CSV export (§5.3) — one definition per column, not three independently-maintained ones. A column's label, field mapping, and render/format logic are defined once; header, cell and CSV all read from it. This is an internal architecture note, not a new interaction pattern — no visual output changes as a result.

---

## DoQ Sign-Off

- [x] Column layout, sort/filter controls, and candidate card design documented
- [x] Data freshness indicator specified (last updated timestamp + manual refresh trigger)
- [x] Empty states documented (no results, no market data, stale data)
- [x] Watchlist promotion confirmation flow documented
- [x] Progressive loading (skeleton UI) specified
- [x] All DS-02 interaction patterns covered
- Signed off by: Sprint Execution Engine (autonomous class)
- Date: 2026-04-23
- Comments: Autonomous class sign-off — all four qualifying criteria met (all stories autonomous, all AC code-review-verifiable, no frontend implementation, engine signer populated). DS-02 implementation deferred to v3.0; this spec is the prerequisite.

---

## Known Deviations

| ID | Description | Canonical requirement | Priority | Target resolution | Owner | Backlog reference |
|----|-------------|----------------------|----------|------------------|-------|------------------|
| DEV-01 | News panel not displayed on screener results page (DS-02 portion of DS-06 AC-1). The `GET /news/{ticker}` backend endpoint is available; UI attachment to the screener results page is deferred pending DS-02 page implementation in v3.0. | §9 News Panel: "display on screener results page" (ST-07 AC-1). DS-02 implementation is a prerequisite. | P3 | v3.0 (DS-02 — screener results page implementation) | Backend Engineering Patterns Owner + Frontend Specifications & UX Documentation Owner | BLG-FE-18 |
| DEV-EPIC06-ST33-01 | A failed earnings lookup (`data_status: unavailable`, or a failed request) is held 60 seconds in the session cache, so the first render after that retries; it is still never cached for the session (`src/hooks/useEarnings.js`). Product Owner ruling 2026-11-24, after the ST-33 code review found every remount re-sent every failed lookup while Yahoo throttled. | §4 Earnings: "A failed lookup … is not cached" | P3 | Resolved 2026-12-31 (v9.23 design gate, v1.14): §4 now states the 60 seconds | Frontend Specifications & UX Documentation Owner | Accepted as-is (PO ruling); `qa_evidence_EPIC-06.md` (v9.18) |

---

## Keyboard Sorting (v9.20 design gate)

**Design source:** `docs/design/2026-12-17__release-v9.20/keyboard-and-reflow/decision_record.md` §2 (approved 2026-12-17).

The Price, ATR and Signal headers use the shared `SortableHeader` (replacing `Screener.js` `SortHeader`): a `<button type="button">` inside the `th` with `FOCUS_RING`, the existing chevrons (`aria-hidden`), and `aria-sort` on the active column only. Enter and Space sort; the sort cycling is unchanged.

---

## Changelog

| Version | Date | Change |
|---------|------|--------|
| 1.14 | 2026-12-31 | v9.23 design gate: UK rows show a dash for earnings; 60-second retry. Design sources: `docs/design/2026-12-31__release-v9.23/splits-and-earnings/decision_record.md`. Approved by Head of UX & Design + Product Owner. |
| 1.13 | 2026-12-17 | v9.20 design gate — ST-01 (BLG-FE-345): §Keyboard Sorting. Design source: `docs/design/2026-12-17__release-v9.20/keyboard-and-reflow/decision_record.md`. Approved by Head of UX & Design + Product Owner. |
| 1.12 | 2026-11-18 | v9.18 design gate (ST-33, BLG-FE-294): Earnings column shows "Unknown" for a failed lookup, not cached; UK rows make no lookup (decision recorded here, per the story's AC). Design source: `docs/design/2026-11-18__release-v9.18/position-data-states/decision_record.md`. Head of UX & Design sign-off: 2026-11-18. Product Owner approved: 2026-11-18. Head of Specs Team confirmed. |
| 1.11 | 2026-11-06 | v9.16 design gate — new §11.1 "Plan this" (ST-07, EPIC-02, BLG-FE-255): on every result row, after "Research", opens a pre-filled, unsaved Trade Plan (ticker, market, entry price). Design source: `docs/design/2026-11-06__release-v9.16/signal-to-plan-flow/decision_record.md`. |
| 1.10 | 2026-10-16 | v9.13 design gate — ST-25 (EPIC-04, BLG-FE-221): "Add to Watchlist" and the empty-state Scan button are `bg-emerald-700 hover:bg-emerald-800 text-white`. Their authored `bg-emerald-600` never rendered and fails AA with white text. Design source: `docs/design/2026-10-16__release-v9.13/coloured-button-fills/decision_record.md`. Head of UX & Design sign-off: 2026-10-16. Product Owner approved: 2026-10-16. Head of Specs Team confirmed. |
| 1.9 | 2026-09-29 | ST-26 (EPIC-05, v9.8, BLG-SPEC-161): §4/§5.3 corrected to match live `SCREENER_COLUMNS` — added the missing Earnings column (present in code since an earlier cycle but never documented) and replaced the stale separate "Actions" column with its actual shape (Watchlist + Research actions live inside the News cell, not a distinct column). No code change. Authority: Head of Specs Team. |
| 1.8 | 2026-09-28 | v9.8 design gate — ST-02 (EPIC-01, BLG-FE-185): added §14 Column Definition Architecture — `SCREENER_COLUMNS` documented as the single source for header, body cell and CSV value. No visual change. Design source: `docs/design/2026-09-28__release-v9.8/screener-watchlist-shared-column-definitions/decision_record.md`. Authority: Head of Specs Team. |
| 1.7 | 2026-09-21 | v9.6 design gate — ST-03 (EPIC-01, BLG-FEAT-97): added §5.3 CSV Export — "Download CSV" button in the filter bar; exports displayed (filtered/sorted) rows and the full §4 columns except Actions; machine-readable values; UTF-8/RFC 4180, dated filename, formula-injection guard; disabled at zero rows. Design source: `docs/design/2026-09-21__release-v9.6/screener-watchlist-csv-export/decision_record.md`. Authority: Head of Specs Team. |
| 1.6 | 2026-09-15 | v9.4 sprint execution — ST-25 (EPIC-06, BLG-FE-174): §10 implementation confirmed — `Screener.js`'s `SkeletonRow` refactored to compose from the shared `Skeleton` primitive (`bg-slate-700/50` override preserves colour). No visual/row-count change. `SC-SCR-09` passes unchanged. |
| 1.5 | 2026-09-14 | v9.4 design gate — ST-25 (EPIC-06, BLG-FE-174): §10 Progressive Loading Pattern now cites the canonical loading-skeleton pattern — Table/List Row Skeleton template (`base44_prompt_template_library.md` §8) backed by the shared `Skeleton` primitive, superseding the implicit assumption that `SkeletonRow` was a standalone pattern. No visual/row-count change. Design source: `docs/design/2026-09-14__release-v9.4/loading-skeleton-standardisation/decision_record.md`. Head of UX & Design sign-off: 2026-09-14. Product Owner approved: 2026-09-14. Head of Specs Team confirmed. |
| 1.4 | 2026-08-08 | v8.5 design gate — ST-21 (EPIC-06, BLG-FEAT-29): added §5.0 Regime History Panel — rolling 30d/60d/All window selector (Segmented button, reusing the Market filter pattern) and a two-segment percentage breakdown bar (risk-on/risk-off), reusing the per-row Regime column's chip colours. Design source: `regime-distribution-panel/decision_record.md`. Approved: Head of UX & Design + Product Owner 2026-08-08. Head of Specs Team confirmed. |
| 1.3 | 2026-06-19 | v6.0 design gate — §12 replaced: Degraded Run Warning Banner (v3.9) superseded by Run Quality Panel with FULL/DEGRADED/FAILED states, loaded ratio, expandable failed ticker list, stale advisory, and retry prompt. §3 API reference updated: new response fields (tickers_requested, tickers_loaded, tickers_failed, last_full_run_utc, run_quality); legacy degraded_run/failure_rate deprecated. Design source: screener-quality-telemetry/ux_spec.md. Approved: Product Owner 2026-06-19. Head of Specs Team confirmed. |
| 1.2 | 2026-05-21 | v3.9 design gate — added §12 Degraded Run Warning Banner (ST-04: banner when degraded_run: true, percentage text, amber style, SC-SCR-DEG-01/02). §3 API reference updated to note degraded_run and failure_rate fields. Design source: degraded-run-banner/ux_spec.md. Approved: Product Owner 2026-05-21. Head of Specs Team confirmed. |
| 1.1 | 2026-05-05 | v3.2 design gate — added §11 Research Navigation (ST-04); added Actions column to §4 column layout. Design source: screener-to-research-navigation/ux_spec.md. |
| 1.0 | 2026-04-23 | Initial spec. |
