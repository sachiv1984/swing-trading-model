# trade_history.md

**Owner:** Frontend Specifications & UX Documentation Owner
**Class:** Canonical Specification (Class 1)
**Status:** Canonical
**Version:** 1.31
**Last Updated:** 2026-12-31 (v9.23 design gate — "Not known" wording; calendar stale prices and outside days; stock split line; CSV effect columns); prior — 2026-12-30 (ST-25, EPIC-02, v9.22, BLG-SPEC-227 — §Filters: the `?ticker=` link filter); prior — 2026-12-29 (v9.22 design gate — §Calendar View: the ticker banner says the calendar shows all tickers); prior history retained — see prior entries in version control
**Design Source (v1.29 additions):** docs/design/2026-12-29__release-v9.22/review-pages/decision_record.md
**Design Source (v1.16):** docs/design/2026-10-16__release-v9.13/exit-reason-badges/decision_record.md; light-theme tokens per docs/design/2026-10-12__release-v9.12/light-theme-support/decision_record.md §3
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md
**Design Source (v1.15 Debrief Regenerate):** docs/design/2026-10-08__release-v9.11/debrief-regenerate-feedback/decision_record.md
**Design Source (v2.8 AI Journal Summary):** docs/design/2026-04-17__release-v2.8/ai-journal-summary/ux_spec.md
**Design Source (v2.6 UX polish):** docs/design/2026-04-11__release-v2.6/trade-history-ux/ux_spec.md
**Design Source (v2.1 slippage):** docs/design/2026-03-18__release-v2.1/slippage-tracking/ux_spec.md
**Design Source (v3.5 additions):** docs/ux_specs/plan-vs-reality/ux_spec.md
**Design Source (v1.11 saved filters & calendar view):** docs/design/2026-07-17__release-v7.5/saved-filters-calendar-view/ux_spec.md

## Purpose & User Goals
The Trade History page provides a complete record of all **closed trades**, allowing users to review past performance, analyze decisions, and learn from journal entries.

Users should be able to:
- Understand their long‑term trading performance  
- Review each closed trade in detail  
- Filter by tags, dates, outcomes, and markets  
- Read entry/exit notes using an expandable journal view  
- Compare winning vs losing trades  
- Identify behavioral or strategic patterns  

---

## Layout Structure

### Summary Stats
A row of key metrics:
- Total trades
- Win rate (%): `count(pnl > 0) / total_trades × 100`, per `metrics_definitions.md` §Win Rate. A break-even (`pnl = 0`) trade counts in Total trades but is neither a win nor a loss: it is left out of the Total Trades `W / L` subtitle, Average winner and Average loser (v1.17, ST-15, `BLG-FE-239`).
- Total P&L (GBP)
- Average winner
- Average loser
- **Avg Slippage** (new — v2.1, ST-14)
- **Avg Fee Drag** (new — v2.5, ST-09)

These values give the user an instant overview of performance quality.

#### Avg Slippage (Summary Stat)

| Property | Value |
|----------|-------|
| Label | **Avg Slippage** |
| Source | Backend-provided `avg_slippage_pct` (computed across all trades with Fill Price captured) |
| Format | Signed percentage to 2dp: e.g. `–0.05%`, `+0.12%`, `0.00%` |
| Colour | Negative (favourable) = green tone; Positive (unfavourable) = red tone; Zero = neutral |
| Null / no data | Display `—`; tooltip: `"No Fill Price data available yet."` |
| Placement | Second-rightmost stat in the summary row (Avg Fee Drag follows); wraps to second row on narrow screens |

#### Avg Fee Drag (Summary Stat — new v2.5, ST-09)

| Property | Value |
|----------|-------|
| Label | **Avg Fee Drag** |
| Source | Backend-provided `avg_fee_drag_pct` from GET /trades response envelope (mean of `fee_drag_pct` across all trades with `gross_proceeds > 0`) |
| Format | Always-positive percentage with `+` prefix: `+X.XX%` (e.g. `+0.42%`) |
| Colour | Amber/orange tone — fee drag is always a cost; not binary green/red |
| Null / no data | Not applicable — always populated when trades exist |
| Tooltip (ⓘ) | "Average Fee Drag = Total exit fees / Gross proceeds × 100" / "Higher % means a greater proportion of gross proceeds consumed by fees." |
| Placement | Rightmost stat in the summary row (after Avg Slippage); wraps to second row on narrow screens |
| Naming constraint | Label is "Avg Fee Drag" or "Fee Drag" — never "slippage" |
| Design source | `docs/design/2026-04-05__release-v2.5/fee-drag/ux_spec.md` |

#### Summary Stats Bar Layout (v2.6, ST-09)

| Breakpoint | Grid Columns | Behaviour |
|------------|-------------|-----------|
| Below `md` (<768px) | Stacked | Existing responsive behaviour unchanged |
| `md` (≥768px) | `grid-cols-4` | 4 cards in row 1, 3 cards in row 2 |
| `xl` (≥1280px) | `grid-cols-7` | All 7 cards in single row |

Card padding at `md`–`xl`: `px-3 py-3` (reduced from default to improve fit).  
No horizontal scroll. All 7 cards readable and unstacked at `xl` (≥1280px).  
Design source: `docs/design/2026-04-11__release-v2.6/trade-history-ux/ux_spec.md`

---

### Filters
A flexible filtering system allowing users to narrow down the list of trades.

**Available filters:**
- Date range  
- Win / Loss: Win shows `pnl > 0`, Loss shows `pnl < 0`; a break-even trade appears under neither (v1.17)  
- Market (US / UK)  
- Exit reason  
- Tag filter (multi‑select)  
  - Shows all available tags  
  - Selected tags appear as removable pills  
  - Filtering uses OR logic (any trade containing at least one selected tag)

When no trades have tags, the tag filter does not appear.

**Ticker filter from a link (v1.30, ST-25, BLG-SPEC-227).** Trade History has no ticker control of its own. A link opens it with `?ticker={TICKER}` in the address: the Journal's red flags use it ("View trade", `navigation.md` §Onward Links).

- **Match:** the whole ticker, in any letter case, with or without the UK `.L` ending. `?ticker=VOD` and `?ticker=VOD.L` both show VOD.L trades.
- **Banner:** above the summary stats, "Showing trades for {TICKER}" (upper case, without `.L`; `trade-history-ticker-filter`) and a "Show all trades" button (`trade-history-ticker-filter-clear`), which removes the parameter with a replace navigation. In Calendar view the banner reads differently (§Calendar View).
- **With the other filters:** it applies on top of them, so the summary stats, the rules counts, the table and the AI Journal Summary cover only that ticker's trades. "Clear filters" removes it too.
- **Not stored:** it lives only in the address. It is not saved with the page's remembered filters or in a filter preset.
- **Export CSV** ignores it, as it ignores every filter: the file holds all closed trades.

### Rules Filter (v1.18 — ST-13, BLG-FE-320)

**Design source:** `docs/design/2026-11-18__release-v9.18/rules-followed-filter/decision_record.md`

- **Data:** `GET /trades` gains two server-computed fields per trade (ST-13; `trade_endpoints.md` and `openapi.yaml`): `rules_followed: true | false | null` and `rules_broken: string[]` (reason codes; empty when followed). The definition is `metrics_definitions.md` §Rules Followed, written by the Metrics Definitions & Analytics Owner in ST-13 before the build. `null` means the trade cannot be classified (e.g. no `position_id`, or no linkable pre-entry evidence); it is never shown as followed.
- **Control:** a segmented control in the filter bar, label "Rules", options "All" (default) · "Followed" · "Broken" · "Not known", `data-testid="rules-filter"`. AND-combined with the other filters; saved with saved filter presets; `?rules=followed|broken|unknown` when set.
- **Summary counts** above the table, over the trades the other filters leave: "{a} followed · {b} broken · {c} not known"; each number selects its option. `data-testid="rules-summary"`.
- **Expanded row:** a "Rules" line: "Followed", "Broken: {reason labels}" (`text-app-negative`, the word always shown), or "Not known" *(v1.31, ST-26, BLG-FE-338: one wording for every unclassified case, since the API does not give a reason; was "Not known (no entry check recorded)")*.
- **Filtered empty state:** "No trades match these filters." with "Clear filters".
- **Journal red flags:** unchanged (the Journal Red flags tab already lists the events).
- **§13:** a deterministic classification of the user's own recorded events; no score, ranking or advice.

| ID | Behaviour | Test |
|----|-----------|------|
| RF-01 | With a fixture of followed, broken and not-known closed trades, each option shows only its trades, and the counts match | Playwright (ST-13) |
| RF-02 | A legacy trade with `rules_followed: null` appears only under "Not known" | Playwright (ST-13) |

**Build notes (v1.19, ST-13, built 2026-11-26):** the definition is `metrics_definitions.md` v1.36.0 §Rules Followed and the fields are `trade_endpoints.md` v2.7.0. The page reads only the two fields (`src/lib/rulesFilter.js`, with unit tests): anything other than a real `true`/`false`, including a payload with no field, is "Not known". The control's options are buttons with `aria-pressed` (`rules-filter-{all|followed|broken|unknown}`); each summary number is a button (`rules-summary-{followed|broken|unknown}`). Choosing All removes `?rules=`. The option is also kept in the device-local filter envelope (`tradeHistory.filters`, with the market, result, date and tag filters): `?rules=` wins, and with none the stored option is restored once on arrival. A preset, or a stored envelope, saved before v9.18 has no `rules` value and applies as All. As with the other filters, the Calendar view does not apply the rules option (pre-existing: `CalendarView` reads its own daily P&L, not the filtered list). "Clear filters" on the filtered empty state (`trades-filtered-empty`) resets every filter, the `?ticker=` filter and the rules option; the empty state shows only when trades exist and some filter is active (otherwise the table's "No trade history yet"). The expanded row's line is `trade-rules-line-{id}`. Tests: `tests/e2e/rules-filter.spec.js` SC-RF-01 to SC-RF-08; pytest `tests/test_rules_followed.py`, `tests/test_rules_followed_db.py` (real Postgres, CI Phase B).

---

### AI Journal Summary (v2.8 — ST-08, EPIC-04)

**Design source:** `docs/design/2026-04-17__release-v2.8/ai-journal-summary/ux_spec.md`

**Placement:** Collapsible section positioned above the Trade History table, below the filter bar.

**SRB compliance:** CONDITIONALLY COMPLIANT under SRB-v1.7 (2026-03-02). AI output is display-only; must NOT be used as input to any signal, scoring, compliance, or recommendation calculation.

#### Section Header

- Title: "AI Journal Summary"
- Subtitle: "AI-generated themes across your journal entries."
- Expand/collapse toggle (chevron icon); **collapsed by default** on page load.
- Session-only state (not persisted to localStorage).

#### When Collapsed (default)

Header row only visible. No API call made until the user expands.

#### When Expanded

**Disclaimer label (mandatory):**
> *"AI-generated summary — for reference only. Not a trading recommendation."*

- Displayed in a muted amber/info banner style above the summary text.
- Cannot be dismissed. Always visible whenever the summary is shown.
- No user interaction required to display it.

**Generate / Refresh button:**

| Property | Value |
|----------|-------|
| Label (first time) | "Generate Summary" |
| Label (after load) | "Refresh Summary" |
| Action | `POST /ai/journal-summary` with current filter context (date range and trade IDs from visible trades) |
| Placement | Section header row, right side (inline with title) |
| Disabled | While loading |

**Summary text panel:**

| Property | Value |
|----------|-------|
| Source | `summary` field from `POST /ai/journal-summary` response |
| Background | Distinct card — e.g. slate-800 or subtle differentiation from raw journal entries |
| Font | Regular body size; not journal-entry styling |
| Overflow | Max-height with scroll if content is long |
| Marks *(v1.28, BLG-FE-376)* | `**word**` shows as bold, `*word*` as italic and a `# ` heading line as bold without its marks, by the same rule as `positions.md` §Ask the AI Widget (shared `AiText`); paragraphs are kept. Playwright: SC-TH-AI-05 |

#### States

| State | Behaviour |
|-------|-----------|
| Not yet generated | Placeholder: "Click 'Generate Summary' to get an AI overview of your journal entries." |
| Loading | Spinner inside summary panel; button disabled |
| Loaded | Disclaimer above; summary text rendered |
| Error / Unavailable | "Summary unavailable. Please try again later." — muted; no error icon or technical message |

#### Hard Rules

- Section **collapsed by default** — opt-in per session; user must expand and click Generate.
- No auto-generation on page load.
- Filter context: summary covers the same trade scope as the currently visible filtered list. Pass trade IDs or date range to `POST /ai/journal-summary`.
- Disclaimer label is mandatory and must appear whenever the summary is shown — not dismissible.
- AI summary is display-only. It must NOT feed into any signal, scoring, compliance, or recommendation logic.
- **Strategy Rules owner sign-off required before merge** (AC in ST-08).

---

### Trade History Table
The main content area displays all closed trades in a table format.  
Columns include:

- Ticker
- Market flag
- Entry date
- Exit date
- Shares (fractional display)
- Entry price (native currency)
- Exit price (native currency)
- P&L (GBP)
- P&L %

  *(v1.23, BLG-BE-242)* `pnl` and `pnl_pct` can be `null` (`trade_endpoints.md` v2.8.1). Such a row shows "—" in both cells, in the neutral muted tone (`text-slate-600 dark:text-slate-400`) with no up or down arrow, never as a profit or a £0.00. It matches neither the Win nor the Loss result filter, adds nothing to Total P&L, and counts as a trade but not a win in Win Rate (`metrics_definitions.md` §Win Rate), on the page and in the server's `total_pnl`/`win_rate`. Playwright: SC-TNP-01/02 (`tests/e2e/trade-null-pnl.spec.js`).

- R-Multiple
- **Slippage** (new — v2.1, ST-14; positioned after P&L %)
- **Fee Drag %** (new — v2.5, ST-09; positioned after Slippage)
- Days held
- Exit reason

#### Slippage Column

**Formula (canonical):** `Slippage = (Fill Price − Market Price) / Market Price`

**Source field:** Backend-provided `slippage_pct` per trade (computed from Fill Price and Market Price at entry). The frontend does not calculate slippage.

**Display format:** Signed percentage to 2dp:
- `–0.08%` — filled below market (favourable, green tone per design system)
- `+0.12%` — filled above market (unfavourable, red tone per design system)
- `0.00%` — neutral (no colour treatment)

**Null handling:** If `slippage_pct` is null (Fill Price not captured — applicable to trades entered before v2.1): display `—` (em dash, muted, no colour).

**Column header tooltip:** An info icon (ⓘ) adjacent to the "Slippage" header. Hover:
> `"Slippage = (Fill Price − Market Price) / Market Price"`
> `"Negative slippage = filled below market price (favourable). Positive = above (unfavourable)."`

**Sortable:** Yes — ascending and descending. Null values sort to end.

**Historical trades:** Pre-v2.1 trades without Fill Price show `—`. The column is still rendered; it is not hidden when historical trades are present.

---

#### Fee Drag % Column (new — v2.5, ST-09)

**Formula (canonical):** `Fee Drag % = exit_fees / gross_proceeds × 100` (rounded to 2dp)

**Source field:** Backend-provided `fee_drag_pct` per trade from GET /trades response. The frontend does not calculate fee drag.

**Display format:** Always-positive percentage with `+` prefix:
- `+0.38%`, `+1.20%`, `+0.05%`
- Decimal precision: 2dp

**Colour treatment:** Amber/neutral tone — fee drag is always a cost; do NOT use green/red (reserved for P&L direction). Consistent with Avg Fee Drag StatsCard.

**Column header tooltip:** An info icon (ⓘ) adjacent to the "Fee Drag %" header. Hover:
> `"Fee Drag % = Exit fees / Gross proceeds × 100"`
> `"Measures the proportion of gross sale proceeds consumed by broker exit fees."`

**Null handling:** Not applicable — always populated for closed trades. No `—` state.

**Sortable:** Yes — ascending and descending. Ascending = lowest fee drag first.

**Naming constraint:** Column header is "Fee Drag %" — never "slippage".

**Design source:** `docs/design/2026-04-05__release-v2.5/fee-drag/ux_spec.md`

---

#### R-Multiple Column

**Calculation:** Frontend-only. Canonical formula (per `metrics_definitions.md` v1.5.7 --- Tier 1, Visualisation-Only):

```
R = (exit_price - entry_price) / (entry_price - stop_price)
```

**Data source:** `trades_for_charts` array from `GET /analytics/metrics`. Fields used:

-   `entry_price`
-   `exit_price`
-   `stop_price`

> **Note:** The Trade History table is currently sourced from `GET /trades`. R-multiple requires `stop_price`, which is not present in `GET /trades` (confirmed D2a --- absent from direct response). The R-multiple column reads from `trades_for_charts` via `GET /analytics/metrics` and is joined to the trade table by trade `id`. The page must call both endpoints when this column is visible.

**Null handling:** If a trade has no matching entry in `trades_for_charts`, or if `stop_price` is null or zero for that trade (denominator would be zero), display `---` (em dash) in the R-multiple cell. Do not show 0 or an error.

**Display format:** Signed to 2 decimal places with "R" suffix.

-   Positive: `+2.31R` (use profit colour --- green tone per design system)
-   Negative: `-0.87R` (use loss colour --- red tone per design system)
-   Zero: `0.00R` (neutral colour)
-   Missing: `---` (muted, no colour treatment)

**Colour treatment:** Follows profit/loss colour convention from `design_system.md`. Positive R is green, negative R is red. Thresholds (green ≤5%, amber ≤10% etc.) defined for the Drawdown widget do **not** apply here --- R-multiple uses binary profit/loss colouring only.

**Column sort:** Sortable ascending / descending. Trades with `---` sort to the end.

**Interaction:**  
- Clicking a row expands it to show the full journal.

---

#### Column Header Styling (v2.6, ST-10)

Trade History-specific override. Applied within the Trade History component (not a DataTable.js base style change — avoids regression to other tables).

Target class string: `text-xs font-semibold text-slate-300 uppercase tracking-wide`

Changes from DataTable.js default (`text-xs font-medium text-slate-400 uppercase`):
- `font-semibold` replaces `font-medium` — improved weight and legibility
- `text-slate-300` replaces `text-slate-400` — improved contrast on dark background
- `tracking-wide` added — improves uppercase character spacing

Design source: `docs/design/2026-04-11__release-v2.6/trade-history-ux/ux_spec.md`

---

#### Sortable Columns (v2.6, ST-11)

All sortable columns in the Trade History table:

| Column | Sort Behaviour | Status |
|--------|---------------|--------|
| Entry Date | Ascending = oldest first; descending = newest first | New — ST-11 |
| Exit Date | Ascending = oldest first; descending = newest first | New — ST-11 |
| P&L (GBP) | Ascending = worst P&L first | New — ST-11 |
| P&L % | Ascending = worst P&L % first | New — ST-11 |
| Days Held | Ascending = shortest hold first | New — ST-11 |
| Slippage | Ascending = best slippage first; nulls sort to end | Existing |
| Fee Drag % | Ascending = lowest fee drag first | Existing |
| R-Multiple | Ascending = worst R first; nulls sort to end | Existing |

**Default sort:** Exit Date descending (most recent trades first).

**One sorted column (v9.20 ST-01, Product Owner ruling 2026-12-17):** only one column is sorted at a time. Choosing a column clears the others, so the header just chosen always decides the order. Each column cycles unsorted → ascending → descending → unsorted. With no column sorted, rows keep the API's order (`GET /trades`, exit date newest first), and no header shows a solid arrow. Before v9.20 each column kept its own state and all applied in a fixed order, so Entry Date had no visible effect while the default Exit Date sort was on.

**Non-sortable:** Ticker, Market flag, Shares, Entry price, Exit price, Exit reason.

**Sort icon treatment:** Active sort column shows solid ↑ or ↓; hovering over sortable columns shows dimmed indicator. Consistent with existing Slippage/Fee Drag/R-Multiple behaviour.

Design source: `docs/design/2026-04-11__release-v2.6/trade-history-ux/ux_spec.md`

---

### Expandable Journal Row
The expanded row appears as a full‑width card below the trade’s main table row.

Contains up to four color‑accented sections (five for closed trades with a trade plan):

1. **Entry Analysis**  
   Shows the entry note.  
   Displays “No entry note” if empty.

2. **Exit Reflection**  
   Shows the exit note.  
   Displays “No exit note” if empty.

2a. **Price and currency** *(v1.20 — ST-18; US trades only, see §Price and Currency Effect)*

3. **Strategy Tags**  
   Tags displayed as colored pills.

4. **Plan vs Reality** *(v3.5 — ST-06 PO-01; conditionally rendered — see §Plan vs Reality below)*

5. **Post-Trade Debrief** *(v8.9 — ST-06 BLG-FEAT-90; always rendered for closed trades — see §Post-Trade Debrief below)*

The expandable card uses a clean, visually distinct layout to support long‑form reading.

---

### Plan vs Reality (v3.5 — ST-06 PO-01)

**Design source:** docs/ux_specs/plan-vs-reality/ux_spec.md

**Visibility:** Rendered as the 4th section of the Expandable Journal Row **only for closed trades** where `GET /trades/{id}/plan-vs-reality` returns HTTP 200 with a comparison record. The call is made lazily on row expand. Hidden (no section rendered, no placeholder) when response is 404 or `{“status”: “trade_open”}`.

**Section label:** “Plan vs Reality”

**Left accent border:** Blue (`#2563EB`, 4px) — distinguishes this section from entry/exit analysis sections.

#### Comparison Rows

| Row | Planned (muted) | Actual (bold) | Indicator |
|-----|-----------------|---------------|-----------|
| Entry Timing | “Planned zone: {entry_zone_description}” or “No entry zone recorded” | “Actual entry: {actual_entry_price}” | Pill: `On Time` (green) / `Early` (amber) / `Late` (amber) / `N/A` (grey) |
| Entry Delta | “Planned: {planned_entry_price}” or “—“ | “+X.XX%” / “−X.XX%” (two decimal places, signed) | Green if positive (entry below plan), red if negative (entry above plan). When `entry_delta_pct` is null: row shows “Entry delta: data not available for historical trades” in muted style — planned/actual columns not rendered. |
| R Achieved | “Target: {r_target}R” or “No R target set” | “{r_achieved}R” | Colour: green if ≥ target; amber if ≥ target × 0.8; red if < target × 0.8 |
| Exit Alignment | “Planned: {planned_exit_conditions}” or “No exit conditions” | “Actual: {actual_exit_reason}” | Pill: `Matched` (green) / `Partially Matched` (amber) / `Diverged` (red) |
| State at Exit | — | Lifecycle state badge (reuses Positions page badge design) | Per `positions.md §Position Lifecycle State Badge` colour scheme |

#### Null / Partial Data

- Individual null fields: display “—“ in planned value; show actual without comparative colour.
- Section entirely hidden if no plan vs reality record (404) — no “no plan” message shown.

#### Loading / Error

- On row expand (API in flight): single-line skeleton placeholder for the section.
- On 5xx or timeout: section hidden entirely; other sections unaffected.

#### API Dependency

| Endpoint | Purpose |
|----------|---------|
| `GET /trades/{id}/plan-vs-reality` | Returns plan vs reality comparison record. 404 when no trade plan. Called lazily on row expand. |

---

### Post-Trade Debrief (v8.9 — ST-06 BLG-FEAT-90)

**§13 review (CONDITIONAL, 9 binding conditions):** `docs/product/decisions/decisions--2026-08-17__release-v8.9--ST-06-section13-review.md`

**Visibility:** Rendered as a section of the Expandable Journal Row for **every closed trade** (unlike Plan vs Reality, this section is not conditional on a linked trade plan existing). `GET /trades/{id}/debrief` is called lazily on row expand.

**Section label:** “Post-Trade Debrief”, with an “AI-generated” badge.

**Left accent border:** Violet, 4px — visually distinct from Plan vs Reality's blue accent.

#### Empty State (no debrief generated yet — 404)

Shows “No debrief generated yet for this trade.” and a **Generate Debrief** button (`data-testid="generate-debrief-btn"`). Clicking it calls `POST /trades/{id}/debrief` and renders the result on success. **§13 Condition 4:** no other button, link, or affordance may appear in this section — nothing here may auto-adjust strategy parameters, create a trade plan, or modify any other record.

#### Populated State (debrief exists)

- **Summary text:** the deterministic, non-AI factual plan-vs-reality summary — always present.
- **Focus area** (labelled “Focus area”, italic): the one AI-generated pattern-surfacing sentence, shown only when `focus_area_text` is non-null. *(v1.28, BLG-FE-376)* Its bold, italic and heading marks show as formatting (shared `AiText`). Playwright: SC-DBF-11a.
- When `focus_area_text` is null: a muted italic message explains why (`generation_status`-dependent — either AI generation was unavailable, or the §13 Condition 9 output-side compliance check failed twice and fell back). The summary still renders.
- A **Regenerate** button (`data-testid="regenerate-debrief-btn"`) re-runs `POST /trades/{id}/debrief`, overwriting the prior debrief. *(v1.15 — ST-05, BLG-FE-205)* It uses the `outline` variant at `size="sm"`, the same as **Generate Debrief**, so it has a visible border and background in both themes. While pending it reads "Regenerating…" and is disabled. It is still the only action in the section (§13 Condition 4).
- **Generated time** *(v1.15 — ST-05)*: on the same row as Regenerate, to its left, muted `text-xs`: "Generated {relative time}" (for example "Generated 3 min ago"), from `generated_at`. The `title` attribute holds the absolute local date and time. `data-testid="debrief-generated-at"`. Omitted when `generated_at` is null. Updates after a successful regenerate.

#### Loading / Error

- On row expand (API in flight): single-line skeleton placeholder for the section.
- On generation failure: an inline error message in `text-xs text-rose-700 dark:text-rose-400` (v1.16 — ST-21, BLG-FE-212); the empty-state Generate button remains available to retry.
- *(v1.15 — ST-05)* On **regenerate** failure (any non-2xx response from `POST /trades/{id}/debrief` in the populated state): the existing debrief stays on screen unchanged, and an inline message appears under the action row in `text-xs text-rose-700 dark:text-rose-400` (v1.16 — ST-21; was bare `text-rose-400`): "Could not regenerate the debrief. The previous version is still shown. Try again shortly." `data-testid="debrief-regenerate-error"`, `role="status"`. It clears on the next Regenerate click.

#### Light Theme (v1.16 — ST-21, BLG-FE-212)

The whole section uses the `design_system.md` §Light-Theme Colour Tokens pairs, so its axe scan passes in both themes in every state, including errors. Design source: `docs/design/2026-10-12__release-v9.12/light-theme-support/decision_record.md` §3 (pre-existing rule; no new decision record).

| Element | Light | Dark (unchanged) | Light contrast |
|---------|-------|------------------|----------------|
| Card surface | `bg-white border-slate-200` (violet left accent unchanged) | `bg-slate-800/50 border-slate-700/30` | — |
| Section label, Focus area label, `Sparkles` icon | `text-violet-700` | `text-violet-400` | 7.10 on white |
| "AI-generated" badge | `bg-violet-100 text-violet-800 border-violet-200` | `bg-violet-500/20 text-violet-300 border-violet-500/30` | 7.57 |
| Summary and focus-area text | `text-slate-800` | `text-slate-300` | 14.63 |
| Muted and empty-state text | `text-slate-600` | `text-slate-400` | 7.58 |
| Generate and regenerate error text | `text-rose-700` | `text-rose-400` | 6.29 |
| Inner dividers | `border-slate-200` | `border-slate-700/30` | — |

#### API Dependency

| Endpoint | Purpose |
|----------|---------|
| `GET /trades/{id}/debrief` | Returns the existing debrief, or 404 if none generated yet. Called lazily on row expand. |
| `POST /trades/{id}/debrief` | Generates (or regenerates, overwriting) the debrief on demand. |

---

## Price and Currency Effect

*Added v1.20 (ST-18, BLG-FEAT-102).*

**Design source:** `docs/design/2026-12-10__release-v9.19/us-trade-fx-split/decision_record.md` (definition §2, to be stated in `metrics_definitions.md` before the build).

In the expanded row, after Exit Reflection, US trades only (`market === 'US'`):

| Line | Value |
|------|-------|
| Heading | "Price and currency", with help text "Currency move is the effect of the pound–dollar rate changing between entry and exit." |
| Price move | `price_effect_gbp`, signed, semantic positive/negative token |
| Currency move | `fx_effect_gbp`, signed, semantic token |
| Fees | `fees_gbp` (`entry_fees + exit_fees`, from `GET /trades`; *v1.22*), shown negative, `text-app-muted` |
| P&L | the trade's `pnl` (matches the table row) |

- All values `tabular-nums`. `data-testid="trade-fx-split"`; rows `trade-fx-split-{price|currency|fees|pnl}`.
- **Not available** (`price_effect_gbp` null on a US trade): "Price and currency: not available — this trade has no entry exchange rate." Never shown as £0.00.
- **API dependency:** `GET /trades` gains `price_effect_gbp`, `fx_effect_gbp` and `fees_gbp` per trade (ST-18, `trade_endpoints.md` v2.8.0, with `openapi.yaml` in the same commit). *(v1.22 build:)* `fees_gbp` was added because `GET /trades` returns neither fee column; the browser does no arithmetic. The block is "not available" when any of the three is null. Component: `src/components/trades/TradeFxSplit.js`; the block carries `data-trade-id` so a test can scope to one expanded row.
- **Reconciliation:** price move + currency move − fees = P&L exactly: the currency move is computed as the remainder (`metrics_definitions.md` v1.39.0, owner ruling `ESC-EXEC-20261211-01`); unit test `tests/test_fx_split.py`.
- **AI data note (v1.20, ST-03):** the AI Journal Summary and the Post-Trade Debrief show the line "Uses Anthropic: portfolio details are sent to generate this. Where your data goes" (`AiDataNote`, link → `/Help#data`) under their existing advisory text. *(v1.21, ST-03 build:)* the line shows in each surface's ready, empty and error states and is hidden while that surface loads or generates (the journal summary's spinner; the debrief's loading skeleton and its Generate/Regenerate in progress), as `dashboard.md` §3A and the design record §7.4 state for loading.

## Exit Reason Labels and Badges (v1.16 — ST-03, BLG-FE-227)

**Design source:** `docs/design/2026-10-16__release-v9.13/exit-reason-badges/decision_record.md`

One module, `src/constants/exitReasons.js`, is the only frontend source of exit-reason labels, colours and §8 categories. Every consumer imports it: Trade History, Trade Reflections, the Trade Reflection modal, `ExitModal`, Performance Analytics, Reports breakdown, Monthly Heatmap and Export. The §8 category for each value comes from `data_model.md` (ST-02).

| Stored value | Full label (text, tables, exports) | Short label (badges) | Colour family |
|--------------|-------------------------------------|----------------------|---------------|
| "Stop Loss Hit" | Stop Loss Hit | Stop Hit | rose |
| "Trailing Stop" | Trailing Stop | Trailing Stop | cyan |
| "Risk-Off Signal" | Risk-Off Signal | Risk-Off | amber |
| "Manual Exit" | Manual Exit | Manual | violet |
| "Target Reached" | Target Reached | Target | emerald |
| "Partial Profit Taking" | Partial Profit Taking | Partial | blue |
| "Rebalance Exit" | Rebalance Exit | Rebalance | teal *(v1.24; §8.4 Month-end rebalance exit; design source `docs/design/2026-12-17__release-v9.20/rebalance-exit-reason/decision_record.md`; contrast light 6.73:1, dark 6.17:1)* |

- **Legacy aliases** resolve first: `stop_hit`; `manual`, `manual_exit`; `target`, `target_reached`; `market_regime`, `risk_off`, `risk_off_signal`; `trailing_stop`; `partial`, `partial_profit_taking`.
- **Unknown** values are shown as stored with the slate badge. **Null** shows "—".
- **Badge tokens** (`rounded-full border px-2 py-0.5 text-xs font-medium`), per family `{c}`: `bg-{c}-100 text-{c}-800 border-{c}-200 dark:bg-{c}-500/20 dark:text-{c}-400 dark:border-{c}-500/30`. Slate fallback uses the same pattern. Measured: light 6.37–13.35:1, dark 4.77–6.77:1 (decision record §2.3).
- The Trade History column shows the short label in the badge. Dark-theme colours are unchanged from v1.15.

---

## Brokerage Cost Capture (v6.0 — ST-03)

**Design source:** `docs/design/2026-06-19__release-v6.0/net-of-costs-tracking/ux_spec.md`

Two new optional fields on the trade record edit form, in a **"Brokerage Costs"** subsection below existing P&L fields:

| Field | Label | Type | Required | Format |
|-------|-------|------|----------|--------|
| `commission_gbp` | **Commission (£)** | Decimal numeric | No | 2dp (e.g. 6.00) |
| `spread_cost_gbp` | **Spread Cost (£)** | Decimal numeric | No | 2dp (e.g. 2.40) |

**Validation:** Non-numeric input → "Enter a number (e.g. 6.00)". Zero is valid. Both fields default to empty (null) — existing trades are unaffected.

---

## Net-of-Costs R-Multiple Display (v6.0 — ST-03)

**Design source:** `docs/design/2026-06-19__release-v6.0/net-of-costs-tracking/ux_spec.md`

Net R is displayed **only when** at least one of `commission_gbp` or `spread_cost_gbp` is non-null and non-zero on the trade record.

### Trade History Table

In the R-Multiple column, when cost data is present:
- Gross R shown in normal weight (existing display; unchanged)
- Net R shown directly below in smaller, muted text: "Net: –0.85R"

When no cost data: column behaves identically to current spec.

### Expanded Trade Row

| Label | Condition |
|-------|-----------|
| Gross R | Always shown (existing behaviour) |
| Net R (after costs) | Shown only when cost data present |

**Net R colour:** Positive → green; Negative → red; Zero → neutral grey. Matches gross R colour convention.

---

## Saved Filter Presets & Calendar View (v7.5 — ST-04 BLG-FE-118)

**Design source:** `docs/design/2026-07-17__release-v7.5/saved-filters-calendar-view/ux_spec.md`
**Depends on:** `docs/specs/blg_fe_118_pre_implementation_readiness_pass.md` (`saved_filters` schema, day-bucketed realised-P&L date sourcing, realised/unrealised split constraint)

**Placement decision:** Trade History was chosen as the single home for both features — it has the richest existing filter set of any page (§Filters: date range, win/loss, market, exit reason, tags) and the calendar's date sourcing is built on `trade_history.exit_date`, the same field already driving the Exit Date column and default sort.

### Saved Filter Presets

Below the existing §Filters row:

- **"Save current filters as…"** — visible whenever 1+ filters are active. Opens an inline name input (max 100 chars); submits `POST /saved-filters` with `{ name, filter_state }`. Duplicate name (`400`, `UNIQUE (portfolio_id, name)`) shows inline error: `"A preset named '{name}' already exists."`
- **"Saved filters"** dropdown lists all `GET /saved-filters` rows by name; selecting one applies its `filter_state` to the active filter controls (overwrites current selection; does not auto-resave).
- Each preset has a delete (×) affordance with inline confirmation: `"Delete preset '{name}'?"` — calls `DELETE /saved-filters/{id}`. Deleting a preset does not affect the currently-active filter selection.

**Persistence distinction:** the currently-active filter selection remains the existing ephemeral, versioned-localStorage-envelope pattern (reusing the `BLG-FE-40` pattern already implemented for `RedFlagJournal.js`) — independent of saved presets, which are server-side `saved_filters` rows persisting across devices/sessions.

### Calendar View

A **Table** / **Calendar** view toggle at the top of the page, alongside the filter row. Table remains the default and unchanged; Filters, Saved Filters, and Summary Stats remain visible and functional in both views.

Calendar view renders a standard month-grid (`react-day-picker`, single-month mode, prev/next navigation). Each day cell with 1+ trade exits (`exit_date`) shows a compact realised-P&L indicator (green/red dot); hovering shows `"+£240.50 (3 trades)"` style detail. Clicking a day with exits switches to Table view with the date range filter set to that single day (reuses the existing Date range filter — no new detail view). Empty days are not clickable.

**With `?ticker=` in the address (v1.29, ST-26, BLG-FE-276).** `GET /reports/daily-pnl` takes a year and a month only, so the calendar cannot be filtered by ticker. In Calendar view the ticker banner reads "Calendar shows all tickers. {TICKER} filters the table only." with the same "Show all trades" button. In Table view it still reads "Showing trades for {TICKER}". Clicking a day opens the table with that date and the ticker both applied.

**Unrealised P&L:** never shown per-day (not date-attributable — no historical daily mark-to-market source exists). Shown once, in a summary banner above the grid: `"Unrealised P&L (as of today): {value}"` — reuses the exact wording/treatment already used on the Monthly P&L and Tax Year reports. *(v1.31, ST-25, BLG-FE-331)* When `unrealised_price_stale_count` is above 0, the same line as on those reports shows under it: "⚠ {n} position price(s) stale".

**Days outside the month (v1.31, ST-24, BLG-FE-305):** `text-slate-500 dark:text-slate-400`, 4.76:1 on white and 6.94:1 on the dark card.

**Empty state:** a month with zero exits still renders the grid (no indicators). If the account has no closed trades at all, the standard full-page `DataState` empty state is shown above the grid instead: `"No closed trades yet."` / `"Your trading calendar will populate as you close trades."`

### §13 Compliance

Both features are read-only presentation/filtering conveniences over existing trade history data or user-authored filter names. No automated decision-making or recommendation logic.

---

## Key Components Used
- Trade summary cards  
- Filters and tag selector  
- Trade table  
- Expandable journal card  
- Tag pills  

---

## States

### Loading State
- Table skeleton rows while fetching closed trades  
- Summary stats show placeholder values  

### Empty State
Shown when:
- No trades exist  
- Filters hide all results  

Displays:
- Message explaining no trades match the criteria  
- Option to reset filters  

### Error State
- Global error banner for failed trade history fetch  
- Retry button available  

---

## Responsive Behavior
- **Table does not collapse to cards.** `TradeHistoryTable.js` uses the shared `DataTable` component (`overflow-x-auto` wrapper, `src/components/ui/DataTable.js`): all ~10 data columns (§Trade History Table) render unconditionally at every width — the user scrolls horizontally below `md` (768px) to reach columns past the viewport. `TH_CLASS`'s reduced header padding (`px-2`, vs `DataTable`'s `px-6` default) narrows the table to reduce how much scroll is typically needed, but does not eliminate it on narrow viewports. No column-hiding/priority logic exists — every column is always present
- **Journal expansion is an in-table expanded row**, not a card panel: clicking a trade opens a full-width `<tr>` (`colSpan={11}`) beneath that row, at every viewport width — there is no separate "card" layout to expand within
- Filters collapse into a drawer or stacked inputs on mobile
- Tags wrap into multiple lines

**Corrected v1.14 (ST-05, BLG-SPEC-158):** the prior "Table collapses into stacked cards" and "vertical panel under each card" bullets did not match the actual code (no card layout exists for this table at any width) — see the two bullets above.

---

## UX Notes
- The journal experience should feel educational and reflective, not cramped  
- Tag filtering helps users spot patterns (e.g., “momentum” trades)  
- P&L values should use clear profit/loss color coding  
- Expandable rows should animate smoothly and feel discoverable  
- Users should be able to navigate back and forth between trades without losing filter context  

---

## Keyboard Navigation Requirements (v1.13 — ST-07, BLG-SPEC-99, EPIC-01, v9.1)

Documentation-only requirements baseline for this table-based page — no implementation change ships with this addition; conformance is verified per-component as each is next touched.

- **Trade History Table:** row order is the DOM/tab order; each row's expand control (Expandable Journal Row) is reachable via Tab and toggles on Enter or Space, exposing its expanded/collapsed state to assistive tech (`aria-expanded` or equivalent).
- **Expandable Journal Row / Plan vs Reality / Post-Trade Debrief:** once a row is expanded, its interactive controls (journal tag editor, Generate/Regenerate Debrief action) follow the row in tab order — a user tabbing through an expanded row never has to tab past the entire remaining table to reach that row's own controls.
- **Filters:** all filter inputs (including Saved Filter Presets) are reachable via Tab and operable via keyboard alone (text entry, select, or button activation — no filter control that requires a mouse-only interaction, e.g. drag).
- **Calendar View:** day cells are reachable via Tab in calendar (row-major) order; Enter or Space on a focused day cell performs the same day-click navigation to Table view filtered to that date as a mouse click.
- **AI Journal Summary:** if interactive (e.g. a regenerate action), it follows the same Tab-reachable / Enter-or-Space-activates rule as other row-level actions above.
- **Focus indicator:** every interactive element above renders a focus indicator meeting design_system.md's "Focus indicator contrast" rule (≥3:1 against adjacent colour, both themes).

---

## Known Deviations

### DEV-ST14-01 — Avg Slippage StatsCard renders without gradient (cosmetic) — Resolved

- **Description:** `TradeHistory.js` passed `color="cyan"` to the Avg Slippage `StatsCard`. The `StatsCard` gradient map has no `"cyan"` key — the card rendered without the expected gradient background. All non-null slippage states (negative/emerald, positive/rose) use colour-coded values at cell level, so this was a cosmetic regression on the summary card only.
- **Canonical requirement:** Avg Slippage `StatsCard` renders with a gradient background consistent with other stat cards on the page.
- **Priority:** P3
- **Status:** ✅ Resolved — v2.5 (2026-04-06)
- **Resolution:** Fixed in two stages: commit `8650223` ([EPIC-03][ST-07]) changed to `gradient="violet"`; commit `67d7285` ([EPIC-05][ST-12]) updated to conditional `gradient={avg_slippage_pct <= 0 ? "emerald" : "rose"}` for the data-present state. Current code uses valid gradient keys for all states (emerald/rose when data present, violet when null). Full detail: `docs/testing/slippage_scenarios.md#DEV-ST14-01`.
- **Owner:** Frontend Specifications & UX Documentation Owner
- **Backlog reference:** BLG-FE-08 — Fix Avg Slippage StatsCard gradient rendering *(supersedes BLG-FE-01, archived)*
- **Acceptance record:** Director of Quality 2026-03-20 (original finding); Director of Quality 2026-04-06 (resolution confirmed).
- **Consolidation note (ST-12, EPIC-04, v8.1, 2026-08-03):** This entry was found still marked unresolved here despite `docs/testing/slippage_scenarios.md`'s sibling entry recording resolution since 2026-04-06 — a spec/QA-doc resolution-status drift, corrected by this update. See `docs/governance/deviation_consolidation_review_2026-08-03.md` Finding 3.

---

## Keyboard Sorting and Row Expansion (v9.20 design gate)

**Design source:** `docs/design/2026-12-17__release-v9.20/keyboard-and-reflow/decision_record.md` §2–§3 (approved 2026-12-17).

- **Sortable headers:** each sortable column header holds a `<button type="button">` (shared `SortableHeader`) with `FOCUS_RING`, the existing label classes and the existing arrow icon (`aria-hidden`). Enter and Space sort. The `th` carries `aria-sort="ascending"` or `"descending"` only on the column that decides the order; unsorted columns carry no attribute. Only one column is sorted at a time (§Sortable Columns, One sorted column), so exactly one `th` carries `aria-sort` while a sort is on, and none when the sort is cleared.
- **Row expansion:** a row with notes has a chevron `<button type="button" aria-expanded aria-controls="{detail row id}" aria-label="Show trade journal for {TICKER}, exited {d MMM yy}">` (label wording: Product Owner ruling 2026-12-17, v9.20 ST-02 — the panel is the Trade Journal and every row with a trade id can open it, notes or not; was "Show notes for {TICKER} trade exited {date}") with `FOCUS_RING` and a 24 × 24 px target; the detail row carries that `id` (`trade-history-detail-{trade id}`). The row click still toggles for the mouse; the button stops propagation. Rows with nothing to expand have no chevron. Tab order in a row: chevron, then the Research link.

## Plan vs Reality R Basis (v9.20 design gate)

**Design source:** `docs/design/2026-12-17__release-v9.20/trade-figures/decision_record.md` §2 (approved 2026-12-17).

- The panel uses the debrief's plan choice and R basis through one shared helper: plan stop when the plan is not abandoned, has `r_target > 0` and `0 < planned_stop_price < entry_price`; otherwise `positions.initial_stop`. Plan choice: `active` or `closed` first, then any not `abandoned`, then any.
- `GET /trades/{trade_id}/plan-vs-reality` returns `r_basis` (`"planned_stop" | "initial_stop" | null`) and `r_stop`.
- When `r_basis = "planned_stop"`, under the R Achieved value, `text-xs text-app-muted`: "Measured from your planned stop of {price}" (native currency). Otherwise no basis line.
- The panel and the debrief show the same R achieved for the same trade. Worked examples: decision record §2.5.
- **Built (v1.27, ST-16):** `PlanVsReality` takes the trade's `market` from `TradeHistoryTable` for the currency symbol (`formatCurrency` with `currencyForMarket`); the line has `data-testid="pvr-r-basis"` and sits in the Actual column under the R Achieved row. Playwright SC-PVR-06a–c (`tests/e2e/plan-vs-reality.spec.js`). A trade with no `market` (`trade_history.market` is nullable) shows the stop with no currency symbol ("Measured from your planned stop of 868.00"), as the debrief does — SC-PVR-06d (pre-PR review, 2026-12-21).

## Debrief Summary Stop Wording (v9.20 design gate)

**Design source:** `docs/design/2026-12-17__release-v9.20/trade-figures/decision_record.md` §3 (approved 2026-12-17).

- The summary names a stop as hit only when the exit reason is a stop exit and `exit_price ≤ stop_at_exit × (1 + T)`, `T` set by the Metrics Definitions & Analytics Owner in `metrics_definitions.md`. Both the trailing and the plain stop sentences follow this.
- Otherwise sentence 1 reads "… exited at {exit} ({exit reason label}) …", naming no stop. Worked examples: decision record §3.3 (INTC 2026-09-08 not counted; DELL 2026-09-24 counted).
- **Built (v1.27, ST-17):** `T` = 2%, inclusive (`metrics_definitions.md` §Debrief Stop-Hit Tolerance, ruling 2026-12-21). The label is the stored exit reason (e.g. "Trailing Stop"). A stop exit with no recorded stop keeps "(exit reason: …)".

---

## Stock Split Line

*Added v1.31 (ST-14, BLG-FE-329). Design source: `docs/design/2026-12-31__release-v9.23/splits-and-earnings/decision_record.md` §3.*

The expanded row of a trade whose position had a confirmed split shows `positions.md` §Split Applied Line, from `split_adjustments` on `GET /trades`. A trade with no position link, or no split, shows no line.

---

## CSV Export Columns

*Added v1.31 (ST-27, BLG-FE-340). Design source: `docs/design/2026-12-31__release-v9.23/review-figures/decision_record.md` §4.*

`GET /trades/export/csv` gains `price_effect_gbp` and `fx_effect_gbp` as its last two columns, with the values of `GET /trades`. They are blank for non-US trades and for trades the split leaves out. The existing columns and their order do not change.

---

## Change Log

| Version | Date | Change |
| --- | --- | --- |
| 1.31 | 2026-12-31 | v9.23 design gate: "Not known" wording; calendar stale prices and outside days; stock split line; CSV effect columns. Design sources: `docs/design/2026-12-31__release-v9.23/review-figures/decision_record.md`, `docs/design/2026-12-31__release-v9.23/splits-and-earnings/decision_record.md`. Approved by Head of UX & Design + Product Owner. |
| 1.30 | 2026-12-30 | ST-25 (EPIC-02, v9.22, BLG-SPEC-227): §Filters documents the shipped `?ticker=` filter. No UI change. |
| 1.29 | 2026-12-29 | v9.22 design gate. (ST-26) §Calendar View: what the `?ticker=` banner says in Calendar view |
| 1.28 | 2026-12-29 | BLG-FE-376 (user report): §AI Journal Summary — bold, italic and heading marks in the summary show as formatting; so do those in the debrief's focus area. |
| 1.27 | 2026-12-21 | ST-16 (EPIC-03, v9.20, BLG-BE-245) build: §Plan vs Reality R Basis — the basis line and the `market` prop; Playwright SC-PVR-06a–d. ST-17 (BLG-BE-246) build: §Debrief Summary Stop Wording — T = 2%. |
| 1.26 | 2026-12-17 | ST-02 (EPIC-01, v9.20, BLG-FE-351) build: §Keyboard Sorting and Row Expansion — the row toggle's label reads "Show trade journal for {TICKER}, exited {d MMM yy}" (Product Owner ruling 2026-12-17), 24 × 24 px target, detail row id `trade-history-detail-{trade id}`. Tests: `tests/e2e/trade-history-row-toggle-keyboard.spec.js`. |
| 1.25 | 2026-12-17 | ST-01 (EPIC-01, v9.20, BLG-FE-345) build: §Sortable Columns gains "One sorted column" (Product Owner ruling 2026-12-17; the design record's premise that the handlers already reset the other columns was false); §Keyboard Sorting states one `aria-sort` at a time. Tests: `tests/e2e/keyboard-sortable-headers.spec.js`. |
| 1.24 | 2026-12-17 | v9.20 design gate. ST-01 (BLG-FE-345) and ST-02 (BLG-FE-351): §Keyboard Sorting and Row Expansion. ST-16 (BLG-BE-245): §Plan vs Reality R Basis (debrief's plan choice and basis; basis line). ST-17 (BLG-BE-246): §Debrief Summary Stop Wording. ST-28 (BLG-SPEC-206): §Exit Reason Labels and Badges gains "Rebalance Exit" (teal, Product Owner decision 2026-12-17). Design sources: `docs/design/2026-12-17__release-v9.20/keyboard-and-reflow/`, `trade-figures/`, `rebalance-exit-reason/`. Approved by Head of UX & Design + Product Owner. |
| 1.23 | 2026-12-14 | EPIC-02 PR #2361 follow-up (v9.19, BLG-BE-242, null-P&L half): a row with no stored P&L shows "—" in the neutral tone with no arrow; before, `GET /trades` failed with a 500 for such a row. |
| 1.22 | 2026-12-11 | ST-18 (EPIC-02, v9.19, BLG-FEAT-102) build: the Fees line reads `GET /trades` `fees_gbp` (new, `trade_endpoints.md` v2.8.0) because the endpoint returns no fee columns; reconciliation is exact by the remainder rule (`metrics_definitions.md` v1.39.0). Playwright SC-USFX-01–03, 07. |
| 1.21 | 2026-12-10 | ST-03 (EPIC-01, v9.19, BLG-UX-18) build: one rule for both AI surfaces — the AI data note is hidden while the journal summary or the debrief loads or generates, and shown in ready, empty and error states (design record §7.4). Raised by the pre-commit code review, which found the two surfaces differed. |
| 1.20 | 2026-12-10 | v9.19 design gate. (ST-18, BLG-FEAT-102) new §Price and Currency Effect: US trades' expanded row shows price move, currency move, fees and P&L from `GET /trades` `price_effect_gbp`/`fx_effect_gbp`; "not available" without an entry rate. (ST-03, BLG-UX-18) the AI Journal Summary and Post-Trade Debrief show the AI data note. Design sources: `docs/design/2026-12-10__release-v9.19/us-trade-fx-split/decision_record.md`, `docs/design/2026-12-10__release-v9.19/app-identity-and-help/decision_record.md` §5.2 |
| 1.19 | 2026-11-26 | ST-13 (EPIC-02, v9.18, BLG-FE-320): §Rules Filter built; build notes (field reading, test ids, `?rules=` and preset behaviour, filtered empty state). No behaviour change to the spec. |
| 1.18 | 2026-11-18 | v9.18 design gate (ST-13, BLG-FE-320): new §Rules Filter — All / Followed / Broken / Not known, summary counts, expanded-row Rules line, from new `GET /trades` fields `rules_followed`/`rules_broken` (the definition is written in ST-13). RF-01, RF-02. Design source: `docs/design/2026-11-18__release-v9.18/rules-followed-filter/decision_record.md`. Head of UX & Design sign-off: 2026-11-18. Product Owner approved: 2026-11-18. Head of Specs Team confirmed. |
| 1.17 | 2026-11-04 | ST-15 (EPIC-03, v9.15, `BLG-FE-239`): §Summary Stats and §Filters state the win test, `pnl > 0` per `metrics_definitions.md` §Win Rate. A break-even trade is in Total trades but in neither the W/L counts, the averages nor the Win/Loss filters. Implementation-only fix to match the canonical metric; Design Pre-Approved (`sprint_backlog.md` ST-15). |
| 1.16 | 2026-10-16 | v9.13 design gate. (ST-03, BLG-FE-227) New §Exit Reason Labels and Badges: one shared module, six stored values, legacy aliases, light/dark badge tokens. (ST-21, BLG-FE-212) §Post-Trade Debrief: error text `text-rose-700 dark:text-rose-400`, and a new §Light Theme token table for the section. Design sources: `docs/design/2026-10-16__release-v9.13/exit-reason-badges/decision_record.md`; light-theme tokens per `docs/design/2026-10-12__release-v9.12/light-theme-support/decision_record.md` §3. Head of UX & Design sign-off: 2026-10-16. Product Owner approved: 2026-10-16. Head of Specs Team confirmed. |
| 1.15 | 2026-10-08 | v9.11 design gate (ST-05, EPIC-01, BLG-FE-205): §Post-Trade Debrief — Regenerate uses the `outline` variant; "Generated {relative time}" label from `generated_at`; regenerate failure keeps the existing debrief and shows an inline error. Design source: `docs/design/2026-10-08__release-v9.11/debrief-regenerate-feedback/decision_record.md`. Head of UX & Design sign-off: 2026-10-08. Product Owner approved: 2026-10-08. Head of Specs Team confirmed. |
| 1.14 | 2026-09-28 | ST-05 (BLG-SPEC-158, EPIC-01, v9.8): §Responsive Behavior corrected to match `TradeHistoryTable.js`'s actual implementation — the table scrolls horizontally (no card collapse, no column-hiding); journal expansion is an in-table expanded row, not a card panel. Documentation-only; no implementation change. |
| 1.13 | 2026-09-04 | v9.1 ST-07 (BLG-SPEC-99, EPIC-01): added §Keyboard Navigation Requirements — documentation-only baseline covering Trade History Table row/expand tab order, Expandable Journal Row / Plan vs Reality / Post-Trade Debrief control tab order, Filters (incl. Saved Filter Presets), Calendar View day-cell keyboard activation, and focus-indicator contrast. No implementation change. |
| 1.12 | 2026-08-20 | v8.9 (ST-06, EPIC-02, BLG-FEAT-90): Post-Trade Debrief section added to Expandable Journal Row — 5th section, rendered for every closed trade (not conditional on a linked plan, unlike Plan vs Reality); deterministic summary text always shown, one AI-generated pattern-surfacing "focus area" sentence shown when present; on-demand Generate/Regenerate action (`POST /trades/{id}/debrief`) since generation is not hooked into the live trade-close event path; §13 review CONDITIONAL (9 binding conditions) — Condition 4 requires no other action affordance in this section. Design decision documented directly in this spec (no separate ux_spec.md — component mirrors the existing Plan vs Reality precedent closely enough that a dedicated design artefact was not required). Approved: Product Owner 2026-08-20 (agent-mediated). |
| 1.11 | 2026-07-17 | v7.5 design gate — added §Saved Filter Presets & Calendar View (ST-04, BLG-FE-118): named saved filter presets (new `saved_filters` table, server-side, distinct from the existing ephemeral localStorage active-filter state), Table/Calendar view toggle, month-grid with day-level realised-P&L indicators sourced from `exit_date`, day-click navigates to Table view filtered to that date, unrealised P&L shown once as a summary banner (never per-day). Design source: saved-filters-calendar-view/ux_spec.md. Approved: Product Owner 2026-07-17. Design gate: 2026-07-17__release-v7.5. Head of Specs Team confirmed. |
| 1.10 | 2026-06-19 | v6.0 design gate — Brokerage Cost Capture section added: two new optional trade edit form fields (commission_gbp, spread_cost_gbp) in "Brokerage Costs" subsection. Net-of-Costs R-Multiple Display section added: Net R shown below Gross R in table and expanded row when cost data present; absent when no cost data (backward-compatible). Design source: net-of-costs-tracking/ux_spec.md. Approved: Product Owner 2026-06-19. Head of Specs Team confirmed. |
| 1.9 | 2026-05-16 | v3.6 design gate (ST-02, EPIC-01): Entry Delta row added to Plan vs Reality comparison table — displays `entry_delta_pct` as signed percentage (+X.XX%/−X.XX%) with green/red colouring; null state shows "Entry delta: data not available for historical trades" in muted style. API source: `GET /trades/{id}/plan-vs-reality` `entry_delta_pct` field (added in ST-01). Head of UX & Design confirmed 2026-05-16. |
| 1.8 | 2026-05-15 | v3.5 design gate: (ST-06 PO-01) Plan vs Reality section added to Expandable Journal Row — 4th section, conditionally rendered for closed trades with a trade plan; displays entry timing accuracy, R achieved vs R target (colour-coded), exit alignment badge, lifecycle state at exit badge; lazy-loaded on row expand via `GET /trades/{id}/plan-vs-reality`; hidden entirely when 404 (no plan). Design source: docs/ux_specs/plan-vs-reality/ux_spec.md. Approved: Product Owner 2026-05-15. |
| 1.7 | 2026-04-17 | v2.8 design gate (ST-08, EPIC-04): AI Journal Summary section added — collapsible section above trade table (below filters), collapsed by default, disclaimer always visible when expanded, Generate/Refresh button calls `POST /ai/journal-summary` with filter context, 4 states (not-generated/loading/loaded/error). SRB-v1.7 conditional compliance constraints documented. Strategy Rules sign-off required before merge. Design source: `docs/design/2026-04-17__release-v2.8/ai-journal-summary/ux_spec.md`. Head of Specs Team confirmed compliant. |
| 1.6 | 2026-04-11 | v2.6 design gate: (ST-09) Summary Stats Bar Layout spec added — `grid-cols-7` at `xl`, `grid-cols-4` at `md`, 7-card row; (ST-10) Column Header Styling spec added — Trade History-specific override (`text-xs font-semibold text-slate-300 uppercase tracking-wide`); (ST-11) Sortable Columns section added — 8 sortable columns, Exit Date descending as default sort. Design source: `docs/design/2026-04-11__release-v2.6/trade-history-ux/ux_spec.md`. Head of Specs Team confirmed compliant. |
| 1.5 | 2026-04-06 | v2.5 design gate (ST-09): Avg Fee Drag StatsCard added to Summary Stats section (after Avg Slippage). Fee Drag % column added to Trade History Table columns list (after Slippage). Fee Drag % Column spec section added. Design source: `docs/design/2026-04-05__release-v2.5/fee-drag/ux_spec.md`. Head of Specs Team confirmed compliant. |
| 1.4 | 2026-04-04 | OA-2 closure (v2.4): DEV-ST14-01 entry updated — Target resolution release v2.2→v2.5 (not resolved in v2.2/v2.3/v2.4; carried forward as delegated_frontend constraint); backlog reference BLG-FE-01→BLG-FE-08; DoQ acceptance reconfirmed at v2.4 verification. Head of Specs Team action per verification_report.md §5 and closure_record.md OA-2. |
| 1.3 | 2026-03-21 | Post-ship closure: Known Deviations section added. DEV-ST14-01 (StatsCard gradient cosmetic) filed per post_ship_closure STEP 5 — deviation compliance. |
| 1.2 | 2026-03-18 | v2.1 slippage tracking (ST-14, BLG-FEAT-03): Slippage column added to trade history table (after P&L %, before R-Multiple). Avg Slippage stat added to summary stats bar. Column header info tooltip specced. Null handling for pre-v2.1 trades (show `—`). Lifecycle headers upgraded to Class 1 compliant format. Design source: docs/design/2026-03-18__release-v2.1/slippage-tracking/ux_spec.md. Design gate: 2026-03-18__release-v2.1. |
| 1.1 | 2026-02-25 | BLG-FEAT-02: Add R-Multiple column specification. Frontend-only calculation from trades_for_charts. Null handling for missing stop_price. Display format with signed R suffix and profit/loss colour. QWB D2, D2a. |
| 1.0 | 2026-02-18 | Initial version. |
