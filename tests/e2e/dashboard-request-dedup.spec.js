/**
 * Dashboard: one request per resource — Playwright tests
 * ST-14 (EPIC-02, v9.19, BLG-FE-316). Head of Engineering ruling 2026-12-11:
 * app-wide staleTime 30 s; a successful write marks every query stale.
 *
 * Covers:
 *   SC-DRQ-01  A Dashboard load with 3 open positions requests GET /positions once and
 *              GET /signals once (6 components read them; 9 requests before this story)
 *   SC-DRQ-02  Going to another page and back within 30 s requests neither again,
 *              and the Dashboard still shows the positions
 *   SC-DRQ-03  The Today list's Retry still refetches the shared queries (explicit refresh unchanged)
 *   SC-DRQ-04  The page asks the browser to preconnect to the API origin
 */

'use strict';

const { test, expect } = require('./fixtures/api-status-guard');

const API = 'http://localhost:8000';
const json = (body, status = 200) => ({ status, contentType: 'application/json', body: JSON.stringify(body) });

function pos(ticker) {
  return {
    id: `pos-${ticker}`, ticker, market: 'US', status: 'open',
    entry_price: 100, current_price: 110, current_price_native: 110,
    current_trailing_stop: 90, current_trailing_stop_native: 90,
    stop_price: 90, stop_price_native: 90, shares: 10, fx_rate: 1, live_fx_rate: 1,
    holding_days: 20, grace_period: false, grace_days_remaining: null,
    risk_off_exit: false, entry_date: '2026-09-01', pnl: 100, pnl_percent: 10,
    position_state: 'PROFITABLE', days_in_state: 3,
  };
}
const POSITIONS = [pos('AAA'), pos('BBB'), pos('CCC')];
const SIGNALS = [{ id: 'sig-DDD', ticker: 'DDD', market: 'US', status: 'new', signal_date: '2026-12-11', rank: 1 }];

async function mockApi(page) {
  const counts = { positions: 0, signals: 0 };
  await page.route(new RegExp(`${API}/`), (r) => r.fulfill(json({ status: 'ok', data: [] })));
  await page.route(`${API}/market/status`, (r) => r.fulfill(json({
    status: 'ok', data: { spy: { is_risk_on: true }, ftse: { is_risk_on: true } },
  })));
  await page.route(`${API}/positions`, (r) => {
    counts.positions += 1;
    return r.fulfill(json(POSITIONS));
  });
  await page.route(`${API}/signals`, (r) => {
    counts.signals += 1;
    return r.fulfill(json(SIGNALS));
  });
  return counts;
}

// The Open Positions card shows the count of the 3 mocked positions.
const openPositions = (page) => page.getByRole('link', { name: 'Open Positions 3 3 profitable' });

async function gotoDashboard(page) {
  await page.goto('/#/DashboardHome');
  await expect(page.getByRole('heading', { level: 1, name: 'Dashboard', exact: true })).toBeVisible({ timeout: 15000 });
  await expect(page.getByTestId('today-list')).toBeVisible({ timeout: 15000 });
  await page.waitForLoadState('networkidle');
}

test.beforeEach(async ({ page }) => {
  await page.addInitScript(() => window.localStorage.setItem('command-palette-tooltip-seen', 'true'));
});

test('SC-DRQ-01: a Dashboard load requests GET /positions and GET /signals once each', async ({ page }) => {
  const counts = await mockApi(page);
  await gotoDashboard(page);
  // The positions reached the cards (one request fed them all).
  await expect(openPositions(page)).toBeVisible({ timeout: 15000 });
  expect(counts).toEqual({ positions: 1, signals: 1 });
});

test('SC-DRQ-02: away and back within 30 s makes no repeat request', async ({ page }) => {
  const counts = await mockApi(page);
  await gotoDashboard(page);
  expect(counts).toEqual({ positions: 1, signals: 1 });

  await page.getByTestId('sidebar-footer-help').click();
  await expect(page.getByRole('heading', { level: 1, name: 'How this works' })).toBeVisible({ timeout: 15000 });
  await page.evaluate(() => { window.location.hash = '#/DashboardHome'; });
  await expect(page.getByRole('heading', { level: 1, name: 'Dashboard', exact: true })).toBeVisible({ timeout: 15000 });
  await expect(openPositions(page)).toBeVisible({ timeout: 15000 });
  // A hash change is not a page load, so networkidle would return at once; give
  // a refetch-on-mount regression time to be counted.
  await page.waitForTimeout(2000);
  expect(counts).toEqual({ positions: 1, signals: 1 });
});

test('SC-DRQ-03: Retry still refetches the shared queries', async ({ page }) => {
  // Every Today source fails, so the list shows its Retry (TodayList retryAll → refetch).
  const counts = { positions: 0, signals: 0 };
  let fail = true;
  const ok = { status: 'ok', data: { spy: { is_risk_on: true }, ftse: { is_risk_on: true } } };
  await page.route(new RegExp(`${API}/`), (r) => r.fulfill(json({ status: 'ok', data: [] })));
  await page.route(`${API}/market/status`, (r) => r.fulfill(fail ? json({ status: 'error' }, 500) : json(ok)));
  await page.route(`${API}/positions`, (r) => {
    counts.positions += 1;
    return r.fulfill(fail ? json({ status: 'error' }, 500) : json(POSITIONS));
  });
  await page.route(`${API}/signals`, (r) => {
    counts.signals += 1;
    return r.fulfill(fail ? json({ status: 'error' }, 500) : json(SIGNALS));
  });
  await page.goto('/#/DashboardHome');
  const unavailable = page.getByTestId('today-unavailable');
  await expect(unavailable).toBeVisible({ timeout: 20000 });
  const before = { ...counts };
  fail = false;
  await unavailable.getByRole('button', { name: 'Retry' }).click();
  await expect.poll(() => counts.positions).toBeGreaterThan(before.positions);
  await expect.poll(() => counts.signals).toBeGreaterThan(before.signals);
  await expect(openPositions(page)).toBeVisible({ timeout: 15000 });
});

test('SC-DRQ-04: the page preconnects to the API origin', async ({ page }) => {
  await mockApi(page);
  await page.goto('/#/DashboardHome', { waitUntil: 'domcontentloaded' });
  const href = await page.locator('link[rel="preconnect"]').first().getAttribute('href');
  expect(new URL(href).origin).toBe(API);
  await expect(page.locator('link[rel="preconnect"]').first()).toHaveAttribute('crossorigin', '');
});
