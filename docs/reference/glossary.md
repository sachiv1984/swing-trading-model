**Owner:** Head of Specs Team
**Class:** Supporting Document (Class 2)
**Status:** Active
**Version:** 1.8
**Last Updated:** 2026-12-10 (ST-04, EPIC-01, v9.19, BLG-UX-14 — §UI Labels: new "Strategy-rule references" rule, § only in tooltips); prior — 2026-12-10 (ST-01, EPIC-01, v9.19, BLG-UX-16 — §UI Labels: "How this works" row for `/Help`; tab titles use the product name "Momentum Trading Assistant"); prior — 2026-11-24 (ST-08, EPIC-02, v9.18, BLG-FE-323 — §UI Labels: Ticker Universe is a Settings detail page; Strategy Benchmark becomes the palette entry "Strategy vs backtest", a Performance section); prior history retained — see prior entries in version control
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md

---

# Glossary

**Scope:** Shared terminology across the specification system
**Authority:** Language only — canonical definitions live in domain specs

This glossary defines shared terms used across specs. It does not introduce behavior or override domain specifications.  
In case of conflict, the relevant **domain canonical spec prevails** (Strategy / Data Model / Metrics / API Contracts / Frontend).

---

## A

**Action (HOLD / EXIT)**: Result of position analysis. `HOLD` means no user action required; `EXIT` means exit is recommended and requires user confirmation.

**Analytics Service**: Backend service responsible for calculating all metrics from trade and portfolio data.

**API Contract**: Canonical specification of an endpoint’s purpose, request/response shapes, defaults, validation, errors, and idempotency rules.

**API Envelope (Standard Response Wrapper)**: Standard JSON wrapper for successful and error responses:
- Success: `{ "status": "ok", "data": ... }`
- Error: `{ "status": "error", "message": "..." }`
Health endpoints may explicitly be exceptions.

**ATR (Average True Range)**: Volatility measure used for stop-loss calculations. Typically calculated over a 14-day rolling period.

**ATR Multiplier**: Strategy parameter applied to ATR to set stop distance (e.g., `5 × ATR` for wide stops; `2 × ATR` for tighter trailing stops).

---

## B

**Backtest**: Simulation of strategy rules over historical data to estimate performance. Backtests are not proof of future results.

**Base Currency**: The portfolio’s reporting currency. In this system, portfolio-level values and P&L are tracked in **GBP**.

**Behavioral Contract**: A spec that defines expected system behavior in deterministic terms and is treated as authoritative.

---

## C

**Canonical (Document)**: The authoritative source of truth for a domain. Canonical docs must comply with the documentation lifecycle guide.

**Cash Balance**: Available portfolio cash in base currency (GBP).

**Cash Flow**: Deposits and withdrawals. Used to distinguish portfolio performance from changes due to adding/removing capital.

**Closed Trade**: A position that has been exited and recorded into trade history.

**Cohort**: A group of trades segmented by the period in which positions were opened (e.g., monthly, quarterly, yearly). Used in cohort analysis to compare performance across entry time-windows. Canonical definition: `docs/specs/metrics_definitions.md`.

**Compliance Score** *(ST-41, EPIC-05, v9.1)*: The Arc 5 signal compliance score displayed on the Performance Analytics page, distinct from **Drift Score** (below) — Compliance Score summarises rule-validation pass rates over a rolling window (overrides, sizing, regime); Drift Score measures *behavioural change over time* relative to a trader's own recent baseline. Canonical definition: `docs/specs/api_contracts/arc5_compliance_analytics.md`; component spec: `docs/specs/frontend/components/arc5_compliance_section.md`.

**Concentration (Sector Concentration)** *(ST-41, EPIC-05, v9.1)*: A sizing-adjustment factor that reduces a suggested position size when opening it would increase exposure to a sector already heavily represented among open positions. Surfaced to the trader as an inline `concentration_reason` note, not a hard block. Canonical definition: `docs/specs/api_contracts/portfolio_endpoints.md` (`POST /portfolio/size`); component behaviour: `docs/specs/frontend/pages/trade_plan.md` §10.7.

**Contract-Affecting Change**: A change that alters endpoints, request/response shapes, status codes, defaults, validation rules, or user-visible API behavior. Requires OpenAPI alignment review (when applicable).

---

## D

**Data Model**: Canonical definition of stored entities, fields, currency semantics, and lifecycle/state representation.

**Days Underwater**: Number of calendar days since portfolio last reached its peak equity, as defined by the canonical metric method.  
See **Metrics Definitions** for the exact calculation.

**Deprecated (Document Status)**: A document that is still historically accurate but no longer active truth. Must declare what supersedes it and from when.

**Deterministic**: Identical inputs produce identical outputs. Determinism is a core system requirement for rule execution and analytics.

**Drawdown**: Decline from peak to trough in portfolio value. Often expressed as a negative percentage (e.g., `-25%`).

**Drift Score** *(ST-41, EPIC-05, v9.1)*: SI-02 Behavioural Drift Detection's composite measure of how a trader's recent execution (entry timing, sizing, post-loss behaviour, regime adherence) diverges from their own stated plan/settings over a rolling 90-day window. Distinct from **Compliance Score** (above) — Drift Score is baseline-relative and behavioural; Compliance Score is rule-pass-rate-relative. Canonical definition: `docs/specs/metrics/si02_drift_score.md`.

---

## E

**Effective From**: Deprecation metadata indicating the date/version a document was superseded.

**Entry Date**: The date a position was opened.

**Entry Price**: Execution price used to open a position (native currency).

**Exit Date**: The date a position (or portion of a position) was closed.

**Exit Price**: User-provided broker execution price used to close a position (native currency).

**Exit Reason**: User-selected reason for exit (e.g., Manual Exit, Stop Loss Hit, Risk-Off Signal). Used for analytics breakdowns.

---

## F

**Fees Paid**: Total fees associated with a transaction (e.g., stamp duty, FX fee, commission). Fees affect cost basis and P&L.

**Frontend-only Calculation (Exception)**: A calculation performed client-side only for visualization or UX, explicitly documented as an exception (e.g., R-Multiple visualization when necessary).

**FX Fee**: Percentage fee applied when converting currency for USD transactions.

**FX Rate (Entry / Exit)**: Exchange rate used at entry or exit to convert native currency amounts into GBP. FX impacts P&L but must not move native-currency stop levels.

---

## G

**Grace Period**: A fixed number of days after entry during which stop-loss enforcement is disabled, even though stops are calculated and stored.

**Gross Proceeds**: Proceeds from a sale before fees.

---

## H

**Health Endpoint**: API endpoints used for service health/diagnostics. May be exceptions to standard API envelope rules.

**Holding Days**: Number of calendar days a position has been held (entry date to current date or exit date, inclusive as defined by system rules).

**Portfolio Heat**: Aggregate portfolio risk expressed as a percentage of total portfolio value. Computed as the sum of all open position risks (GBP) divided by total portfolio value (GBP), multiplied by 100. Canonical formula: `docs/specs/metrics_definitions.md §Portfolio Heat`.

**Portfolio Heat Thresholds**: Display categories based on heat percentage (Low < 10%, Moderate 10–20%, High 20–30%, Extreme ≥ 30%). Canonical thresholds: `docs/specs/metrics_definitions.md §Portfolio Heat Display Thresholds`.

---

## I

**Idempotent**: Repeating a request has the same effect as calling it once (e.g., an upsert). `GET` is generally idempotent. Some `DELETE` operations may explicitly be non-idempotent.

**Implementation (Non-Canonical)**: Code or artifacts that implement behavior. Implementation must conform to canonical specs.

---

## J

**Journal Completion Rate**: Percentage of closed trades that have a non-empty trade journal entry (entry note, exit note, or structured reflection). Used as a compliance metric to measure trading discipline. Canonical definition: `docs/specs/metrics_definitions.md`.

---

## L

**Lifecycle (Document)**: The state of a document: Draft, Canonical, Deprecated, Archived. Governed by the documentation lifecycle guide.

**Live FX Rate**: The current FX rate fetched at query time for display or conversion.

---

## M

**Market (US/UK)**: Market classification used for pricing, fees, and regime indicators.

**Market Regime**: Risk-on/risk-off classification based on index vs its moving average (e.g., SPY vs 200-day MA for US).

**MA200 (200-day Moving Average)**: Long-term moving average used as the regime threshold.

**Manual Exit**: User-initiated exit outside automated stop or regime recommendations.

**Metrics Definitions**: Canonical source of truth for metric formulas, thresholds, and failure behaviors.

---

## N

**Native Currency**: The currency in which an asset trades (USD for US stocks, GBP for UK stocks). Stops are stored and enforced in native currency.

**Net Cash Flow**: `Total Deposits − Total Withdrawals`. Used as the portfolio cost basis for performance calculations.

**Net Proceeds**: Proceeds after fees.

---

## O

**Open Position**: A position currently held (not yet exited).

**Owner (Document Owner)**: The role accountable for the accuracy, maintenance, and governance of a document or domain.

---

## P

**P&L (Profit and Loss)**: Profit/loss expressed in base currency (GBP) unless explicitly stated.  
- **Unrealized P&L**: P&L on open positions  
- **Realized P&L**: P&L on closed trades

**P&L %**: Percentage gain/loss relative to entry cost basis.

**Parameter (Strategy Parameter)**: A tunable value (e.g., grace period length, ATR multipliers) that expresses strategy intent. Parameters may change via versioned strategy updates.

**Portfolio History (Snapshot)**: Daily time-series record of portfolio totals used for charting and portfolio-based metrics.

**Position**: A holding created by entering a trade. Can be open or closed depending on lifecycle state.

**Position State / Display Status**: User-visible classification derived from holding days and profitability (e.g., GRACE / LOSING / PROFITABLE).

**Profit Factor**: Metric defined as gross profits divided by gross losses. Canonical definition lives in Metrics Definitions.

---

## R

**R-Multiple**: Ratio of actual profit/loss to initial risk.
Formula: `(Exit Price - Entry Price) / (Entry Price - Stop Price)`.
May be calculated frontend-only for visualization when explicitly documented. See `docs/product/decisions/ADR-002-frontend-only-r-multiple.md`.

**Rebalance Frequency**: How often positions are reviewed/selected in a systematic portfolio strategy (primarily relevant to backtest logic if used).

**R-Target** *(ST-41, EPIC-05, v9.1)*: A trader-entered target R-multiple on a trade plan, expressing the intended risk/reward ratio before entry — distinct from **R-Multiple** (above), which is the realised/actual ratio computed after a trade closes. Field: `trade_plans.r_target`. Canonical definition: `docs/specs/frontend/pages/trade_plan.md` §10.6a.

**Reference Artifact**: A supporting representation of canonical specs (e.g., OpenAPI YAML). Must not contradict canonical documents and must be reviewed inline when contract-affecting changes occur.

**Risk-Off Signal**: Regime condition indicating defensive posture (e.g., index below MA200). Often triggers exit recommendation.

**Risk-On Signal**: Regime condition indicating favorable market environment (e.g., index above MA200).

---

## S

**Setup Thesis** *(ST-41, EPIC-05, v9.1)*: The free-text narrative rationale for a trade plan — either manually authored or AI-drafted via the "Improve with AI" feature (`isAiDraft: true`, editable before submission). Field: `trade_plans.setup_thesis`. Canonical definition: `docs/specs/frontend/pages/trade_plan.md`; AI-generation contract: `docs/specs/api_contracts/ai_endpoints.md`.

**Sharpe Ratio**: Risk-adjusted return metric. Portfolio-based method preferred; trade-based fallback.
See **Metrics Definitions** for exact calculation and variance conventions.

**Stop Distance**: The percentage gap between current price and stop price: `|(current_stop − current_price) / current_price × 100|`. Used for sorting positions by proximity to stop-out. Displayed on the Risk Dashboard. Purely presentational — the underlying values come from the backend. Canonical display rule: `docs/specs/frontend/pages/risk_dashboard.md §6.2`.

**Stop-Based Exit Rate**: Percentage of closed trades where the actual exit price was at or below the stop price (i.e., the stop was triggered). Used as a discipline metric. Canonical definition: `docs/specs/metrics_definitions.md`.

**Stop Price**: Price level at which position should be exited to limit loss. Stored and enforced in **native currency**.

**Stop Tightening Rule**: Stop prices must not move downwards. Stops may only stay the same or rise (tighten).

**Supporting Spec**: Non-canonical document that aids understanding or provides reference, without overriding canonical definitions.

**Superseded By**: Deprecation metadata indicating the document that replaces a deprecated document.

---

## T

**Tag**: User-defined label used to categorize positions/trades (e.g., `momentum`, `breakout`). Tag format and limits are governed by API and frontend rules.

**Trade**: A completed lifecycle from entry to exit (or partial exit portion). Trades are immutable records in trade history.

**Trade History**: Immutable record of closed trades used for analytics and review.

---

## U

**Unrealized P&L**: P&L on currently open positions.

---

## V

**Validation**: Automated testing of analytics calculations against known expected values and tolerances.  
See the Validation System documentation where applicable.

**Version (Document Version)**: A MAJOR.MINOR identifier used when changes alter interpretation or meaning (per lifecycle guide).

**Volatility**: Degree of price variation. In this system, ATR is the primary volatility measure used for stops.

---

## W

**Win Rate**: Percentage of closed trades with positive P&L. Canonical definition lives in Metrics Definitions.

---

## UI Labels

*Added v1.3 (ST-08, EPIC-02, v9.15, BLG-SPEC-214). Placement and areas: `docs/specs/frontend/pages/navigation.md` v2.0 §Page Placement.*

This section is the single source for what each page and primary action is called in the UI. The sidebar entry, the page heading (`PageHeader` title or `<h1>`), the command-palette label and the browser-tab title all use the canonical label. Where one of them deliberately differs, the **Deliberate difference** column says so and why. Any difference not recorded there is a defect.

### Page labels

Page labels are in Title Case. The browser-tab title is `{Canonical label} · Momentum Trading Assistant`, the product name (Product Owner decision 2026-12-10, ST-01, v9.19; was "Position Manager") (`navigation.md` §Browser Tab Title).

| Page key | Canonical label | Area | Sidebar | Heading | Palette | Deliberate difference |
|----------|-----------------|------|---------|---------|---------|-----------------------|
| `DashboardHome` | Dashboard | Today | Yes | Yes | Yes | The area is called "Today". The page keeps the label "Dashboard". |
| `notifications` (`Notifications.js`) | Notifications | Today | Yes | Yes | Yes | — |
| `NotificationsHistory` | Notification History | Today | No (detail) | Yes | No | Detail page: no sidebar or palette entry. The current heading "Alert History" changes to the canonical label. |
| `Positions` | Positions | Portfolio | Yes | Yes | Yes | — |
| `TradeEntry` | Trade Entry | Portfolio | Yes | Yes | Yes | — |
| `RiskDashboard` | Risk Dashboard | Portfolio | Yes | Yes | Yes | — |
| `Signals` | Signals | Find trades | Yes | Yes | Yes | — |
| `Screener` | Screener | Find trades | Yes | Yes | Yes | — |
| `Watchlist` | Watchlist | Find trades | Yes | Yes | Yes | — |
| `Research` | Research | Find trades | Yes | Yes | Yes | The sidebar and palette entries open the `/Research` landing (`navigation.md` §Page Placement). With a ticker, the heading is `{TICKER} — Research` and the tab title is `{TICKER} · Research · Momentum Trading Assistant`. |
| `TradePlans` | Trade Plans | Find trades | Yes | Yes | Yes | — |
| `TradePlan` | Trade Plan | Find trades | No (detail) | Yes | Yes | Detail page: no sidebar entry. Its parent is Trade Plans. |
| `TickerUniverse` | Ticker Universe | Settings | No (detail) | Yes | Yes | Detail page from v9.18 (ST-08, `navigation.md` v2.5): route `/settings/ticker-universe`, parent Settings, reached from the Settings "Screener universe" row and the palette. `/TickerUniverse` redirects. |
| `TradeHistory` | Trade History | Review | Yes | Yes | Yes | — |
| `Performance` | Performance | Review | Yes | Yes | Yes | Replaces "Analytics" and "Reports" (ST-06, v9.17); sections "Summary", "Reports", "Analytics", "Compliance", "Strategy vs backtest" (`performance.md` §3; the last added by ST-08, v9.18). |
| `StrategyVsBacktest` (`StrategyBenchmark.js`) | Strategy vs backtest | Review | No (Performance section) | Yes (`<h2>`) | Yes | Was the Strategy Benchmark page (ST-08, v9.18, `performance.md` §4.1). The palette entry opens `/Performance?section=strategy-vs-backtest`; "Strategy Benchmark" is kept as its search alias. `/StrategyBenchmark` redirects. |
| `Replay` | Replay | Review | Yes | Yes | Yes | — |
| `Journal` | Journal | Review | Yes | Yes | Yes | Replaces "Trade Reflections" and "Red Flag Journal" (ST-05, v9.17); their tabs are "Reflections", "Red flags" and "Position notes" (`journal.md` §3). |
| `WeeklyDigest` | Weekly Digest | Review | Yes | Yes | Yes | — |
| `Settings` | Settings | Settings | Yes | Yes | Yes | — |
| `NotificationPreferences` | Notification Preferences | Today | No (detail) | Yes | No | Detail page: no sidebar or palette entry. Its parent is Notifications; Settings links to it. |
| `SystemStatus` | System Status | Settings | Yes | Yes | Yes | — |
| `Help` | How this works | — | No (sidebar footer link) | Yes | Yes | Added v1.7 (ST-01, v9.19, `navigation.md` v2.8 §How This Works Route): route `/Help`, reached from the sidebar footer link and the palette; reference, not a job, so in no area. Sentence case, not Title Case, by design: the label is the decided view name (`docs/design/2026-12-10__release-v9.19/app-identity-and-help/decision_record.md` §3.1). |
| `Dashboard` (legacy) | — | — | — | — | — | Removed (ST-12). `/Dashboard` redirects to `/`. |
| `PerformanceAnalytics`, `Reports` (legacy) | — | — | — | — | — | Removed (ST-06, v9.17). Redirect to `/Performance?section=analytics` and `/Performance?section=reports`. |
| `TradeReflection`, `RedFlagJournal` (legacy) | — | — | — | — | — | Removed (ST-05, v9.17). Redirect to `/Journal?section=reflections` and `/Journal?section=red-flags`. |

**Labels that change from the v9.14 UI** (ST-11 applies them): sidebar "Reflections" → "Trade Reflections"; headings "Open Positions" → "Positions", "Enter New Position" → "Trade Entry", "Performance Analytics" → "Analytics", "Monthly Signals" → "Signals", "Replay Mode" → "Replay", "Alert History" → "Notification History"; palette "Trade Reflection" → "Trade Reflections". ST-11 also adds palette entries for Replay and Notifications; the Research palette entry follows once `BLG-FE-250` builds the `/Research` landing.

### Primary action labels

Buttons are in Title Case. The keyboard-shortcut legend uses sentence case with the same words.

| Action | Canonical label | Where | Notes |
|--------|-----------------|-------|-------|
| Open Trade Entry | New Position | Positions header button; shortcut `n` legend ("New position") | Empty-state variant: "Enter First Position" (Positions) and "Enter Your First Position" (Analytics; replaces "Log a trade"). |
| Save a new position | Create Position | Trade Entry submit | — |
| Close all or part of a position | Exit (opens the exit modal); Confirm Exit (modal submit) | Position card button; Positions table icon button (accessible name `Exit {TICKER}`); Exit modal | — |
| Start a trade plan | New Trade Plan | Trade Plans header and empty state | — |
| Save a trade plan | Save Plan (new) / Update Plan (existing) | Trade Plan submit | — |
| Add a ticker to the watchlist | Add to Watchlist | Screener; watchlist modal submit; shortcut `w` legend ("Add to watchlist") | On the Watchlist page itself the header button reads "Add Ticker": the page name already says where the ticker goes. |
| Run the screener | Run Screener | Screener | — |
| Open the Daily Position Monitor | Daily Monitor | Positions header button | The modal title is "Daily Position Monitor". |
| Reload page data | Refresh | Shortcut `r` legend; refresh buttons | — |

### "Trade" or "position"

- **Position** is what the user holds, or held: something with an entry, a stop and, while open, a live P&L. Use it for anything about a holding: Positions, New Position, Create Position, open position, position size.
- **Trade** is the act of buying or selling, the plan for it, and the closed record of it. Use it for Trade Entry, Trade Plan(s), Trade History and "closed trade" (see **Trade** and **Closed Trade** above).
- Entering a trade opens a position, and exiting a position closes the trade. A sentence may use both words when it refers to both. Do not use one in place of the other: a button that opens a holding says "position", not "trade".
- The shortcut legend's "New trade" (`n`) becomes "New position" under this rule (ST-11).

### Strategy-rule references

**Decision (Product Owner, 2026-12-10; recorded by ST-04, EPIC-01, v9.19, BLG-UX-14):** visible text uses plain words, not strategy-rule section numbers. A reference such as "§7.2" may appear only in a tooltip (a `title` attribute, a hover or focus tooltip), where it helps a reader find the rule without cluttering the page.

- Applies to every string a user can see: page copy, labels, helper text, captions, empty and error states, and backend messages the UI shows (an error `detail`, a 409 message).
- Allowed: tooltip text (the Positions lifecycle badge tips, the Risk table's grace "not enforced" title, the stop details tooltip); internal values never shown or stored as text (the `SECTION_8_*` exit-category keys, which map to `stop_loss`, `risk_off` and `manual`); code comments; API-only messages that no screen triggers (the `stop_price` 400, the Settings fixed-field 400); `strategy_rules.md` itself and the specs.
- Stored exit-reason values (`Stop Loss Hit`, `Manual Exit` and the rest) contain no §, so nothing is migrated.
- Checked by `src/uiCopyRuleReferences.test.js` (front end) and `tests/test_ui_rule_references_backend.py` (the backend messages swept in ST-04).
- Where a reference used to explain a rule, the plain words now carry it, and a message that rejects an action says what to do next (for example the no-valid-stop caption and 400: "Check the entry price; if it is right, the strategy has no stop for this trade, so skip it.").

---

## Consolidation Notes

*Added ST-41, EPIC-05, v9.1, BLG-SPEC-126.*

This glossary predates most of this system's shipped features (v1.1, 2026-03-08) — a large span of terminology introduced since then had never been reviewed against it. This pass added the 3 terms the backlog item's own problem statement explicitly named as inconsistently-defined (**Drift Score**, **Compliance Score** — genuinely missing; **Grace Period** was already present, confirmed) plus 2 more heavily-used, genuinely-missing terms found while cross-referencing this cycle's own spec work (**R-Target**, **Setup Thesis**, **Concentration**). This is not an exhaustive audit of every term shipped since v1.1 — that would be a substantially larger effort than this `M`-sized story budgets for. No inconsistency was found between the 5 added terms' usage across specs (each cross-references a single, unambiguous canonical source); this pass's scope was closing genuine terminology *gaps*, not resolving *conflicts* (none were found this pass).
