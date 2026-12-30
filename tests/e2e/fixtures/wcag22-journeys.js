/**
 * Journey pages and states for the WCAG 2.2 AA journey checks
 * (v9.19 ST-12, BLG-QA-270): daily review, exit, signal to entry, weekly review.
 *
 * Payloads are copied from accessibility-axe-scan.spec.js (ST09_POSITIONS,
 * ST09_TRADES, mockSt09Populated, st01MockHeatmap), where they were built from
 * the writing services' response shapes and run green in CI, and from
 * routed-pages-populated.js. Each page's `ready` step waits for populated
 * content, so the checks never run against a loading or empty shell.
 */

'use strict';

const { expect } = require('./api-status-guard');
const routed = require('./routed-pages-populated');
const { limitStatusBody } = require('./limit-status');
const { mockAnalyticsMetrics } = require('./analytics-metrics');
const { ALL_TRADES, ANALYTICS_SETTINGS } = require('../mocks/analytics-mock-data');

const API = 'http://localhost:8000';
const json = (body) => ({ status: 200, contentType: 'application/json', body: JSON.stringify(body) });

const POSITIONS = [
  {
    id: 'pos-wcag-us', ticker: 'WDC', market: 'US', entry_price: 100.0, current_price: 92.31,
    current_price_native: 120.0, initial_stop: 80.0, current_trailing_stop: 76.92,
    current_trailing_stop_native: 100.0, stop_distance_pct: 16.67, stop_price: 76.92, stop_price_native: 100.0, shares: 10,
    pnl: 153.85, pnl_percent: 20.0, holding_days: 15, grace_days_remaining: null, status: 'open',
    entry_date: '2026-07-25', tags: null,
  },
  {
    id: 'pos-wcag-uk', ticker: 'VOD.L', market: 'UK', entry_price: 120.0, current_price: 100.0,
    current_price_native: 100.0, initial_stop: 95.0, current_trailing_stop: 95.0,
    current_trailing_stop_native: 95.0, stop_distance_pct: 5.0, stop_price: 95.0, stop_price_native: 95.0, shares: 10,
    pnl: -200.0, pnl_percent: -16.67, holding_days: 3, grace_days_remaining: 2, status: 'open',
    entry_date: '2026-11-05', tags: null, grace_period: true, grace_end_date: '2026-11-12',
  },
];

const TRADES = [
  {
    id: 'trade-wcag-win', ticker: 'AAPL', market: 'US', entry_date: '2026-10-01', exit_date: '2026-10-20',
    entry_price: 170, exit_price: 184, shares: 100, pnl: 1400, pnl_pct: 8.24, fee_drag_pct: 0.45,
    slippage_pct: -0.25, net_r_multiple: 1.8, exit_reason: 'Trailing stop',
    entry_note: 'Breakout above the 50-day high on volume.', exit_note: 'Trail hit after earnings drift.',
    tags: ['breakout'],
  },
  {
    id: 'trade-wcag-loss', ticker: 'VOD.L', market: 'UK', entry_date: '2026-10-05', exit_date: '2026-10-12',
    entry_price: 75, exit_price: 70, shares: 200, pnl: -1000, pnl_pct: -6.67, fee_drag_pct: null,
    slippage_pct: 0.5, net_r_multiple: -1.0, exit_reason: 'Initial stop', entry_note: null, exit_note: null, tags: [],
  },
];

/** Positions, trades, portfolio, signals and digest, as the axe spec's ST-09 scans. */
async function mockCore(page) {
  await page.route(new RegExp(`${API}/`), (route) => {
    const url = route.request().url();
    if (url.includes('/market/status')) {
      return route.fulfill(json({ status: 'ok', data: { spy: { is_risk_on: true }, ftse: { is_risk_on: true } } }));
    }
    if (url.includes('/settings')) return route.fulfill(json({ status: 'ok', data: [{ id: 'settings-1', default_risk_percent: 1.0 }] }));
    if (/\/positions(\?|$)/.test(url)) return route.fulfill(json([]));
    const limit = limitStatusBody(url);
    if (limit) return route.fulfill(json(limit));
    return route.fulfill(json({ status: 'ok', data: [] }));
  });
  await page.route(new RegExp(`${API}/positions(\\?|$)`), (route) => route.fulfill(json(POSITIONS)));
  await page.route(new RegExp(`${API}/earnings/`), (route) =>
    route.fulfill(json({ days_until_earnings: route.request().url().includes('/earnings/WDC') ? 0 : 3, next_earnings_date: '2026-11-13' })));
  await page.route(new RegExp(`${API}/portfolio(\\?|$)`), (route) =>
    route.fulfill(json({ status: 'ok', data: { portfolio_heat_percent: 18.2, positions: [] } })));
  await page.route(new RegExp(`${API}/trades(\\?|$)`), (route) =>
    route.fulfill(json({ status: 'ok', total_trades: 2, win_rate: 50, total_pnl: 400, trades: TRADES })));
  await page.route(new RegExp(`${API}/signals(\\?|$)`), (route) =>
    route.fulfill(json([{ id: 'sig-1', ticker: 'MSFT', market: 'US', status: 'new' }])));
  await page.route(/\/analytics\/arc5-compliance/, (route) =>
    route.fulfill(json({ status: 'ok', data: { validation_pass_rate_by_rule: { stop: 0.9, size: 0.8 } } })));
  await page.route(/\/portfolio\/red-flag-journal/, (route) => route.fulfill(json({ status: 'ok', data: { total: 2, items: [] } })));
  await page.route(/\/digest\/weekly/, (route) => route.fulfill(json({
    status: 'ok',
    data: {
      realised_pnl_7d: 166.1, unrealised_pnl_delta_7d: -42.8, alerts_fired_7d: 5, alerts_dismissed_7d: 3,
      journal_completion_rate_current: 80.0, journal_completion_rate_7d_ago: 75.0, closed_trades_total: 20,
      closed_trades_total_7d_ago: 16, red_flags_7d: 2,
      loop: { week_start: '2026-11-23', signals: 3, plans: 1, entries: 1, reflections: 0, reviews: 2 },
      compliance_score_current: 80.0, compliance_score_7d_ago: 75.0, staleness_hours: 18.5,
      as_of_utc: '2026-04-01T10:30:00+00:00',
    },
  })));
}

async function mockHeatmap(page) {
  await page.route(new RegExp(`${API}/`), (route) => route.fulfill(json({ status: 'ok', data: [] })));
  await page.route(`${API}/trades`, (route) => route.fulfill(json(ALL_TRADES)));
  await page.route(`${API}/settings`, (route) => route.fulfill(json(ANALYTICS_SETTINGS)));
  await mockAnalyticsMetrics(page, { trades: ALL_TRADES });
}

const main = (page) => page.locator('main');

async function openPositionsTable(page) {
  const tableBtn = page.locator('[aria-label="Table view"]');
  await tableBtn.waitFor({ state: 'visible', timeout: 10000 });
  await tableBtn.click();
  await expect(page.getByRole('row').filter({ hasText: 'WDC' })).toBeVisible({ timeout: 10000 });
}

async function openHeatmapAllTime(page) {
  await expect(page.locator('[class*="animate-spin"]')).toHaveCount(0, { timeout: 20000 });
  await page.locator('button[role="combobox"]').first().click();
  await page.locator('[role="option"]').filter({ hasText: 'All Time' }).click();
  await expect(page.getByRole('button').filter({ hasText: '2026-01' })).toBeVisible({ timeout: 10000 });
}

/**
 * Journey pages: [journey, page name, route, mock, ready step].
 * The ready step leaves the page in the state the journey walks.
 */
const JOURNEY_PAGES = [
  ['Daily review', 'Dashboard', '/#/DashboardHome', mockCore, async (page) => {
    await expect(page.getByText('Heat elevated — monitor closely')).toBeVisible({ timeout: 10000 });
  }],
  ['Daily review', 'Positions (table)', '/#/positions', mockCore, openPositionsTable],
  ['Daily review', 'Risk Dashboard', '/#/RiskDashboard', routed.mockRiskDashboard, async (page) => {
    await expect(main(page).getByText('ALPHA').first()).toBeVisible({ timeout: 10000 });
  }],
  ['Daily review', 'Notifications', '/#/notifications', routed.mockNotifications, async (page) => {
    await expect(main(page).getByText('Stop Loss Approaching: LGEN').first()).toBeVisible({ timeout: 10000 });
  }],
  ['Exit', 'Trade History', '/#/TradeHistory', mockCore, async (page) => {
    await expect(main(page).getByText('AAPL').first()).toBeVisible({ timeout: 15000 });
  }],
  ['Signal to entry', 'Signals', '/#/Signals', routed.mockSignals, async (page) => {
    await expect(main(page).getByText('VOD').first()).toBeVisible({ timeout: 10000 });
  }],
  ['Signal to entry', 'Screener', '/#/Screener', routed.mockScreener, async (page) => {
    await expect(main(page).getByText('BARC').first()).toBeVisible({ timeout: 15000 });
  }],
  ['Signal to entry', 'Trade Plan', '/#/TradePlan?ticker=AAPL&market=US', routed.mockWhatIfSizing, async (page) => {
    await expect(page.locator('h1').filter({ hasText: /Trade Plan/i })).toBeVisible({ timeout: 10000 });
  }],
  ['Signal to entry', 'Trade Entry', '/#/TradeEntry', mockCore, async (page) => {
    await expect(page.locator('h1')).toBeVisible({ timeout: 10000 });
  }],
  ['Weekly review', 'Weekly Digest', '/#/WeeklyDigest', mockCore, async (page) => {
    await expect(main(page).getByText(/166/).first()).toBeVisible({ timeout: 10000 });
  }],
  ['Weekly review', 'Performance summary', '/#/Performance', routed.mockPerformance, async (page) => {
    await expect(main(page).getByText('Profit Factor').first()).toBeVisible({ timeout: 10000 });
  }],
  ['Weekly review', 'Performance analytics', '/#/Performance?section=analytics', mockHeatmap, openHeatmapAllTime],
  ['Weekly review', 'Journal', '/#/Journal?section=reflections', routed.mockJournal, async (page) => {
    await expect(main(page).getByText('LGEN').first()).toBeVisible({ timeout: 10000 });
  }],
];

/**
 * Overlays the journeys open. Each has a trigger (focused and opened with
 * Enter, so opening is itself a keyboard check, 2.1.1), `open` (a locator inside
 * the overlay that is visible only while it is open) and `exit` (the overlay's
 * own Close or Cancel control, scoped to the overlay, for overlays that do not
 * close with Escape).
 */
const JOURNEY_OVERLAYS = [
  {
    journey: 'Exit', name: 'Exit Position dialog', route: '/#/positions', mock: mockCore, ready: openPositionsTable,
    trigger: (page) => page.getByRole('button', { name: 'Exit WDC' }),
    open: (page) => page.getByRole('dialog', { name: 'Exit Position' }),
    exit: (page) => page.getByRole('dialog', { name: 'Exit Position' }).getByRole('button', { name: 'Cancel' }),
  },
  {
    journey: 'Daily review', name: 'Daily Position Monitor', route: '/#/Positions', mock: routed.mockDailyMonitor,
    ready: async (page) => { await expect(page.getByTestId('daily-monitor-button')).toBeVisible({ timeout: 10000 }); },
    trigger: (page) => page.getByTestId('daily-monitor-button'),
    open: (page) => page.getByRole('dialog').filter({ has: page.getByRole('heading', { name: 'Daily Position Monitor' }) }),
    exit: (page) => page.getByRole('dialog').getByRole('button', { name: /^close$/i }),
  },
  {
    journey: 'Signal to entry', name: 'Screener add-to-watchlist panel', route: '/#/Screener', mock: routed.mockScreener,
    ready: async (page) => { await expect(main(page).getByText('BARC').first()).toBeVisible({ timeout: 15000 }); },
    trigger: (page) => main(page).getByRole('button', { name: 'Watchlist', exact: true }).first(),
    open: (page) => main(page).getByRole('button', { name: 'Add to Watchlist' }),
    exit: (page) => main(page).locator('div').filter({ has: page.getByRole('button', { name: 'Add to Watchlist' }) })
      .last().getByRole('button', { name: 'Cancel', exact: true }),
  },
  {
    journey: 'Weekly review', name: 'Heatmap month detail', route: '/#/Performance?section=analytics', mock: mockHeatmap,
    ready: openHeatmapAllTime,
    trigger: (page) => page.getByRole('button').filter({ hasText: '2026-01' }),
    open: (page) => page.getByRole('dialog', { name: /Trades\s*—\s*Jan 2026/ }),
    exit: (page) => page.getByRole('dialog', { name: /Trades\s*—\s*Jan 2026/ }).getByRole('button', { name: /^close$/i }),
  },
  {
    journey: 'Daily review', name: 'Ask the AI chat', route: '/#/Positions', mock: routed.mockAdvisorChat,
    ready: async (page) => { await expect(page.getByTestId('ai-chat-open-btn')).toBeVisible({ timeout: 10000 }); },
    trigger: (page) => page.getByTestId('ai-chat-open-btn'),
    open: (page) => page.getByTestId('ai-chat-panel'),
    exit: (page) => page.getByTestId('ai-chat-close'),
  },
];

module.exports = { JOURNEY_PAGES, JOURNEY_OVERLAYS, mockCore, POSITIONS, TRADES };
