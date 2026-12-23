/**
 * API requests carry no Authorization header — Playwright tests
 * ST-12 (EPIC-02, v9.20, BLG-FE-230). The client used to read a localStorage
 * token ('app_token') and send it as `Authorization: Bearer` on every request,
 * though no backend code reads it. The frontend now authenticates with
 * X-API-Key only (credential_policy.md §1.1).
 *
 * Covers:
 *   SC-RAH-01  With a leftover 'app_token' in localStorage, no API request made
 *              while loading Dashboard, Signals, Positions and Settings carries
 *              an Authorization header (before ST-12, every one did)
 *   SC-RAH-02  A write (dismissing a signal) carries no Authorization header
 */

'use strict';

const { test, expect } = require('./fixtures/api-status-guard');

const API = 'http://localhost:8000';
const json = (body, status = 200) => ({ status, contentType: 'application/json', body: JSON.stringify(body) });
// Shaped like signal-card.spec.js's WL_MOCK_SIGNAL (GET /signals envelope).
const SIGNAL = {
  id: 'sig-DDD', ticker: 'DDD', market: 'US', signal_date: '2026-12-11', rank: 1,
  momentum_percent: 18.5, current_price: 182.3, price_gbp: 143.0, atr_value: 3.45, volatility: 0.012,
  initial_stop: 164.85, suggested_shares: 10, allocation_gbp: 1430.0, total_cost: 1430.0, status: 'new',
};

async function setUp(page, { signals = false } = {}) {
  const apiRequests = [];
  await page.addInitScript(() => window.localStorage.setItem('app_token', 'leftover-token'));
  page.on('request', (req) => {
    if (req.url().startsWith(API)) apiRequests.push({ method: req.method(), url: req.url(), headers: req.headers() });
  });
  await page.route(new RegExp(`${API}/`), (r) => r.fulfill(json({ status: 'ok', data: [] })));
  if (!signals) return apiRequests;
  // Signals page only: the Dashboard reads /signals in a different shape.
  await page.route(`${API}/signals**`, (r) => (r.request().method() === 'GET'
    ? r.fulfill(json({ status: 'ok', data: [SIGNAL] })) : r.fallback()));
  await page.route(`${API}/signals/sig-DDD`, (r) => r.fulfill(json({ status: 'ok', data: { ...SIGNAL, status: 'dismissed' } })));
  return apiRequests;
}

const withAuthorization = (reqs) => reqs.filter((r) => 'authorization' in r.headers).map((r) => `${r.method} ${r.url}`);

test('SC-RAH-01: page loads send no Authorization header, even with a stored app_token', async ({ page }) => {
  const apiRequests = await setUp(page);
  for (const route of ['/#/DashboardHome', '/#/Signals', '/#/Positions', '/#/Settings']) {
    // Leave the app first. Moving between hash routes is not a page load: the data
    // is already cached, so Positions and Settings would send nothing to check.
    await page.goto('about:blank');
    const before = apiRequests.length;
    await page.goto(route);
    await expect(page.locator('main')).toBeVisible({ timeout: 15000 });
    await expect.poll(() => apiRequests.length, { message: `${route} sends API requests` }).toBeGreaterThan(before);
    await page.waitForLoadState('networkidle');
  }
  expect(apiRequests.length).toBeGreaterThan(5);
  expect(withAuthorization(apiRequests)).toEqual([]);
});

test('SC-RAH-02: a write sends no Authorization header', async ({ page }) => {
  const apiRequests = await setUp(page, { signals: true });
  await page.goto('/#/Signals');
  await page.waitForLoadState('networkidle');
  const dismiss = page.getByRole('main').getByRole('button', { name: 'Dismiss', exact: true });
  await expect(dismiss).toBeVisible({ timeout: 15000 });
  await dismiss.click();
  await expect.poll(() => apiRequests.filter((r) => r.method !== 'GET' && r.url.includes('/signals/sig-DDD')).length).toBeGreaterThan(0);
  const writes = apiRequests.filter((r) => r.method !== 'GET' && r.method !== 'OPTIONS');
  expect(withAuthorization(writes)).toEqual([]);
});
