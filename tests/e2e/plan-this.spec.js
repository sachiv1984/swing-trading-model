/**
 * "Plan this" from Signals and Screener — ST-07 (BLG-FE-255, EPIC-02, v9.16)
 *
 * Design: docs/design/2026-11-06__release-v9.16/signal-to-plan-flow/decision_record.md §2.1, §6
 * Specs: signals.md v0.9 §"Plan this" Action; screener_results.md v1.11 §11.1;
 *        trade_plan.md v1.22 §2 (route parameters) and §5a.1 (signal_id presence)
 *
 *   SC-PT-01  Signals (new card): one click opens a pre-filled Trade Plan (ticker, market, entry)
 *             with the Signal Context panel; the signal is not changed (no PATCH)
 *   SC-PT-02  Signals: shown on new and watchlisted cards; hidden on dismissed, entered,
 *             already_held and allocation_insufficient
 *   SC-PT-03  Screener row: one click opens a pre-filled Trade Plan with no signal_id and no panel
 *   SC-PT-04  Screener row: the panel shows when a watchlisted signal exists for the ticker
 *   SC-PT-05  A dismissed signal_id falls back to the watchlisted lookup (no panel here)
 *   SC-PT-05b A dismissed signal_id with a watchlisted signal on the ticker shows that signal's panel
 *   SC-PT-06  A failed GET /signals for signal_id falls back to the watchlisted lookup
 *   SC-PT-06b A signal_id not in a successful GET /signals falls back to the watchlisted lookup
 *             (trade_plan.md v1.23 §5a.1)
 *   SC-PT-07  (v9.22 ST-23) Watchlisted card: the button sits right of the banner; below sm it is full width under it
 *   SC-PT-08  (v9.22 ST-87) UK signal: the plan keeps the stored `.L` ticker and market UK (trade_plan.md §2),
 *             with that signal's Signal Context
 *   SC-PT-09  (v9.22 ST-87) UK screener row: the same, and the watchlisted signal's Signal Context when there is one
 *   SC-PT-10  (v9.22 ST-88) At 375 px each action of a new Signals card is visible and inside the card
 *   SC-PT-11  (v9.22 ST-88) At 375 px each action of a Screener row is visible, inside its cell, and reachable
 *             by scrolling the table only
 * SC-PT-01 and SC-PT-03 run in the dark and light themes.
 *
 * Infrastructure: page.route() network interception — no live backend.
 * ROUTING NOTE: App uses HashRouter — navigate via page.goto('/#/…').
 */

'use strict';

const { test, expect } = require('./fixtures/api-status-guard');

const API = 'http://localhost:8000';

const SIGNAL = {
  id: 'sig-pt-0001', ticker: 'AAPL', market: 'US', signal_date: '2026-11-09', rank: 1,
  momentum_percent: 18.5, current_price: 182.3, price_gbp: 143.0, atr_value: 3.45,
  volatility: 0.012, initial_stop: 164.85, suggested_shares: 10, allocation_gbp: 1430.0,
  total_cost: 1430.0, status: 'new', ma200: 160, regime_on: true,
};

function screenerRow(overrides = {}) {
  return {
    ticker: 'MSFT', market: 'US', price: 410.25, currency: 'USD', atr: 6.1, atr_pct: 1.5,
    regime_status: 'risk_on', signal_score: 0.8, sector: 'Technology',
    proximity_to_entry_zone: 'near_entry', news_headline_count: 0, ...overrides,
  };
}

const ok = (body) => ({ status: 200, contentType: 'application/json', body: JSON.stringify(body) });

/** Catch-all first; later routes take precedence. Returns the list of non-GET /signals calls. */
async function mockApi(page, { signals = [SIGNAL], screener = [] } = {}) {
  const writes = [];
  await page.route(new RegExp(`${API}/`), (r) => r.fulfill(ok({ status: 'ok', data: [] })));
  await page.route(`${API}/market/status`, (r) =>
    r.fulfill(ok({ status: 'ok', data: { spy: { price: 521, ma200: 480, is_risk_on: true }, ftse: { price: 7800, ma200: 7200, is_risk_on: true }, fx_rate: 1.27 } }))
  );
  await page.route(`${API}/cash/summary`, (r) => r.fulfill(ok({ status: 'ok', current_cash: 10000 })));
  await page.route(`${API}/positions**`, (r) => r.fulfill(ok([])));
  await page.route(new RegExp(`${API}/signals(\\?.*)?$`), (r) => {
    if (r.request().method() !== 'GET') { writes.push(r.request().method()); return r.fulfill(ok({ status: 'ok' })); }
    const status = new URL(r.request().url()).searchParams.get('status');
    const data = status ? signals.filter((s) => s.status === status) : signals;
    return r.fulfill(ok({ status: 'ok', data }));
  });
  await page.route(new RegExp(`${API}/signals/[^/?]+$`), (r) => { writes.push(r.request().method()); return r.fulfill(ok({ status: 'ok' })); });
  await page.route(`${API}/screener/results**`, (r) =>
    r.fulfill(ok({ results: screener, run_id: 'run-pt', run_timestamp: new Date().toISOString(), total: screener.length, limit: 200, offset: 0 }))
  );
  await page.route(`${API}/screener/regime-distribution**`, (r) =>
    r.fulfill(ok({ ok: true, data: { window: '30d', run_count: 1, total_observations: 1, risk_on_count: 1, risk_off_count: 0, risk_on_pct: 100, risk_off_pct: 0 } }))
  );
  await page.route(`${API}/watchlist`, (r) => r.fulfill(ok({ items: [] })));
  return writes;
}

async function expectTradePlanPrefilled(page, { ticker, entry, market = 'US' }) {
  await expect(page).toHaveURL(/#\/TradePlan\?/, { timeout: 8000 });
  await expect(page.getByTestId('planned-entry-price-input')).toHaveValue(entry, { timeout: 8000 });
  await expect(page.locator('h1, [class*="PageHeader"]').filter({ hasText: /Trade Plan/i })).toBeVisible();
  await expect(page.getByText(`${ticker} — ${market}`)).toBeVisible();
}

for (const theme of ['dark', 'light']) {
  test.describe(`Plan this (${theme} theme)`, () => {
    test.beforeEach(async ({ page }) => {
      await page.addInitScript((t) => window.localStorage.setItem('theme', t), theme);
    });

    test(`SC-PT-01 (${theme}): a Signals card opens a pre-filled Trade Plan with Signal Context, without changing the signal`, async ({ page }) => {
      const writes = await mockApi(page);
      await page.goto('/#/Signals');
      const btn = page.getByTestId('signal-plan-this-AAPL');
      await expect(btn).toBeVisible({ timeout: 10000 });
      await expect(btn).toHaveAccessibleName('Plan this: AAPL');
      await btn.click();
      await expectTradePlanPrefilled(page, { ticker: 'AAPL', entry: '182.3' });
      const url = new URL(page.url().replace('#/', ''));
      expect(url.searchParams.get('signal_id')).toBe('sig-pt-0001');
      expect(url.searchParams.get('market')).toBe('US');
      await expect(page.getByTestId('signal-context-panel')).toBeVisible({ timeout: 8000 });
      expect(writes).toEqual([]);
    });

    test(`SC-PT-03 (${theme}): a Screener row opens a pre-filled Trade Plan with no signal_id and no panel`, async ({ page }) => {
      await mockApi(page, { signals: [], screener: [screenerRow()] });
      await page.goto('/#/Screener');
      const btn = page.getByTestId('screener-plan-this-MSFT');
      await expect(btn).toBeVisible({ timeout: 10000 });
      await expect(btn).toHaveAccessibleName('Plan this: MSFT');
      await btn.click();
      await expectTradePlanPrefilled(page, { ticker: 'MSFT', entry: '410.25' });
      const url = new URL(page.url().replace('#/', ''));
      expect(url.searchParams.get('signal_id')).toBeNull();
      await expect(page.getByTestId('signal-context-panel')).toHaveCount(0);
    });
  });
}

test('SC-PT-02: Plan this shows on new and watchlisted cards only', async ({ page }) => {
  const statuses = ['new', 'watchlisted', 'dismissed', 'entered', 'already_held', 'allocation_insufficient'];
  const signals = statuses.map((status, i) => ({ ...SIGNAL, id: `sig-${status}`, ticker: `T${i}${status.slice(0, 3).toUpperCase()}`, rank: i + 1, status }));
  await mockApi(page, { signals });
  await page.goto('/#/Signals');
  await expect(page.getByTestId(`signal-plan-this-${signals[0].ticker}`)).toBeVisible({ timeout: 10000 });
  // Dismissed cards may be hidden by the page's own filter; when shown, they carry no Plan this.
  await expect(page.getByTestId(`signal-plan-this-${signals[1].ticker}`)).toBeVisible();
  for (const s of signals.slice(2)) {
    await expect(page.getByTestId(`signal-plan-this-${s.ticker}`)).toHaveCount(0);
  }
});

test('SC-PT-04: a Screener row shows Signal Context when a watchlisted signal exists for the ticker', async ({ page }) => {
  await mockApi(page, { signals: [{ ...SIGNAL, ticker: 'MSFT', status: 'watchlisted' }], screener: [screenerRow()] });
  await page.goto('/#/Screener');
  await page.getByTestId('screener-plan-this-MSFT').click();
  await expectTradePlanPrefilled(page, { ticker: 'MSFT', entry: '410.25' });
  await expect(page.getByTestId('signal-context-panel')).toBeVisible({ timeout: 8000 });
});

test('SC-PT-05: a dismissed signal_id falls back to the watchlisted lookup', async ({ page }) => {
  await mockApi(page, { signals: [{ ...SIGNAL, status: 'dismissed' }] });
  await page.goto('/#/TradePlan?ticker=AAPL&market=US&entry_price=182.3&signal_id=sig-pt-0001');
  await expect(page.getByTestId('planned-entry-price-input')).toHaveValue('182.3', { timeout: 10000 });
  await expect(page.getByTestId('signal-context-panel')).toHaveCount(0);
});

test('SC-PT-05b: a dismissed signal_id falls back to a watchlisted signal on the same ticker', async ({ page }) => {
  await mockApi(page, { signals: [{ ...SIGNAL, status: 'dismissed' }, { ...SIGNAL, id: 'sig-pt-wl', status: 'watchlisted', rank: 4 }] });
  await page.goto('/#/TradePlan?ticker=AAPL&market=US&entry_price=182.3&signal_id=sig-pt-0001');
  await expect(page.getByTestId('signal-context-panel')).toBeVisible({ timeout: 10000 });
  await expect(page.getByTestId('signal-context-panel')).toContainText('#4');
});

test('SC-PT-06: a failed signal_id fetch falls back to the watchlisted lookup', async ({ page }) => {
  await mockApi(page, { signals: [{ ...SIGNAL, status: 'watchlisted', rank: 7 }] });
  // GET /signals with no status filter (the signal_id lookup) fails; the watchlisted lookup still answers.
  await page.route(new RegExp(`${API}/signals$`), (r) =>
    r.fulfill({ status: 500, contentType: 'application/json', body: JSON.stringify({ status: 'error' }) })
  );
  await page.goto('/#/TradePlan?ticker=AAPL&market=US&entry_price=182.3&signal_id=sig-missing');
  await expect(page.getByTestId('signal-context-panel')).toBeVisible({ timeout: 10000 });
  await expect(page.getByTestId('signal-context-panel')).toContainText('#7');
});

test('SC-PT-06b: a signal_id missing from a successful fetch falls back to the watchlisted lookup', async ({ page }) => {
  await mockApi(page, { signals: [{ ...SIGNAL, id: 'sig-pt-other', status: 'watchlisted', rank: 9 }] });
  await page.goto('/#/TradePlan?ticker=AAPL&market=US&entry_price=182.3&signal_id=sig-not-in-list');
  await expect(page.getByTestId('signal-context-panel')).toBeVisible({ timeout: 10000 });
  await expect(page.getByTestId('signal-context-panel')).toContainText('#9');
});

test('SC-PT-07: on a watchlisted card Plan this sits beside the banner, and under it on a phone', async ({ page }) => {
  await mockApi(page, { signals: [{ ...SIGNAL, status: 'watchlisted' }] });
  await page.goto('/#/Signals');
  const banner = page.getByTestId('signal-watchlisted-banner-AAPL');
  const button = page.getByTestId('signal-plan-this-AAPL');
  await expect(button).toBeVisible({ timeout: 10000 });
  // Boxes settle once the card's entrance animation has ended.
  await expect(async () => {
    const [b, p] = [await banner.boundingBox(), await button.boundingBox()];
    expect(p.x).toBeGreaterThanOrEqual(b.x + b.width);
    expect(Math.abs(p.y - b.y)).toBeLessThanOrEqual(1);
    expect(Math.abs(p.height - b.height)).toBeLessThanOrEqual(1);
  }).toPass({ timeout: 5000 });

  await page.setViewportSize({ width: 390, height: 844 });
  await expect(async () => {
    const [b, p] = [await banner.boundingBox(), await button.boundingBox()];
    expect(p.y).toBeGreaterThanOrEqual(b.y + b.height);
    expect(Math.abs(p.width - b.width)).toBeLessThanOrEqual(1);
    expect(p.height).toBeGreaterThanOrEqual(44);
  }).toPass({ timeout: 5000 });
});

// ST-87 (BLG-QA-254, v9.22). Ruling 2026-12-30 (Frontend Specifications & UX Documentation
// Owner): "Plan this" passes the ticker as stored, so a UK plan keeps `.L` (trade_plan.md §2).
const UK_SIGNAL = {
  ...SIGNAL, id: 'sig-pt-uk01', ticker: 'BP.L', market: 'UK', rank: 3,
  current_price: 4.82, price_gbp: 4.82, atr_value: 0.11, initial_stop: 4.27, suggested_shares: 290, allocation_gbp: 1400, total_cost: 1400,
};

test('SC-PT-08: a UK signal opens a plan with the stored .L ticker, market UK and its own Signal Context', async ({ page }) => {
  // A watchlisted signal on the same share must not win over the signal_id one.
  const writes = await mockApi(page, { signals: [UK_SIGNAL, { ...UK_SIGNAL, id: 'sig-pt-uk02', status: 'watchlisted', rank: 8 }] });
  await page.goto('/#/Signals');
  await page.getByTestId('signal-plan-this-BP.L').first().click();
  await expectTradePlanPrefilled(page, { ticker: 'BP.L', market: 'UK', entry: '4.82' });
  const params = new URL(page.url().replace('#/', '')).searchParams;
  expect([params.get('ticker'), params.get('market'), params.get('signal_id')]).toEqual(['BP.L', 'UK', 'sig-pt-uk01']);
  await expect(page.getByTestId('signal-context-panel')).toBeVisible({ timeout: 8000 });
  await expect(page.getByTestId('signal-context-panel')).toContainText('#3');
  expect(writes).toEqual([]);
});

test('SC-PT-09: a UK screener row opens a plan with the stored .L ticker and market UK', async ({ page }) => {
  const row = screenerRow({ ticker: 'BP.L', market: 'UK', price: 4.82, currency: 'GBP', atr: 0.11 });
  await mockApi(page, { signals: [], screener: [row] });
  await page.goto('/#/Screener');
  await page.getByTestId('screener-plan-this-BP.L').click();
  await expectTradePlanPrefilled(page, { ticker: 'BP.L', market: 'UK', entry: '4.82' });
  const params = new URL(page.url().replace('#/', '')).searchParams;
  expect([params.get('ticker'), params.get('market'), params.get('signal_id')]).toEqual(['BP.L', 'UK', null]);
  await expect(page.getByTestId('signal-context-panel')).toHaveCount(0);
});

test('SC-PT-09b: a UK screener row shows Signal Context from the watchlisted signal on the same share', async ({ page }) => {
  const row = screenerRow({ ticker: 'BP.L', market: 'UK', price: 4.82, currency: 'GBP', atr: 0.11 });
  await mockApi(page, { signals: [{ ...UK_SIGNAL, status: 'watchlisted' }], screener: [row] });
  await page.goto('/#/Screener');
  await page.getByTestId('screener-plan-this-BP.L').click();
  await expectTradePlanPrefilled(page, { ticker: 'BP.L', market: 'UK', entry: '4.82' });
  await expect(page.getByTestId('signal-context-panel')).toBeVisible({ timeout: 8000 });
  await expect(page.getByTestId('signal-context-panel')).toContainText('#3');
});

// ST-88 (BLG-QA-255, v9.22)
const PHONE = { width: 375, height: 812 };
const pageOverflow = (page) => page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
const inside = (inner, outer) =>
  inner.x >= outer.x - 0.5 && inner.y >= outer.y - 0.5 &&
  inner.x + inner.width <= outer.x + outer.width + 0.5 && inner.y + inner.height <= outer.y + outer.height + 0.5;

test('SC-PT-10: at 375 px every action of a new Signals card is visible and inside the card', async ({ page }) => {
  await page.setViewportSize(PHONE);
  // A long ticker and four-figure prices are the widest content the card takes.
  await mockApi(page, { signals: [{ ...SIGNAL, ticker: 'GOOGL', current_price: 1182.35, initial_stop: 1064.85 }] });
  await page.goto('/#/Signals');
  const plan = page.getByTestId('signal-plan-this-GOOGL');
  await expect(plan).toBeVisible({ timeout: 10000 });
  const card = page.locator('.rounded-2xl', { has: plan }).last();
  const actions = [card.getByTestId('add-to-watchlist-btn'), plan, card.getByRole('button', { name: 'Dismiss' })];
  // Boxes settle once the card's entrance animation has ended.
  await expect(async () => {
    const outer = await card.boundingBox();
    for (const action of actions) {
      await expect(action).toBeVisible();
      expect(inside(await action.boundingBox(), outer)).toBe(true);
    }
    expect(outer.x).toBeGreaterThanOrEqual(0);
    expect(outer.x + outer.width).toBeLessThanOrEqual(PHONE.width);
  }).toPass({ timeout: 5000 });
  expect(await pageOverflow(page)).toBeLessThanOrEqual(0);
});

test('SC-PT-11: at 375 px every action of a Screener row is visible, inside its cell, with no page scroll', async ({ page }) => {
  await page.setViewportSize(PHONE);
  await mockApi(page, { signals: [], screener: [screenerRow({ ticker: 'GOOGL', news_headline_count: 12 })] });
  await page.goto('/#/Screener');
  const plan = page.getByTestId('screener-plan-this-GOOGL');
  await expect(plan).toBeAttached({ timeout: 10000 });
  const cell = page.locator('td', { has: plan });
  const actions = [
    cell.getByRole('button', { name: '12' }), cell.getByRole('button', { name: 'Watchlist' }),
    cell.getByRole('button', { name: 'Research' }), plan,
  ];
  for (const action of actions) {
    await action.scrollIntoViewIfNeeded();
    await expect(action).toBeInViewport({ ratio: 0.99 });
    expect(inside(await action.boundingBox(), await cell.boundingBox())).toBe(true);
  }
  // Only the table's own container scrolled.
  expect(await pageOverflow(page)).toBeLessThanOrEqual(0);
  expect(await page.evaluate(() => window.scrollX)).toBe(0);
});
