**Owner:** Head of UX & Design
**Class:** Design Decision Record
**Status:** Approved
**Cycle:** 2026-12-17__release-v9.20
**Stories:** ST-03 (BLG-FE-350) — EPIC-01

# Decision Record — Chart Text Alternatives and "Show data"

## 1. Scope of this record

Every Recharts chart renders as an unnamed `<svg role="application">` (WCAG 1.1.1 failure). This record sets the naming rule, the summary wording and the "Show data" control.

Spec impact: `pages/performance.md` v1.6 → v1.7, `pages/risk_dashboard.md` v0.1.16 → v0.1.17, `pages/settings.md` v1.13 → v1.14, `pages/strategy_benchmark.md` v0.13 → v0.14 (§Chart Text Alternatives on each). The rule itself goes into `design_system.md` §Accessibility in-story (slice AC 2; outside this gate's write scope).

## 2. Product Owner decision, 2026-12-17

**A collapsed "Show data" toggle under the chart** (the user, in session). Nothing changes visually until it is used.

**Head of UX & Design simplification:** every chart gets the toggle, not only those whose values are missing from the page as text. That removes a per-chart judgement that would need re-checking each time a page changes, and the shared component makes it cheap.

## 3. The rule (for `design_system.md` §Accessibility)

1. **Name.** Every chart has a short accessible name: the card's visible title ("Portfolio growth"). Pass it as the chart's `title`, or label the chart's wrapper with `aria-labelledby` pointing at the visible card title. A visible title is preferred to a hidden one.
2. **Summary.** Every chart has a one-sentence description (`desc`, or a visible line linked by `aria-describedby`) that states what is plotted, the range, and the headline figure, computed from the same data the chart draws:
   - Pattern: "{What} from {start} to {end}: {headline}."
   - Example (Portfolio growth): "Portfolio value from 2 Jan 2026 to 17 Dec 2026: £10,000 to £12,340, a high of £12,910 on 3 Dec."
   - Example (Win rate by month): "Win rate by month for 12 months: highest 80% in March, lowest 20% in October."
   - Plain words, no "chart showing", no colour names, figures formatted as the tooltip formats them.
   - **Empty or loading:** charts that render nothing do not need a description; the existing empty-state text is the alternative.
3. **Show data.** Under every chart, right-aligned: a `text-xs` ghost button "Show data" (`aria-expanded`, `aria-controls`), which toggles to "Hide data". It reveals a compact table:
   - One column for the x value and one per plotted series, headed as the legend or axis names them; one row per data point, in the chart's order.
   - Values formatted as the tooltip formats them (currency, %, R, dates).
   - `max-h-64 overflow-auto` with a sticky header, so a long series does not push the page; the table is inside a `role="region"` with `aria-label="{chart name} data"` and `tabIndex={0}` so it can scroll by keyboard.
   - Default collapsed. The open/closed state is not remembered between visits.
4. Recharts' keyboard `accessibilityLayer` stays on.

## 4. Charts in scope (count check)

The slice note counts 18 files under `src/` that import a Recharts chart component. The rendered charts are 12, in 9 files (`grep -rnoE "<(LineChart|BarChart|AreaChart|ComposedChart|ScatterChart)" src`); `src/components/ui/chart.js` is a wrapper with no rendered chart.

| Page | Chart | File |
|------|-------|------|
| Performance | Portfolio growth | `reports/PortfolioGrowthChart.js:82` |
| Performance | Underwater equity curve | `analytics/UnderwaterChart.js:232` |
| Performance | Time-based analysis (4 charts) | `analytics/TimeBasedCharts.js:23, 56, 74, 99` |
| Performance | R-multiple analysis | `analytics/RMultipleAnalysis.js:181` |
| Performance | R-multiple distribution | `analytics/RMultipleDistribution.js:87` |
| Performance | Win rate by month | `analytics/WinRateByMonth.js:72` |
| Risk Dashboard | Sector & regime exposure trend | `risk/SectorRegimeTrend.js:104` |
| Settings | AI spend trend | `charts/AiSpendTrendChart.js:47` |
| Strategy Benchmark | Benchmark bar chart | `pages/StrategyBenchmark.js:679` |

The Monthly heatmap (`MonthlyHeatmap.js`) is an HTML grid with text in each cell, not an SVG chart; it is out of scope.

## 5. Pre-approval checks (design gate STEP 2.2)

- **Data sources:** no new field. Each summary and table is computed from the props the chart already receives.
- **Writers:** "no chart passes `title`, `desc` or `aria-label`" holds (grep of the 9 files).
- **Worked examples:** the summary for a series with 0 points (no description; empty state), 1 point ("… on {date}: {value}."), and a normal series. One surface per chart.
- **Dependent states:** chart × loading / empty / error / ready (description and toggle only when ready); toggle × open / closed.
- **Callers:** the 9 files above, each covered; the shared `ChartDataTable` and toggle are new.

## 6. Approval

Head of UX & Design: approved, 2026-12-17 (agent-mediated, Design Gate Engine). Product Owner: approved, 2026-12-17 (the user, in session), including the §2 decision.
