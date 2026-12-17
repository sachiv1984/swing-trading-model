**Owner:** Head of UX & Design
**Class:** Design Decision Record
**Status:** Approved
**Cycle:** 2026-12-17__release-v9.20
**Stories:** ST-01 (BLG-FE-345), ST-02 (BLG-FE-351), ST-04 (BLG-FE-357) — EPIC-01

# Decision Record — Keyboard Sorting, Keyboard Row Expansion, 320 px Reflow

## 1. Scope of this record

Three WCAG 2.2 Level A/AA fixes found by v9.19's journey checks. None changes what a mouse user sees at rest, apart from the focus ring when a header or chevron has keyboard focus.

Spec impact: `pages/trade_history.md` v1.23 → v1.24 (§Keyboard Sorting and Row Expansion); `pages/screener_results.md` v1.12 → v1.13 (§Keyboard Sorting); `pages/performance.md` v1.6 → v1.7 (§Keyboard Sorting, §320 px Reflow); `pages/signals.md` v0.10 → v0.11 (§320 px Reflow).

## 2. Sortable column headers (ST-01)

### 2.1 One shared component

`SortableHeader` (new, `src/components/ui/SortableHeader.js`) renders:

```
<th aria-sort={ariaSort}>            ← only when this column's state is not "none"
  <button type="button" className={FOCUS_RING + existing header text classes}>
    {label}<SortIcon aria-hidden="true" />
  </button>
</th>
```

- **Props:** `label`, `state` (`"ascending" | "descending" | "none"`), `onActivate`, `className` (for the existing responsive `th` classes). The component never decides the next state: each table keeps its own cycling logic, so no sort behaviour changes.
- **The button fills the header cell's text area**, keeps the header's uppercase, size and colour classes, and inherits the hover colour. The `th` keeps `onClick` for the mouse only where today's hit area is wider than the text; the button stops propagation (the Alert History pattern, `NotificationsHistory.js:177–193`).
- **Icon:** the table's existing icon (Screener chevrons, Trade History arrows, Reports `SortIcon`) passed as a child, `aria-hidden="true"`. The visual state is unchanged.
- **Focus:** `FOCUS_RING` (`src/lib/focusRing.js`), the v9.19 standard.
- **Enter and Space** activate the button natively. No custom key handling.

### 2.2 `aria-sort`

| Column state | `aria-sort` on its `th` |
|--------------|-------------------------|
| Sorted ascending | `"ascending"` |
| Sorted descending | `"descending"` |
| Not sorted | attribute absent (not `"none"`; APG pattern) |

Trade History holds a sort state per column (`TradeHistoryTable.js:110–112`). If two of its columns are ever non-`none` at once, only the column that decides the order (the one most recently activated) carries `aria-sort`; the other shows its icon but no attribute. Today's handlers reset the other columns; the story confirms this and records it.

### 2.3 Tables in scope (callers)

| Table | File | Columns |
|-------|------|---------|
| Screener results | `src/pages/Screener.js:416` (`SortHeader`, replaced) | Price, ATR, Signal |
| Trade History | `src/components/trades/TradeHistoryTable.js:268–270` | every sortable column |
| Performance — trade report table | `src/components/performance/ReportViews.js:343–349` | every column in the list |
| Performance — Tag Performance | `src/components/analytics/TagPerformance.js:95, 104, 113` | Count, Win rate, P&L |

Alert History (`NotificationsHistory.js:177`) already meets the pattern and may move to the shared component; it is not required.

## 3. Trade History row expansion (ST-02)

- The chevron becomes `<button type="button" aria-expanded={open} aria-controls={detailRowId} aria-label="Show notes for {TICKER} trade exited {date}">` (the Alert History pattern, v9.18 ST-01), with `FOCUS_RING`.
- The expanded detail row gets `id={detailRowId}`.
- The row's mouse click still toggles. The button stops propagation, so one click toggles once.
- Rows with nothing to expand keep no chevron (unchanged), so the button exists only where it does something.
- Tab order in a row: chevron button, then the Research link (unchanged).

## 4. 320 px reflow (ST-04)

| Row | File | Below `sm` (< 640 px) | `sm` and up |
|-----|------|------------------------|-------------|
| Signal card actions (Add to Watchlist, Dismiss) | `SignalCard.js:194` | `flex flex-col gap-2`: buttons stack, full width, Add to Watchlist first; `h-11` kept (44 px targets) | unchanged `flex gap-2` row |
| Tax year report buttons (Download PDF, CSV) | `ReportViews.js:188` | `flex flex-wrap items-center gap-2`: wraps onto a second line when needed; order kept | unchanged (no wrap occurs at desktop widths) |
| Monthly heatmap legend | `MonthlyHeatmap.js:155` | `flex flex-wrap items-center justify-center gap-x-4 gap-y-2` | unchanged |

No text is truncated or hidden. Desktop layout and visual baselines do not change (slice AC 2).

## 5. Pre-approval checks (design gate STEP 2.2)

- **Data sources:** none in scope. No field is added or changed.
- **Writers:** "Alert History already uses the button pattern" holds (`NotificationsHistory.js:177–193`). "The Screener has one `SortHeader`" holds (`Screener.js:416`, used at `:1115`).
- **Worked examples:** none in scope. No value shows on two surfaces and no rule has a threshold.
- **Dependent states:** `aria-sort` × column state (§2.2, three states); chevron × row expandable/not, open/closed (§3). Reflow × viewport below and at/above `sm` (§4).
- **Callers:** the four tables in §2.3, each covered; `TradeHistoryTable.js` is shared by ST-01 and ST-02 (sequenced in the slice).

## 6. Approval

Head of UX & Design: approved, 2026-12-17 (agent-mediated, Design Gate Engine). Product Owner: approved, 2026-12-17 (the user, in session).
