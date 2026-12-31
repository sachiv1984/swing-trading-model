# settings.md

**Owner:** Frontend Specifications & UX Documentation Owner
**Class:** Class 1
**Status:** Canonical
**Version:** 1.16
**Last Updated:** 2026-12-31 (v9.23 design gate — fee rates as percentages with limits; data download; unsaved-edits prompt); prior — 2026-12-23 (hotfix, BLG-FE-371 — §Number Fields added); prior — 2026-12-17 (v9.20 design gate — ST-03/BLG-FE-350: §Chart Text Alternatives for the AI spend trend chart); prior history retained — see prior entries in version control
**Design Source (§1 Strategy Parameter Editability):** docs/design/2026-10-06__release-v9.10/stop-parameter-settings-presentation/decision_record.md
**Design Source (§6a AI Spend Trend Chart):** docs/design/2026-07-24__release-v7.8/ai-spend-trend-chart/ux_spec.md
**Design Source (§6 AI Usage & Costs):** docs/design/2026-07-20__release-v7.6/consolidated-ai-cost-view/ux_spec.md (v1.1 addendum)
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md

## Purpose & User Goals
The Settings page allows users to configure **strategy parameters**, **trading fees**, **UI preferences**, **analytics thresholds**, and **risk limits** that control how the Position Manager Web App behaves and calculates results.

Users should be able to:
- Adjust core strategy settings (minimum hold days, ATR parameters, stop multipliers).
- Set the default risk percentage pre-populated in the Position Sizing Calculator.
- Configure commissions, stamp duty, and FX fee rates used in cost and P&L calculations.
- Set the theme preference.
- Define the minimum number of trades required before analytics are displayed.
- Configure concentration alert thresholds for position and sector risk limits.
- Save settings with clear, immediate feedback that changes have been applied.
- View Claude API spend for the current month at a glance (read-only, v7.6).

---

## Layout Structure

### Page Header
- **Title:** `Settings`
- **Description:** "Set fees, risk limits and preferences. Strategy parameters are shown for reference." *(v1.12, ST-05: was "Configure your strategy parameters and preferences")*
- **Primary action:** `Save Settings` button, with dynamic label:
  - `Save Settings` (idle)
  - `Saving...` (while mutation is in progress)
  - `Saved!` (short success state)

### Content Layout
- Page is constrained to a single column, centered, `max-w-2xl` width with vertical spacing between sections.
- Main content is grouped into **SectionCards**, each with:
  - Icon
  - Title
  - Colored icon background
  - Form fields and helper text inside

Sections:

1. **Strategy Parameters**
2. **Commission & Fees**
3. **Preferences** (theme)
4. **Risk Limits** (concentration alert thresholds)
5. **Analytics** (minimum trades for analytics)
6. **AI Usage & Costs** (read-only, v7.6 — see §6 below)

---

## Key Components Used

- **PageHeader** – main title, description, and Save button actions.
- **SectionCard** – reusable layout wrapper with motion/animation, icon, title, and content.
- **Form Controls**:
  - `Input` for numeric values (days, multipliers, commissions, rates, thresholds, risk percent).
  - `Select` for `theme`.
  - `Label` and small helper text for each field.
- **Save Button** (`Button`):
  - Shows `Loader2` icon when saving
  - Shows `CheckCircle2` icon on success
  - Disabled during save mutation

---

## Settings Groups & Fields

### 1. Strategy Parameters

These values define the core risk model, stop logic, and position sizing defaults.

> Minimum Hold Days, ATR Period and the two ATR multiples are the backtest-optimised `strategy_rules.md` §11 values (26.37% CAGR, 1.29 Sharpe, −25.38% max drawdown). Since v9.10 (ST-01, parameter-authority ruling (a)) they are fixed and shown read-only. They change only through a §12.3 strategy change. Default Risk % stays an editable user preference.

**Fields:**

- **Minimum Hold Days**
  - Type: number
  - Default: `10`
  - Helper text: "Grace period in calendar days. Stops are not enforced or recalculated during grace." *(v1.9, ST-20: was "Days before stop can trail")*
  - Used as the *grace period* before trailing stops become active. With the default of `10`, grace covers days 0–9 inclusive; day 10 is the first day stop logic is active. In general, grace covers days `0` through `min_hold_days − 1`.

- **ATR Period**
  - Type: number
  - Default: `14`
  - Helper text: "Lookback for the ATR calculation, in days." *(v1.9, ST-20)*

- **Initial Stop (ATR Multiple)**
  - Type: number, step `0.1`
  - Default: `5.0`
  - Helper text: "Stop = price − 5×ATR for new and losing positions." *(v1.9, ST-20: was "e.g., 5 = Entry − 5×ATR …"; after entry the losing stop uses current price)*
  - Applied to positions that are at a loss to give room to recover.

- **Trailing Stop (ATR Multiple)**
  - Type: number, step `0.1`
  - Default: `2.0`
  - Helper text: "Stop = price − 2×ATR for profitable positions, never below entry." *(v1.9, ST-20: was "e.g., 2 = High − 2×ATR …"; the code uses current price, with the §7.2 entry floor)*
  - Applied to positions that are profitable to protect gains.

- **Default Risk %**
  - Type: number, step `0.01`, min `0.01`, max `100`
  - Default: `1.00`
  - Helper text: "Pre-filled in the Position Sizing Calculator on trade entry. This is your default — you can override it per trade."
  - Maps to `default_risk_percent` in `GET /PUT /settings`.
  - This is a **user preference default**, not an enforced limit. The user may type any valid risk percentage on any individual trade entry without restriction.
  - Stored as `DECIMAL(4,2)` — accepts up to two decimal places (e.g. `1.50`, `0.75`).
  - Constraint: must be `> 0` and `<= 100`. Values outside this range are rejected by the API with a `400`.

#### Strategy Parameter Presentation (v9.10)

Introduced by ST-01 (`BLG-BE-138`) under parameter-authority ruling (a).


- The four Strategy Parameters (Minimum Hold Days `10`, ATR Period `14`, Initial Stop `5.0`, Trailing Stop `2.0`) render as **read-only values, not disabled inputs**, with their existing labels and helper text (`data-testid="strategy-param-{min-hold-days|atr-period|atr-multiplier-initial|atr-multiplier-trailing}"`).
- Caption under the section header (`data-testid="strategy-params-fixed-caption"`): "These parameters are fixed by the strategy rules and are shown for reference."
- The displayed values come from `src/constants/strategy.js`, the display mirror of the backend source `backend/strategy_parameters.py`; `tests/test_strategy_parameter_parity.py` fails if the two drift. The values no longer come from the settings row, so a stored row cannot show a different number.
- Save omits these four fields. Any values still stored in the `settings` row are ignored by every stop path (`settings_endpoints.md`).
- Default Risk % stays editable.
- **Helper text (v1.9, ST-20, BLG-FE-201):** each helper line states the rule in force in `strategy_rules.md` §5–§7.2 and ends with a period. The "e.g." framing is dropped because the values are fixed. The numbers in the text come from the strategy constants module (ST-21), not literals. Design source: `docs/design/2026-10-12__release-v9.12/settings-copy-and-last-change/decision_record.md`.

> **Important:** Changes to `default_risk_percent` take effect on the next load of the Trade Entry page. No positions are affected.

---

### 2. Commission & Fees

These fields define the fee assumptions used in Trade Entry and Exit previews.

**Fields:**

- **UK Commission (£)**
  - Type: number, step `0.01`
  - Default: `9.95`

- **US Commission ($)**
  - Type: number, step `0.01`
  - Default: `0`

- **UK Stamp Duty (%)** *(v1.16, ST-04, BLG-FE-388; was "UK Stamp Duty Rate", a fraction)*
  - Type: number, step `0.01`
  - Default: `0.5`
  - Helper text: "Default: 0.5%"

- **US FX Fee (%)** *(v1.16; was "US FX Fee Rate", a fraction)*
  - Type: number, step `0.01`
  - Default: `0.15`
  - Helper text: "Default: 0.15%"

**Limits for both (v1.16; Product Owner decision 2026-12-31):** 0, or 0.01% to 2%. Anything else is refused with "Enter 0, or a rate from 0.01% to 2%." The API stores and accepts fractions (0, or 0.0001 to 0.02). A stored rate outside the limits still shows, and blocks Save until it is corrected. Design source: `docs/design/2026-12-31__release-v9.23/trade-costs/decision_record.md`.

> Fee changes apply to new transactions only. Existing trade history is not recalculated.

---

### 3. Preferences

Preferences control how the interface is presented.

**Fields:**

- **Theme**
  - Type: select
  - Options: `dark`, `light`
  - Default: `dark`

> **`default_currency`** is a stored field (`GBP` only) that is not user-configurable via this UI. Multi-currency support is position-level (USD positions are tracked in native currency), not portfolio-level. The backend will reject any value other than `"GBP"` if submitted.

- **Screener universe** *(v1.11, ST-08, BLG-FE-323)*: a read-only row, last in this group. Label "Screener universe", body "The tickers the screener scans each night.", and a link "Ticker Universe" (shared `OnwardLink` style) → `/settings/ticker-universe`, `data-testid="settings-ticker-universe-link"`. Ticker Universe has no sidebar entry from v9.18; this row and the command palette reach it (`navigation.md` v2.5). Design source: `docs/design/2026-11-18__release-v9.18/navigation-phase4-moves/decision_record.md` §3.

---

### 4. Risk Limits

Configures the concentration alert thresholds shown on the Positions page. When a breach is detected, a warning banner appears with a link back to this section.

**Fields:**

- **Position Concentration Limit (%)**
  - Type: number, integer, `min=1`, `max=100`
  - Default: `15`
  - Helper text: "Alert when 1 position exceeds this % of total portfolio heat (default: 15%)"
  - Maps to `concentration_position_threshold_pct` in settings. Read by `GET /portfolio/concentration-status`.

- **Sector Concentration Limit (%)**
  - Type: number, integer, `min=1`, `max=100`
  - Default: `30`
  - Helper text: "Alert when 1 sector exceeds this % of total portfolio heat (default: 30%)"
  - Maps to `concentration_sector_threshold_pct` in settings. Read by `GET /portfolio/concentration-status`.

> Threshold changes take effect on the next poll of `GET /portfolio/concentration-status` (every 2 minutes on the Positions page).

---

### 5. Analytics

Configures when analytics become meaningful enough to display.

**Fields:**

- **Minimum Trades for Analytics**
  - Type: number, integer, `min=1`
  - Default: `10`
  - Helper text: "Minimum number of closed trades required to display analytics"

Analytics views show only once this threshold is met, avoiding misleading statistics on very small samples.

> **Analytics page default period note:** The Analytics page explicitly passes `period=last_month` on initial load as a UX decision — it does not rely on the API's default (`all_time`). This is intentional: `last_month` presents a meaningful recent window rather than the full historical dataset on first view. `all_time` remains available as a user-selectable option on the Analytics page. This note is here because the `min_trades_for_analytics` threshold applies across all period selections; a user who has enough trades all-time may not meet the threshold for `last_month`.

---

### 6. Claude API Usage & Costs (v7.6 — ST-07, BLG-FEAT-77)

**Design source:** docs/design/2026-07-20__release-v7.6/consolidated-ai-cost-view/ux_spec.md (v1.1 addendum)

**Reframed per `ESC-EXEC-20260720-01`:** the original design assumed Gemini and Claude were two separate cost-generating providers, sourced from `gemini_audit_log` and a Claude equivalent respectively, summed into a "Combined Total." Tracing the actual implementation during sprint execution found this codebase integrates only the Anthropic Claude API — `gemini_service.py` (despite its filename) calls only `anthropic`, and no `google-generativeai` package or `GEMINI_API_KEY` exists anywhere in the codebase. `gemini_audit_log` and `claude_audit_log` both log the *same* Claude spend event per call, not two providers' independent costs. The original design would have double-counted one real cost stream as two. This section now shows a single Claude API total.

A **read-only** section showing Claude API spend for the current calendar month. Unlike sections 1–5, this section has no form fields and does not participate in the `Save Settings` mutation — it loads via its own independent query and is excluded from the Save button's scope.

**Fields (read-only):**

| Row | Source | Format |
|-----|--------|--------|
| Claude API spend (current month) | `GET /ai/monthly-cost` — aggregates `claude_audit_log.cost_usd` for the current calendar month | `$X.XX`, bold |

**Loading:** inline skeleton within the card only — does not block the rest of the Settings page.
**Error:** card shows "AI cost data unavailable" — no numeric fallback is rendered (never shown as `$0.00` or `—`); rest of the page is unaffected.

#### 6a. AI Spend Trend Chart (v7.8 — ST-06, EPIC-06, BLG-FEAT-82)

**Design source:** docs/design/2026-07-24__release-v7.8/ai-spend-trend-chart/ux_spec.md

Added directly below the current-month figure, inside the same card — not a new top-level section. A bar chart showing Claude API spend for the last 6 release cycles (or fewer if less history exists — no zero-padding), following the same fixed-pattern bar chart convention as `analytics.md` §12 Win Rate by Month.

| Element | Value |
|---------|-------|
| X-axis | Release cycle labels (e.g. "v7.3" … "v7.8"), oldest to newest |
| Y-axis | Spend (USD), auto-scaled to the max value shown (no fixed ceiling) |
| Bar value | Total Claude API spend for that cycle's date window |
| Bar colour | Single accent — `bg-blue-500` dark / `bg-blue-600` light (informational-monitoring accent; the emerald/rose profit-loss convention does not apply to a cost-only metric) |
| Tooltip | On hover/focus per bar: cycle label + exact spend (`$X.XX`) |
| Reference line | None (spend has no natural target/threshold) |

**Loading:** inline skeleton within the chart area only.
**Error:** "AI spend trend unavailable" in place of the chart; independent of the current-month figure's own query/error state above.

**Naming note:** the backlog title says "Gemini/Claude" but this codebase integrates only the Claude API (per this section's v1.5 reframing above) — the chart shows Claude spend only, consistent with the single-total figure it extends.

**Backend dependency:** requires a new endpoint/query-param to aggregate `claude_audit_log.cost_usd` by release-cycle window (`GET /ai/monthly-cost` only covers the current calendar month today) — not new data collection, but a new aggregation endpoint. Implementation detail for sprint execution; API contract entry required in `docs/specs/api_contracts/` in the same commit.

---

## Data Behavior

### Loading Existing Settings
- On load, a query retrieves settings via `GET /settings`.
- The response is an array containing a single settings object (`settings[0]`).
- The form is initialized with a merge of defaults and the stored record.
- If no settings exist, the form is initialized with defaults only.
- `default_risk_percent` defaults to `1.00` if not present in the stored record.
- `concentration_position_threshold_pct` defaults to `15` if not present in the stored record.
- `concentration_sector_threshold_pct` defaults to `30` if not present in the stored record.

### Saving Settings
- On save:
  - If `formData.id` exists, a `PUT /settings` update call is made.
  - Otherwise, a create call is made (first time settings are saved).
- On success:
  - Settings query is invalidated/refetched.
  - A success toast appears: "Settings saved successfully".
  - Button temporarily shows "Saved!".

### Number Fields (v1.15 — BLG-FE-371)
- Each number field keeps the text as typed until Save; it is not converted or refilled while the user types. `.5` saves as 0.5.
- Changing one field does not rebuild the cards: the cursor stays in the field and the entrance animation plays only when the page opens.
- An empty or unreadable number is not saved. Nothing is sent, the toast reads "Please fix the errors below before saving", and the field shows "Enter a number." until it is edited.
- Minimum Trades for Analytics is saved as a whole number.

### Last Change Line (v1.9 — ST-26, BLG-SEC-41)

**Design source:** `docs/design/2026-10-12__release-v9.12/settings-copy-and-last-change/decision_record.md`

Every settings write appends a change-log row (field, old value, new value, timestamp, request source). The page shows the most recent one.

- **Data:** `last_change` on `GET /settings` (recommended; no new route). It is `null` when nothing has been logged.
- **Placement:** in the save bar, left of the Save button. On narrow screens it wraps above the button, full width. `text-xs text-slate-600 dark:text-slate-400`, `data-testid="settings-last-change"`.
- **Format:** "Last change: {Field label} {old} → {new} · {d MMM yyyy, HH:mm} · {source}". Values use the canonical number format (`design_system.md` §Number and Currency Formatting). The time is the viewer's local time.
- **Several fields in one save:** "Last change: {first field label} {old} → {new} and {n} more · {time} · {source}". The full list is in a `title` tooltip.
- **Fee rates (v1.16):** the two fee fields use the labels above and show percentages ("0.15%"), not the stored fractions.
- **Source labels:** `settings_page` → "Settings page"; any other source → "API".
- **Empty:** "No changes recorded yet."
- **After a save,** the line updates from the refetched settings. Nothing is computed client-side.

---

## States

### Loading State
- When `isLoading` is true or `formData` is not yet created:
  - The page shows a centered spinner with muted text.
  - No inputs are visible yet.

### Ready State
- When `formData` is available: all SectionCards render with fields populated from `formData`.

### Saving State
- While a save mutation is in progress: Save button is disabled, shows spinner + "Saving…".

### Saved State
- After successful save: button shows icon + "Saved!" briefly, toast notifies the user.

### Error State
- If saving fails: global banner / toast informs the user. Form data is preserved.

---

## Responsive Behavior
- Container is `max-w-2xl` and centered — naturally responsive.
- Field groups use `grid grid-cols-2 gap-4`, stacking to a single column on smaller viewports.

---

## UX Notes
- Defaults match the canonical strategy parameters. Users can adopt them without changes.
- Helper text clarifies how each parameter is used (ATR multipliers, stamp duty, FX fee, analytics threshold, risk percent default).
- The `default_risk_percent` field helper text makes clear it is a convenience default, not a hard limit — users retain full control per trade.
- Grouping into Strategy Parameters, Commission & Fees, Preferences, Risk Limits, Analytics, and (v7.6) AI Usage & Costs mirrors the domain model.
- Save feedback (button state + toast) confirms changes are persisted and applied.
- AI Usage & Costs (§6) is read-only monitoring, not configuration — deliberately placed last and excluded from Save, so its presence doesn't imply the figures are editable.

---

## Chart Text Alternatives (v9.20 design gate)

**Design source:** `docs/design/2026-12-17__release-v9.20/chart-text-alternatives/decision_record.md` §3 (approved 2026-12-17). Rule recorded in `design_system.md` §Accessibility in-story.

Charts on this page: AI spend trend (§6a).

- **Name:** each chart's accessible name is its visible card title (`title`, or `aria-labelledby` on the wrapper).
- **Summary:** one sentence, "{What} from {start} to {end}: {headline}.", computed from the data the chart draws, formatted as the tooltip formats it. No description while the chart is loading, empty or in error; the existing state text is the alternative.
- **Show data:** under the chart, right-aligned, a `text-xs` ghost button "Show data" / "Hide data" (`aria-expanded`, `aria-controls`), collapsed by default and not remembered. It reveals a table: x value column plus one column per series, one row per point, `max-h-64 overflow-auto`, sticky header, in a `role="region"` labelled "{chart name} data" with `tabIndex={0}`.
- Recharts' keyboard `accessibilityLayer` stays on.

---

## Your Data

*Added v1.16 (ST-33, BLG-FEAT-104). Design source: `docs/design/2026-12-31__release-v9.23/data-download/decision_record.md` §1.*

The last section on the page. Text: "Download a copy of your trading records as a zip of CSV files." Button: "Download all my data" (secondary, `data-testid="download-all-data"`). It is not part of Save.

- **Running:** "Preparing…", disabled. **Failure:** "The download failed. Please try again." (`role="alert"`).
- **File:** `trading-data-{YYYY-MM-DD}.zip` (UTC date), with one CSV per record type and `manifest.json` (export time, schema version, row counts). A type with no rows has a file with headings only.
- **Record types:** positions, closed trades, trade plans, journal notes and reflections, red-flag events, cash transactions, portfolio snapshots, stock splits, signals, watchlist, and settings with their change log.
- **Never included:** keys, tokens, API and AI call logs, caches and job records.

---

## Unsaved Edits

*Added v1.16 (ST-41, BLG-FE-337). Design source: `docs/design/2026-12-31__release-v9.23/data-download/decision_record.md` §2.*

Leaving the page with unsaved edits opens a dialog: "Leave without saving?", "Your changes to Settings haven't been saved.", buttons **Stay** (focused first; Escape does the same) and **Leave**. It covers in-app links, sidebar items, palette choices and keyboard shortcuts. Closing or reloading the tab uses the browser's own prompt. **Limit:** the browser's Back and Forward buttons do not ask. Edits put back to the saved values do not count.

---

## Changelog

| Version | Date | Change |
|---------|------|--------|
| 1.16 | 2026-12-31 | v9.23 design gate: fee rates as percentages with limits; data download; unsaved-edits prompt. Design sources: `docs/design/2026-12-31__release-v9.23/trade-costs/decision_record.md`, `docs/design/2026-12-31__release-v9.23/data-download/decision_record.md`. Approved by Head of UX & Design + Product Owner. |
| 1.15 | 2026-12-23 | Hotfix (BLG-FE-371), user direction: §Number Fields. A number stays as typed until Save, and an empty one is not saved. |
| 1.14 | 2026-12-17 | v9.20 design gate — ST-03 (BLG-FE-350): §Chart Text Alternatives. Design source: `docs/design/2026-12-17__release-v9.20/chart-text-alternatives/decision_record.md`. Approved by Head of UX & Design + Product Owner. |
| 1.13 | 2026-12-10 | ST-04 (EPIC-01, v9.19, BLG-UX-14): Strategy Parameters caption and helper text drop the § references. Rule: `glossary.md` §UI Labels "Strategy-rule references" (§ only in tooltips). |
| 1.12 | 2026-12-10 | v9.19 design gate (ST-05, BLG-FE-310): page description "Set fees, risk limits and preferences. Strategy parameters are shown for reference." (was "Configure your strategy parameters and preferences", which contradicted the read-only strategy block). Design source: `docs/design/2026-12-10__release-v9.19/plain-language-copy/decision_record.md` §3 row 8 |
| 1.11 | 2026-11-18 | v9.18 design gate (ST-08, BLG-FE-323): §3 Preferences gains the "Screener universe" row linking to Ticker Universe, now a Settings detail page. Head of UX & Design sign-off: 2026-11-18. Product Owner approved: 2026-11-18. Head of Specs Team confirmed. |
| 1.10 | 2026-11-10 | ST-23 (EPIC-05, v9.16, BLG-SPEC-201): §1 names the Strategy Parameter display mirror at its current path, `src/constants/strategy.js`; it still named the module's old `src/lib/` location, from before the v9.12 move (ST-21, BLG-GOV-369). Documentation only. |
| 1.9 | 2026-10-12 | v9.12 design gate. (ST-20, BLG-FE-201) §1 helper text for the four fixed Strategy Parameters restated to the rules in force (`strategy_rules.md` §5, §6, §7.1, §7.2), "e.g." framing dropped. (ST-26, BLG-SEC-41) New §Last Change Line in the save bar from `GET /settings` `last_change`. Design source: `docs/design/2026-10-12__release-v9.12/settings-copy-and-last-change/decision_record.md`. Head of UX & Design sign-off: 2026-10-12. Product Owner approved: 2026-10-12. Head of Specs Team confirmed. |
| 1.8 | 2026-10-06 | ST-01 (EPIC-01, BLG-BE-138): parameter-authority ruling (a), 2026-10-06 (`ESC-EXEC-20261006-01`). The four Strategy Parameters are read-only §11 values with the fixed caption; Save omits them. The ruling-conditional (b)/(c) branches are removed, as the design record requires. The Important note no longer says strategy-parameter changes take effect on the next analyze call. |
| 1.7 | 2026-10-06 | v9.10 design gate — ST-01 (EPIC-01, BLG-BE-138): §1 gains Strategy Parameter Fallbacks and Editability. Fallbacks must equal the §11 values; editability is presented per the pending ST-01 parameter-authority ruling (a/b/c branches). Design source: `docs/design/2026-10-06__release-v9.10/stop-parameter-settings-presentation/decision_record.md`. Head of UX & Design sign-off: 2026-10-06. Product Owner approved: 2026-10-06. Head of Specs Team confirmed. |
| 1.6 | 2026-07-24 | v7.8 design gate — ST-06 (EPIC-06, BLG-FEAT-82): §6a AI Spend Trend Chart added below the current-month figure, inside the existing §6 card — bar chart of Claude API spend across the last 6 release cycles (or fewer if less history exists), reusing the `analytics.md` §12 Win Rate by Month fixed-axis bar chart pattern. Naming resolved: chart shows Claude spend only (no separate Gemini stream exists, per v1.5 reframing). New spend-by-cycle aggregation endpoint required (not new data collection) — flagged as a sprint-execution implementation dependency requiring an API contract entry in the same commit. Design source: `docs/design/2026-07-24__release-v7.8/ai-spend-trend-chart/ux_spec.md`. Head of UX & Design sign-off: 2026-07-24. Product Owner approved: 2026-07-24. Head of Specs Team confirmed. |
| 1.5 | 2026-07-20 | v7.6 sprint execution (ST-07, EPIC-07, BLG-FEAT-77) — reframed §6 per `ESC-EXEC-20260720-01`: title changed from "AI Usage & Costs" to "Claude API Usage & Costs"; removed the Gemini row and client-side Combined Total (both premised on a Gemini provider that does not exist in this codebase — `gemini_service.py` calls only the Anthropic Claude API); now shows a single `GET /ai/monthly-cost` figure. Sprint Execution Engine, agent-mediated Director of Quality sign-off. |
| 1.4 | 2026-07-20 | v7.6 design gate — added §6 AI Usage & Costs (ST-07, BLG-FEAT-77): read-only SectionCard showing Gemini + Claude current-month spend and a client-side-summed Combined Total; independent query, excluded from Save Settings scope. Sections list corrected to include the pre-existing Risk Limits section (previously missing from the top-of-file summary). Design source: consolidated-ai-cost-view/ux_spec.md. Approved: Product Owner 2026-07-20. Design gate: 2026-07-20__release-v7.6. Head of Specs Team confirmed. |
