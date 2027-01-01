**Owner:** Frontend Specifications & UX Documentation Owner
**Class:** Supporting Document (Class 2)
**Status:** Active
**Version:** 0.12
**Last Updated:** 2026-12-31 (v9.23 design gate — UK rows make no earnings lookup; 60-second retry); prior — 2026-11-24 (ST-33, EPIC-06, v9.18, BLG-FE-294 — new Known Deviations section: a failed earnings lookup is held 60 s, Product Owner ruling); prior — 2026-11-18 (v9.18 design gate — ST-33/BLG-FE-294: Earnings Cell with Unknown state); prior history retained — see prior entries in version control
**Design Source (v0.9 column architecture):** docs/design/2026-09-28__release-v9.8/screener-watchlist-shared-column-definitions/decision_record.md
**Design Source (v0.8 CSV export):** docs/design/2026-09-21__release-v9.6/screener-watchlist-csv-export/decision_record.md
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md
**Design Source:** docs/design/2026-03-18__release-v2.1/watchlist/ux_spec.md
**Design Source (v0.3 research indicator):** docs/design/2026-05-09__release-v3.3/trade-plan-quick-wins/ux_spec.md §F
**Design Source (v0.4 bulk actions):** docs/design/2026-07-17__release-v7.5/bulk-actions-toolbar/ux_spec.md
**Design Source (v0.5 staleness indicator):** docs/design/2026-07-27__release-v7.9/watchlist-staleness-review/ux_spec.md

---

# watchlist.md — Watchlist

## Purpose & User Goals

The Watchlist page lets the user monitor tickers that are not yet active positions. It surfaces entry signal status, target entry price, and stop fields per ticker, allowing the user to track candidates and move them into a position entry when signals become favourable.

Users should be able to:
- View all monitored tickers with current entry signal status
- See target entry and stop prices per ticker
- Add, edit, and remove watchlist entries
- Open the position entry modal pre-populated with a watchlist entry's data

---

## Navigation & Route

- Top-level nav item: **"Watchlist"**
- Route: `/watchlist`
- Page title: **"Watchlist"**

---

## API Reference

- **Endpoint:** `GET /watchlist` — list all watchlist entries
- **Create:** `POST /watchlist`
- **Update:** `PATCH /watchlist/{id}`
- **Delete:** `DELETE /watchlist/{id}`
- **Canonical contract:** `docs/specs/api_contracts/watchlist_endpoints.md`

---

## Page Header

- H1: **"Watchlist"**
- Right-aligned action group: **"Download CSV"** (secondary/outline, v0.8 — see §CSV Export) immediately left of **"+ Add Ticker"** (primary action)

---

## Watchlist Table

One row per watchlist entry. Default sort: entry signal status (Active first, then Watch, then No Signal), then alphabetically by ticker within each group.

### Columns

| Column | Source | Notes |
|--------|--------|-------|
| Ticker | `ticker` | Uppercase. Clicking the ticker opens the edit modal. |
| Market | `market` | Badge pill: "UK" / "US" |
| Entry Signal | `signal_status` | See Signal Status Values below. |
| Added | `added_at` | *(v7.9 — ST-01, BLG-FEAT-66)* Days on watchlist — see §Staleness Indicator. **Placement correction (v0.6):** the ux_spec.md design placed this "after Research, before Target Entry", but the shipped table's actual column order has Research much later (after Earnings, before News) — that description assumed an order the implementation doesn't have. Placed here instead (after Entry Signal, before Target Entry) to honour the design's own stated rationale: signal/status metadata columns first, then price fields — this is where that metadata group actually ends in the shipped table. |
| Target Entry | `target_entry_price` | Native currency (GBP for UK, USD for US). Display `—` if null. |
| Stop (Initial) | `initial_stop_price` | Native currency. Display `—` if null. |
| Stop (Current) | `current_stop_price` | Native currency. Display `—` if null. |
| Actions | — | "Research" link + "Add to Position" button + "Remove" icon (trash) |

### Signal Status Values

| Value | Display | Colour |
|-------|---------|--------|
| `active` | **Active** | Green badge |
| `watch` | **Watch** | Amber badge |
| `no_signal` | **No Signal** | Muted grey badge |

Signal status is read-only — sourced from backend signal integration; not user-editable.

---

## Add Ticker Modal

Triggered by **"+ Add Ticker"** button.

### Fields

| Field | Type | Required | Validation |
|-------|------|----------|------------|
| Ticker symbol | Text | Yes | Alphanumeric; 1–10 characters; uppercase-enforced on input |
| Market | Radio: UK / US | Yes | — |
| Target Entry Price | Numeric | No | Positive decimal |
| Initial Stop Price | Numeric | No | Positive decimal |
| Current Stop Price | Numeric | No | Positive decimal |

**Duplicate check:** If the submitted ticker already exists on the watchlist, show inline error below the ticker field: `"This ticker is already on your watchlist."`

### Actions
- **"Add to Watchlist"** (primary) — submits `POST /watchlist`
- **"Cancel"** (secondary) — closes modal without saving

---

## Edit Modal

Opened by clicking the ticker name in the table.

- Pre-populated with current values.
- Ticker symbol field is **read-only** in edit mode.
- All price fields are editable.
- Submits `PATCH /watchlist/{id}`.

### Actions
- **"Save Changes"** (primary)
- **"Cancel"** (secondary)
- **"Remove from Watchlist"** (destructive, bottom of modal) — triggers confirmation prompt

### Remove Confirmation Prompt
Inline within the modal (not a separate dialog):
> `"Remove [TICKER] from your watchlist?"`
- **"Remove"** (destructive) — calls `DELETE /watchlist/{id}`; closes modal; removes row from table
- **"Cancel"** — dismisses the confirmation; modal remains open

---

## Add to Position

The **"Add to Position"** button (per table row) opens the existing position entry modal, pre-populated with:
- Ticker symbol
- Market
- Target entry price (as the entry price field)
- Initial stop price (as the initial stop field)
- Current stop price (as the current stop field)

**On successful position entry:**
- The watchlist entry is automatically removed from the watchlist (backend responsibility: `DELETE /watchlist/{id}` or equivalent on position creation).
- The row disappears from the watchlist table.

**On cancelled position entry:**
- Watchlist entry is unchanged.

---

## States

### Loading State
Skeleton table rows (3–5 rows) while the watchlist loads from the API.

### Empty State
Displayed when no watchlist entries exist:
- Heading: **"Your watchlist is empty"**
- Body: `"Add tickers you're monitoring for entry opportunities."`
- **"+ Add Ticker"** button shown in the empty state body (in addition to the page header)

### Error State
Full-width error panel: `"Unable to load watchlist. Please refresh."` with a **"Retry"** button.

### Row Removal Animation
On removal (via Remove or Add to Position): row slides out or fades out before the table re-renders. Duration: ≤200ms.

---

## Constraints

- Signal status is read-only; the watchlist does not compute or derive signals.
- All price fields are in native currency (GBP for UK, USD for US). No FX conversion is shown on this page.
- The watchlist is a monitoring list only — no execution actions beyond routing to the position entry modal.

---

## Research Status Indicator (v3.3 — ST-17 BLG-FE-29)

**Design source:** docs/design/2026-05-09__release-v3.3/trade-plan-quick-wins/ux_spec.md §F

**Column label:** "Research" — narrow column, icon only (no text in cell).

| Condition | Icon | Tooltip |
|-----------|------|---------|
| Research record exists (`has_research = true`) | ✅ (green checkmark) | "Research available" |
| No research record (`has_research = false`) | ○ (hollow circle, grey) | "No research yet" |

**Scope:** Binary only — does not indicate freshness or quality.

**Data source:** `has_research` boolean per watchlist entry from `GET /watchlist` response (backend extension required), or batch resolution from frontend after initial load. No blocking dependency on research data — if unavailable, show grey circle.

**Accessibility:** Icon has `aria-label="Research available"` or `"No research for {TICKER}"`.

**Performance:** Must not regress watchlist loading. If fetched separately, use debounced batch request post-render.

---

## Staleness Indicator (v7.9 — ST-01, BLG-FEAT-66)

**Design source:** docs/design/2026-07-27__release-v7.9/watchlist-staleness-review/ux_spec.md

**Column label:** "Added" — placed after "Research", before "Target Entry".

**Data source:** `added_at` — an API-level alias for the existing `created_at` column (captured at add time; no `data_model.md` change — the "no backend schema change" premise holds via exposing `created_at` under this name at the serialisation boundary, rather than a literal new `added_at` column). `days_on_watchlist` is server-computed, not client-derived.

**Staleness threshold:** 30 days (default, server-configurable constant, not user-editable this cycle).

| Condition | Display | Style |
|-----------|---------|-------|
| Not stale (`days_on_watchlist < 30`) | `"{N}d"` | `text-slate-500 dark:text-slate-400` (existing secondary-text token) |
| Stale (`days_on_watchlist ≥ 30`) | `"{N}d, no action"` + clock icon prefix | `text-amber-700 dark:text-amber-400` (v0.10, ST-08: was `text-amber-600`, 3.19:1 on white) |

`aria-label`: `"On watchlist {N} days with no action — consider Keep or Remove"` (stale) / `"Added {N} days ago"` (not stale).

**Legacy rows:** entries with no `added_at` (pre-dating this feature) are treated as added today on first read — never mass-flagged as stale on ship day.

### Stale-Row Actions (AC-03, AC-04)

For stale rows only, the Actions column gains a **"Keep"** button (secondary, outlined), placed before the existing "Research" / "Add to Position" / "Remove" actions:

- **"Keep"** — calls `PATCH /watchlist/{id}` with `{ added_at: now() }`, resetting the staleness clock. No confirmation modal. Toast: `"{TICKER} kept on watchlist."` Row updates optimistically.
- **"Remove"** — existing action, unchanged (§Edit Modal / §Remove Confirmation Prompt).

**No automatic removal (AC-04):** there is no scheduled sweep or silent expiry. The stale badge is advisory only; a human decision (Keep or Remove) is required in all cases.

**Accessibility:** clock icon has no independent meaning — colour + icon + label text together carry the state; label text alone is sufficient (colour is never the sole differentiator).

---

## Research Navigation (v3.2 — ST-04)

Each ticker entry in the watchlist table has a **"Research"** action (text link or secondary button) in the Actions column, adjacent to "Add to Position".

| Attribute | Specification |
|-----------|---------------|
| Label | "Research" |
| Placement | Actions column, first action (before "Add to Position" and "Remove") |
| Target | `/research/{ticker}` |
| Context carry | None |

**Back navigation:** User clicking `← Back` on the research view returns to `/watchlist` via browser back.

**Design source:** `docs/design/2026-05-05__release-v3.2/screener-to-research-navigation/ux_spec.md`

---

## Bulk Actions (v7.5 — ST-03 BLG-FE-117)

**Design source:** docs/design/2026-07-17__release-v7.5/bulk-actions-toolbar/ux_spec.md
**Depends on:** docs/specs/blg_fe_117_pre_implementation_readiness_pass.md (batch-mutation endpoint pattern, §13 pre-check PASS)

### Row Selection

A checkbox is added as the first column of the Watchlist table (left of Ticker). The header row gains a header checkbox: checked selects all rows currently visible under the active state (no filters exist on this page today, so this selects the full table). Selected rows render with a subtle persistent background tint.

### Bulk-Action Toolbar

Renders above the table only when 1+ rows are selected (no "0 selected" state is designed — the toolbar's presence is itself the indicator). Contains: selected count (`"{N} selected"`), available actions (**Bulk Tag**, **Bulk Remove**), and a **"Clear"** text button that deselects all rows.

### Bulk Tag

Opens an inline expand with the existing Tag Editor autocomplete component (`journal_components.md` §4 / `trade_plan.md` §5c pattern), reusing the same tag validation rules. Tags are added to (not replacing) each selected row's existing tag set. Submits `POST /positions/bulk-tag` with `{ ids, tags }`.

### Bulk Remove

Destructive — shows a confirmation dialog: `"Remove {N} selected watchlist entries?"` — "Remove" calls `DELETE /watchlist/bulk` with `{ ids }`; "Cancel" dismisses (selection retained).

### Partial-Failure Feedback

The batch response returns `{ succeeded: [...], failed: [{id, reason}] }`. All-succeeded: toast `"{N} entries updated."`, rows updated/removed, selection cleared. Partial failure: toast `"{N} succeeded, {M} failed."` with an expandable per-row detail listing failed IDs and reasons — never a single opaque "some failed" message.

### §13 Compliance

User-initiated batch of the same manual mutations already available one row at a time (tag, remove). No new automated decision-making.

---

## CSV Export (v0.8 — ST-03 BLG-FEAT-97)

**Design source:** docs/design/2026-09-21__release-v9.6/screener-watchlist-csv-export/decision_record.md

A secondary (outline) **"Download CSV"** button with the download icon — same label and weight as the Reports page's button — in the Page Header action group, immediately left of "+ Add Ticker". Narrow screens: drops below the header row, full width.

- **Rows:** exactly the rows currently displayed, in display order. Bulk-action row selection (§Bulk Actions) has **no effect** on the export.
- **Columns:** the table's full column set (`TABLE_HEADERS`) in display order, **excluding** the selection checkbox and the Actions column. The column list is defined once and consumed by both the table and the CSV builder so the two cannot drift.
- **Header row:** the displayed header labels. **Values** are machine-readable: plain numbers (no currency symbol or grouping), ISO dates, and label text for badge columns (`Active`/`Watch`/`No Signal`; `UK`/`US`).
- **Format:** UTF-8, RFC 4180 quoting, no BOM, filename `watchlist-YYYY-MM-DD.csv` (local date). Client-side; nothing persisted. String cells starting with `=`, `+`, `-` or `@` are prefixed with `'` (formula-injection guard — watchlist notes and tickers are user-entered); numeric cells are unaffected.
- **States:** disabled with tooltip `"Nothing to export"` when the watchlist is empty or loading. On failure: Error toast (8s) `"CSV download failed. Please try again."`. No success toast; no "Generating…" state (synchronous).

---

## Column Definition Architecture (v0.9 — ST-02, EPIC-01, v9.8, BLG-FE-185)

**Design source:** docs/design/2026-09-28__release-v9.8/screener-watchlist-shared-column-definitions/decision_record.md

`WATCHLIST_COLUMNS` (`src/components/watchlist/WatchlistTable.js`) is the single definition consumed by the table header, each body cell's render logic, and the CSV export (§CSV Export) — one definition per column, not three independently-maintained ones. Internal architecture note; no visual output changes as a result.

---

## Earnings Cell (v0.11 — ST-33, BLG-FE-294)

*(The Earnings column (`WatchlistEarningsBadge`) predates this spec's column table and was undocumented; this section documents it.)* Source: `GET /earnings/{ticker}?market=` via `useEarnings`. `days_until_earnings` 0 → "Today" (`text-app-warning`); 1–5 → "{n}d" (`text-app-warning`); 6–14 → "{n}d" (yellow); above 14 → "{n}d" (muted); null or negative → "—". **New (ST-33):** `data_status: unavailable` → "Unknown" (`text-xs text-app-muted`, tooltip "The earnings date could not be fetched. It will be retried."), held for 60 seconds and then retried, never cached for the session *(v0.12)*. **UK rows (v0.12, ST-16, BLG-FE-334; Product Owner decision 2026-12-31):** no lookup; the cell shows "—" with "US shares only" as its tooltip and accessible description, and sorts as no date. Design source: `docs/design/2026-11-18__release-v9.18/position-data-states/decision_record.md` §4.

---


## Known Deviations

### Failed earnings lookup is held 60 seconds

- **ID:** DEV-EPIC06-ST33-01
- **Description:** §Earnings Cell says an `unavailable` answer is "not cached for the session". The shipped hook holds it for 60 seconds, so the first render after that retries; it is never cached for the session. A failed request is treated as `unavailable` too (`src/hooks/useEarnings.js`).
- **Canonical requirement:** §Earnings Cell: `data_status: unavailable` → "Unknown" … "not cached for the session".
- **Priority:** P3
- **Target resolution release:** Resolved 2026-12-31 (v9.23 design gate, v0.12): §Earnings Cell now states the 60 seconds
- **Owner:** Frontend Specifications & UX Documentation Owner
- **Backlog reference:** Accepted as-is (Product Owner ruling 2026-11-24); `claude/cycles/2026-11-18__release-v9.18/qa_evidence_EPIC-06.md`

---

## Changelog

| Version | Date | Change |
|---------|------|--------|
| 0.12 | 2026-12-31 | v9.23 design gate: UK rows make no earnings lookup; 60-second retry. Design sources: `docs/design/2026-12-31__release-v9.23/splits-and-earnings/decision_record.md`. Approved by Head of UX & Design + Product Owner. |
| 0.11 | 2026-11-18 | v9.18 design gate (ST-33, BLG-FE-294): new §Earnings Cell documenting the existing badge and adding "Unknown" for a failed lookup (not cached). Design source: `docs/design/2026-11-18__release-v9.18/position-data-states/decision_record.md`. Head of UX & Design sign-off: 2026-11-18. Product Owner approved: 2026-11-18. Head of Specs Team confirmed. |
| 0.10 | 2026-11-17 | ST-08 (EPIC-03, v9.17, BLG-FE-265), semantic colour token sweep: §Added column stale style `text-amber-600` → `text-amber-700 dark:text-amber-400` (amber-600 is 3.19:1 on white). The watchlist card is now white in the light theme (it was dark in both themes since v9.16 review pass 4). |
| 0.9 | 2026-09-28 | v9.8 design gate — ST-02 (EPIC-01, BLG-FE-185): added §Column Definition Architecture — `WATCHLIST_COLUMNS` documented as the single source for header, body cell and CSV value. No visual change. Design source: `docs/design/2026-09-28__release-v9.8/screener-watchlist-shared-column-definitions/decision_record.md`. Authority: Head of Specs Team. |
| 0.8 | 2026-09-21 | v9.6 design gate — ST-03 (EPIC-01, BLG-FEAT-97): added §CSV Export and updated the Page Header action group — "Download CSV" button; exports displayed rows and the `TABLE_HEADERS` columns excluding checkbox/Actions; machine-readable values; UTF-8/RFC 4180, dated filename, formula-injection guard; disabled when empty. **Note:** no row for 0.7 (the v9.5 ST-30 heading fix) was appended to this table — recoverable via version control. Authority: Head of Specs Team. |
| 0.6 | 2026-07-27 | ST-01 (BLG-FEAT-66, EPIC-01, v7.9) implementation: corrected the §Watchlist Table "Added" column placement (design said "after Research, before Target Entry"; the shipped table's actual column order has Research much later — placed after Entry Signal instead, honouring the design's stated signal/status-metadata-first rationale). `added_at` is an API-level alias for the existing `created_at` column, not a new column — no `data_model.md` change. `PATCH /watchlist/{id}` `added_at` is a server-authoritative reset trigger, never a client-supplied timestamp. Contract: `watchlist_endpoints.md` v1.2. |
| 0.5 | 2026-07-27 | v7.9 design gate — added §Staleness Indicator (ST-01, BLG-FEAT-66): new "Added" column showing days-on-watchlist (`added_at`, existing field); staleness threshold 30 days (fixed, server-side); stale rows get amber "{N}d, no action" text + clock icon and a new "Keep" action (resets clock, `PATCH /watchlist/{id}`); no automatic removal — Keep/Remove remain the only paths off the list. Design source: watchlist-staleness-review/ux_spec.md. Approved: Product Owner 2026-07-27. Design gate: 2026-07-27__release-v7.9. Head of Specs Team confirmed. |
| 0.4 | 2026-07-17 | v7.5 design gate — added §Bulk Actions (ST-03, BLG-FE-117): row checkboxes, bulk-action toolbar (renders only when 1+ selected), Bulk Tag (reuses existing Tag Editor), Bulk Remove (destructive, confirmation required), per-row partial-failure feedback. New `POST /positions/bulk-tag` and `DELETE /watchlist/bulk` endpoints. Design source: bulk-actions-toolbar/ux_spec.md. Approved: Product Owner 2026-07-17. Design gate: 2026-07-17__release-v7.5. Head of Specs Team confirmed. |
| 0.3 | 2026-05-09 | v3.3 design gate — added Research Status Indicator section (BLG-FE-29: binary has_research icon per row); added "Research" column to table. Design source: trade-plan-quick-wins/ux_spec.md §F. Approved: Product Owner 2026-05-09. |
| 0.2 | 2026-05-05 | v3.2 design gate — added Research Navigation section (ST-04); updated Actions column. Design source: screener-to-research-navigation/ux_spec.md. |
| 0.1 | 2026-03-18 | Initial spec. ST-10 — EPIC-03 (Watchlists & Screening). Design gate: 2026-03-18__release-v2.1. Design source: UX spec approved by Product Owner 2026-03-18. |
