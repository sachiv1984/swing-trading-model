# reports.md

> **Superseded by `performance.md` (v0.27, ST-06, EPIC-02, v9.17, BLG-FE-259).** Tax Year, Monthly and Reconciliation are the Performance page's Reports section (`/Performance?section=reports&report=…`); the Performance tab is split into Summary and Analytics; the Monthly "Strategy Compliance" block moved to Compliance as "Last 30 days" (no Most Frequent Breach); the Trade Breakdown card is removed. This file stays canonical for the report views' content and states.

**Owner:** Frontend Specifications & UX Documentation Owner
**Class:** Supporting Document (Class 2)
**Status:** Active — **Superseded by `performance.md` for route, placement and layout (v9.17)**
**Version:** 0.38
**Last Updated:** 2026-12-31 (v9.23 design gate — stock split note under a tax-year trade); prior — 2026-12-30 (ST-80, EPIC-06, v9.22, BLG-AI-52 — a summary saved during the tax year is not shown after 5 April); prior — 2026-12-29 (v9.22 design gate — share-matching statement on the tax-year page, PDF and CSV; a failed Regenerate keeps the AI summary); prior history retained — see prior entries in version control
**Design Source (v0.36 additions):** docs/design/2026-12-29__release-v9.22/tax-share-matching/decision_record.md, docs/design/2026-12-29__release-v9.22/review-pages/decision_record.md
**Design Source (v0.26 exit condition breakdown):** docs/design/2026-10-29__release-v9.14/monthly-pnl-exit-condition-breakdown/decision_record.md
**Design Source (v0.21 AI summary):** docs/design/2026-10-08__release-v9.11/monthly-pnl-ai-narrative/decision_record.md
**Design Source (v0.20 restated-notice year-scoped link):** docs/design/2026-09-28__release-v9.8/tax-year-restated-notice-year-scoped-link/decision_record.md
**Design Source (v0.19 fees-not-recorded field-name correction):** docs/design/2026-09-23__release-v9.7/monthly-pnl-fees-surfacing/decision_record.md
**Design Source (v0.19 restatement field-name correction):** docs/design/2026-09-23__release-v9.7/monthly-pnl-restatement-surfacing/decision_record.md
**Design Source (v0.18 fees-not-recorded visibility):** docs/design/2026-09-21__release-v9.6/monthly-pnl-fees-not-recorded/decision_record.md
**Design Source (v0.18 restatement diff):** docs/design/2026-09-21__release-v9.6/monthly-pnl-restatement-diff/decision_record.md
**Design Source (v0.17 carried-forward loss field):** docs/design/2026-09-14__release-v9.4/carried-forward-loss-field/decision_record.md
**Design Source (v0.11 monthly CSV export):** docs/design/2026-07-24__release-v7.8/monthly-csv-export/ux_spec.md
**Design Source (v0.7 CSV export + monthly realised/unrealised split):** docs/design/2026-07-12__release-v7.0/tax-year-csv-export/ux_spec.md, docs/design/2026-07-12__release-v7.0/realized-unrealized-split/ux_spec.md
**Design Source (v0.6 SI-02 gate status):** docs/design/2026-07-08__release-v6.8/si02-gate-visibility-indicator/ux_spec.md
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md
**Design Source (v2.1 PDF export):** docs/design/2026-03-18__release-v2.1/pdf-export/ux_spec.md

---

## Purpose & User Goals

The Reports page provides a structured, tax-year-scoped view of a user's realised trading P&L. It is a financial reference record — not an analytics view. Users access it to understand their gains and losses within a specific UK tax year for personal record-keeping and tax reference purposes.

Users should be able to:
- Select a UK tax year and see all closed trades attributed to that year
- See a summary of total realised P&L, gross profit, gross loss, and win rate for the year
- Review each individual trade's contribution to the year's P&L
- See an indicative unrealised P&L for currently open positions (clearly distinguished from realised figures)
- Understand the limitations of the data before using it for tax purposes

> **Disclaimer (displayed on page):** This report is provided for user reference only. It is not a substitute for qualified tax advice. Users are responsible for verifying figures against their broker records and obtaining appropriate professional advice before submitting any tax return.

---

## Page Layout

### Page Header Controls

The page header contains three controls, right-aligned:

1. **Year Selector** (left) — dropdown for selecting the UK tax year (see Year Selector section below)
2. **"Download PDF"** button — secondary button style; triggers server-side PDF generation
3. **"Download CSV"** button (right, v7.0 — ST-13) — secondary button style, same visual weight as PDF; triggers server-side CSV generation

Layout (left to right): `[Year Selector ▼]  [Download PDF]  [Download CSV]`

On narrow screens: stacked vertically in the same order — year selector, then PDF, then CSV (each full width).

#### Download PDF Button States

| State | Label | Behaviour |
|-------|-------|-----------|
| Idle | **"Download PDF"** (with download icon) | Enabled when page loaded successfully |
| Generating | **"Generating…"** (spinner replaces icon) | Button disabled; fires `GET /reports/tax-year?format=pdf&year=YYYY` |
| Success | Returns to Idle | Browser file download begins; no success toast required |
| Error | Returns to Idle | Error toast (`sonner`, 8 s): `"The PDF was not created. Try again in a moment."` (v0.33) |

The PDF is valid for empty years (zero closed trades). The button is always enabled once the page loads.

#### Download CSV Button States (v7.0 — ST-13, BLG-FEAT-69)

| State | Label | Behaviour |
|-------|-------|-----------|
| Idle | **"Download CSV"** (with download icon) | Enabled when page loaded successfully |
| Generating | **"Generating…"** (spinner replaces icon) | Button disabled; fires `GET /reports/tax-year?format=csv&year=YYYY` |
| Success | Returns to Idle | Browser file download begins; no success toast required |
| Error | Returns to Idle | Error toast (`sonner`, 8 s): `"The CSV was not created. Try again in a moment."` (v0.33) |

Valid for empty years (zero closed trades) — same rule as PDF. Button always enabled once the page loads. Exported figures must match the on-screen summary bar and monthly table exactly — no client-side recalculation. Design source: `docs/design/2026-07-12__release-v7.0/tax-year-csv-export/ux_spec.md`.

---

### Disclaimer Banner

A prominent banner at the top of the page displays the disclaimer above verbatim. The banner must be visible without scrolling.

**Share-matching statement (v0.36, ST-02, BLG-FE-366).** Directly under the disclaimer, inside the same banner, for every tax year including one with no trades (`data-testid="tax-share-matching-note"`):

> "Each trade's profit is worked out on its own. HMRC's same-day, 30-day and share-pooling rules are not applied, so your gains for Capital Gains Tax may differ. This does not matter for shares held in an ISA."

The same words appear in the PDF, as a second paragraph under the disclaimer in its style, and in the CSV, as a sixth metadata row: key "Share Matching", value the statement. The CSV's blank row and headings each move down by one row (`reports_endpoints.md` changes in the same commit). One constant in `reports_service.py` supplies the PDF and CSV, and a test checks that the page's text is identical.

---

### Year Selector

- A dropdown control for selecting the UK tax year
- Label format: `"2025/26"`, `"2024/25"`, etc. — matching `tax_year_label` from the API response
- Default: the current UK tax year (the tax year whose `tax_year_start` is on or before today's date)
- Future years are disabled (the backend returns 400 for future years; the frontend must not allow their selection)
- On year change: triggers a new `GET /reports/tax-year?year=YYYY` request and re-renders the page
- The selected `year` value is the start year of the UK tax year (e.g. `2025` for "2025/26")

---

### Summary Bar

Displayed below the year selector. Sourced from the `summary` object in the API response.

| Field | Label | Notes |
|-------|-------|-------|
| `total_realised_pnl` | Total Realised P&L | GBP. Green if positive, red if negative. |
| `carried_forward_loss_gbp` | Carried Forward Loss | GBP, red text. **Design Only — Implementation Pending (v0.17, ST-17, BLG-FR-03).** Shown only when non-zero, directly below `total_realised_pnl`, preceded by muted caption "Carried forward from `<prior_tax_year_label>`". No backend field exists yet — field mapping locked (prior tax year's `total_realised_pnl` if negative, else absent) but not implemented this cycle; does not compound across more than one prior year. Design source: `docs/design/2026-09-14__release-v9.4/carried-forward-loss-field/decision_record.md`. |
| `total_gross_profit` | Gross Profit | GBP. Always ≥ 0. |
| `total_gross_loss` | Gross Loss | GBP. Always ≤ 0. |
| `win_rate` | Win Rate | Percentage. |
| `total_closed_trades` | Trades | Integer count. |

All values are sourced directly from the API response. The frontend must not calculate or derive these figures. (`carried_forward_loss_gbp` is Design Only — see row above — no API response contains it yet.)

**Restated-months notice (v0.18, ST-08, BLG-FR-05; link scoped to the selected tax year v0.20, ST-03, BLG-FE-190):** a one-line muted notice below the Summary Bar — `"Includes {k} restated month(s) — see the Monthly tab for details."`, with a link to the Monthly tab — shown **only when** `summary.restated_month_count ≥ 1` for the selected tax year. The count is supplied by the API (a restated month is one whose live figures differ from its immutable month-end snapshot, §Monthly Restatement Marker); the frontend does not derive it. No tax-year-level snapshot is stored. The link carries the Tax Year tab's currently `selectedYear` through to the Monthly tab, which applies it as its own §Monthly Financial Table Tax Year filter on arrival — so the notice always lands on a view that shows the months it counted, not just when the selected tax year happens to be the current one. `data-testid="taxyear-restated-notice"`. Design sources: `docs/design/2026-09-21__release-v9.6/monthly-pnl-restatement-diff/decision_record.md`; `docs/design/2026-09-28__release-v9.8/tax-year-restated-notice-year-scoped-link/decision_record.md`.

---

### Trades Table

Displays the `trades[]` array from the API response. One row per trade.

| Column | Field | Notes |
|--------|-------|-------|
| Ticker | `ticker` | |
| Market | `market` | "UK" or "US" badge |
| Entry Date | `entry_date` | YYYY-MM-DD |
| Exit Date | `exit_date` | YYYY-MM-DD |
| Holding Days | `holding_days` | Integer |
| Entry Price | `entry_price_native` | Native currency |
| Exit Price | `exit_price_native` | Native currency |
| Shares | `shares` | Decimal |
| Total Cost | `total_cost_gbp` | GBP |
| Exit Proceeds | `exit_proceeds_gbp` | GBP |
| Realised P&L | `realised_pnl_gbp` | GBP. Colour-coded: green if positive, red if negative, grey/neutral if exactly zero *(converged v0.16 — see Changelog; previously red-for-zero, see `DEV-REPORTS-ST01-02` resolution)* |
| P&L % | `pnl_pct` | Percentage |
| Tags | `tags` | Displayed as tag pills; empty if none |

**FX rates:** `entry_fx_rate` and `exit_fx_rate` are available for US trades (`null` for UK trades). These may be shown as a tooltip or in an expandable column — not required as primary columns.

**Sorting:** Default sort by `exit_date` ascending. User may sort by any column.

**Stock splits (v0.38, ST-14, BLG-FE-329):** a trade whose position had a confirmed split has a muted second line, "Figures adjusted for a {ratio} split on {d MMM yyyy}", on the page and in the PDF, from `split_adjustments` on the trade. The CSV layout does not change. Design source: `docs/design/2026-12-31__release-v9.23/splits-and-earnings/decision_record.md` §3.

**Currency indicator:** The native currency (`currency` field) is shown alongside entry/exit prices to disambiguate GBP vs USD values.

---

### Unrealised P&L Card

Displayed below the trades table, clearly separated from the realised section.

- Shows `estimated_unrealised_pnl` (GBP) — the sum of `pnl` across all currently open positions
- Displays the full `unrealised_note` text from the API response verbatim
- Card header: **"Indicative Unrealised P&L (current positions)"**
- Must be visually distinct from the realised summary bar — users must not mistake this figure for a tax-year-scoped value
- **Colour (v0.9 — ST-06, BLG-SPEC-83):** profit `text-emerald-400`, loss `text-rose-400` — matches the Open Positions Panel P&L convention (`open-positions-panel/ux_spec.md`, v6.4), explicitly aligned rather than distinct, so the same figure reads consistently wherever it appears in the app. Design source: `docs/design/2026-07-12__release-v7.0/realized-unrealized-split/ux_spec.md`.
- **Live basis (v0.28 — ST-30, BLG-SPEC-203; Product Owner decision 2026-11-18, option (a); shipped v0.29):** `estimated_unrealised_pnl` is the sum of live `pnl` (GBP) from `get_positions_with_prices()`, the Positions page's path, so the two pages show the same figure at the same moment (verified on staging). `unrealised_note` keeps its tax-year caveat and gains: "Calculated live at current prices, on the same basis as the Positions page." A position whose live price cannot be fetched uses its last stored price, as on Positions; the card then adds "⚠ {n} position price(s) stale" (`text-xs text-amber-700 dark:text-amber-400`, the Dashboard Card 2 wording; `unrealised_price_stale_count` from the API, both cards: Tax Year `tax-year-unrealised-stale-notice`, Monthly `monthly-unrealised-stale-notice`). If the live path fails entirely the API returns `null` and the card is hidden. `DEV-REPORTS-ST06-01` is resolved (v0.29). On the Tax Year tab the card reads `summary.estimated_unrealised_pnl`, `summary.unrealised_note` and `summary.unrealised_price_stale_count`, where `GET /reports/tax-year` returns them; before v0.29 it read them from `data` and never rendered. Design source: `docs/design/2026-11-18__release-v9.18/position-data-states/decision_record.md` §3.

---

### Arc 5 Compliance Summary

> **Design Only — Implementation Pending (v0.8, ST-06 reconciliation):** This section is specified but **not currently rendered** in `Reports.js`'s Tax Year P&L view. The v4.1 changelog entry below was worded as a shipped feature but ST-08 (BLG-FEAT-42)'s actual delivered scope was spec-authoring only — confirmed via `git log -S` across all history (commit `5c7d8587` touched only `metrics_definitions.md`/`reports.md`/`execution_state.json`, no `src/` files). See `BLG-SPEC-71` for full root-cause investigation. The field mappings and rendering rules below remain locked and ready to implement if/when the Product Owner schedules this as a new `BLG-FEAT` item — re-implementation effort is low since the design is already fully specified and previously signed off.

Displayed below the Unrealised P&L Card. This section is collapsible and **collapsed by default**.

**Data source:** `GET /analytics/arc5-compliance`

When the composite score formula is available (per `docs/specs/metrics_definitions.md` §Arc 5 Compliance Composite Score), the computed `composite_score` is displayed as the headline metric.

When the composite score is unavailable (null API inputs), individual metric components are displayed instead.

#### Fields Displayed

| Field | Source | Label | Notes |
|-------|--------|-------|-------|
| `composite_score` | Computed (formula) | **Compliance Score** | Displayed as percentage if formula inputs available; "N/A" otherwise |
| `events_per_week` | `data.events_per_week` | Red Flag Events/Week | Float |
| `override_rate` | `data.override_rate` | Override Rate | Percentage |
| `validation_pass_rate_by_rule` (top 3) | `data.validation_pass_rate_by_rule` | Top Rule Pass Rates | Top 3 rules by fail rate; displayed as list |
| `top_rule_breach` | `data.top_rule_breach` | Top Rule Breach | Rule type label; null → "None" |

#### Rendering Conditions

- Section header: **"Arc 5 Signal Compliance"**
- Collapsed by default; user can expand with a chevron toggle
- Loading state: skeleton placeholder while `GET /analytics/arc5-compliance` is pending
- Error state: "Unable to load compliance data" if API returns error
- Empty state (no data): display "No compliance data recorded yet"

#### Sign-off

- **Financial Reporting & Records Owner:** agent-mediated sign-off cleared 2026-05-27 (ST-08, EPIC-03, v4.1)
- **Product Owner:** agent-mediated sign-off cleared 2026-05-27 (ST-08, EPIC-03, v4.1)

---

### SI-02 Gate Status (v0.6 — ST-06, BLG-FEAT-71)

**Design source:** `docs/design/2026-07-08__release-v6.8/si02-gate-visibility-indicator/ux_spec.md`

Displayed below "Arc 5 Compliance Summary" and above "Gross vs Net Comparison". Collapsible, collapsed by default — same pattern as Arc 5 Compliance Summary. Distinct from the Dashboard's "Gate Progress" strip (`dashboard.md` §6, single headline count only) — this section surfaces the fuller breakdown: total vs. trade-plan-linked closed trades, plus per-condition MET/NOT MET status.

**Data sources:** `GET /trades` (total closed trades), `GET /trade-plans` (trade-plan-linked closed trade count), `GET /analytics/arc5-compliance` (`trade_plan_adherence_rate` and other gate-condition inputs)

#### Fields Displayed

| Field | Source | Label | Notes |
|-------|--------|-------|-------|
| Total closed trades | `GET /trades` count | "{N} total closed trades" | |
| Linked closed trades | `GET /trade-plans` closed, `position_id` non-null count | "{N} linked to a trade plan" | Reflects ST-01 (BLG-BE-46) finding as-is, live — not suppressed or approximated if 0 |
| Gate Condition 1 (20-trade threshold) | `total closed trades >= 20` | MET / NOT MET badge | |
| Gate Condition 2 (20-linked-trade threshold) | `linked closed trades >= 20` | MET / NOT MET badge | Product-reviewed 2026-08-03 (ST-14, BLG-SPEC-72) — formalises the value the implementing engine had already used, consistent with the same 20-trade sufficiency bar used by Condition 1 and by the separate SI-02 backend readiness gate (`BLG-GOV-107`) |
| Gate Condition 3 (trade plan adherence) | `trade_plan_adherence_rate >= 0.50` | MET / NOT MET badge | Product-reviewed 2026-08-03 (ST-14, BLG-SPEC-72) — a majority of the user's closed trades must show trade-plan discipline. No prior threshold existed anywhere in the spec (`arc5_compliance_section.md` documents this metric as §13-compliant display-only, no automated threshold); 50% chosen as a meaningful "more disciplined trades than not" bar rather than the previous placeholder (`> 0`, which passed at any non-zero rate including 1%) |

**Badge style:** green "MET" pill / amber "NOT MET" pill — consistent with Dashboard gate colour treatment (`dashboard.md` §6).

#### Rendering Conditions

- Section header: **"Trades needed to judge results"** *(v0.30, ST-05: was "SI-02 Gate Status", an internal ID shown to the user)*
- Collapsed by default; user can expand with a chevron toggle
- Loading state: skeleton placeholder
- Error state: "Unable to load gate status" — does not block rest of Reports page
- Empty state (no closed trades): all counts show 0; all conditions show NOT MET

**§13 Compliance:** Display-only status readout. No automated action or recommendation.

**Playwright coverage required:** section presence/collapse, two-count display, 3-condition MET/NOT MET rendering, loading/error states (ST-06 AC-05).

---

### Gross vs Net Comparison (v6.0 — ST-03)

> **Design Only — Implementation Pending (v0.8, ST-06 reconciliation):** This section is specified but **not currently rendered** in `Reports.js`'s Tax Year P&L Summary Bar. Confirmed via `git log -S` — the v6.0 design gate commit `b8e9df34` touched only spec files, no `src/` files. ST-03 (BLG-FEAT-20, Net-of-costs)'s actual delivered scope was a "Net R column" on the **Trade History** page (`TradeHistoryTable.js`) — a real, shipped, differently-scoped feature — while this Reports-page summary row was written into the spec but never built. See `BLG-SPEC-71` for full root-cause investigation. The field mappings and rendering rules below remain locked and ready to implement if/when the Product Owner schedules this as a new `BLG-FEAT` item.

A gross vs net comparison row is shown in the Summary Bar **only when** the selected tax year's trade set contains at least one trade with cost data (`commission_gbp` or `spread_cost_gbp` non-null and non-zero).

**Placement:** New row below the Win Rate row in the summary bar.

| Metric | Gross | Net (after costs) |
|--------|-------|-------------------|
| Average R-multiple | +0.72R | +0.54R |

- "Net (after costs)" column: computed average across trades that have cost data; trades without cost data excluded from net average
- Footnote below row: _(Net figures based on N trades with brokerage cost data recorded.)_
- When no trades in the year have cost data: row is absent (no "0" placeholder)

All values sourced from API response — frontend does not calculate averages.

---

### Empty State

When `trades[]` is empty (no closed trades in the selected tax year):

> "No closed trades recorded for the [tax_year_label] tax year."

The summary bar still renders with zero values. The unrealised P&L card still renders if `estimated_unrealised_pnl` is non-zero.

---

### Scope Note

A note at the bottom of the page:

> "UK tax year only (6 April to 5 April). Verify all figures against your broker records and seek qualified tax advice before filing."

---

## Light Theme (v0.23 — ST-23, BLG-FE-200)

**Design source:** `docs/design/2026-10-12__release-v9.12/light-theme-support/decision_record.md`

Light mode is a supported theme (`design_system.md` §Theme Modes; ST-23 ruling, resolving RISK-03). Every colour on this page uses a light+dark pair from the light-theme token set in the design source (§3), which ST-23 also adds to `design_system.md`. No bare dark-only class may remain. Dark values are unchanged.

| Role | Class pair |
|------|------------|
| Card surface | `bg-white border-slate-200 dark:bg-slate-800/50 dark:border-slate-700/50` |
| Nested row surface | `bg-slate-50 dark:bg-slate-800/40` |
| Primary text (headings, figures) | `text-slate-900 dark:text-white` |
| Strong body text | `text-slate-800 dark:text-slate-200` |
| Secondary / label text | `text-slate-600 dark:text-slate-400` |
| Positive / negative P&L | `text-emerald-700 dark:text-emerald-400` / `text-rose-700 dark:text-rose-400` |
| Warning / information text | `text-amber-700 dark:text-amber-400` |
| Accent (active tab, link) | `text-cyan-700 dark:text-cyan-400` |

The 700-shade colour tokens are used only on white, `slate-50` or `slate-100` surfaces. Elsewhere they fail AA (`slate-200`: 4.07–4.45:1). Acceptance: the light-theme axe scans of the Monthly tab (with a restated month expanded) and the Tax Year tab pass with no `color-contrast` entry in `KNOWN_VIOLATIONS`.

---

## API Reference

- **Endpoint:** `GET /reports/tax-year?year=YYYY` — page data
- **PDF export:** `GET /reports/tax-year?format=pdf&year=YYYY` — server-side PDF download (`Content-Disposition: attachment`)
- **CSV export:** `GET /reports/tax-year?format=csv&year=YYYY` — CSV download, triggered by the "Download CSV" header button (v7.0 — ST-13, BLG-FEAT-69; supersedes the v2.1 "no button, URL-parameter only" note — that variant was never implemented and was inconsistent with the PDF button on the same page)
- **SI-02 Gate Status section (v0.6 — ST-06):** `GET /trades`, `GET /trade-plans`, `GET /analytics/arc5-compliance` — existing endpoints, no new backend work
- **Monthly CSV export (v7.8):** `GET /reports/monthly-pnl?format=csv` — CSV download, triggered by the Monthly P&L Report's "Download CSV" button (ST-05, BLG-FEAT-81)
- **Reconciliation Report (v0.13):** `GET /reports/reconciliation?year=YYYY` — new endpoint, contract specified in §Reconciliation Report below (ST-01, BLG-FEAT-88; implementation and contract filing are sprint-execution scope)
- **Canonical contract:** `docs/specs/api_contracts/reports_endpoints.md`

All values displayed on this page are sourced from the API response. The frontend must not recalculate P&L, FX conversions, or fee adjustments.

---

---

## Monthly P&L Report

Covers the Monthly P&L view (`GET /reports/monthly-pnl`). This view renders a month-by-month breakdown table of realised P&L for the current and prior calendar years.

> **Note:** The monthly financial table (year, month, realised_pnl_gbp, trade_count columns) is the core existing view. This section specifies the **Strategy Compliance** section added by ST-18 (v4.3).

**Design source (Avg P&L/Trade column, v0.14):** `docs/design/2026-08-07__release-v8.4/avg-pnl-per-trade-column/decision_record.md`

---

### Monthly Financial Table

One row per calendar month (descending order). Sourced from `GET /reports/monthly-pnl`.

| Column | Field | Notes |
|--------|-------|-------|
| Year | `year` | Calendar year |
| Month | `month` | 1=January … 12=December; display as full month name |
| Realised P&L | `realised_pnl_gbp` | GBP. Colour-coded: green if positive, red if negative, grey/neutral if exactly zero *(corrected v0.15; converged with the Tax Year Trades Table at v0.16 — both tables now share this rule, see Changelog)* |
| Trades | `trade_count` | Integer count of closed trades |
| Avg P&L/Trade | *derived* (v0.14 — ST-01, BLG-FE-141) | `realised_pnl_gbp / trade_count`, GBP, 2dp. Same colour rule as this table's Realised P&L column (green if positive, red if negative, grey/neutral if exactly zero — breakeven is not a loss). `trade_count = 0`: display **"—"** (no colour), not `£0.00` — avoids implying a computed zero average. Client-side display arithmetic on already-fetched row values, not a P&L recalculation — same basis as the Combined Total Line below. |

Empty state (no closed trades in scope): "No monthly P&L data available yet."

#### Tax Year Filter (v0.20 — ST-03, EPIC-01, v9.8, BLG-FE-190)

**Design source:** `docs/design/2026-09-28__release-v9.8/tax-year-restated-notice-year-scoped-link/decision_record.md`

A UK tax year filter control, matching the Tax Year tab's §Year Selector pattern (same control, same position — above the table), scopes which months `GET /reports/monthly-pnl` fetches/displays.

- **Default:** the current UK tax year, same as the Tax Year tab's own default — matches today's behaviour for anyone arriving via direct tab navigation.
- **Arrival via the Tax Year tab's restated-months notice link (§Summary Bar):** the filter is pre-set to whichever tax year the notice was shown for, so the linked-to view always contains the months the notice counted — including tax years other than the current one.
- Changing the filter re-fetches `GET /reports/monthly-pnl?year=YYYY` (or client-side filters the existing response, implementation's choice) and re-renders the table; does not affect the Restated marker, detail row, CSV export, or Unrealised P&L Card behaviour documented below, which are unaffected by this filter beyond showing/hiding rows.

#### Fees-Not-Recorded Visibility (v0.18 — ST-07, BLG-FR-04; field names corrected v0.19 — ST-03, BLG-FE-187)

**Design source:** `docs/design/2026-09-21__release-v9.6/monthly-pnl-fees-not-recorded/decision_record.md`; field-name correction: `docs/design/2026-09-23__release-v9.7/monthly-pnl-fees-surfacing/decision_record.md`

> **v0.19 correction:** the v9.6 record specified `fees_missing_count`/`fees_missing_total`. The live API (`reports_endpoints.md` v0.13) instead returns `null_fee_trade_count` per month, with **no top-level aggregate field**. The field names and aggregate-derivation note below are corrected to match; the UX itself (notice/indicator/caption wording and placement) is unchanged from v0.18.

- **Aggregate notice** — directly under the "Monthly Realised P&L" heading, `StandingAlert` Info tone, non-dismissible, shown **only when** `N ≥ 1`, where `N` is the **sum of `null_fee_trade_count` across all months currently loaded in the table** (client-side derived, same convention as the Avg P&L/Trade column above — not a new backend field): `"{N} closed trade(s) have no fees recorded, so these figures may not reflect their costs."` (`data-testid="monthly-fees-missing-notice"`). Hidden at N = 0, while loading and on error.
- **Per-month indicator** — in the **Trades** cell, when a month's `null_fee_trade_count = k ≥ 1`: `"{trade_count} · {k} no fees"` (muted secondary text; `aria-label` `"{trade_count} trades, {k} without fees recorded"`; `data-testid="monthly-fees-missing-count"`). Months with `k = 0` render unchanged.
- **Basis caption** — one muted line beneath the table: `"Realised P&L is {net|gross} of recorded fees."` The wording is set by the ST-07 audit and mirrors the basis documented in `metrics_definitions.md`; it states the *actual current* basis even if a discrepancy is found (a fix item is filed; reported figures are not changed by ST-07). Never omitted.
- **API:** `GET /reports/monthly-pnl` returns `null_fee_trade_count` per month (`reports_endpoints.md` v0.13). No top-level aggregate field exists or is added — the aggregate notice's count is derived client-side per the bullet above.
- **CSV unchanged:** the Monthly CSV keeps its four columns; the NULL-fee count is not exported (it would change the export's column contract and its reconciliation rule below).

#### Monthly Restatement Marker (v0.18 — ST-08, BLG-FR-05; field names corrected v0.19 — ST-04, BLG-FE-188)

**Design source:** `docs/design/2026-09-21__release-v9.6/monthly-pnl-restatement-diff/decision_record.md`; field-name correction: `docs/design/2026-09-23__release-v9.7/monthly-pnl-restatement-surfacing/decision_record.md`

> **v0.19 correction:** the v9.6 record specified a nested per-month `restatement` object. The live API (`reports_endpoints.md` v0.13) instead returns flat fields — `snapshotted`, `restated`, `snapshot_realised_pnl_gbp`, `restated_diff_gbp` — always present (not gated on differing), with **no snapshot trade-count field**. The data contract and detail-row scope below are corrected to match; the marker's visual treatment is unchanged from v0.18.

A closed month (calendar month ended, UK time) has an **immutable, read-only snapshot** of its Realised P&L taken at month-end; months already closed when the feature ships are baselined once with their then-current figures (never retroactively "restated"). The in-progress month has no snapshot and never shows a marker. There is **no acknowledge / re-baseline action** in the UI.

- **Marker:** shown when `restated = true`, the **Month** cell displays `"Restated"` with a history-style icon prefix in `text-amber-700 dark:text-amber-400` (plain text + icon, not red — information, not an error; v0.23, ST-23: was `text-amber-600`, 3.19:1 on white, below AA). It is a keyboard-operable button (`aria-expanded`) that expands an inline detail row; collapsed by default (`data-testid` `monthly-restated-marker` / `monthly-restatement-detail`).
- **Detail row:** a single **Realised P&L** metric row — As reviewed (`snapshot_realised_pnl_gbp`) | Now (`realised_pnl_gbp`) | Change (`restated_diff_gbp`). The "As reviewed" label is **undated**: `GET /reports/monthly-pnl` returns no snapshot date, and the snapshot is by definition the month-end baseline, so the month itself dates it. *(v0.22 — ST-29, BLG-SPEC-170: `{snapshot_date}` removed; resolves DEV-v9.7-ST04-01.)* Change values use the standard P&L tone rule and the canonical number format (`design_system.md` §Number and Currency Formatting). There is no Trades row — the API returns no snapshot trade count to compare against. Existing expandable-row pattern; default animation only (≤ 200 ms).
- **Trade-count-only restatement:** `restated` can be `true` while `restated_diff_gbp = 0.00` (only the month's trade count changed). When this occurs (`restated = true` and `restated_diff_gbp = 0`), a muted line appears beneath the Realised P&L metric: `"Trade count for this month has also changed since it was reviewed."` No exact before/after count is shown.
- **API:** each closed month carries `snapshotted` (bool), `restated` (bool), `snapshot_realised_pnl_gbp` (float | null), `restated_diff_gbp` (float | null) — flat fields, always present for closed months (`reports_endpoints.md` v0.13). The in-progress month has `snapshotted = false` and the remaining three fields `false`/`null`. Persisting snapshots uses the `monthly_pnl_snapshots` table (`data_model.md` DS-20).
- **Failure (signal defined v0.22 — ST-29, BLG-SPEC-170):** the API has no partial-failure field. The restatement check counts as unavailable when the response has at least one month and **no** month carries a boolean `restated` (a response that cannot answer the restatement question). Then the table renders normally without markers and a muted line `"Restatement check unavailable."` appears (`data-testid="monthly-restatement-unavailable"`). A response in which any month carries `restated` is treated as checked. *(v0.25 — ST-09, BLG-BE-156)* A failure to read or write `monthly_pnl_snapshots` returns P&L for every month without the snapshot fields (`reports_endpoints.md` v0.18), so this line is what shows; P&L is never blocked by the snapshot store.
- **Exports:** Monthly and Tax Year CSVs export **live** figures with unchanged columns.

---

### AI Summary (Monthly P&L Narrative)

**Added:** v0.21 (ST-25, EPIC-04, v9.11, BLG-FEAT-59)
**Design source:** `docs/design/2026-10-08__release-v9.11/monthly-pnl-ai-narrative/decision_record.md` (Product Owner approved 2026-10-09)
**§13:** `docs/product/decisions/decisions--2026-10-08__release-v9.11--ST-25-monthly-pnl-narrative-section13-review.md` (CONDITIONAL, 12 binding conditions)
**Security:** `docs/design/2026-10-08__release-v9.11/monthly-pnl-ai-narrative/ai_endpoint_security_checklist.md`

An optional, on-request, AI-written plain-language summary of the months in the selected tax year. It is advisory only and never part of the financial record.

**Placement and shell**
- A separate card, `data-testid="monthly-narrative-card"`, directly below the Monthly Realised P&L table card and its basis caption, above the Unrealised P&L Card.
- Shell: the same light+dark pair as the Unrealised P&L Card.
- Rendered only when the table has at least one row.

**Header**
- Heading: "AI summary".
- Badge: the `AiDisclaimer` badge variant labelled "AI Advisory" (`data-testid="monthly-narrative-badge"`), with the non-dismissible caption **"Describes your recorded figures only. Not a forecast, recommendation or tax advice."** (`monthly-narrative-caption`). The caption is supplied through a new optional `caption` prop. The prop's default keeps the existing "All actions require your confirmation" text, so the Dashboard briefing is unchanged.
- **AI data note (v0.31, ST-03, v9.19, BLG-UX-18):** under the badge line, "Uses Anthropic: portfolio details are sent to generate this. Where your data goes" (`data-testid="ai-data-note"`, link → `/Help#data`), from the shared `AiDisclaimer` badge variant (`dashboard.md` v4.9). Shown in every visible state except while the first summary is generated (the skeleton).
- Hide: an icon button (`X`, `ghost`, `size="icon"`), `aria-label="Hide AI summary"`, `monthly-narrative-hide`.
- The heading, badge, caption and Hide button appear in every visible state.

**States**

| State | Body | Actions | Message |
|-------|------|---------|---------|
| Not generated (default) | "Get a short written summary of these months." | **Generate summary** (`monthly-narrative-generate`), Hide | — |
| Generating (first) | 3-bar skeleton (`bg-slate-300/60 dark:bg-slate-700/60`, `aria-hidden`) | Generating… (disabled), Hide | — |
| Regenerating | previous text kept | Regenerating… (disabled), Hide | — |
| Populated | summary text (`monthly-narrative-text`), its bold, italic and heading marks shown as formatting (shared `AiText`, v0.35, BLG-FE-376; Playwright: SC-MPN-12); "Generated {relative time}" | Regenerate, Hide | — |
| Fallback (`source: "fallback"`) | note **"The AI summary couldn't be checked against your figures, so a standard summary is shown."** (`monthly-narrative-fallback-note`), then the standard summary; "Generated {relative time}" | Regenerate, Hide | — |
| Previous summary kept *(v0.36, ST-28)* | note **"A new summary couldn't be checked against your figures, so your previous one is still shown."** (`monthly-narrative-kept-note`, `role="status"`), then the previous AI summary with its own "Generated {relative time}" | Regenerate, Hide | — |
| Failed (non-2xx, network, 503) | previous body unchanged | Generate/Regenerate, Hide | "Could not write the summary. Try again shortly." |
| Limited (429) | previous body unchanged | Generate/Regenerate, Hide | the API's `message` |
| Hidden | — | **Show AI summary** (`monthly-narrative-show`) | — |

- "Generated {relative time}" carries the absolute local time in a `title`.
- Error and limit messages: `text-xs text-rose-700 dark:text-rose-400`, `role="status"`, `monthly-narrative-error`. Cleared on the next Generate or Regenerate press.

**Behaviour**
- **Load:** on page load and on every tax-year change, the page calls `GET /reports/monthly-pnl/narrative?year=YYYY`. A stored summary for the current figures renders at once with no `POST`.
- **After the tax year ends (v0.37, ST-80, BLG-AI-52):** from 6 April, a summary saved during the year, or one that describes the finished year as "to date" or "so far", is not returned, so the card offers Generate as if none were stored.
- **Generation:** generation happens only on Generate or Regenerate (`POST`). There is no automatic, scheduled or background generation and no notification.
- **A failed Regenerate keeps the AI summary (v0.36, ST-28, BLG-FE-272; Product Owner, 2026-12-29).** When a Regenerate ends in the standard summary (the text failed its checks twice, or failed once and the second call could not be made), and a stored `source: "ai"` summary exists for the same figures and passes today's checks, that summary is kept and returned with `kept_previous: true`; nothing is overwritten. Otherwise the standard summary replaces it, as before. Reason: a checked summary of unchanged figures is worth more to the reader than the standard one. Each model call is still recorded as today. The note shows for that answer only, not after a reload.
- **Stale responses:** responses echo `year`. A response whose `year` differs from the selected tax year is discarded.
- **Hiding:** Hide/Show is remembered per browser in `localStorage` (`reports.monthlyNarrative.hidden`). If storage is blocked or throws, the card is visible. Hiding deletes nothing.
- **Month names:** every month is named with its year. A tax year can contain two Aprils.
- **No other affordances (§13 Condition 7):** apart from Generate/Regenerate and Hide/Show, the card has no buttons, links or prompts. Nothing in it creates a plan, changes a setting or edits a record.

**Standard summary template** (code-written; used when the AI text fails its checks twice):

> "{Tax year}[ so far]: realised P&L of {total} across {trades} closed trades in {months} months. Highest month: {month year}, {value}. Lowest month: {month year}, {value}. {profitable} month[s] ended above zero and {losing} below."

- "so far" appears only for the in-progress tax year.
- *(v0.26 — ST-26, BLG-FE-215)* Each count takes the singular noun when it is 1, as "closed trade[s]" and "month[s]" already do earlier in the sentence: "1 month ended above zero", "3 months ended above zero". The losing count has no noun of its own. Signed values use the canonical money format (`design_system.md` §Number and Currency Formatting) with a minus sign.
- When any month has `null_fee_trade_count > 0`, the table notice's sentence is appended verbatim:
  - "1 closed trade has no fees recorded, so these figures may not reflect its costs."
  - "{N} closed trades have no fees recorded, so these figures may not reflect their costs."

**Kept out of the record (§13 Condition 5).** The summary is never included in, written to, or used to compute, alter or annotate any of these:
- the Monthly CSV, the Tax Year CSV or the Tax Year PDF;
- `monthly_pnl_snapshots` (DS-20) or any stored figure;
- the Tax Year tab, the Reconciliation tab, the Dashboard or notifications.

The table's figures stay authoritative.

**API:** `GET` and `POST /reports/monthly-pnl/narrative`. The response carries `year`, `narrative`, `source` (`"ai"` | `"fallback"`), `generated_at` and `advisory: true`. The contract (`reports_endpoints.md`) and `openapi.yaml` entry are added in the implementation commit.

---

### Exit Condition Breakdown (v0.26 — ST-24, BLG-FEAT-99)

**Design source:** `docs/design/2026-10-29__release-v9.14/monthly-pnl-exit-condition-breakdown/decision_record.md`

A card, "Realised P&L by exit condition" (`data-testid="monthly-exit-condition-card"`), after the AI summary card and before the Unrealised P&L Card. It follows the Tax Year Filter and renders only when the Monthly Financial Table has at least one row.

| Column | Content |
|--------|---------|
| Month | Full month name and year |
| Stop-loss | P&L, then a muted "{n} trade(s)" line |
| Risk-off | Same |
| Manual | Same |
| Rebalance | Same *(v0.34 — ST-28, BLG-SPEC-206: §8.4 Month-end rebalance exits)* |
| Total | The month's `realised_pnl_gbp` and `trade_count` (the Monthly Financial Table's figures) |

- One row per month, in the Monthly Financial Table's order. A footer row, "Tax year total", sums each column.
- A category with no trades shows "—" and no trade line.
- P&L tone and format as the Monthly Financial Table. Light+dark pairs from §Light Theme.
- Categories are `metrics_definitions.md` §Exit Condition Category, computed on the backend (`by_exit_condition` per month on `GET /reports/monthly-pnl`). Each month's categories sum to its Total.
- No caption *(v0.34 — ST-28, BLG-SPEC-206: the "recorded as Manual Exit" caption is removed now that §8.4 has its own exit reason; rebalance exits recorded before v9.20 stay under Manual)*.
- **Unavailable** (field absent or failed): "Exit-condition breakdown unavailable." (`monthly-exit-condition-unavailable`). The Monthly Financial Table is unaffected.
- **Narrow viewports:** horizontal scroll inside the card with a sticky Month column.
- Exports, the AI summary's inputs and `monthly_pnl_snapshots` are unchanged.

---

### Monthly CSV Export (v7.8 — ST-05, BLG-FEAT-81)

**Design source:** `docs/design/2026-07-24__release-v7.8/monthly-csv-export/ux_spec.md`

A **"Download CSV"** button, right-aligned above the Monthly Financial Table — reuses the Tax Year tab's §Download CSV Button States pattern verbatim (idle/generating/success/error, same visual weight). On narrow screens: drops below the section header, full width.

| State | Label | Behaviour |
|-------|-------|-----------|
| Idle | **"Download CSV"** (with download icon) | Enabled once the Monthly P&L Report has loaded successfully |
| Generating | **"Generating…"** (spinner replaces icon) | Button disabled; fires `GET /reports/monthly-pnl?format=csv` |
| Success | Returns to Idle | Browser file download begins; no success toast required |
| Error | Returns to Idle | Error toast (`sonner`, 8 s): `"The CSV was not created. Try again in a moment."` (v0.33) |

Exports exactly the rows rendered in the Monthly Financial Table above (`Year`, `Month`, `Realised P&L (GBP)`, `Trades`) for whatever range is already loaded — no separate date-range picker, no client-side recalculation. Valid for empty ranges; button always enabled once the section loads. **Does not include Avg P&L/Trade (v0.14)** — that column is a display-only derived figure, not part of the exported column set; unaffected by its addition to the on-screen table.

**Reconciliation rule:** for any calendar year present in both exports, the sum of that year's rows in this CSV must equal the realised P&L total in the Tax Year tab's CSV for the same year — both derive from the same `trade_history.pnl` ledger, grouped differently (month vs. UK tax year). Verified at QA sign-off, not a UI-visible feature.

Does **not** cover the §Unrealised P&L Card or §Strategy Compliance Section figures below — export scope matches the Tax Year export's scope (realised trades table only).

---

### Unrealised P&L Card (v7.0 — ST-14, BLG-FEAT-70)

Displayed directly below the Monthly Financial Table. Reuses the Tax Year tab's approved §Unrealised P&L Card pattern verbatim (same field, same disclaimer, same visual-separation rule) rather than a new one — `realised_pnl_gbp` in the monthly table remains per-row/per-month; unrealised P&L is a current-snapshot figure with no month attribution, so it is shown once, not per row.

- Shows `estimated_unrealised_pnl` (GBP) — same field/computation as the Tax Year tab (sum of `pnl` across all currently open positions)
- Displays the `unrealised_note` disclaimer text verbatim (same API field)
- Card header: **"Indicative Unrealised P&L (current positions)"**
- Colour: profit `text-emerald-400`, loss `text-rose-400` (matches Open Positions Panel convention, `open-positions-panel/ux_spec.md` v6.4)
- Must be visually distinct from the monthly table — users must not mistake this figure for a period-scoped value

#### Combined Total Line (satisfies AC-02 regression check)

Below the Unrealised P&L Card: **"Total (Realised + Unrealised): £X,XXX.XX"**, computed client-side as `sum(displayed monthly rows' realised_pnl_gbp) + estimated_unrealised_pnl` — display-only arithmetic on already-fetched values; no new endpoint, no server-side recalculation of either source figure (consistent with the page's "must not recalculate P&L" rule).

**Colour (v0.9 — ST-06, BLG-SPEC-83):** same convention as the Tax Year tab's Unrealised P&L Card above — profit `text-emerald-400`, loss `text-rose-400`, aligned with the Open Positions Panel P&L convention (`open-positions-panel/ux_spec.md`, v6.4).

Design source: `docs/design/2026-07-12__release-v7.0/realized-unrealized-split/ux_spec.md`.

**Reconciliation rule (v0.10 — ST-06, BLG-SPEC-83, AC-03):** The Combined Total is an **approximate**, not exact, tie-back to `GET /portfolio`'s `total_pnl` field (the portfolio's lifetime "true P&L" — `total_value − net_cash_flow`, a balance-sheet-style calculation independent of the trade-ledger sum used here). The two are expected to differ by a small amount because they are derived through entirely separate computation paths: `total_pnl` uses the portfolio's current live valuation, while realised is a lifetime sum of `trade_history.pnl` (fixed at each trade's own exit-time FX/price) and unrealised is the last nightly-job snapshot (see Data Freshness note above) — not the same live basis `total_pnl` uses. **Verified against production data, 2026-07-14:** realised (lifetime, all 20 closed trades) = £1,100.46; unrealised (`estimated_unrealised_pnl`) = −£126.25; combined = £974.21. `GET /portfolio`'s `total_pnl` at the same moment = £988.19 (diff £13.98, ≈1.4%) — consistent in direction and rough magnitude with one open US position's live-vs-nightly-snapshot valuation gap, not an unexplained divergence. Do not treat the Combined Total as a substitute for `total_pnl`; it is a period-scoped, ledger-based approximation for tax-reference reading, not the authoritative portfolio P&L figure.

---

### Strategy Compliance Section

Displayed below the monthly financial table. Data sourced from a separate call to `GET /analytics/arc5-compliance`.

**Section header:** **"Strategy Compliance"**

#### Fields Displayed

| Field | API Source | Label | Notes |
|-------|-----------|-------|-------|
| Overall validation pass rate | Mean of `data.validation_pass_rate_by_rule[*].pass_rate` | Validation Pass Rate | Percentage; null → "N/A" |
| `override_rate` | `data.override_rate` | Override Rate | Percentage; null → "N/A" |
| `events_per_week` | `data.events_per_week` | Red Flag Events/Week | Float; rounded to 1 dp |
| `top_rule_breach` | `data.top_rule_breach` | Most Frequent Rule Breach | Rule type label; null → "None" |

> **AC field mapping:** ST-18 AC-02 uses names `validation_pass_rate`, `override_count`, `red_flag_events_count`, `most_frequent_rule_breach`. These map to the above API fields; no endpoint extension required. Resolved at design gate 2026-05-29.

#### Rendering Conditions

- Always visible below the monthly financial table (not collapsible)
- Loading state: skeleton placeholder while `GET /analytics/arc5-compliance` is pending
- Error state: "Unable to load compliance data" if API returns error
- Empty state (no data): "No compliance data recorded yet"

#### Design Basis

Follows the Arc 5 Compliance Summary design language from the tax-year report (§Arc 5 Compliance Summary, added v4.1). Stat-card or list layout with metric labels and values. Same `GET /analytics/arc5-compliance` data source.

#### Sign-off

- **Head of UX & Design:** Design artefact confirmed (existing Arc 5 Compliance Summary pattern, reports.md v0.3). Design gate: 2026-05-29__release-v4.3.
- **Product Owner:** Confirmed no new design decisions required; rate-based field mapping accepted. Design gate: 2026-05-29__release-v4.3.

---

## Reconciliation Report (v0.13 — ST-01, BLG-FEAT-88)

**Design source:** `docs/design/2026-08-04__release-v8.2/pnl-reconciliation-report/decision_record.md`

A new **"Reconciliation"** tab (4th tab in the page's tab navigation, alongside Performance / Tax Year / Monthly). Gives the user a single confirming view that the system-computed realised P&L total for a tax year and an independently re-derived sum of that year's individual trade export rows agree — surfacing user-visibly what the Monthly CSV export's and Combined Total's existing reconciliation rules (§Monthly CSV Export, §Unrealised P&L Card) only state in prose.

**Scope:** realised P&L vs. trade export only — does not cover unrealised P&L (already caveated by the Combined Total note) or portfolio `total_pnl` (already covered by the existing approximate-tie-back rule).

### Layout

| Element | Content |
|---------|---------|
| Year selector | Reuses the page's existing shared §Year Selector |
| System Total card | Label "System-Computed Total", value `system_total_pnl_gbp`, page's standard profit/loss colour convention (`text-emerald-400` / `text-rose-400`) |
| Export Total card | Label "Trade Export Total", value `export_total_pnl_gbp`, same colour convention |
| Match indicator | Badge — "✓ Reconciled" (reuses the SI-02 Gate Status `MET` badge style verbatim) when `matched: true`; "⚠ Discrepancy — £X.XX difference" (reuses the `NOT MET` badge style) when `matched: false` |
| Sign-off note | Static text: "Reviewed and confirmed matching by the Financial Reporting & Records Owner on \<date\>" |

### States

| State | Content |
|-------|---------|
| Loading | Skeleton placeholder, matches existing page loading pattern |
| Error | "Unable to load reconciliation data" |
| Empty (no trades in selected year) | "No trade data available for {year} — reconciliation not applicable" |

### API Contract (shape only)

`GET /reports/reconciliation?year=YYYY` →

```
{
  "system_total_pnl_gbp": number,
  "export_total_pnl_gbp": number,
  "matched": boolean
}
```

`export_total_pnl_gbp` must be computed via a query path independent of the one powering the existing CSV export, so a divergence is meaningful rather than definitionally impossible. Endpoint implementation, the `## GET /reports/reconciliation` entry in `docs/specs/api_contracts/reports_endpoints.md`, and the `docs/reference/openapi.yaml` entry (same-commit, per `CLAUDE.md` §2) are sprint-execution scope — this design gate specifies the contract shape only.

### Sign-off

- **Head of UX & Design:** Approved — 2026-08-04 (reuses existing badge/card visual language verbatim; no new visual pattern introduced)
- **Financial Reporting & Records Owner:** Scope confirmed as matching BLG-FEAT-88's acceptance criteria — 2026-08-04
- **Product Owner:** Approved — 2026-08-04

---

## Known Deviations

### DEV-REPORTS-ST06-01 — Unrealised P&L differs between Reports and Positions page (data freshness) (RESOLVED v0.29)

- **Description:** `GET /reports/monthly-pnl` and `GET /reports/tax-year`'s `estimated_unrealised_pnl` field (`get_estimated_unrealised_pnl()`, `backend/services/reports_service.py`) sums `positions.pnl` via a raw `database.get_positions()` read — a column written once per night by `run_nightly_trailing_stop_update()` (`backend/services/position_service.py`), not recomputed live. The Positions page (`GET /positions` → `get_positions_with_prices()`) computes `pnl` fresh against the current live price on every request. The two pages can therefore show different unrealised P&L figures for the same position at the same moment, with no in-app indication that one is a snapshot. Discovered during ST-06's AC-03 reconciliation verification (2026-07-14): production showed Reports' `estimated_unrealised_pnl` = −£126.25 vs the Positions page's live figure = −£115.06 for the same single open position at the same time (£11.19 gap).
- **Canonical requirement:** §Unrealised P&L Card states the figure is "the sum of `pnl` across all currently open positions" with no staleness caveat — a user could reasonably read this as reflecting current market price, matching the Positions page.
- **Priority:** P3 (informational figure only, clearly labelled "Indicative" with an existing not-a-tax-liability disclaimer; not a financial-record-integrity issue — no money moves based on this number)
- **Target resolution release:** v9.18 — **Resolved** (ST-30, EPIC-05, BLG-SPEC-203)
- **Resolution (v0.29, ST-30, BLG-SPEC-203; Product Owner decision 2026-11-18, option (a)):** `get_estimated_unrealised_pnl()` now sums the live `pnl` from `get_positions_with_prices()`, the Positions page's path, so both pages show the same figure at the same moment (the staging check of slice AC 1 runs after merge, tracked by `BLG-QA-276`; its result is recorded in `claude/cycles/2026-11-18__release-v9.18/qa_evidence_EPIC-05.md`). Stale prices are counted and shown on the card. See §Unrealised P&L Card.
- **Owner:** Frontend Specifications & UX Documentation Owner
- **Backlog reference:** BLG-SPEC-203 (re-filed 2026-10-15; the original item, BLG-SPEC-87, filed sprint execution 2026-07-14, cycle 2026-07-14__release-v7.1, ST-06, was archived at `2026-08-03__release-v8.1` without shipping) — candidate fix directions: (a) switch `get_estimated_unrealised_pnl()` to live-compute via `get_positions_with_prices()` instead of the raw nightly-snapshot read, or (b) keep the snapshot for performance/cost reasons but add an explicit "as of last nightly update" caveat to `unrealised_note`. Not decided here — ST-06's scope is documentation/verification, not a fix.

### DEV-REPORTS-ST01-02 — Monthly Financial Table's zero-P&L colour rule differs from the Tax Year Trades Table's (RESOLVED v0.16)

- **Description:** Both tables display `realised_pnl_gbp` and both were documented with identical wording ("green if positive, red if negative or zero"), but the two live components actually disagreed at the exact-zero case: the Tax Year tab's Trades Table (`TaxYearReport`, `src/pages/Reports.js`) rendered exact-zero as **red** (binary `pnl > 0 ? emerald : rose`, no neutral branch); the Monthly P&L Report's table (`MonthlyPnlTable`) renders exact-zero as **grey/neutral** (three-way ternary with a dedicated zero case). Discovered during ST-01's Avg P&L/Trade column work (2026-08-07) when the new column's colour rule was checked against its cited spec text and found to match the Monthly table's actual code, not the words on this page — which had been silently describing the Tax Year table's behaviour for both all along.
- **Resolution (v0.16, ST-08, BLG-FE-144, v8.5 design gate):** both tables converge on grey/neutral-for-zero. `TaxYearReport`'s `Realised P&L` column changed to match `MonthlyPnlTable`'s existing three-way rule. Design source: `docs/design/2026-08-08__release-v8.5/exact-zero-pnl-colour-convention/decision_record.md`.
- **Priority:** P3 (colour-only, no figure is wrong or missing; exact-zero months/trades are visually rare and the underlying number is always correct regardless of colour)
- **Owner:** Frontend Specifications & UX Documentation Owner
- **Backlog reference:** BLG-FE-144 (filed sprint execution 2026-08-07, cycle 2026-08-07__release-v8.4, ST-01; resolved 2026-08-08, cycle 2026-08-08__release-v8.5, ST-08).

### DEV-v9.7-ST04-01 — Restatement detail row specifies a snapshot date and an unavailable-state trigger the live API does not provide

- **Status:** ✅ **RESOLVED — 2026-10-08, BLG-SPEC-170 (ST-29, EPIC-05, v9.11).** The spec moved to match the API and the shipped UI: the "As reviewed" label is undated, and the unavailable state is defined as "no month in the response carries a boolean `restated`" (§Monthly Restatement Marker, v0.22; `reports_endpoints.md` v0.16 states the same). The remaining gap (a snapshot-store failure blocks the whole report) is a backend behaviour, filed as `BLG-BE-156`.

- **Description:** §Monthly Restatement Marker specifies that the detail row's "As reviewed" value is labelled with `{snapshot_date}`, but `GET /reports/monthly-pnl` (`reports_endpoints.md` v0.13) returns no snapshot date — only `snapshotted`, `restated`, `snapshot_realised_pnl_gbp` and `restated_diff_gbp` — so ST-04's implementation (BLG-FE-188) shows "As reviewed" without a date. The same section's Failure line ("if snapshot data cannot be loaded ... `Restatement check unavailable.`") names no API signal for that condition; the endpoint has no partial-failure field, so the implementation shows the line when no row in the response carries the snapshot fields at all (a response that cannot answer the restatement question), which is an implementation choice this spec did not make.
- **Canonical requirement:** the dated "As reviewed" label and the unspecified failure trigger, as written in §Monthly Restatement Marker. Intent check: the v0.19 design record (`monthly-pnl-restatement-surfacing/decision_record.md` §2.1–2.2) corrected the data contract to the flat fields but did not carry the date through; a dated label cannot be built without a backend field, so this is a genuine spec/API gap rather than a wording difference.
- **Priority:** P4 (informational label only; every P&L figure and the restatement diff itself are correct and shown)
- **Target resolution release:** v9.11 (resolved — ST-29)
- **Owner:** Frontend Specifications & UX Documentation Owner (with API Contracts & Documentation Owner if the API side moves)
- **Backlog reference:** BLG-SPEC-170 (filed sprint execution 2026-09-24, cycle 2026-09-23__release-v9.7, ST-04) — candidate directions: drop `{snapshot_date}` from the spec, or add `snapshot_date` (the `monthly_pnl_snapshots.snapshotted_at` column already exists) to the response and contract; define the failure signal either way. Not decided here.

---

## Changelog

| Version | Date | Change |
|---------|------|--------|
| 0.38 | 2026-12-31 | v9.23 design gate: stock split note under a tax-year trade. Design sources: `docs/design/2026-12-31__release-v9.23/splits-and-earnings/decision_record.md`. Approved by Head of UX & Design + Product Owner. |
| 0.37 | 2026-12-30 | ST-80 (EPIC-06, v9.22, BLG-AI-52): §AI Summary: a summary saved during a tax year is not shown once the year has ended. No layout change. |
| 0.36 | 2026-12-29 | v9.22 design gate. (ST-02) §Disclaimer Banner: share-matching statement, also in the PDF and CSV. (ST-28) §AI Summary: a failed Regenerate keeps the stored AI summary, with a note |
| 0.35 | 2026-12-29 | BLG-FE-376: §AI Summary — bold, italic and heading marks in the summary show as formatting. |
| 0.34 | 2026-12-22 | ST-28, EPIC-05, v9.20, BLG-SPEC-206: §Exit Condition Breakdown gains a Rebalance column (§8.4) after Manual, and its caption is removed (the trigger it named). Design source: `docs/design/2026-12-17__release-v9.20/rebalance-exit-reason/decision_record.md`. |
| 0.33 | 2026-12-11 | ST-13 (EPIC-02, v9.19, BLG-FE-315): the tax-year PDF and the tax-year and monthly CSV download failure toasts are `sonner` error toasts at 8 s (was the Radix toast at 5 s, below the §Toast Notification Timing error duration), reading "The PDF was not created. Try again in a moment." / "The CSV was not created. Try again in a moment." (`design_system.md` §Error Messages; Head of UX & Design ruling, 2026-12-11). |
| 0.32 | 2026-12-10 | ST-04 (EPIC-01, v9.19, BLG-UX-14): Exit Condition Breakdown headers read Stop-loss, Risk-off, Manual; caption drops "(§8.4)". Rule: `glossary.md` §UI Labels "Strategy-rule references" (§ only in tooltips). |
| 0.31 | 2026-12-10 | ST-03 (EPIC-01, v9.19, BLG-UX-18): §AI Summary gains the AI data note from the shared `AiDisclaimer` badge variant (`dashboard.md` v4.9 already names this card); hidden while the first summary is generated. Spec sync for the build. |
| 0.30 | 2026-12-10 | v9.19 design gate (ST-05, BLG-FE-310): §SI-02 Gate Status's visible section header becomes "Trades needed to judge results" (was "SI-02 Gate Status", an internal ID). The section's spec heading and code names are unchanged. Design source: `docs/design/2026-12-10__release-v9.19/plain-language-copy/decision_record.md` §3 row 6 |
| 0.29 | 2026-11-23 | ST-30 (EPIC-05, v9.18, BLG-SPEC-203): live basis shipped (`reports_endpoints.md` v0.21). Stale-price line on both cards from `unrealised_price_stale_count`; card hidden when the live path fails. Tax Year card now reads the unrealised fields from `summary`, where the API returns them; before, it read `data` and never rendered. v0.10 snapshot bullet removed; `DEV-REPORTS-ST06-01` resolved. |
| 0.28 | 2026-11-18 | v9.18 design gate (ST-30, BLG-SPEC-203): §Unrealised P&L Card live basis, option (a) chosen by the Product Owner; note sentence and stale-price line fixed; the v0.10 snapshot bullet and `DEV-REPORTS-ST06-01` are retired by ST-30 when it ships. Design source: `docs/design/2026-11-18__release-v9.18/position-data-states/decision_record.md`. Head of UX & Design sign-off: 2026-11-18. Product Owner approved: 2026-11-18. Head of Specs Team confirmed. |
| 0.27 | 2026-11-16 | ST-06 (EPIC-02, v9.17, BLG-FE-259), per `performance.md` §2 and brief §4: "Superseded by `performance.md`" header for route, placement and layout. Tax Year, Monthly and Reconciliation are the Performance page's Reports section (`/Performance?section=reports&report=…`); the Performance tab is split into Summary and Analytics; the Monthly "Strategy Compliance" block moved to Compliance as "Last 30 days" (no Most Frequent Breach); the Trade Breakdown card is removed. This file stays canonical for the report views' content and states. |
| 0.26 | 2026-10-29 | v9.14 design gate. (ST-24, BLG-FEAT-99) new §Exit Condition Breakdown: per-month realised P&L and trade count by `strategy_rules.md` §8 exit condition, reconciling to the month's realised P&L. (ST-26, BLG-FE-215) §AI Summary standard summary template pluralises the profitable-month count ("1 month ended above zero"); wording only, FI-P3-02. Design source: `docs/design/2026-10-29__release-v9.14/monthly-pnl-exit-condition-breakdown/decision_record.md`. Head of UX & Design sign-off: 2026-10-29. Product Owner approved: 2026-10-29. Head of Specs Team confirmed. |
| 0.25 | 2026-10-17 | §Monthly Restatement Marker, Failure: the Known limitation note is removed. `GET /reports/monthly-pnl` now returns P&L without the snapshot fields when `monthly_pnl_snapshots` fails (`reports_endpoints.md` v0.18), so "Restatement check unavailable." is reachable (Playwright SC-MPR-05c). No UI change. ST-09, EPIC-02, v9.13, BLG-BE-156. |
| 0.24 | 2026-10-15 | Known Deviations: `DEV-REPORTS-ST06-01`'s backlog reference updated from the archived `BLG-SPEC-87` to its re-file, `BLG-SPEC-203` (deviation consolidation review 2026-10-07 Finding 1; post-ship closure `2026-10-12__release-v9.12` §6 row 3). The deviation is still open; no requirement change. Edited on user direction for the Frontend Specifications & UX Documentation Owner. |
| 0.23 | 2026-10-12 | v9.12 design gate. (ST-23, BLG-FE-200) Light mode ruled a supported theme (resolves RISK-03). New §Light Theme: every colour uses a light+dark pair from the light-theme token set. The restated marker moves from `text-amber-600` (3.19:1 on white) to `text-amber-700 dark:text-amber-400`. Design source: `docs/design/2026-10-12__release-v9.12/light-theme-support/decision_record.md`. Head of UX & Design sign-off: 2026-10-12. Product Owner approved: 2026-10-12. Head of Specs Team confirmed. |
| 0.22 | 2026-10-08 | Sprint execution — ST-29 (EPIC-05, v9.11, BLG-SPEC-170): §Monthly Restatement Marker reconciled with `GET /reports/monthly-pnl` — "As reviewed" is undated (no snapshot date in the API); the unavailable state is "no month carries a boolean `restated`". DEV-v9.7-ST04-01 resolved. Snapshot-store failure blocking the report filed as BLG-BE-156. (0.21 is left for EPIC-04's ST-25 §Monthly P&L Report update, which merges first.) Authority: Frontend Specifications & UX Documentation Owner; API Contracts & Documentation Owner. |
| 0.21 | 2026-10-09 | v9.11 sprint execution — ST-25 (EPIC-04, BLG-FEAT-59): new §AI Summary (Monthly P&L Narrative). An optional, on-request, dismissible AI summary card below the Monthly Realised P&L table: AiDisclaimer badge with a new `caption` prop; states including a code-written fallback; kept out of every export, snapshot and stored figure; `GET`/`POST /reports/monthly-pnl/narrative`. Design source: `docs/design/2026-10-08__release-v9.11/monthly-pnl-ai-narrative/decision_record.md`. §13 CONDITIONAL (`decisions--2026-10-08__release-v9.11--ST-25-monthly-pnl-narrative-section13-review.md`). Head of UX & Design and Financial Reporting & Records Owner (agent-mediated) confirmed 2026-10-09. Product Owner approved 2026-10-09. Head of Specs Team lifecycle confirmation (agent-mediated) 2026-10-09. |
| 0.20 | 2026-09-28 | v9.8 design gate — ST-03 (EPIC-01, BLG-FE-190): §Summary Bar restated-months notice now carries the Tax Year tab's selected year through its Monthly tab link; new §Monthly Financial Table Tax Year Filter (default: current tax year; pre-set from the notice link) so the linked-to view always contains the months the notice counted, including non-current tax years. Design source: `docs/design/2026-09-28__release-v9.8/tax-year-restated-notice-year-scoped-link/decision_record.md`. Authority: Head of Specs Team. |
| 0.19 | 2026-09-23 | v9.7 design gate — ST-03 (EPIC-02, BLG-FE-187): §Fees-Not-Recorded Visibility field names corrected from the v9.6 design's `fees_missing_count`/`fees_missing_total` to the live API's `null_fee_trade_count` (per-month; no top-level aggregate field — aggregate notice now documented as a client-side sum across loaded months). ST-04 (EPIC-02, BLG-FE-188): §Monthly Restatement Marker corrected from a nested `restatement` object to the live API's flat `snapshotted`/`restated`/`snapshot_realised_pnl_gbp`/`restated_diff_gbp` fields; detail row reduced to Realised P&L only (no snapshot trade-count field exists) with a new muted fallback line for the trade-count-only-restatement edge case (`restated=true`, `restated_diff_gbp=0`). Neither correction changes previously-approved UX beyond the new fallback line. Design sources: `docs/design/2026-09-23__release-v9.7/monthly-pnl-fees-surfacing/decision_record.md`, `.../monthly-pnl-restatement-surfacing/decision_record.md`. Authority: Head of Specs Team. |
| 0.18 | 2026-09-21 | v9.6 design gate — ST-07 (EPIC-02, BLG-FR-04): Monthly P&L gains §Fees-Not-Recorded Visibility — aggregate Info notice, per-month "k no fees" indicator in the Trades cell, and a mandatory net/gross basis caption; additive `fees_missing_count`/`fees_missing_total` API fields; CSV unchanged. ST-08 (EPIC-02, BLG-FR-05): §Monthly Restatement Marker — immutable month-end snapshot, amber "Restated" marker with expandable snapshot-vs-live detail, no acknowledge action, failure fallback line; Tax Year Summary Bar gains an API-supplied restated-months notice (no second snapshot store); exports stay live. Design sources under `docs/design/2026-09-21__release-v9.6/`. Authority: Head of Specs Team. |
| 0.17 | 2026-09-14 | v9.4 design gate — ST-17 (EPIC-04, BLG-FR-03): Carried Forward Loss row added to the Summary Bar — **Design Only — Implementation Pending**, same convention as §Arc 5 Compliance Summary/§Gross vs Net Comparison (v0.8). Field mapping locked (`carried_forward_loss_gbp`, prior year's negative `total_realised_pnl`), no backend work this cycle. Design source: `docs/design/2026-09-14__release-v9.4/carried-forward-loss-field/decision_record.md`. Head of UX & Design sign-off: 2026-09-14. Financial Reporting & Records Owner: 2026-09-14. Product Owner approved: 2026-09-14. Head of Specs Team confirmed. |
| 0.16 | 2026-08-08 | v8.5 design gate — ST-08 (EPIC-03, BLG-FE-144): resolved `DEV-REPORTS-ST01-02` — Tax Year Trades Table's `Realised P&L` column colour rule converged with the Monthly Financial Table's (green if positive, red if negative, grey/neutral if exactly zero; was binary red-for-zero on the Tax Year table). No change to non-zero colouring in either table. Design source: `docs/design/2026-08-08__release-v8.5/exact-zero-pnl-colour-convention/decision_record.md`. Head of UX & Design sign-off: 2026-08-08. Product Owner approved: 2026-08-08. Head of Specs Team confirmed. |
| 0.15 | 2026-08-07 | Sprint execution — ST-01 (EPIC-01, BLG-FE-141) follow-up correction, agent-mediated on behalf of Frontend Specifications & UX Documentation Owner (Product Owner directed): Monthly Financial Table's Realised P&L and Avg P&L/Trade rows corrected from "red if negative or zero" to "red if negative, grey/neutral if exactly zero" — the prior wording never matched `MonthlyPnlTable`'s actual code (only the separate Tax Year Trades Table implements literal red-for-zero). Filed as `DEV-REPORTS-ST01-02`/`BLG-FE-144` rather than silently rewritten, since the two tables' now-documented behaviours still disagree with each other — that convergence decision is not made here. |
| 0.14 | 2026-08-07 | v8.4 design gate — ST-01 (EPIC-01, BLG-FE-141): Avg P&L/Trade column added to the Monthly Financial Table — client-side derived (`realised_pnl_gbp / trade_count`), same colour rule as Realised P&L, zero-trade months show "—" rather than a fabricated `£0.00`. Explicitly excluded from the Monthly CSV export's column set (display-only figure). Design source: `docs/design/2026-08-07__release-v8.4/avg-pnl-per-trade-column/decision_record.md`. Head of UX & Design sign-off: 2026-08-07. Product Owner approved: 2026-08-07. Head of Specs Team confirmed. |
| 0.13 | 2026-08-04 | v8.2 design gate — ST-01 (EPIC-01, BLG-FEAT-88): §Reconciliation Report added — new "Reconciliation" tab comparing the system-computed realised P&L total against an independently re-derived sum of the individual trade export, for a selected year, with a match/discrepancy badge (reuses SI-02 Gate Status's MET/NOT MET badge style verbatim). New endpoint `GET /reports/reconciliation?year=YYYY` contract specified (shape only — implementation, `reports_endpoints.md` entry, and `openapi.yaml` entry are sprint-execution scope, same-commit per CLAUDE.md §2). Design source: `docs/design/2026-08-04__release-v8.2/pnl-reconciliation-report/decision_record.md`. Head of UX & Design sign-off: 2026-08-04. Financial Reporting & Records Owner scope confirmation: 2026-08-04. Product Owner approved: 2026-08-04. Head of Specs Team confirmed. |
| 0.12 | 2026-08-03 | ST-14 (EPIC-05, v8.1, BLG-SPEC-72): §SI-02 Gate Status Condition 2 and Condition 3 thresholds product-reviewed and formally documented, closing the `Specs_Index.md`-tracked "engine-filled gap" (never previously product-reviewed). Condition 2 confirmed at the existing `linked closed trades >= 20` (consistent with Condition 1's own 20-trade bar and the separate `BLG-GOV-107` backend gate). Condition 3 changed from the placeholder `trade_plan_adherence_rate > 0` to `>= 0.50` — a majority-discipline bar; no prior threshold existed for this metric anywhere in the spec. `src/pages/Reports.js`'s `SI02GateStatusSection` updated to match, with new Playwright coverage for the changed threshold. Product Owner decision (agent-mediated, §5.3, explicit user direction). |
| 0.11 | 2026-07-24 | v7.8 design gate — ST-05 (EPIC-05, BLG-FEAT-81): Monthly CSV Export added to the Monthly P&L Report view — "Download CSV" button reusing the Tax Year tab's export pattern verbatim (idle/generating/success/error states), new `GET /reports/monthly-pnl?format=csv` endpoint, reconciliation rule against the Tax Year CSV documented. Scope excludes Unrealised P&L Card and Strategy Compliance Section figures (matches Tax Year export's scope). Design source: `docs/design/2026-07-24__release-v7.8/monthly-csv-export/ux_spec.md`. Head of UX & Design sign-off: 2026-07-24. Product Owner approved: 2026-07-24. Head of Specs Team confirmed. |
| 0.10 | 2026-07-14 | v7.1 sprint execution (ST-06, BLG-SPEC-83): §Unrealised P&L Card (both tabs) — added Data Freshness note (nightly-snapshot vs live-computed distinction) and Reconciliation Rule (AC-03, verified against production data: realised £1,100.46 + unrealised −£126.25 = £974.21 vs `GET /portfolio.total_pnl` £988.19, diff £13.98/≈1.4%, explained by the snapshot-vs-live valuation gap — approximate tie-back, not exact). Added §Known Deviations, filed `DEV-REPORTS-ST06-01` (P3, BLG-SPEC-87) for the underlying Reports-vs-Positions unrealised P&L data-freshness gap discovered during this verification. |
| 0.9 | 2026-07-14 | v7.1 design gate (ST-06, BLG-SPEC-83): Explicit colour convention added to both Unrealised P&L Card sections (Tax Year tab and Monthly P&L Report) — profit `text-emerald-400`, loss `text-rose-400`, aligned with the Open Positions Panel P&L convention. Closes ST-06 AC-04 (visual treatment confirmation) — the v7.0 `realized-unrealized-split` design artefact already specified this colour; it had not yet been written into this canonical spec's text. Existing artefact reviewed and confirmed current — no new design work required. Head of UX & Design sign-off: 2026-07-14. Product Owner approved: 2026-07-14. Head of Specs Team confirmed. |
| 0.8 | 2026-07-13 | v7.0 sprint execution (ST-06, BLG-SPEC-71): Reconciled §Arc 5 Compliance Summary and §Gross vs Net Comparison to explicitly state "Design Only — Implementation Pending" — both were specified with changelog entries worded as shipped features, but neither is actually rendered in `Reports.js`'s Tax Year P&L view (confirmed via `git log -S`: both design gate commits touched only spec files, no `src/` files). Root cause: spec-authoring stories' changelog entries were indistinguishable from shipped-feature entries, letting this drift persist undetected for 8+ release cycles (v4.1/v6.0 → v6.8). No code change — documentation reconciliation only. Re-implementation remains available as a Product Owner scheduling decision (new `BLG-FEAT` items), not a default reconciliation path. |
| 0.7 | 2026-07-12 | v7.0 design gate: (ST-13, BLG-FEAT-69) Tax-year CSV export — "Download CSV" header button added alongside "Download PDF" (idle/generating/success/error states, same pattern); supersedes the stale v2.1 "no button, URL-parameter only" API Reference note (never implemented, inconsistent with PDF button). (ST-14, BLG-FEAT-70) Monthly P&L Report — Unrealised P&L Card added below the Monthly Financial Table, reusing the Tax Year tab's approved card pattern (`estimated_unrealised_pnl`, `unrealised_note`); Combined Total line added (client-side sum, no new endpoint). Design sources: v0.7 additions listed above. Head of UX & Design sign-off: 2026-07-12. Product Owner approved: 2026-07-12. Head of Specs Team confirmed. |
| 0.6 | 2026-07-08 | v6.8 design gate — SI-02 Gate Status section added (ST-06, BLG-FEAT-71): collapsible, collapsed by default, below Arc 5 Compliance Summary and above Gross vs Net Comparison. Shows total closed trades vs. trade-plan-linked closed trades as two distinct numbers, plus MET/NOT MET badges for 3 SI-02 gate conditions. Sourced from existing `GET /trades`, `GET /trade-plans`, `GET /analytics/arc5-compliance` — no new backend work. Reflects ST-01 (BLG-BE-46) finding live, as-is. Distinct from Dashboard's single-metric Gate Progress strip (dashboard.md §6). Design source: si02-gate-visibility-indicator/ux_spec.md. Approved: Product Owner 2026-07-08. Head of Specs Team confirmed. |
| 0.5 | 2026-06-19 | v6.0 design gate — Gross vs Net Comparison section added to Summary Bar (ST-03): conditional row showing average gross vs net R-multiple when ≥1 trade in selected year has brokerage cost data; footnote showing trade count with cost data; absent when no cost data. Design source: net-of-costs-tracking/ux_spec.md. Approved: Product Owner 2026-06-19. Head of Specs Team confirmed. |
| 0.4 | 2026-05-29 | v4.3 Monthly P&L Strategy Compliance section (ST-18, BLG-FE-38): Monthly P&L Report section added — financial table spec and Strategy Compliance section (validation pass rate, override rate, red flag events/week, most frequent rule breach from GET /analytics/arc5-compliance). AC field mapping resolved (override_count→override_rate, red_flag_events_count→events_per_week). Design artefact: Arc 5 Compliance Summary v4.1 pattern. Design gate: 2026-05-29__release-v4.3. Head of UX & Design + Product Owner sign-off. |
| 0.3 | 2026-05-27 | v4.1 Arc 5 P&L integration (ST-08, BLG-FEAT-42): Arc 5 Compliance Summary section added — collapsible, collapsed by default, data from GET /analytics/arc5-compliance, composite score or individual metrics per FEAT-40 formula availability. Financial Reporting & Records Owner + Product Owner agent-mediated sign-off cleared. |
| 0.2 | 2026-03-18 | v2.1 PDF export (ST-12, BLG-FR-01): Page Header Controls section added with Download PDF button spec (idle, generating, success, error states). API Reference updated to include PDF and CSV export endpoints. Design source: docs/design/2026-03-18__release-v2.1/pdf-export/ux_spec.md. Design gate: 2026-03-18__release-v2.1. |
| 0.1 | 2026-03-17 | Initial spec. ST-05 — EPIC-02 (4.1b Tax-Year P&L Statement). Design gate: 2026-03-17__release-v2.0. Approved by Head of UX & Design + Product Owner. |
