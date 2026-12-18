/**
 * Chart text alternatives — ST-03 (EPIC-01, v9.20, BLG-FE-350)
 *
 * Every chart has a name (SVG <title>), a one-sentence summary (SVG <desc>)
 * and a "Show data" table (design_system.md §Accessibility, Chart text
 * alternatives; decision record
 * docs/design/2026-12-17__release-v9.20/chart-text-alternatives §3).
 *
 *   SC-CTA-01  Performance summary and analytics: every rendered chart has a
 *              non-empty name and summary, and its own Show data toggle
 *   SC-CTA-02  Show data: collapsed by default; opens a labelled, focusable,
 *              scrolling region with one row per point; closes again
 *   SC-CTA-03  Time-Based Analysis: each tab's chart is named for its tab
 *   SC-CTA-04  Risk Dashboard: sector trend summary and table (regimes as words)
 *   SC-CTA-05  Settings: AI spend summary, exact sentence and table values
 *   SC-CTA-06  Backtest results: candidate and live distributions summarised
 *   SC-CTA-07  A chart that renders nothing gets no toggle (R-Multiple Distribution, no buckets)
 *
 * Expected sentences are built by hand from the fixtures, not copied from the
 * page. Performance fixtures use dates relative to today, so SC-CTA-01/02
 * assert the sentence pattern rather than fixed dates.
 *
 * ROUTING NOTE: App uses HashRouter. ALL navigation must use page.goto('/#/…').
 */

'use strict';

const { test, expect } = require('./fixtures/api-status-guard');
const routed = require('./fixtures/routed-pages-populated');
const { JOURNEY_PAGES } = require('./fixtures/wcag22-journeys');

const API = 'http://localhost:8000';
const json = (body) => ({ status: 200, contentType: 'application/json', body: JSON.stringify(body) });

const journeyPage = (name) => {
  const row = JOURNEY_PAGES.find((r) => r[1] === name);
  return { route: row[2], mock: row[3], ready: row[4] };
};

async function openJourneyPage(page, name) {
  const { route, mock, ready } = journeyPage(name);
  await mock(page);
  await page.goto(route);
  await ready(page);
}

/** Name and summary of every rendered chart surface, in page order. */
async function chartTexts(page) {
  await expect(page.locator('svg.recharts-surface').first()).toBeVisible({ timeout: 15000 });
  return page.locator('svg.recharts-surface').evaluateAll((svgs) =>
    svgs
      .filter((s) => !s.closest('.recharts-legend-wrapper'))
      .map((s) => ({
        title: (s.querySelector(':scope > title')?.textContent || '').trim(),
        desc: (s.querySelector(':scope > desc')?.textContent || '').trim(),
      })));
}

const toggle = (page, testId) => page.getByTestId(`${testId}-toggle`);
const table = (page, testId) => page.getByTestId(`${testId}-table`);

async function openData(page, testId) {
  const button = toggle(page, testId);
  await button.scrollIntoViewIfNeeded();
  await button.click();
  await expect(button).toHaveAttribute('aria-expanded', 'true');
  return table(page, testId);
}

test.describe('Chart text alternatives (ST-03)', () => {
  test('SC-CTA-01: every chart on Performance summary and analytics has a name and a summary', async ({ page }) => {
    for (const name of ['Performance summary', 'Performance analytics']) {
      await openJourneyPage(page, name);
      const charts = await chartTexts(page);
      expect(charts.length, `${name}: charts found`).toBeGreaterThanOrEqual(3);
      for (const c of charts) {
        expect(c.title, `${name}: a chart has no name`).not.toBe('');
        expect(c.desc, `${name}: "${c.title}" has no summary`).not.toBe('');
        expect(c.desc, `${name}: "${c.title}" summary is one sentence`).toMatch(/^[A-Z][^]*\.$/);
        expect(c.desc).not.toMatch(/NaN|undefined|chart showing/i);
      }
      expect(charts.map((c) => c.title)).toEqual(expect.arrayContaining(['Portfolio Growth', 'Underwater Equity Curve']));
      const growth = charts.find((c) => c.title === 'Portfolio Growth');
      expect(growth.desc).toMatch(/^Cumulative P&L from \d{1,2} \w{3} \d{4} to \d{1,2} \w{3} \d{4}: .+ to .+, a high of .+ on \d{1,2} \w{3} \d{4}\.$/);
      const underwater = charts.find((c) => c.title === 'Underwater Equity Curve');
      expect(underwater.desc).toMatch(/^Drawdown below peak equity from .+ to .+: .+%, a low of .+% on .+\.$/);
      // One Show data toggle per chart (the four Time-Based charts share one tab panel; one is mounted).
      await expect(page.getByRole('button', { name: 'Show data' })).toHaveCount(charts.length);
    }
  });

  test('SC-CTA-02: Show data opens a labelled, scrollable table and closes again', async ({ page }) => {
    await openJourneyPage(page, 'Performance summary');
    const button = toggle(page, 'portfolio-growth-data');
    await expect(button).toHaveText('Show data');
    await expect(button).toHaveAttribute('aria-expanded', 'false');
    await expect(table(page, 'portfolio-growth-data')).toHaveCount(0);

    const region = await openData(page, 'portfolio-growth-data');
    await expect(button).toHaveText('Hide data');
    await expect(region).toHaveAttribute('role', 'region');
    await expect(region).toHaveAttribute('aria-label', 'Portfolio Growth data');
    await expect(region).toHaveAttribute('tabindex', '0');
    await expect(region).toHaveAttribute('id', (await button.getAttribute('aria-controls')) || 'missing');
    await expect(region).toHaveCSS('overflow-y', 'auto');
    await expect(region.locator('thead th')).toHaveText(['Date', 'Cumulative P&L']);
    await expect(region.locator('thead')).toHaveCSS('position', 'sticky');
    expect(await region.locator('tbody tr').count()).toBeGreaterThan(1);
    // Row header holds the x value; money is formatted as the tooltip formats it.
    await expect(region.locator('tbody tr').first().locator('th[scope="row"]')).toHaveText(/^\d{1,2} \w{3} \d{4}$/);
    await expect(region.locator('tbody tr').last().locator('td')).toHaveText(/^[+−]?£[\d,]+\.\d{2}$/);

    // The region takes keyboard focus so it can scroll.
    await button.focus();
    await page.keyboard.press('Tab');
    await expect(region).toBeFocused();

    await button.click();
    await expect(button).toHaveText('Show data');
    await expect(button).toHaveAttribute('aria-expanded', 'false');
    await expect(table(page, 'portfolio-growth-data')).toHaveCount(0);
  });

  test('SC-CTA-03: each Time-Based Analysis tab names its own chart', async ({ page }) => {
    await openJourneyPage(page, 'Performance analytics');
    const card = page.locator('div.rounded-2xl').filter({ has: page.getByRole('heading', { name: 'Time-Based Analysis' }) });
    for (const [tab, testId] of [['Day of Week', 'time-day-data'], ['Monthly', 'time-month-data'], ['Holding Period', 'time-holding-data'], ['Entry Analysis', 'time-entry-data']]) {
      await card.getByRole('tab', { name: tab }).click();
      const svg = card.locator('[role="tabpanel"][data-state="active"] svg.recharts-surface').first();
      await expect(svg.locator(':scope > title')).toHaveText(`Time-Based Analysis: ${tab}`);
      await expect(svg.locator(':scope > desc')).not.toHaveText('');
      const region = await openData(page, testId);
      await expect(region).toHaveAttribute('aria-label', `Time-Based Analysis: ${tab} data`);
      expect(await region.locator('tbody tr').count()).toBeGreaterThan(0);
    }
    // Win Rate by Month: the Trades column holds each month's count (the
    // caller sends `trades`, not `tradeCount`; found at the ST-03 review).
    const winRate = await openData(page, 'win-rate-by-month-data');
    await expect(winRate.locator('thead th')).toHaveText(['Month', 'Win rate', 'Trades']);
    const counts = await winRate.locator('tbody tr td:nth-of-type(2)').allTextContents();
    expect(counts.length).toBeGreaterThan(0);
    for (const c of counts) expect(c).toMatch(/^[1-9]\d*$/);
  });

  test('SC-CTA-04: Risk Dashboard sector trend summary and table', async ({ page }) => {
    await routed.mockRiskDashboard(page);
    await page.route(`${API}/portfolio/sector-regime-trend*`, (r) => r.fulfill(json({
      status: 'ok',
      data: {
        insufficient_history: false,
        weeks: [
          { week_start: '2026-06-01', sectors: [{ sector_name: 'Technology', exposure_pct: 42.5 }, { sector_name: 'Financials', exposure_pct: 57.5 }], regime_us: true, regime_uk: null },
          { week_start: '2026-06-08', sectors: [{ sector_name: 'Technology', exposure_pct: 60 }, { sector_name: 'Financials', exposure_pct: 40 }], regime_us: false, regime_uk: true },
        ],
      },
    })));
    await page.goto('/#/RiskDashboard');
    const svg = page.locator('svg.recharts-surface').filter({ has: page.locator(':scope > title', { hasText: 'Sector & Regime Exposure Trend' }) });
    await expect(svg.locator(':scope > desc')).toHaveText(
      'Sector exposure by week from 2026-06-01 to 2026-06-08: largest sector in the latest week Technology at 60.0%.', { timeout: 15000 });
    const region = await openData(page, 'sector-regime-trend-data');
    await expect(region.locator('thead th')).toHaveText(['Week of', 'Technology', 'Financials', 'US regime', 'UK regime']);
    await expect(region.locator('tbody tr').nth(0).locator('th, td')).toHaveText(['2026-06-01', '42.5%', '57.5%', 'risk-on', 'unknown (index data unavailable)']);
    await expect(region.locator('tbody tr').nth(1).locator('th, td')).toHaveText(['2026-06-08', '60.0%', '40.0%', 'risk-off', 'risk-on']);
  });

  test('SC-CTA-05: Settings AI spend summary and table', async ({ page }) => {
    await routed.mockAiSpendTrend(page);
    await page.goto('/#/Settings');
    const chart = page.getByTestId('ai-spend-trend-chart');
    await expect(chart.locator('svg.recharts-surface > title')).toHaveText('Spend by release cycle', { timeout: 15000 });
    await expect(chart.locator('svg.recharts-surface > desc')).toHaveText(
      'AI spend by release cycle for 6 release cycles: highest $6.20 in v7.7, lowest $1.45 in v7.8.');
    const region = await openData(page, 'ai-spend-trend-data');
    await expect(region).toHaveAttribute('aria-label', 'Spend by release cycle data');
    await expect(region.locator('tbody th[scope="row"]')).toHaveText(['v7.3', 'v7.4', 'v7.5', 'v7.6', 'v7.7', 'v7.8']);
    await expect(region.locator('tbody td')).toHaveText(['$4.12', '$2.87', '$5.03', '$3.91', '$6.20', '$1.45']);
  });

  test('SC-CTA-06: backtest results summarise both distributions', async ({ page }) => {
    const buckets = (counts) => ['< -3R', '-3R to -2R', '-2R to -1R', '-1R to 0R', '0R to 1R', '1R to 2R', '2R to 3R', '> 3R']
      .map((label, i) => ({ label, count: counts[i] }));
    await page.route(/\/strategy\/benchmark\/open-positions/, (r) => r.fulfill(json({ open_positions: [], summary: { count: 0, total_unrealized_pnl_gbp: null } })));
    await page.route(/\/strategy\/benchmark\/summary/, (r) => r.fulfill(json({ backtest_stats: {}, yearly_breakdown: [] })));
    await page.route(/\/strategy\/benchmark\/trades/, (r) => r.fulfill(json({ backtest_trades: [], actual_trades: [] })));
    await page.route(new RegExp(`${API}/strategy/backtest-rule-change/run`), (r) => r.fulfill(json({
      status: 'ok',
      data: {
        id: 'run-cta', created_at: '2026-08-18T10:00:00Z', initiated_by: null, rule_diff_summary: 'min_hold_days: 10 -> 15',
        candidate_params: {}, live_params: {}, universe_tickers: ['AAPL'], universe_start_date: '2022-08-18', universe_end_date: '2026-08-18',
        candidate_result: { trade_count: 34, win_rate_pct: 58.82, max_drawdown_pct: -14.21, median_r: 0.42, r_multiple_buckets: buckets([0, 1, 3, 8, 10, 7, 3, 2]) },
        live_result: { trade_count: 31, win_rate_pct: 54.84, max_drawdown_pct: -15.03, median_r: 0.35, r_multiple_buckets: buckets([1, 2, 4, 6, 5, 7, 4, 2]) },
      },
    })));
    await page.goto('/#/Performance?section=strategy-vs-backtest');
    await page.getByTestId('benchmark-tab-backtest-rule-change').click();
    await page.getByTestId('backtest-input-min_hold_days').fill('15');
    await page.getByTestId('backtest-run-btn').click();
    await expect(page.getByTestId('backtest-results-loaded')).toBeVisible({ timeout: 5000 });

    const svg = page.getByTestId('backtest-results-loaded').locator('svg.recharts-surface')
      .filter({ has: page.locator(':scope > title', { hasText: 'R-multiple distribution, candidate vs live' }) });
    await expect(svg.locator(':scope > title')).toHaveText('R-multiple distribution, candidate vs live');
    await expect(svg.locator(':scope > desc')).toHaveText(
      'Candidate R-multiple distribution for 34 trades across 8 ranges: most in 0R to 1R (10). '
      + 'Live R-multiple distribution for 31 trades across 8 ranges: most in 1R to 2R (7).');
    const region = await openData(page, 'backtest-rmultiple-data');
    await expect(region.locator('thead th')).toHaveText(['R range', 'Candidate', 'Live']);
    await expect(region.locator('tbody tr')).toHaveCount(8);
    await expect(region.locator('tbody tr').nth(4).locator('th, td')).toHaveText(['0R to 1R', '10', '5']);
  });

  test('SC-CTA-07: a chart that renders nothing has no Show data toggle', async ({ page }) => {
    // The analytics fixture returns no R-multiple buckets, so that card shows
    // its empty-state text (the alternative) and no chart and no toggle.
    await openJourneyPage(page, 'Performance analytics');
    await expect(page.getByText('Not enough closed trades for R-multiple distribution.')).toBeVisible({ timeout: 15000 });
    await expect(toggle(page, 'r-multiple-distribution-data')).toHaveCount(0);
    await expect(page.locator('svg.recharts-surface > title', { hasText: 'R-Multiple Distribution' })).toHaveCount(0);
    // The page's other charts still have theirs.
    await expect(toggle(page, 'underwater-data')).toHaveCount(1);
  });
});
