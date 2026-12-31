**Owner:** Frontend Specifications & UX Documentation Owner
**Class:** Canonical Specification (Class 1)
**Status:** Active
**Version:** 0.1.21
**Last Updated:** 2026-12-31 (v9.23 design gate — no history is shown as "Not enough history yet", not as a zero drawdown); prior — 2026-12-30 (ST-01, EPIC-01, v9.22, PR #2641 review — §7: Calculate stays enabled and shows what is missing); prior — 2026-12-29 (v9.22 design gate — §5.2 next-ends wording and one grace count; §7 heat calculator inputs, market, fields and errors); prior history retained — see prior entries in version control
**Design Source (v0.1.19 additions):** docs/design/2026-12-29__release-v9.22/heat-calculator/decision_record.md, docs/design/2026-12-29__release-v9.22/grace-and-warning-strip/decision_record.md
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md
**Design Source (v0.1.14):** docs/design/2026-10-29__release-v9.14/fx-rate-source-indicator/decision_record.md, docs/design/2026-10-29__release-v9.14/stale-price-marker/decision_record.md
**Design Source (v0.1.12):** docs/design/2026-10-08__release-v9.11/risk-price-integrity/decision_record.md
**Design Source (v0.1.11 correction):** §8b.1 data-dependency premise corrected at implementation — see Metrics Definitions & Analytics Owner amendment recorded in `execution_state.json` for ST-02, EPIC-02, v7.9.
**Design Source (v0.1.10):** docs/design/2026-07-27__release-v7.9/sector-regime-exposure-trend/ux_spec.md
**Design Source (v0.1.9):** docs/design/2026-06-22__release-v6.1/sector-heatmap/ux_spec.md
**Design Source (v0.1.0):** docs/design/2026-03-04__release-v1.8/risk-dashboard/ux_spec.md
**Confirmed by:** Head of Specs Team — 2026-07-27

---

# Frontend Specification — Risk Dashboard Page

**Route:** `/risk`
**Release:** v1.8
**EPIC:** EPIC-01

---

## 1. Page Identity

| Field | Value |
|-------|-------|
| Route | `/risk` |
| Nav label | Risk |
| Browser title | Risk Dashboard — Momentum Trading Assistant |
| Page heading (h1) | Risk Dashboard |
| Nav position | Between Portfolio and Analytics |
| Access control | Always visible; no gating |

---

## 2. Layout

Two-column top row (Portfolio Heat Gauge + Drawdown Summary, approximately equal width), followed by four full-width rows: Grace Period Status Panel, Position-Level Risk Table, Sector Concentration Heat Map (§8a), Prospective Heat Indicator.

Single-column layout on narrow viewports (below standard breakpoint).

Data refresh: on page load only. No polling. No auto-refresh.

---

## 2a. FX Rate Source Notice (v0.1.14 — ST-04/ST-05, BLG-BE-194/BLG-BE-169)

**Design source:** `docs/design/2026-10-29__release-v9.14/fx-rate-source-indicator/decision_record.md`

When `GET /portfolio`'s `fx_rate_source` is not `live`, one line appears directly under the page heading, above the top row. It covers every FX-dependent figure on the page.

- `AlertTriangle` icon (`w-3.5 h-3.5`, `aria-hidden`) and text in `text-xs text-amber-700 dark:text-amber-400`, `data-testid="risk-fx-source-notice"`.
- Text: "⚠ FX rate not live: GBP/USD {rate} from {age}" (`last_known`) or "⚠ FX rate unavailable: using fixed GBP/USD {rate}" (`constant`).
- The line is focusable and carries the decision record §2.2 explanation as its accessible description and hover/focus/tap tooltip (the §6.6 marker pattern).
- Nothing is shown for `live`.

---

## 3. Component: Portfolio Heat Gauge

### 3.1 Data

- **Source:** `GET /portfolio`
- **Field:** `portfolio_heat_percent` (number, 0–100)
- **Canonical formula:** `docs/specs/metrics_definitions.md §Portfolio Heat` v1.6.0

### 3.2 Display

- Card heading: "Portfolio Heat"
- Gauge style: circular arc or prominent horizontal bar (engineering choice; must be consistent with design source)
- Centre/primary value: current percentage formatted to 1 decimal place (e.g., `14.2%`)
- Secondary: threshold label badge (see §3.3)
- Tertiary: GBP value at risk in smaller text (e.g., `£4,260 at risk`) — derived from portfolio response
- The gauge's labels are never cut off by the drawing. Its unfilled track is `slate-200` in light and `slate-700` in dark, and its labels use `app-muted`, so both follow the theme.
- **Every neutral card on this page** has the solid card colour: `bg-app-card` (`design_system.md` §Semantic Colour Tokens, rule 7), or the same colours written out in the sector heat map and regime trend cards. Error cards are rose.

### 3.3 Colour Thresholds

Thresholds are canonical and sourced from `metrics_definitions.md §Portfolio Heat Display Thresholds` v1.6.0. Must not be altered without a spec version increment.

| Condition | Label | Colour | Hex |
|-----------|-------|--------|-----|
| 0% ≤ heat < 10% | Low | Green | `#22c55e` |
| 10% ≤ heat < 20% | Moderate | Amber | `#f59e0b` |
| 20% ≤ heat < 30% | High | Orange | `#f97316` |
| heat ≥ 30% | Extreme | Red | `#ef4444` |

Colour applies to: gauge fill, threshold label badge, card left-border accent.

### 3.4 States

| State | Behaviour |
|-------|-----------|
| Loaded | Gauge renders with value, label, and colour |
| Zero positions | 0%, label "Low", sub-text "No open positions" |
| Loading | Skeleton placeholder (animated grey bar) |
| Error | "Unable to load heat data" + retry button |

---

## 4. Component: Current Drawdown Summary

### 4.1 Data

- **`current_drawdown_percent`** — Source: `GET /portfolio` (`PortfolioOverview.current_drawdown_percent`)
  - Value is `<= 0.0`; zero means portfolio is at peak equity
- **`days_underwater`** — Source: `GET /analytics/metrics` (behavioral metrics section)
  - Field: `days_underwater` (integer) — maximum days since peak running equity, computed from trade P&L sequence
  - Documented in `docs/specs/api_contracts/analytics_endpoints.md` §behavioral metrics

> **Note (Head of Specs Team — 2026-03-06):** §4.1 previously listed `GET /analytics/metrics` as the source for both fields. Investigation for ST-06 confirmed that `current_drawdown_percent` is computed by `drawdown_service.py` and returned on `GET /portfolio` (confirmed in `portfolio_service.py` and `openapi.yaml` PortfolioOverview schema). `days_underwater` is computed by `analytics_service.py` and returned on `GET /analytics/metrics`. Split-source data model documented here. `days_underwater` is absent from `openapi.yaml` AnalyticsMetricsResponse (schema is `additionalProperties: true`); a schema addition is deferred to a future spec debt cycle. DEV-ST03-08 resolved.

### 4.2 Display

- Card heading: "Drawdown"
- Two metric rows:
  - **Current drawdown:** formatted as `−3.4%` (negative sign, 1 decimal place). Colour: red if in drawdown.
  - **Days underwater:** integer (e.g., `12 days`). Colour: amber if > 0.

### 4.3 States

| State | Behaviour |
|-------|-----------|
| No portfolio history *(v0.1.21, ST-17, BLG-FE-390)* | `current_drawdown_percent` and `peak_portfolio_value` are `null`: "Not enough history yet" (`text-app-muted`), no figure, no "At Peak" and no peak value. Today's value is never used as the peak. The same wording is used on Performance |
| At peak equity | "At peak equity ✓" — green indicator; days underwater row not shown |
| In drawdown | Current % in red, days underwater in amber |
| No trade history | "No closed trades — drawdown not calculable" — muted text |
| Loading | Skeleton |
| Error | "Unable to load drawdown data" |

---

## 5. Component: Grace Period Status Panel

### 5.1 Data

- **Source:** `GET /portfolio` → positions where `grace_period` is `true` *(v0.1.15 — ST-47, BLG-SPEC-189: `GET /portfolio` returns `status: "open"` for every position, so no position has `status = "GRACE"`; the grace state is the `grace_period` boolean, which `GracePeriodPanel.js` filters on. `display_status = "GRACE"` marks the same positions)*
- **Fields:** `ticker`, `entry_date`, `grace_period`, `grace_days_remaining`, `holding_days`

### 5.2 Display

> **v0.1.16 (ST-04, BLG-FE-257) — supersedes the row list below when ST-04 merges.** Grace detail lives only in `positions.md` §Grace Period View. This panel shows: the card heading; the count badge (unchanged); a line from the lowest `grace_days_remaining`, n: "Ends today" when n is 1, "Next ends in {n − 1} day(s)" when n is 2 or more, omitted when null *(v0.1.19, ST-08, BLG-SPEC-234: the shipped `nextEndsText` wording; n = 1 is the last day)*; and a text link "View grace periods on Positions" → `/#/Positions?grace=open` (`data-testid="grace-panel-link"`, trailing `ChevronRight` as the v0.1.13 row link). No rows. §5.3 and §5.4 retire with the rows; §5.5's Empty, Loading and Error states stand, and Loaded renders the count, line and link. Design source: `docs/design/2026-11-11__release-v9.17/positions-decision-first/decision_record.md` §5.3.

- Card heading: "Grace Period Positions"
- Count badge *(v0.1.19, ST-09: the positions for which `isInGrace` holds, the same count as the Positions strip and Dashboard Card 3)*: "N positions in grace period" where N is the count ("1 position in grace period" when N = 1)
- Rows, one per position *(v0.1.13: the shipped component renders a list of rows, not a table. Fields and order are unchanged)*:

| Field | Source field | Format |
|-------|-------------|--------|
| Ticker | `ticker` | Uppercase string |
| Entry Date | `entry_date` | DD MMM YYYY (`dd MMM yyyy`) |
| Days in Grace | `holding_days` | "{n}d in grace" |
| Days Remaining | `grace_days_remaining` | "{n}d remaining" pill, colour-coded (§5.3) |

**Text alignment (v0.1.13 — ST-22, BLG-FE-207):** the shipped heading ("Grace Period"), badge ("N positions") and date format (`dd MMM yy`) are brought into line with the text above. The Product Owner kept the spec's wording rather than amending it to the shipped text.

**Row link (v0.1.13 — ST-22):** each row is a link to `/#/Positions?position={id}` (`positions.md` §Position Deep Link), with `aria-label="Open {TICKER} on Positions"` and a trailing `ChevronRight` icon (14 px, `text-slate-600 dark:text-slate-400`, `aria-hidden`). Hover: `hover:bg-slate-200/60 dark:hover:bg-slate-700/40`. Focus: the default `focus-visible` ring. Design source: `docs/design/2026-10-12__release-v9.12/grace-panel-position-link/decision_record.md`.

### 5.3 Days Remaining Colour Coding

| Days remaining | Colour |
|----------------|--------|
| ≥ 5 | Green |
| 2–4 | Amber |
| ≤ 1 | Red |

### 5.4 Sort Order

Ascending by `grace_days_remaining` (most urgent / fewest days remaining first).

### 5.5 States

| State | Behaviour |
|-------|-----------|
| Empty (no grace positions) | "No positions currently in grace period" — muted text, no table |
| Loaded | Table renders |
| Loading | Skeleton rows |
| Error | "Unable to load position data" |

---

## 6. Component: Position-Level Risk Table

### 6.1 Data

- **Source:** `GET /portfolio` → all open positions (`status = "open"`, which every returned position has)
- **State source (v0.1.15 — ST-47, BLG-SPEC-189):** the State badge (§6.3), the grace-stop treatment (§6.2a) and the sort order (§6.4) read `display_status` (`GRACE`, `LOSING` or `PROFITABLE`). `status` is always `"open"` and never drives the badge
- **Fields:** `ticker`, `status`, `display_status`, `entry_price`, `current_price`, `current_stop`, `holding_days`, `pnl_pct`, `price_is_stale` *(v0.1.12 — ST-10)*, `stop_distance_pct` *(v0.1.12 — ST-13)*, `grace_days_remaining`

### 6.2 Display

- Card heading: "Position Risk"
- Full-width table:

| Column | Source | Format |
|--------|--------|--------|
| Ticker | `ticker` | Uppercase string |
| State | `display_status` | Badge — see §6.3 |
| Entry (GBP) | `entry_price` | GBP, 2 decimal places, for every market. A US row shows "£" and the GBP value `GET /portfolio` returns, never the native-currency symbol *(v0.1.12 — ST-11)* |
| Current (GBP) | `current_price` | GBP, 2 decimal places. Followed by the stale marker when `price_is_stale` is true (§6.6) |
| Stop (GBP) | `current_stop` | GBP, 2 decimal places. GRACE rows: "Not enforced (grace)" (§6.2a) |
| Stop Dist % | `stop_distance_pct` | 1 decimal place followed by "%". Taken from the API, which computes it in native currency; the browser does not derive it *(v0.1.12 — ST-13)*. "—" when null. GRACE rows: "Not enforced (grace)" (§6.2a). Colour: ≤ 5% rose, ≤ 15% amber, otherwise default text |
| Held | `holding_days` | Integer followed by "d" |

**Currency (v0.1.12 — ST-11):** every money column is GBP and its header says so.

#### 6.2a Grace-Period Stops (v0.1.12 — ST-11)

Stops are not enforced during the 10-day grace period (`strategy_rules.md` §6). For a row whose `display_status = "GRACE"`, the Stop and Stop Dist % cells both show **"Not enforced (grace)"** in `text-xs text-slate-600 dark:text-slate-400`, with no rose or amber distance colour. Tooltip: "Stops are not enforced during the 10-day grace period. See strategy rules §6." `data-testid="stop-not-enforced"` on each cell.

### 6.3 State Badges

| `display_status` value | Badge label | Badge colour |
|-------------|-------------|--------------|
| GRACE | GRACE | Blue |
| LOSING | LOSING | Red |
| PROFITABLE | PROFITABLE | Green |

### 6.4 Sort Order

Primary: status group order — GRACE first, then LOSING, then PROFITABLE.
Secondary within group: ascending by `stop_distance_pct` (tightest/smallest distance first = most at risk). Within the GRACE group, stop distance does not apply, so rows sort by `grace_days_remaining` ascending, the same as §5.4 *(v0.1.12 — ST-11)*.

### 6.5 States

| State | Behaviour |
|-------|-----------|
| Empty | "No open positions" |
| Loaded | Table renders |
| Loading | Skeleton rows |
| Error | "Unable to load position data" |

### 6.6 Stale Price Marker (v0.1.12 — ST-10; revised v0.1.14 — ST-08, BLG-FE-214)

**Design source (v0.1.14):** `docs/design/2026-10-29__release-v9.14/stale-price-marker/decision_record.md`

When a position's `price_is_stale` is `true` (the live price fetch failed and `GET /portfolio` returned the last stored native price, converted to GBP), the Current (GBP) cell shows the price followed by the shared `StaleMarker`: a `Clock` icon (lucide, `w-3.5 h-3.5`, `aria-hidden`) and the word "stale", `text-xs text-amber-700 dark:text-amber-400`. `data-testid="price-stale-marker"`. Nothing is shown when the field is false, null or absent.

- **Element:** a `<button type="button">` with a visible focus ring. Accessible name "Price stale". No `title` and no `aria-label`.
- **Explanation**, as the accessible description (`aria-describedby` to an `sr-only` element) and as the tooltip opened by hover, keyboard focus or tap: "Live price unavailable, so the last stored price is shown. Value, P&L and heat use this price until a live price is fetched. Reload the page to try again."
- Escape or a tap elsewhere closes the tooltip. Activating the marker does nothing else.
- **Acceptance:** axe passes on `/risk` with a stale row, and the marker's accessible description matches the text above (Playwright `toHaveAccessibleDescription`).
---

## 8a. Component: Sector Concentration Heat Map

**Design source:** `docs/design/2026-06-22__release-v6.1/sector-heatmap/ux_spec.md`
**Story:** ST-06 (BLG-FE-76)

### 8a.1 Data

- **Source:** `GET /portfolio/sector-weights` (new endpoint, ST-06 AC-04)
- **Key fields:** `sectors[].sector_name`, `sectors[].position_count`, `sectors[].exposure_pct`, `concentration_alert`

### 8a.2 Layout

**Section heading:** "Sector Concentration" (card heading consistent with other Risk Dashboard headings)

**Desktop (> 768px):** Grid of sector tiles, 4 columns (3 minimum). Ordered by `exposure_pct` descending.
**Mobile (≤ 768px):** 2-column grid, same ordering.

### 8a.3 Tile Content

Per sector tile:

| Element | Source | Format |
|---------|--------|--------|
| Sector name | `sector_name` | Title case; truncated with ellipsis > 20 chars |
| Exposure % | `exposure_pct` | `XX.X%` — primary metric, large text |
| Position count | `position_count` | `N position` / `N positions` — secondary muted |

### 8a.4 Tile Colour Thresholds

| Condition | Treatment |
|-----------|-----------|
| `exposure_pct` < 20% | Standard card styling |
| 20% ≤ `exposure_pct` < 40% | Amber left-border accent |
| `exposure_pct` ≥ 40% | Amber/orange background tint + amber border (concentration alert) |

**Concentration threshold: 40% in one sector.** Fixed in v6.1. Not configurable.

### 8a.5 Section-Level Alert

When `concentration_alert: true`: amber alert bar below "Sector Concentration" heading: "⚠ Sector concentration alert: one or more sectors exceed 40% of portfolio". Non-interactive.

When `concentration_alert: false`: no alert bar.

### 8a.6 States

| State | Behaviour |
|-------|-----------|
| Loaded | Tile grid renders; alert bar shown if applicable |
| Empty | "No sector data — open at least one position to see sector concentration." Muted text. |
| Loading | Skeleton tile grid (4 placeholder tiles, animated) |
| Error | "Unable to load sector data." + Retry. Does not affect other Risk Dashboard panels. |

### 8a.7 Constraints

- Display-only in v6.1 MVP. No click interaction on tiles.
- All exposure values sourced from backend. No client-side recalculation.
- `§13 compliance`: informational display only. No trading recommendation.
- `GET /portfolio/sector-weights` must be documented in `docs/specs/api_contracts/` and added to `docs/reference/openapi.yaml` in the same commit as implementation (CLAUDE.md non-negotiable).

---

## 8b. Component: Sector & Regime Exposure Trend (v7.9 — ST-02, BLG-FEAT-67)

**Design source:** `docs/design/2026-07-27__release-v7.9/sector-regime-exposure-trend/ux_spec.md`

**Placement note:** the backlog item that scoped this feature stated it would sit "alongside the existing `SectorHeatMap` ... on the Positions or Reports page" — that is incorrect against the shipped codebase; `SectorHeatMap` renders on this page (§8a), not Positions or Reports. Placement was corrected to the Risk Dashboard at this design gate; see the design source §2 for the full rationale. No AC substance changed by the correction.

**Section heading:** "Sector & Regime Exposure Trend" — placed directly below §8a's Section-Level Alert row, above §7 Prospective Heat Indicator.

### 8b.1 Data

**Data-dependency correction (v0.1.11, resolved at implementation — Metrics Definitions & Analytics Owner amendment, agent-mediated, 2026-07-27):** this section originally stated the trend was "purely a historical view of already-captured data," aggregating `portfolio_history` — this premise did not hold. Neither `GET /portfolio/sector-weights` nor `GET /market/status` ever persisted their live-computed figures anywhere, and `portfolio_history` has no per-sector or per-regime granularity. There was no existing historical sector or regime data to aggregate.

- **Source:** `GET /portfolio/sector-regime-trend?weeks={N}` (new endpoint; default 12 weeks) — reads a new `sector_regime_history` table (`docs/specs/data_model.md` v2.17→v2.18) populated once per weekday, **going forward only**, by the existing daily snapshot job (`POST /portfolio/snapshot`). No retroactive backfill was attempted — there is no reliable way to reconstruct past sector allocations or regime status from current live-computed data without fabricating history.
- **Key fields:** `weeks[].week_start`, `weeks[].sectors[].sector_name`, `weeks[].sectors[].exposure_pct`, `weeks[].regime_us`, `weeks[].regime_uk`
- **Day-one state:** the table is empty immediately after ship — `GET /portfolio/sector-regime-trend` returns `insufficient_history: true` from day one. This is the **expected** initial state (§8b.3), not a fallback; §8b's charts populate automatically once 8 weeks of snapshots have accumulated.

### 8b.2 Layout

Two stacked charts, full width:

1. **Sector concentration trend** — stacked area / multi-line chart, one series per sector (top 5 by current exposure; remainder grouped as "Other"). X-axis: week. Y-axis: exposure %. Legend below chart, wraps on narrow screens.
2. **Regime status trend** — dual-row timeline strip (US row, UK row) beneath the sector chart, same week-aligned X-axis. Green fill = regime on, amber fill = regime off (same colour convention as Dashboard's Signal Status regime badges).

### 8b.3 Insufficient-History State

When fewer than 8 weeks of `portfolio_history` data exist: render a single inline notice in place of both charts — "Not enough history yet to show a trend (8 weeks of data required; N available)." No partial/truncated chart shown.

### 8b.4 States

| State | Behaviour |
|-------|-----------|
| Loading | Skeleton chart placeholder (matches §8a's skeleton tile grid convention) |
| Loaded, ≥8 weeks | Both charts render (§8b.2) |
| Loaded, <8 weeks | Insufficient-history notice (§8b.3) |
| Error | "Unable to load exposure trend." + Retry — does not affect other Risk Dashboard panels |

### 8b.5 Constraints

- Display-only. No new computation, prediction, or recommendation — historical view of data already shown elsewhere (§8a current snapshot, Dashboard current regime).
- `§13 compliance`: informational display only.
- `GET /portfolio/sector-regime-trend` must be documented in `docs/specs/api_contracts/` and added to `docs/reference/openapi.yaml` in the same commit as implementation (CLAUDE.md non-negotiable).

---

## 7. Component: Prospective Heat Indicator

### 7.1 Purpose

Allows the user to estimate portfolio heat impact of a hypothetical new position before entry. Read-only and informational — does not create, record, or execute anything.

### 7.2 Layout

- Collapsible card; default state: **collapsed**
- Card heading: "Prospective Heat" + expand/collapse chevron
- When expanded: input form + result section

### 7.3 Inputs

*(v0.1.19, ST-01, BLG-FE-378: Ticker and Market added; prices are in the instrument's own currency, as the endpoint expects.)*

| Field | Type | Validation |
|-------|------|-----------|
| Ticker | Text | Required |
| Market | Select, US or UK (`data-testid="heat-market"`) | Follows the ticker until the user changes it: UK when it ends in `.L`, otherwise US |
| Shares | Numeric | Required; > 0 |
| Entry price ($ or £, by market) | Numeric decimal | Required; > 0 |
| Stop price ($ or £, by market) | Numeric decimal | Required; > 0; must be < entry price |

- "Calculate" button: stays enabled; with an invalid field it shows that field's error and sends no request *(v0.1.20)*
- "Reset" button: clears all inputs and result

### 7.4 Calculation

All calculation performed server-side using the canonical heat formula (`metrics_definitions.md §Portfolio Heat`). No client-side formula re-implementation.

- Endpoint *(v0.1.19)*: `GET /portfolio/prospective-heat` with `ticker`, `shares`, `entry_price`, `stop_price` and always `market` (`portfolio_endpoints.md`). Without `market` the endpoint assumes UK and reads dollars as pounds
- Input: current portfolio state + hypothetical position parameters
- Output: `prospective_heat_percent`, `incremental_heat_percent`; `valid: false` with `error` when it cannot be worked out

### 7.5 Result Display

Shown after Calculate is pressed successfully:

- "Projected heat: **X.X%**" from `prospective_heat_percent` — 1 decimal place, with the level pill (§3.3: Low, Moderate, High, Extreme)
- "Heat increase: **+X.X%**" from `incremental_heat_percent` — taken from the API, not worked out in the browser
- Threshold label changes if hypothetical position crosses a boundary

### 7.6 States

| State | Behaviour |
|-------|-----------|
| Collapsed | Heading + expand control only |
| Expanded, no result | Input form only |
| Expanded, calculating | Spinner on Calculate button; inputs disabled |
| Expanded, result shown | Input form + result row |
| `valid: false` *(v0.1.19)* | "Couldn't calculate: {reason}" inline (`role="alert"`, `data-testid="heat-error"`), and no result row. Reason by the contract's cases: "the stop price must be below the entry price", "shares and prices must be above zero", "the portfolio has no value yet"; any other text is shown as the API sent it |
| Request failed | "Unable to calculate — please try again" inline error |
| Stop ≥ entry price | Inline validation error on stop price field; no request is sent |

---

## 8. Error Handling

Each component handles its own error state independently. A single API failure must not cause the entire page to become blank or non-functional. Components that load successfully should render; failed components display their individual error state with a retry option.

---

## 9. Acceptance Test Reference

Test scenarios for this page: `docs/testing/` (ST-04 output — authored by QA & Testing Owner).

Key boundary conditions to cover:
- Heat exactly at 10%, 20%, 30% threshold values
- Grace period position at day 1, day 10 (boundary), day 11 (expired / not in grace)
- All three position states present simultaneously
- Prospective heat calculation that crosses a threshold boundary
- All API error states

---

## 10. Constraints

- All displayed values are sourced from backend responses. No client-side recalculation of metric values.
- Colour hex values are canonical (§3.3) and must not be altered without a spec version increment referencing `metrics_definitions.md`.
- The page is read-only. No position modification, trade execution, or data entry (except Prospective Heat indicator inputs, which are ephemeral and not persisted).

---

---

## 11. Known Deviations

### v1.8 Delivery Deviations — All Resolved in v1.9 Sprint 1

The following deviations were identified at v1.8 sprint execution and accepted for v1.8 by Product Owner (2026-03-05). All were resolved in v1.9 Sprint 1 (EPIC-04, 2026-03-09) except DEV-ST03-08 and DEV-ST03-10 which were resolved earlier.

| Ref | Priority | Canonical Requirement | v1.8 Actual | Resolution | Owner | Backlog Ref |
|-----|----------|-----------------------|-------------|------------|-------|-------------|
| DEV-ST03-01 | P2 | §8: Each component renders its own error state independently on `GET /portfolio` failure | Entity store fallback (`base44.entities.Position/Portfolio`) activates on API failure; error states not displayed when entity data is available | RESOLVED 2026-03-09 — v1.9 Sprint 1 (EPIC-04, ST-08): ErrorCard sub-components added to all 5 components; `positionError` suppressed during entity fallback; error states now independent per §8. Commit `20e688f`. | Head of Engineering | BLG-RD-01 |
| DEV-ST03-02 | P3 | §5.5: GracePeriodPanel renders "Unable to load position data" error state | On API failure `positions` is `[]`; "No positions in grace period" shown — indistinguishable from valid empty state | RESOLVED 2026-03-09 — v1.9 Sprint 1 (EPIC-04, ST-08): distinct error card rendered before empty-state check in GracePeriodPanel. | Head of Engineering | BLG-RD-02 |
| DEV-ST03-03 | P2 | §6.4: Sort by stop distance ascending (tightest/smallest first = most at risk) | Sorted descending (largest stop distance first); Base44 prompt incorrectly specified "descending" | RESOLVED 2026-03-09 — v1.9 Sprint 1 (EPIC-04, ST-09): `STATUS_ORDER` primary then `(a._stopDist ?? Infinity) - (b._stopDist ?? Infinity)` ascending sort applied. | Head of Engineering | BLG-RD-03 |
| DEV-ST03-04 | P2 | §6.2: Stop Price column (`current_stop`, GBP, 2 dp) in Position Risk Table | Stop Price column absent; Stop Distance % shown instead (presentational derivation only) | RESOLVED 2026-03-09 — v1.9 Sprint 1 (EPIC-04, ST-09): Stop Price column header and cell (`£${pos.current_stop.toFixed(2)}`) added to PositionRiskTable. | Head of Engineering | BLG-RD-04 |
| DEV-ST03-05 | P3 | §6.3: GRACE badge colour = Blue | GRACE badge rendered in Amber | RESOLVED 2026-03-09 — v1.9 Sprint 1 (EPIC-04, ST-10): `statusBadge.GRACE = "bg-blue-500/20 text-blue-400 border-blue-500/30"`. | Head of Engineering | BLG-RD-05 |
| DEV-ST03-06 | P3 | §3.2: "GBP value at risk" as tertiary metric in Heat Gauge | Absent | RESOLVED 2026-03-09 — v1.9 Sprint 1 (EPIC-04, ST-10): `totalAtRisk` computed from `positionRisks[].position_risk_gbp` sum; rendered as `£${totalAtRisk.toFixed(2)} at risk` in HeatGauge SVG text. | Head of Engineering | BLG-RD-06 |
| DEV-ST03-07 | P3 | §5.2: "Days in Grace" (`holding_days`) column in Grace Period table | `holding_days` column absent from Grace Period table | RESOLVED 2026-03-09 — v1.9 Sprint 1 (EPIC-04, ST-09): `holding_days` column added to GracePeriodPanel rendering `{pos.holding_days}d in grace`. | Head of Engineering | BLG-RD-07 |
| DEV-ST03-08 | — | §4.1: Drawdown data source is `GET /analytics/metrics` | RESOLVED 2026-03-06 — §4.1 updated to split-source model: `current_drawdown_percent` from `GET /portfolio`; `days_underwater` from `GET /analytics/metrics`. See §4.1 note. | Head of Specs Team | BLG-RD-08 (closed) |
| DEV-ST03-09 | P3 | §7.5: Threshold label changes if hypothetical position crosses a boundary | `ProspectiveHeatPanel.js` renders projected heat % and delta only — threshold label absent from result display | RESOLVED 2026-03-09 — v1.9 Sprint 1 (EPIC-04, ST-09): `heatThreshold()` function returns `{label, color}` for 4 bands (Low/Moderate/High/Extreme); threshold label badge rendered alongside projected heat %. | Head of Engineering | BLG-RD-09 |
| DEV-ST03-10 | P2 | §1: Nav label "Risk", nav position between Portfolio and Analytics, always visible | Navigation sidebar entry absent — page is inaccessible via normal UX; route `/risk` IS registered and accessible via direct URL | RESOLVED 2026-03-05 — nav entry added (index.js fix) | Head of Engineering | — |
| DEV-ST03-11 | P2 | §6.2: Entry Price column — "GBP, 2 decimal places" for all positions | US position entry prices display in native USD ($) instead of GBP (£); backend returns `entry_price` in native currency, not GBP-converted | RESOLVED 2026-03-09 — v1.9 Sprint 1 (EPIC-04, ST-07): `portfolio_service.py` converts `entry_price` to GBP using `stored_fx_rate` for US positions. 5 new golden output vectors (FX-01–FX-05). Commit `b31536f`. | Head of Engineering | BLG-RD-10 |
| DEV-ST03-12 | P2 | §6.2: Stop Distance % derived as `(current_price − current_stop) / current_price × 100` — assumes both values in GBP | `current_stop` returned in native USD for US positions; `current_price` is in GBP; display derivation mixes currencies → Stop Distance % incorrect for all US positions | RESOLVED 2026-03-09 — v1.9 Sprint 1 (EPIC-04, ST-07): `portfolio_service.py` converts `current_stop` to GBP using `stored_fx_rate` for US positions. Commit `b31536f`. | Head of Engineering | BLG-RD-11 |

**All v1.8 deviations resolved.** No active deviations as of v1.9 Sprint 1 (2026-03-09).

**v1.8 acceptance:** Product Owner, 2026-03-05 (DEV-ST03-01 through DEV-ST03-12)

**QA observation filed:** QA-OBS-ST07-01 (non-blocking) — `current_price` uses `live_fx_rate` while `entry_price_gbp` and `current_stop_gbp` use `stored_fx_rate`. Minor basis discrepancy in Stop Distance % for US positions (second-order, typically < 1% of the percentage). Pre-existing design pattern. No action required. Logged as future refinement consideration.

---

## Chart Text Alternatives (v9.20 design gate)

**Design source:** `docs/design/2026-12-17__release-v9.20/chart-text-alternatives/decision_record.md` §3 (approved 2026-12-17). Rule recorded in `design_system.md` §Accessibility in-story.

Charts on this page: Sector & regime exposure trend.

- **Name:** each chart's accessible name is its visible card title (`title`, or `aria-labelledby` on the wrapper).
- **Summary:** one sentence, "{What} from {start} to {end}: {headline}.", computed from the data the chart draws, formatted as the tooltip formats it. No description while the chart is loading, empty or in error; the existing state text is the alternative.
- **Show data:** under the chart, right-aligned, a `text-xs` ghost button "Show data" / "Hide data" (`aria-expanded`, `aria-controls`), collapsed by default and not remembered. It reveals a table: x value column plus one column per series, one row per point, `max-h-64 overflow-auto`, sticky header, in a `role="region"` labelled "{chart name} data" with `tabIndex={0}`.
- Recharts' keyboard `accessibilityLayer` stays on.

---

## Change Log

| Version | Date | Change |
|---------|------|--------|
| 0.1.21 | 2026-12-31 | v9.23 design gate: no history is shown as "Not enough history yet", not as a zero drawdown. Design sources: `docs/design/2026-12-31__release-v9.23/portfolio-history/decision_record.md`. Approved by Head of UX & Design + Product Owner. |
| 0.1.20 | 2026-12-30 | (ST-01, PR #2641 review) §7: Calculate stays enabled and shows field errors when pressed, as shipped; no request is sent. |
| 0.1.19 | 2026-12-29 | v9.22 design gate. (ST-01) §7: Ticker and Market inputs; native prices; endpoint and fields named; the `valid: false` state. (ST-08) §5.2 states the shipped next-ends wording. (ST-09) the count uses `isInGrace` |
| 0.1.18 | 2026-12-23 | Owner-reported fault: in dark mode five cards kept a white background under a see-through gradient, so their text was hard to read (since v9.17). The cards now use `bg-app-card`, the gauge track and labels follow the theme, and the gauge's "Portfolio Heat" and "at risk" lines are no longer cut off. Tests SC-RD-29 and SC-RD-30. |
| 0.1.17 | 2026-12-17 | v9.20 design gate — ST-03 (BLG-FE-350): §Chart Text Alternatives. Design source: `docs/design/2026-12-17__release-v9.20/chart-text-alternatives/decision_record.md`. Approved by Head of UX & Design + Product Owner. |
| 0.1.16 | 2026-11-11 | v9.17 design gate. (ST-04, BLG-FE-257) §5 Grace Period Status Panel: the per-position rows are removed; the panel shows its heading, the count badge, "Next ends in {n} day(s)" and a "View grace periods on Positions" link to `/Positions?grace=open` (`positions.md` v2.25 §Grace Period View, the only per-position grace detail). §5.3–§5.4 retire with the rows. §6 "Not enforced (grace)" cells unchanged. Design source: `docs/design/2026-11-11__release-v9.17/positions-decision-first/decision_record.md` §5.3. Approved: Head of UX & Design and Product Owner, 2026-11-11. |
| 0.1.15 | 2026-11-02 | ST-47 (EPIC-07, v9.14, BLG-SPEC-189): §5.1 grace panel source is `grace_period = true`, not `status = "GRACE"` (a value `GET /portfolio` never returns); §6.1 states that `display_status` drives the State badge, with §6.2 State column and §6.3 header renamed to match. Wording only: matches the shipped `GracePeriodPanel.js` and `PositionRiskTable.js`, no behaviour change. Head of Specs Team confirmed. |
| 0.1.14 | 2026-10-29 | v9.14 design gate. (ST-04/ST-05, BLG-BE-194/BLG-BE-169) new §2a FX Rate Source Notice under the heading when the FX rate is last-known or the fixed fallback. (ST-08, BLG-FE-214) §6.6 marker becomes a focusable button with the explanation as its accessible description and a hover/focus/tap tooltip, new copy with a next step, and the light-theme amber pair. Design sources: `docs/design/2026-10-29__release-v9.14/fx-rate-source-indicator/decision_record.md`, `docs/design/2026-10-29__release-v9.14/stale-price-marker/decision_record.md`. Head of UX & Design sign-off: 2026-10-29. Product Owner approved: 2026-10-29. Head of Specs Team confirmed. |
| 0.1.13 | 2026-10-12 | v9.12 design gate. (ST-22, BLG-FE-207) §5.2: each grace row links to `/#/Positions?position={id}`; the heading, badge and `dd MMM yyyy` date format are aligned to this spec (the Product Owner kept the spec wording); the list-of-rows layout is described in place of "Table". Design source: `docs/design/2026-10-12__release-v9.12/grace-panel-position-link/decision_record.md`. Head of UX & Design sign-off: 2026-10-12. Product Owner approved: 2026-10-12. Head of Specs Team confirmed. |
| 0.1.12 | 2026-10-08 | v9.11 design gate. (ST-10, BLG-BE-154) new §6.6 Stale Price Marker driven by `price_is_stale`. (ST-11, BLG-FE-206) §6.2 Entry Price in GBP for every market, money headers state "(GBP)", new §6.2a grace-period stops shown as "Not enforced (grace)" with no distance colour, §6.4 GRACE group sorted by `grace_days_remaining`. (ST-13, BLG-BE-155) Stop Dist % taken from the API's native-currency `stop_distance_pct`. Design source: `docs/design/2026-10-08__release-v9.11/risk-price-integrity/decision_record.md`. Head of UX & Design sign-off: 2026-10-08. Product Owner approved: 2026-10-08. Head of Specs Team confirmed. |
| 0.1.11 | 2026-07-27 | ST-02 (BLG-FEAT-67, EPIC-02, v7.9) implementation: corrected §8b.1's data-dependency premise (Metrics Definitions & Analytics Owner amendment, agent-mediated) — no historical sector/regime data ever existed to aggregate; `sector_regime_history` is a new table, populated going forward only, no retroactive backfill. `insufficient_history: true` is the expected day-one state, not a fallback. Contract: `portfolio_endpoints.md` v2.5.0. |
| 0.1.10 | 2026-07-27 | v7.9 design gate — §8b Sector & Regime Exposure Trend added (ST-02, BLG-FEAT-67): new full-width panel inserted between §8a Sector Concentration Heat Map and §7 Prospective Heat Indicator; sector concentration trend chart (weekly buckets, top 5 sectors + Other) and US/UK regime status timeline strip; new `GET /portfolio/sector-regime-trend` endpoint; insufficient-history state (<8 weeks); display-only. Corrects the backlog item's stated placement ("Positions or Reports page") to this page, where `SectorHeatMap` actually renders — see §8b placement note. Design source: sector-regime-exposure-trend/ux_spec.md. Approved: Product Owner 2026-07-27. Head of Specs Team confirmed. |
| 0.1.9 | 2026-06-22 | v6.1 design gate — §8a Sector Concentration Heat Map added (ST-06, BLG-FE-76): new full-width panel inserted between §6 Position Risk and §7 Prospective Heat; tile grid by sector, exposure % + position count per tile, amber colour-coding ≥ 40% concentration threshold, alert bar when concentration_alert: true; uses new GET /portfolio/sector-weights endpoint; display-only MVP. §2 Layout updated to four full-width rows. Design source: sector-heatmap/ux_spec.md. Approved: Product Owner 2026-06-22. Head of Specs Team confirmed. |
| 0.1.8 | 2026-03-09 | v1.9 Sprint 1 post-ship closure: §11 deviations DEV-ST03-01 through DEV-ST03-07, DEV-ST03-09, DEV-ST03-11, DEV-ST03-12 all marked RESOLVED with resolution detail (EPIC-04 commits b31536f, 20e688f). QA-OBS-ST07-01 noted. Table header updated from "Resolution Target" to "Resolution". |
| 0.1.7 | 2026-03-06 | ST-06 / DEV-ST03-08 resolution: §4.1 updated to split-source data model — `current_drawdown_percent` from `GET /portfolio`, `days_underwater` from `GET /analytics/metrics`. DEV-ST03-08 marked resolved in §11. Head of Specs Team decision 2026-03-06. |
| 0.1.6 | 2026-03-06 | §11 deviation compliance update: backlog references assigned for all active deviations (BLG-RD-01 through BLG-RD-11). Updated by Delivery Verification Engine 2026-03-06 per standard mode deviation compliance. |
| 0.1.5 | 2026-03-05 | Added DEV-ST03-12 (P2): `current_stop` returned in USD for US positions; Stop Distance % display derivation mixes currencies per §6.2. Found SC-RD-27 network tab inspection. Acceptance pending PO. |
| 0.1.4 | 2026-03-05 | Added DEV-ST03-11 (P2): US position entry prices display in USD instead of GBP per §6.2. Found SC-RD-14 live execution. DEV-ST03-10 marked RESOLVED (nav fix applied). |
| 0.1.3 | 2026-03-05 | Added DEV-ST03-10 (P2) to §11: Navigation sidebar entry absent for /risk page per §1. Identified during live scenario execution of SC-RD-01. Subsequently resolved by fix 2026-03-05. |
| 0.1.2 | 2026-03-05 | Added DEV-ST03-09 (P3) to §11: ProspectiveHeatPanel missing threshold label per §7.5. Identified by Director of Quality during ST-04 QA review. Accepted for v1.8; v1.9 resolution target. |
| 0.1.1 | 2026-03-05 | Added §11 Known Deviations. 8 deviations (3×P2, 4×P3, 1×P2 awaiting spec owner) identified from v1.8 delivery and accepted for v1.8 by Product Owner. All carry v1.9 resolution target. |
| 0.1.0 | 2026-03-04 | Initial specification. Design source: docs/design/2026-03-04__release-v1.8/risk-dashboard/ux_spec.md. Approved for EPIC-01 Sprint Planning. |
