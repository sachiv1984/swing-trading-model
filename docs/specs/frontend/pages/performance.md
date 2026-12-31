**Owner:** Frontend Specifications & UX Documentation Owner
**Class:** Canonical Specification (Class 1)
**Status:** Built (`BLG-FE-259`, ST-06, v9.17)
**Version:** 1.8
**Last Updated:** 2026-12-31 (v9.23 design gate — portfolio value chart; no-history wording; one empty block; heading levels; period-independent compliance section; 7-date window); prior — 2026-12-17 (v9.20 design gate — ST-01 keyboard sorting (trade report table, Tag Performance); ST-03 chart text alternatives; ST-04 320 px reflow rows); prior — 2026-12-11 (ST-18, EPIC-02, v9.19, BLG-FEAT-102 build — §5.1a US price and currency group built; shown only past the analytics minimum); prior history retained — see prior entries in version control
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md
**Design Source:** docs/design/2026-11-11__release-v9.17/performance-page-brief/decision_record.md §2
**Builds on:** `reports.md` v0.26, `analytics.md` v2.3, `navigation.md` v2.3, `glossary.md` v1.4, `docs/specs/metrics_definitions.md` v1.35.0, the shared `SectionIndex` (`long-page-section-index` decision record §2; `trade_plan.md` §5g)
**Built by:** `BLG-FE-259` (ST-06, EPIC-02, v9.17): `src/pages/Performance.js`, `src/components/performance/` (`ReportViews.js`, `AnalyticsSection.js`, `Last30DaysCompliance.js`), `src/lib/performanceMetrics.js`

---

# Frontend Specification — Performance

## 1. Purpose

Results are split across two Review pages today:

- **Reports** (`Reports.js`, `/Reports`): a Performance tab (period headline cards, portfolio growth chart, performance summary, trade breakdown), plus Tax Year P&L, Monthly P&L and Reconciliation tabs.
- **Analytics** (`PerformanceAnalytics.js`, `/PerformanceAnalytics`): 21 components on one long scroll, from executive cards to compliance.

Several KPIs appear on both, and some are computed differently (§5). This spec merges them into one **Performance** page with four sections, gives each KPI one home, and reads each headline KPI from its canonical source. It does not change report generation, tax-year boundaries, exports or any server calculation (brief §2.8). Each moved component keeps its existing spec for content and states (`reports.md`, `analytics.md`) except where this spec says otherwise.

## 2. Route, Label and Placement

- **Route:** `/Performance`. **Label:** "Performance" everywhere — sidebar, page heading, palette and tab title `Performance · Momentum Trading Assistant` — from `src/lib/pageLabels.js` (`PAGE_LABELS.Performance`).
- **Placement:** Review area, in the slot Analytics holds today (`navigation.md` §Page Placement, position 2). The Reports and Analytics entries are removed.
- The same story updates: `navigation.md` (§Page Placement, §Onward Links, "Later merges" note), `glossary.md` §UI Labels (one "Performance" row; "Reports" and "Analytics" rows to legacy), `pageLabels.js` (`PAGE_LABELS`, `PALETTE_PAGE_KEYS`), every in-app link to the old routes (§7), and `reports.md` / `analytics.md` (a "Superseded by `performance.md`" header, brief §4).

## 3. Layout

```
Performance                                               (h1)
How your closed trades performed, with tax-year reports and rule compliance.
[ Period: Last Month ▾ ]  [ Export ]  [ Export PDF ]      ← header actions
Metrics staleness indicator
┌ content ─────────────────────────────────┐ ┌ On this page ┐
│ Summary                                   │ │ Summary      │
│ Reports  [Tax year | Monthly | Reconcil.] │ │ Reports      │
│ Analytics                                 │ │ Analytics    │
│ Compliance                                │ │ Compliance   │
│ Strategy vs backtest  (v1.3)              │ │ Strategy vs  │
│                                           │ │  backtest    │
└───────────────────────────────────────────┘ └──────────────┘
```

- **Section index:** the shared `SectionIndex` with ids `summary`, `reports`, `analytics`, `compliance`, `strategy-vs-backtest` (v1.3, ST-08), in that order. Same behaviour as `trade_plan.md` §5g (instant jump, focus to the section `<h2>`, `?section=` by replace, honoured on load once the page's data is ready, `aria-current`). Each section is a `<section>` with a visible `<h2>`: "Summary", "Reports", "Analytics", "Compliance", "Strategy vs backtest". These five are the only `<h2>`s in the page body; headings inside a section are `<h3>`. A Ctrl, Cmd, Shift or middle click on an index link behaves as on any link *(v1.8, ST-19, BLG-FE-302)*.
- **Period selector** (header): one selector, the Analytics options and keys (`last_7_days`, `last_month` default, `last_quarter`, `last_year`, `ytd`, `all_time`), held in `?period=` (replace). It drives Summary and Analytics, and *(v1.8, ST-21, BLG-FE-299; Product Owner decision 2026-12-31)* the Discipline & Compliance section ignores it: that section covers all closed trades, says so under its heading ("All closed trades. The period above doesn't change these figures."), and is not refetched on a period change. `last_7_days` covers exactly 7 dates, `exit_date > today − 7` in UTC *(v1.8, ST-32, BLG-BE-238)*. The Reports section keeps its own tax-year and month selectors and ignores it.
- **Exports** (header): Reports' **Export** (the existing `ExportModal`, period-filtered) and Analytics' **Export PDF** (the existing print report). *(v1.4, ST-05: the print report's section headings "Executive Summary" and "Key Insights" become "Summary" and "What stands out"; the in-app Key Insights card is unchanged. ST-01: the `ExportModal` header reads "Momentum Trading Assistant — Performance Report".)*
- **Reports sub-views:** inside the Reports section, a tablist **Tax year · Monthly · Reconciliation** (the existing three tabs, unchanged content), held in `?report=tax-year|monthly|reconciliation` (replace; default `tax-year`). The tablist scrolls sideways inside itself at narrow widths (§9).
- **Markup:** new markup (page shell, section headings, the period bar, the Reports tablist) uses the `app-*` tokens (`design_system.md` §Semantic Colour Tokens, brief §2.10). Moved components keep their markup; ST-08 sweeps them.

## 4. Sections and What Lands Where

| Section (`id`) | Content, in order | From |
|----------------|-------------------|------|
| **Summary** (`summary`) | Headline cards: Total P&L (with W/L split subtitle on Win Rate), Win Rate, Total Trades (with "N still open"), Profit Factor, Expectancy. Then *(v1.8, ST-18)* the Portfolio value chart (§4.2). Then the closed-trades chart, titled "Closed-trade profit over time" *(v1.8; was "Portfolio Growth")*. Then Key Insights. | Reports Performance tab cards (Total P&L, Win Rate, Profit Factor, Total Trades) and chart; Analytics Expectancy card (moved here) and Key Insights |
| **Reports** (`reports`) | Tax year (summary bar, trades table, Unrealised P&L card, SI-02 Gate Status, restated-months notice), Monthly (Monthly Realised P&L table, AI monthly narrative, Exit Condition Breakdown, monthly CSV export), Reconciliation | Reports tabs, unchanged except: the Monthly view's **Strategy Compliance** block moves to Compliance (§5 one-home rule) |
| **Analytics** (`analytics`) | Risk cards: Sharpe Ratio, Max Drawdown, Recovery Factor, Time Underwater. Advanced metrics: Risk/Reward Ratio, Win Streak, Loss Streak, Avg Hold (Winners), Avg Hold (Losers), Trade Frequency, Capital Efficiency. Then Performance Summary (Gross Profit, Gross Loss, Average Win, Average Loss, Total Fees, Net P&L), Monthly Performance Heatmap, Underwater Equity Curve, Market Comparison, Performance by Exit Reason, Time-Based Analysis, R-Multiple Analysis, R-Multiple Distribution, Win Rate by Month, Top Performers, Best / Worst Trades, Consistency Metrics, Trade Plan Tag Filter, Performance by Strategy Tag, Cohort Analysis, Market Correlation | Analytics §1 (less Profit Factor and Expectancy), §3 (less Profit Factor), §4–§16, §18; Reports Performance Summary (less Best Trade / Worst Trade) |
| **Compliance** (`compliance`) | Discipline & Compliance, Arc 5 Signal Compliance (keeps its `id="strategy-compliance"` anchor), **Last 30 days** (Validation Pass Rate, Override Count, Red Flag Events — the Reports Monthly "Strategy Compliance" block, moved, without Most Frequent Breach), Trade Plan Completion Rate | Analytics §17, §19, §21; Reports Monthly `compliance_summary` (`reports_endpoints.md`), read from the current tax year's monthly report |

**Removed as duplicates:** Reports' **Trade Breakdown** card (its "By Market" and "By Exit Reason" counts are shown by Market Comparison and Performance by Exit Reason); the Best Trade / Worst Trade rows of Performance Summary (Best / Worst Trades lists them with detail); Profit Factor in Analytics §1 and §3; Expectancy in Analytics §1 (moved to Summary).

### 4.1 Strategy vs Backtest Section (v1.3 — ST-08, BLG-FE-323)

**Design source:** `docs/design/2026-11-18__release-v9.18/navigation-phase4-moves/decision_record.md` §2

The whole Strategy Benchmark page body moves here unchanged (`strategy_benchmark.md` remains the content spec): the filter bar, the Benchmark / Version Comparison / Backtest Rule Change tabs, and their panels and states. Three changes inside a section:

- The filter bar sits at the top of the section and is **not sticky**.
- The Benchmark tab's own section index (`strategy_benchmark.md` §3a) is retired; its panels become `<h3>` headings under this section's `<h2>`. This page's index is the only index.
- The old page header is dropped. Its description becomes a one-line intro under the `<h2>`, and any header actions move to the section's tab row.

The section ignores the page's period selector (it has its own filters), and it is shown even when the period has no closed trades (§6): it has its own "No import data" empty state.

| ID | Behaviour | Test |
|----|-----------|------|
| PF-20 | The index lists five sections; "Strategy vs backtest" jumps to its `<h2>`; `?section=strategy-vs-backtest` opens there | Playwright |
| PF-21 | `/StrategyBenchmark` → `/Performance?section=strategy-vs-backtest` (replace; other params kept) | Playwright |
| PF-22 | The section's filter bar is not sticky, and the section renders no second section index | Playwright |

### 4.2 Portfolio Value Chart

*Added v1.8 (ST-18, BLG-FE-381). Design source: `docs/design/2026-12-31__release-v9.23/portfolio-history/decision_record.md` §2.*

- **Data:** `total_value` by date from `GET /portfolio/history`, and deposits and withdrawals from `GET /cash/transactions`, both for the page's period. It does not depend on trades.
- **Line:** one point per stored snapshot on a true date axis. Snapshots up to 4 calendar days apart are joined; a longer gap breaks the line. A missing day is never drawn as zero, and nothing is extended past the last snapshot.
- **Cash:** a dashed vertical line on the transaction's own date, labelled "Deposit" or "Withdrawal", with the amount in the tooltip and data table. Several of one type on one day are added up.
- **Text alternatives** (§Chart Text Alternatives): name "Portfolio value"; summary "Portfolio value from {start} to {end}: {first} to {last}. Deposits {£x}, withdrawals {£y}." (last sentence left out when both are zero); data table Date, Portfolio value, Cash in or out, with "—" for a cash date that has no snapshot.
- **States:** none: "No portfolio snapshots in this period."; one: "One snapshot so far: {£x} on {date}. The chart starts with the second."; failure: error line with Retry; cash request failed: the chart, with "Deposits and withdrawals couldn't be loaded."
- **§13:** display only.

## 5. One Home per KPI

**Scope rule:** a KPI over the page period (the header selector) has exactly one home. The same KPI over a narrower, labelled scope — one tax year, one month, one market, one exit reason, one tag, one cohort — is a different figure and stays with its breakdown. *(Approved by the Head of UX & Design, 2026-11-16.)*

### 5.1 Period-level KPIs

| KPI | Home | Removed from | Canonical definition | Source on the Performance page |
|-----|------|--------------|----------------------|--------------------------------|
| Total P&L | Summary | — | `metrics_definitions.md` §Realized / Unrealized P&L Split (realised) | `GET /analytics/metrics` `summary.total_pnl` |
| Win Rate | Summary | — | §Win Rate | `summary.win_rate` |
| Total Trades | Summary | — | §Win Rate (denominator) | `summary.total_trades` |
| Profit Factor | Summary | Analytics §1, §3 | §Profit Factor | `executive_metrics.profit_factor` |
| Expectancy | Summary | Analytics §1 | §Expectancy | `executive_metrics.expectancy` |
| Sharpe Ratio | Analytics | — | §Sharpe Ratio (incl. Lookback Window) | `executive_metrics.sharpe_ratio`; shown as "N/A" when `sharpe_method` is `insufficient_data` (the server then sends 0.0) |
| Max Drawdown | Analytics | — | §Max Drawdown | `executive_metrics.max_drawdown`; `null` with fewer than 2 snapshots in the period, shown as "Not enough history yet" *(v1.8, ST-17)* |
| Recovery Factor | Analytics | — | §Recovery Factor | `executive_metrics.recovery_factor`; `null` and wording as Max Drawdown *(v1.8)* |
| Time Underwater | Analytics | — | §Days Underwater | `advanced_metrics.days_underwater`, `portfolio_peak_equity` |
| Risk/Reward Ratio | Analytics | — | §Risk/Reward Ratio | `executive_metrics.risk_reward_ratio` |
| Win / Loss Streak | Analytics | — | §Win Streak / Loss Streak | `advanced_metrics.win_streak`, `loss_streak` |
| Avg Hold (Winners / Losers) | Analytics | — | §Average Holding Period (Winners vs Losers) | `advanced_metrics.avg_hold_winners`, `avg_hold_losers` |
| Trade Frequency | Analytics | — | §Trade Frequency | `advanced_metrics.trade_frequency` |
| Capital Efficiency | Analytics | — | §Capital Efficiency | `advanced_metrics.capital_efficiency` |
| Gross Profit, Gross Loss, Average Win, Average Loss, Total Fees, Net P&L | Analytics (Performance Summary) | — | §Profit Factor (gross terms), §Fee Drag (fees) | as today (`trades_for_charts` of the same response) |
| US price move, currency move, fees *(v1.4, ST-18)* | Analytics (Performance Summary, "US trades: price and currency") | — | `metrics_definitions.md` §Price and Currency Effect (written in ST-18) | `summary.us_price_effect_gbp`, `us_fx_effect_gbp`, `us_fees_gbp`, `us_split_trade_count`, `us_split_excluded_count` (new) |
| Best / Worst Trade | Analytics (Best / Worst Trades) | Reports Performance Summary | — (a trade record, not a metric) | as today |
| Consistency (months profitable, P&L volatility, win-rate consistency) | Analytics | — | §Consistency Metrics | `consistency_metrics.consecutive_profitable_months`, `current_streak`, `pnl_std_dev`, `win_rate_std_dev` (a top-level object, not inside `advanced_metrics`) |
| Override Rate, Red Flag Events/Week, Top Rule Breach, Trade Plan Adherence | Compliance (Arc 5 Signal Compliance) | Most Frequent Breach (Reports Monthly "Strategy Compliance") — a duplicate of Top Rule Breach | §Arc 5 Compliance Metrics | `GET /analytics/arc5-compliance` |
| Validation Pass Rate, Override Count, Red Flag Events (last 30 days) | Compliance (Last 30 days) | Reports Monthly (moved) | §Arc 5 Compliance Metrics (30-day counts; a different scope from the per-week and rate figures above) | `GET /reports/monthly-pnl` `compliance_summary` |
| Compliance metrics (§17) | Compliance | — | `metrics_definitions.md` v1.7.0 compliance set (analytics.md §17) | `GET /analytics/compliance-metrics` |
| Trade Plan Completion Rate | Compliance | — | analytics.md §21 | `GET /analytics/trade-plan-completion-rate` |

### 5.1a US Price and Currency Effect

*Added v1.4 (ST-18, BLG-FEAT-102).*

**Design source:** `docs/design/2026-12-10__release-v9.19/us-trade-fx-split/decision_record.md` §4.2. A narrower-scope figure (one market), so it stays with its breakdown, not in Summary.

- In the Analytics section's Performance Summary block, a line group **"US trades: price and currency"**: "Price move {±£x} · Currency move {±£y} · Fees {£z} · {n} US trades", `tabular-nums`, `data-testid="perf-us-fx-split"`.
- When `us_split_excluded_count > 0`: a muted second line, "{m} US trade(s) without an entry exchange rate are left out." When `us_split_trade_count = 0` but some are excluded, only that line renders.
- No US trades in the period: the group is not rendered.
- Same period filter as `summary.total_pnl` (exit date), so a boundary-date trade is in or out exactly as its Total P&L is.
- *(v1.6 build:)* The group sits at the foot of the Performance Summary card (`src/components/reports/PerformanceSummary.js` `UsFxSplit`), so like the rest of that card it renders only when the period has at least `min_required` closed trades; below that the Analytics section shows its "Not enough trades" state. The server still returns the `us_*` fields in both branches. The figures come from `GET /analytics/metrics` `summary` unchanged (`toSummary().usSplit`); the browser adds nothing. Dark theme uses a solid `slate-800` background so contrast can be checked over the card's gradient. Playwright SC-USFX-04–07.

### 5.2 KPIs the two pages compute differently today

The Analytics page computes its §1 and §3 metrics in the browser from `GET /trades` (`PerformanceAnalytics.js` `calculateMetrics()`), while Reports and `analytics.md` §1/§3 use the server's `GET /analytics/metrics`. `metrics_definitions.md` §Sharpe Ratio (Lookback Window) already records the browser Sharpe as non-canonical (per-trade returns, population variance, √252 scaling, no minimum sample). On the Performance page every KPI in §5.1 is read from the server response named in its row; the browser recomputation is removed.

| KPI | Analytics page today | Canonical (kept) | Effect a user may see |
|-----|----------------------|------------------|-----------------------|
| Sharpe Ratio | browser, per-trade `pnl_percent`, population SD × √252 | server, §Sharpe Ratio | value changes |
| Max Drawdown, Recovery Factor | browser, cumulative realised P&L in the order of the list as returned; percent shown positive | server, §Max Drawdown (portfolio snapshots; `percent` zero or negative) / §Recovery Factor | value and sign convention change; the card shows the server percent as returned |
| Expectancy, Profit Factor, Risk/Reward | browser, same formulas, browser period filter | server, same formulas, server period filter | changes only where the two period filters select different trades |
| Win/Loss Streak, Avg Hold, Trade Frequency, Capital Efficiency, Time Underwater, Consistency Metrics | browser (Consistency from the browser monthly grouping) | server `advanced_metrics` | may change |

The Analytics section's charts and tables also group the server's `trades_for_charts` from the same response, so they cover exactly the server's period window (the old page re-filtered `GET /trades` by calendar month in the browser). This is the brief §2.4 case ("the canonical one is kept"). It is not a recalculation of any server figure. *(Confirmed by the Metrics Definitions & Analytics Canonical Owner, 2026-11-16 — slice ST-06 AC 2.)*

## 6. States

- **Page loading:** the header and section index render at once; each section shows its own loading state.
- **Summary / Analytics, too few trades (v1.2, BLG-FE-300):** when the period has fewer than `min_trades_for_analytics` closed trades (server `summary.has_enough_data: false`; the minimum shown is `summary.min_required`), Summary still shows **Total P&L, Win Rate and Total Trades** from `summary` — a sum, a percentage and a count, which the server returns for every period (`analytics_endpoints.md` v2.5.2). Profit Factor, Expectancy, the closed-trades chart and Key Insights are replaced by the existing "Not enough trades" state (with "Enter Your First Position"), and *(v1.8, ST-22, BLG-FE-301)* Analytics shows one muted line instead of repeating the block: "Not enough trades for analytics in this period." with a "See Summary" link. The Portfolio value chart (§4.2) still shows. Reports and Compliance are unaffected. *Product Owner decision, 2026-11-16 (the user, in session), from the PR #2261 review: the old Reports Performance tab had no minimum, and a quiet month must still answer "how did I do?".*
- **No closed trades at all (zero in the period):** Summary shows the empty state and the Portfolio value chart *(v1.8)* — no cards, so no "0.0%" win rate is shown for a period with no trades; the Reports tabs show their existing empty states (`reports.md` §Empty State).
- **Empty-state wording (v1.2):** with zero trades the block keeps "Enter Your First Position". With 1 or more trades it says how many the period has and how many analytics needs, and suggests a longer period, with no button. Win Rate's subtitle counts wins, losses and break-even trades ("xW / yL / z even"), so it adds up to Total Trades.
- **Errors:** a failed request shows the existing error state inside its own section only; the other sections keep working. A component that already has its own error state (Arc 5, Discipline, Completion Rate, Cohort, Market Correlation) keeps it.

## 7. Redirects and Links

| Old route | New behaviour (replace navigation; Back does not loop) |
|-----------|--------------------------------------------------------|
| `/Reports` | `/Performance?section=reports` |
| `/PerformanceAnalytics` | `/Performance?section=analytics` |
| `/PerformanceAnalytics?section=strategy-compliance` | `/Performance?section=compliance` (the SI-05 digest link) |
| `/StrategyBenchmark` (v1.3, ST-08) | `/Performance?section=strategy-vs-backtest` |

Any other query string is kept (e.g. `period`). In-app links change in the same commit: Dashboard Signal Compliance card (`/PerformanceAnalytics` → `/Performance?section=compliance`), Strategy Benchmark onward link (→ `/Performance?section=analytics`, label "Performance"), the SI-05 digest compliance link (`backend/services/si05_digest_service.py`), and any `createPageUrl("Reports" | "PerformanceAnalytics")`. **Onward link:** the page header links to Trade History (Analytics' current onward link).

## 8. §13 Note

Display of existing deterministic metrics only, rearranged. No new AI call, score, rule or recommendation. The existing AI monthly narrative (Reports Monthly, `reports.md` §AI Summary, roster as today) moves with the Monthly view unchanged; Key Insights stay observational (`analytics.md` §2). §5.2 changes which existing server computation a KPI is read from, not any formula.

## 9. Phone Width

At 390 px the page has no page-level horizontal scroll. The section index is the sticky pill row below `lg`. The Reports tablist scrolls inside itself, and the Monthly Realised P&L table scrolls inside its card (`overflow-x-auto`), so the Avg P&L/Trade column can be scrolled into view. The Analytics Time-Based Analysis tab strip (Day of Week, Monthly, Holding Period, Entry Analysis) also scrolls inside itself; at 390 px it was 442 px wide on the old Analytics page. This meets `BLG-FE-237`'s AC (its 375 px checks are run at 375 px too); `groom backlog` can close it on ST-06's evidence.

## 10. Testable Acceptance Criteria

*For `BLG-FE-259`.*

| ID | Behaviour | Test |
|----|-----------|------|
| PF-01 | `/Performance` shows h1 "Performance", the four sections in order Summary, Reports, Analytics, Compliance, each with a visible h2; tab title `Performance · Momentum Trading Assistant` | Playwright |
| PF-02 | The section index lists the four sections; each link reaches its heading in one click and sets `?section=`; `?section=compliance` opens there | Playwright |
| PF-03 | `/Reports` → `/Performance?section=reports`, `/PerformanceAnalytics` → `?section=analytics`, `/PerformanceAnalytics?section=strategy-compliance` → `?section=compliance`; all replace navigations; other params kept | Playwright |
| PF-04 | Sidebar and palette show one "Performance" entry and no "Reports" or "Analytics" entry | Playwright (`sidebar-nav-groups`, `page-labels-single-source`) |
| PF-05 | Each §5.1 KPI label appears exactly once on the page in the populated state (one home) | Playwright: count of each label within `main` |
| PF-06 | Summary, Analytics and Compliance KPIs show the server values from `GET /analytics/metrics` (mocked with values a browser recomputation would not produce); no Sharpe or Expectancy is derived from `GET /trades` | Playwright with mocked responses |
| PF-07 | The period selector updates `?period=` and refetches `GET /analytics/metrics` with the new period and `GET /analytics/compliance-metrics`; the Reports section ignores it | Playwright request capture |
| PF-08 | Reports tablist Tax year / Monthly / Reconciliation, `?report=` by replace, each view as `reports.md` | Playwright (retargeted Reports scenarios) |
| PF-09 | Too few trades (1 or more): Summary shows Total P&L, Win Rate and Total Trades from `summary`, and "Not enough trades" in place of the statistical KPIs; Analytics shows "Not enough trades"; Reports and Compliance still render. Zero trades: Summary shows only the empty state | Playwright |
| PF-10 | A failed `GET /analytics/arc5-compliance` affects only Compliance | Playwright |
| PF-11 | At 390 px and 375 px no page-level horizontal scroll on every Reports view; the Monthly Avg P&L/Trade column scrolls into view inside its card | Playwright |
| PF-12 | Dashboard Signal Compliance card, Strategy Benchmark onward link and the SI-05 digest link point at the new routes | Playwright + pytest (digest) |
| PF-13 | Both exports still open/produce as today | Playwright (retargeted export scenarios) |
| PF-14 | Axe: no violation on the page shell, section index and Reports tablist, light and dark | Playwright + axe |

## Keyboard Sorting (v9.20 design gate)

**Design source:** `docs/design/2026-12-17__release-v9.20/keyboard-and-reflow/decision_record.md` §2 (approved 2026-12-17).

The trade report table (`ReportViews.js`) and Tag Performance (Count, Win rate, P&L) use the shared `SortableHeader`: a `<button type="button">` inside the `th` with `FOCUS_RING`, the existing sort icon (`aria-hidden`), and `aria-sort` on the active column only. Sort cycling is unchanged.

## 320 px Reflow (v9.20 design gate)

**Design source:** `docs/design/2026-12-17__release-v9.20/keyboard-and-reflow/decision_record.md` §4 (approved 2026-12-17).

- Tax year report buttons (Download PDF, CSV): `flex flex-wrap items-center gap-2`; they wrap below `sm`, order kept.
- Monthly heatmap legend: `flex flex-wrap items-center justify-center gap-x-4 gap-y-2`.
- Desktop layout unchanged.

## Chart Text Alternatives (v9.20 design gate)

**Design source:** `docs/design/2026-12-17__release-v9.20/chart-text-alternatives/decision_record.md` §3 (approved 2026-12-17). Rule recorded in `design_system.md` §Accessibility in-story.

Charts on this page: Portfolio value *(v1.8)*; Closed-trade profit over time *(v1.8; was Portfolio growth)*; Underwater equity curve; the four Time-based analysis charts; R-multiple analysis; R-multiple distribution; Win rate by month (the Monthly heatmap is an HTML grid with text in each cell, out of scope).

- **Name:** each chart's accessible name is its visible card title (`title`, or `aria-labelledby` on the wrapper).
- **Summary:** one sentence, "{What} from {start} to {end}: {headline}.", computed from the data the chart draws, formatted as the tooltip formats it. No description while the chart is loading, empty or in error; the existing state text is the alternative.
- **Show data:** under the chart, right-aligned, a `text-xs` ghost button "Show data" / "Hide data" (`aria-expanded`, `aria-controls`), collapsed by default and not remembered. It reveals a table: x value column plus one column per series, one row per point, `max-h-64 overflow-auto`, sticky header, in a `role="region"` labelled "{chart name} data" with `tabIndex={0}`.
- Recharts' keyboard `accessibilityLayer` stays on.

---

## 11. Change Log

| Version | Date | Change |
|---------|------|--------|
| 1.8 | 2026-12-31 | v9.23 design gate: portfolio value chart; no-history wording; one empty block; heading levels; period-independent compliance section; 7-date window. Design sources: `docs/design/2026-12-31__release-v9.23/portfolio-history/decision_record.md`, `docs/design/2026-12-31__release-v9.23/performance-page/decision_record.md`, `docs/design/2026-12-31__release-v9.23/review-figures/decision_record.md`. Approved by Head of UX & Design + Product Owner. |
| 1.7 | 2026-12-17 | v9.20 design gate — ST-01 (BLG-FE-345): §Keyboard Sorting. ST-03 (BLG-FE-350): §Chart Text Alternatives (collapsed "Show data", Product Owner decision 2026-12-17). ST-04 (BLG-FE-357): §320 px Reflow. Design sources: `docs/design/2026-12-17__release-v9.20/keyboard-and-reflow/decision_record.md`, `docs/design/2026-12-17__release-v9.20/chart-text-alternatives/decision_record.md`. Approved by Head of UX & Design + Product Owner. |
| 1.6 | 2026-12-11 | ST-18 (EPIC-02, v9.19, BLG-FEAT-102) build: §5.1a group built in the Performance Summary card; shown only past the analytics minimum (as the card is); figures straight from `summary.us_*`. |
| 1.5 | 2026-12-10 | ST-01 (EPIC-01, v9.19, BLG-UX-16): the tab title in §2 and PF-01 uses the product name "Momentum Trading Assistant" (Product Owner decision 2026-12-10; `navigation.md` v2.8 §Browser Tab Title). No behaviour change. |
| 1.4 | 2026-12-10 | v9.19 design gate. (ST-18, BLG-FEAT-102) §5.1 new row and §5.3 US Price and Currency Effect: a period group in the Analytics Performance Summary from `GET /analytics/metrics` `summary.us_*`. (ST-05, BLG-FE-310) the Export PDF headings become "Summary" and "What stands out". Design sources: `docs/design/2026-12-10__release-v9.19/us-trade-fx-split/decision_record.md` §4.2, `docs/design/2026-12-10__release-v9.19/plain-language-copy/decision_record.md` §3 row 11 |
| 1.3 | 2026-11-18 | v9.18 design gate. (ST-08, BLG-FE-323) new fifth section "Strategy vs backtest" (§4.1) holding the Strategy Benchmark page body; filter bar not sticky, its own section index retired; `/StrategyBenchmark` redirect (§7); PF-20–PF-22. Design source: `docs/design/2026-11-18__release-v9.18/navigation-phase4-moves/decision_record.md`. Head of UX & Design sign-off: 2026-11-18. Product Owner approved: 2026-11-18. Head of Specs Team confirmed. |
| 1.2 | 2026-11-16 | BLG-FE-300 (ST-06, EPIC-02, v9.17), Product Owner decision 2026-11-16 (the user, in session, after the agent-mediated PR #2261 review): §6 — with too few trades, Summary still shows Total P&L, Win Rate and Total Trades; only Profit Factor, Expectancy, the growth chart, Key Insights and Analytics wait for enough trades. Zero trades: Summary shows only the empty state. The empty state's wording depends on whether the period has any trades; Win Rate's subtitle counts break-even trades. PF-09 updated. The server now returns the real `win_rate` and `total_pnl` below the minimum (`analytics_endpoints.md` v2.5.2; they were 0.0, so the old Reports tab showed £0.00 and 0.0% in a quiet month). Summary cards now render in the §4 order. |
| 1.1 | 2026-11-16 | ST-06 build-time ruling (first-time-right check 7: the v1.0 premise that the Monthly "Strategy Compliance" block only duplicated Arc 5 was false — Arc 5 shows no Validation Pass Rate and no 30-day counts). Ruling by the user as Head of UX & Design / Metrics Definitions & Analytics Canonical Owner, 2026-11-16: move the block into Compliance as "Last 30 days" (Validation Pass Rate, Override Count, Red Flag Events) and drop Most Frequent Breach, whose one home is Arc 5's Top Rule Breach. §4 and §5.1 updated. |
| 1.0 | 2026-11-16 | Initial draft. ST-06 (EPIC-02, v9.17, BLG-FE-259) against the `performance-page-brief` §2 brief: route and label, four sections with the shared section index, one home per KPI with the scope rule, the browser-vs-server divergence list (§5.2), states, redirects incl. the SI-05 compliance link, §13 note, 390 px rule absorbing `BLG-FE-237`, ACs PF-01..PF-14. **Head of UX & Design approval: 2026-11-16** (the user, in session, acting in that role; approved as drafted, including the §5 scope rule). **Metrics Definitions & Analytics Canonical Owner KPI confirmation (§5): 2026-11-16** (the user, in session, acting in that role; every KPI keeps its canonical definition, read from its server source per §5.2). |
