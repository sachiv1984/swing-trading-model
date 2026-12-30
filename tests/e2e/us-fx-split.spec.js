/**
 * US trades: price and currency effect — Playwright tests
 * ST-18 (EPIC-02, v9.19, BLG-FEAT-102). Specs: docs/specs/frontend/pages/trade_history.md
 * §Price and Currency Effect; performance.md §5.1a US Price and Currency Effect;
 * metrics_definitions.md v1.39.0 §Price and Currency Effect (US Trades). Design record:
 * docs/design/2026-12-10__release-v9.19/us-trade-fx-split/decision_record.md §4.
 *
 * Covers:
 *   SC-USFX-01  A closed US trade's expanded row shows Price move, Currency move, Fees and P&L
 *              (the metrics_definitions.md worked example: +£160.00, −£36.92, −£9.00, +£114.08)
 *   SC-USFX-02  A US trade with no entry exchange rate shows "not available", never £0.00
 *   SC-USFX-03  A UK trade's expanded row has no block
 *   SC-USFX-04  Performance shows the period total line and the left-out line
 *   SC-USFX-05  Only US trades without the rate: the left-out line alone (singular)
 *   SC-USFX-06  No US trades in the period: no group
 *   SC-USFX-07  axe: both blocks, light and dark
 *
 * Fixture shape: GET /trades rows as backend/services/trade_service.py writes them
 * (price_effect_gbp, fx_effect_gbp, fees_gbp), and GET /analytics/metrics summary as
 * analytics_service.py writes it (us_* fields from utils/fx_split.py).
 */

'use strict';

const { test, expect } = require('./fixtures/api-status-guard');
const AxeBuilder = require('@axe-core/playwright').default;

const API = 'http://localhost:8000';
const json = (body, status = 200) => ({ status, contentType: 'application/json', body: JSON.stringify(body) });
const day = (n) => new Date(Date.now() - n * 86400000).toISOString().slice(0, 10);

const trade = (id, ticker, market, extra = {}) => ({
  id, ticker, market, entry_date: day(30), exit_date: day(10), shares: 10, entry_price: 100, exit_price: 120,
  pnl: 114.08, pnl_pct: 14.19, pnl_percent: 14.19, holding_days: 20, exit_reason: 'Target Reached', entry_note: null,
  exit_note: null, tags: [], fill_price: null, slippage_pct: null, fee_drag_pct: 0.54, commission_gbp: null,
  spread_cost_gbp: null, net_r_multiple: null, rules_followed: true, rules_broken: [],
  price_effect_gbp: null, fx_effect_gbp: null, fees_gbp: 9.0, ...extra,
});

const TRADES = [
  trade('t-us', 'USSPLIT', 'US', { price_effect_gbp: 160.0, fx_effect_gbp: -36.92 }),
  trade('t-us-norate', 'NORATE', 'US'),
  trade('t-uk', 'UKONE.L', 'UK', { pnl: 50, fees_gbp: 11.95 }),
];

async function mockTradeHistory(page) {
  await page.route(new RegExp(`${API}/`), (route) => route.fulfill(json({ status: 'ok', data: [] })));
  await page.route(`${API}/trades`, (route) =>
    route.fulfill(json({ status: 'ok', data: { total_trades: TRADES.length, win_rate: 100, total_pnl: 278.16, trades: TRADES } }))
  );
}

async function gotoTradeHistory(page) {
  await page.addInitScript(() => {
    window.localStorage.removeItem('tradeHistory.filters');
  });
  await page.goto('/#/TradeHistory');
  await expect(page.getByRole('heading', { level: 1, name: 'Trade History', exact: true })).toBeVisible({ timeout: 15000 });
  await expect(page.getByText('USSPLIT').first()).toBeVisible({ timeout: 15000 });
}

const block = (page, id) => page.locator(`[data-testid="trade-fx-split"][data-trade-id="${id}"]`);

// 12 closed trades so the Analytics section is past the minimum (the Performance
// Summary block, which holds the group, renders only then).
const PERF_TRADES = Array.from({ length: 12 }, (_, i) => ({
  id: `p-${i}`, ticker: ['AAPL', 'MSFT', 'BARC.L'][i % 3], market: i % 3 === 2 ? 'UK' : 'US',
  entry_date: day(20 + i), exit_date: day(1 + i), shares: 10, entry_price: 100, exit_price: 110,
  pnl: 78.74, pnl_pct: 10, pnl_percent: 10, exit_reason: 'Target Reached', tags: [], holding_days: 19, fees: 1.5,
}));

function metrics(us) {
  return {
    status: 'ok',
    data: {
      summary: { total_pnl: 944.88, win_rate: 100, total_trades: 12, has_enough_data: true, min_required: 10, ...us },
      executive_metrics: { sharpe_ratio: 1.37, sharpe_method: 'trade', max_drawdown: { percent: -4.2, amount: 118.11, date: day(4) }, recovery_factor: 4.67, expectancy: 45.93, profit_factor: 4.0, risk_reward_ratio: 2.0 },
      advanced_metrics: { win_streak: 12, loss_streak: 0, avg_hold_winners: 19, avg_hold_losers: 0, trade_frequency: 2.3, capital_efficiency: 5.5, days_underwater: 0, portfolio_peak_equity: 944.88, peak_date: day(1) },
      consistency_metrics: { consecutive_profitable_months: 3, current_streak: 2, win_rate_std_dev: 12.4, pnl_std_dev: 210.55 },
      trades_for_charts: PERF_TRADES,
    },
  };
}

const NONE = { us_price_effect_gbp: null, us_fx_effect_gbp: null, us_fees_gbp: null, us_split_trade_count: 0, us_split_excluded_count: 0 };

async function gotoPerformance(page, us) {
  await page.route(new RegExp(`${API}/`), (r) => r.fulfill(json({ status: 'ok', data: [] })));
  await page.route(/localhost:8000\/analytics\/metrics/, (r) => r.fulfill(json(metrics(us))));
  await page.route(/localhost:8000\/trades(\?|$)/, (r) => r.fulfill(json({ status: 'ok', data: { trades: PERF_TRADES } })));
  await page.goto('/#/Performance?section=analytics');
  await expect(page.getByRole('heading', { level: 1, name: 'Performance', exact: true })).toBeVisible({ timeout: 15000 });
  await expect(page.locator('section#analytics').getByText('Performance Summary', { exact: true })).toBeVisible({ timeout: 15000 });
}

test('SC-USFX-01: a closed US trade shows price move, currency move, fees and P&L', async ({ page }) => {
  await mockTradeHistory(page);
  await gotoTradeHistory(page);
  await expect(block(page, 't-us')).toHaveCount(0);

  await page.getByText('USSPLIT').first().click();
  const b = block(page, 't-us');
  await expect(b.getByRole('heading', { name: 'Price and currency' })).toBeVisible();
  await expect(b).toContainText('Currency move is the effect of the pound–dollar rate changing between entry and exit.');
  await expect(b.getByTestId('trade-fx-split-price')).toHaveText('Price move+£160.00');
  await expect(b.getByTestId('trade-fx-split-currency')).toHaveText('Currency move−£36.92');
  await expect(b.getByTestId('trade-fx-split-fees')).toHaveText('Fees−£9.00');
  await expect(b.getByTestId('trade-fx-split-pnl')).toHaveText('P&L+£114.08');
  // Semantic tokens: gain positive, loss negative, fees muted.
  await expect(b.getByTestId('trade-fx-split-price').locator('span').last()).toHaveClass(/text-app-positive/);
  await expect(b.getByTestId('trade-fx-split-currency').locator('span').last()).toHaveClass(/text-app-negative/);
  await expect(b.getByTestId('trade-fx-split-fees').locator('span').last()).toHaveClass(/text-app-muted/);
});

test('SC-USFX-02: a US trade with no entry exchange rate says not available, never £0.00', async ({ page }) => {
  await mockTradeHistory(page);
  await gotoTradeHistory(page);
  await page.getByText('NORATE').first().click();
  const b = block(page, 't-us-norate');
  await expect(b.getByTestId('trade-fx-split-unavailable')).toHaveText(
    'Price and currency: not available — this trade has no entry exchange rate.'
  );
  await expect(b.getByTestId('trade-fx-split-price')).toHaveCount(0);
  await expect(b).not.toContainText('£0.00');
});

test('SC-USFX-03: a UK trade has no price and currency block', async ({ page }) => {
  await mockTradeHistory(page);
  await gotoTradeHistory(page);
  await page.getByText('UKONE').first().click();
  await expect(page.getByTestId('trade-rules-line-t-uk')).toBeVisible();
  await expect(block(page, 't-uk')).toHaveCount(0);
});

test('SC-USFX-04: Performance shows the US period total and the left-out count', async ({ page }) => {
  await gotoPerformance(page, {
    us_price_effect_gbp: 160.0, us_fx_effect_gbp: -36.92, us_fees_gbp: 9.0, us_split_trade_count: 1, us_split_excluded_count: 2,
  });
  const g = page.getByTestId('perf-us-fx-split');
  await expect(g).toContainText('US trades: price and currency');
  await expect(g.getByTestId('perf-us-fx-split-figures')).toHaveText('Price move +£160.00 · Currency move −£36.92 · Fees £9.00 · 1 US trade');
  await expect(g.getByTestId('perf-us-fx-split-excluded')).toHaveText('2 US trades without an entry exchange rate are left out.');
});

test('SC-USFX-05: with only US trades lacking the rate, only the left-out line shows', async ({ page }) => {
  await gotoPerformance(page, { ...NONE, us_split_excluded_count: 1 });
  const g = page.getByTestId('perf-us-fx-split');
  await expect(g.getByTestId('perf-us-fx-split-figures')).toHaveCount(0);
  await expect(g.getByTestId('perf-us-fx-split-excluded')).toHaveText('1 US trade without an entry exchange rate is left out.');
});

test('SC-USFX-06: a period with no US trades has no group', async ({ page }) => {
  await gotoPerformance(page, NONE);
  await expect(page.getByTestId('perf-us-fx-split')).toHaveCount(0);
});

for (const theme of ['light', 'dark']) {
  test(`SC-USFX-07: axe passes on both price and currency blocks (${theme})`, async ({ page }) => {
    await page.setViewportSize({ width: 1280, height: 1400 });
    await page.addInitScript((t) => window.localStorage.setItem('theme', t), theme);
    await mockTradeHistory(page);
    await gotoTradeHistory(page);
    await page.getByText('USSPLIT').first().click();
    await page.getByText('NORATE').first().click();
    await block(page, 't-us').scrollIntoViewIfNeeded();
    let results = await new AxeBuilder({ page }).include('[data-testid="trade-fx-split"]').analyze();
    expect(results.violations).toEqual([]);
    expect(results.incomplete.filter((r) => r.id === 'color-contrast')).toEqual([]);

    await page.unrouteAll({ behavior: 'ignoreErrors' });
    await gotoPerformance(page, {
      us_price_effect_gbp: 160.0, us_fx_effect_gbp: -36.92, us_fees_gbp: 9.0, us_split_trade_count: 1, us_split_excluded_count: 2,
    });
    // The ?section= jump comes once the page is idle; centring before it is undone by it.
    await expect.poll(() => page.evaluate(() => !!document.activeElement?.closest('section#analytics')), { timeout: 10000 }).toBe(true);
    // Centre it: at the top edge the sticky page header overlaps it and axe cannot
    // decide contrast (elmPartiallyObscuring). The Summary block fades in, so wait
    // for full opacity first.
    const group = page.getByTestId('perf-us-fx-split');
    await group.evaluate((el) => el.scrollIntoView({ block: 'center' }));
    await expect.poll(() => group.evaluate((el) => {
      let o = 1;
      for (let n = el; n; n = n.parentElement) o *= Number(getComputedStyle(n).opacity);
      return o;
    })).toBe(1);
    results = await new AxeBuilder({ page }).include('[data-testid="perf-us-fx-split"]').analyze();
    expect(results.violations).toEqual([]);
    expect(results.incomplete.filter((r) => r.id === 'color-contrast')).toEqual([]);
  });
}
