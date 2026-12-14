/**
 * Phone path: a Telegram link opens the Dashboard — Playwright, project "phone-320"
 * ST-20 (EPIC-02, v9.19, BLG-QA-272). Specs: dashboard.md §1B Today list
 * ("Due today"), §Legacy Dashboard Route; positions.md ?exit= deep link;
 * navigation.md §Route Loading.
 *
 * The user taps a link in a Telegram message on a phone (320 × 640, touch). Older
 * digest links point at /#/Dashboard, which now redirects to the Dashboard home.
 *
 * Covers:
 *   SC-PDL-01  /#/Dashboard opens the Dashboard home (replace): "Due today" is in
 *              the first screen, the position that reached its stop is listed, and
 *              the page does not scroll sideways
 *   SC-PDL-02  Tapping "Review exit" reaches that position's exit dialog on
 *              Positions; the dialog fits the 320 px screen, its fields take input,
 *              and Confirm Exit posts the exit and closes it
 *   SC-PDL-03  Back from the exit dialog's page returns to the Dashboard, not to
 *              the /Dashboard redirect
 *
 * Fixture shape: GET /positions rows as positions-exit-modal.spec.js and
 * dashboard-today-list.spec.js use them (position_service fields); POST
 * /positions/{id}/exit as positions-exit-modal.spec.js SC-PEM-01.
 */

'use strict';

const { test, expect } = require('./fixtures/api-status-guard');

const API = 'http://localhost:8000';
const json = (body, status = 200) => ({ status, contentType: 'application/json', body: JSON.stringify(body) });

const base = {
  market: 'US', entry_price: 118.11, current_price: 125.98, current_price_native: 160.0,
  current_trailing_stop: 110.24, current_trailing_stop_native: 140.0, stop_price: 110.24, stop_price_native: 140.0,
  initial_stop: 102.36, live_fx_rate: 1.27, fx_rate: 1.27, shares: 10, pnl: 78.74, pnl_percent: 6.7,
  holding_days: 30, grace_period: false, grace_days_remaining: null, status: 'open',
  entry_date: new Date(Date.now() - 30 * 86400000).toISOString(), risk_off_exit: false,
  lifecycle_state: 'PROFITABLE', position_state: 'PROFITABLE', days_in_state: 20, tags: null,
  last_reviewed_at: new Date().toISOString(),
};
const OK_POS = { ...base, id: 'pos-ok', ticker: 'MSFT' };
// Post-grace, price below the trailing stop: "STOP REACHED" in Due today.
const BREACHED = {
  ...base, id: 'pos-brc', ticker: 'BRCH', current_price: 107.09, current_price_native: 136.0,
  pnl: -110.24, pnl_percent: -9.3, lifecycle_state: 'AT_RISK', position_state: 'AT_RISK',
};

async function mockApp(page, state, exitRequests) {
  await page.route(new RegExp(`${API}/`), (r) => r.fulfill(json({ status: 'ok', data: [] })));
  await page.route(`${API}/market/status`, (r) => r.fulfill(json({
    status: 'ok',
    data: { spy: { price: 500, ma200: 480, is_risk_on: true, regime_status: 'risk_on' }, ftse: { price: 7800, ma200: 7600, is_risk_on: true, regime_status: 'risk_on' }, fx_rate: 1.27 },
  })));
  await page.route(`${API}/signals`, (r) => r.fulfill(json([])));
  await page.route('**/positions*', (route) => {
    const url = route.request().url();
    if (/\/positions\/[^/?]+\/exit/.test(url)) return route.fallback();
    if (url.includes('/compliance')) return route.fulfill(json({ status: 'ok', data: [] }));
    if (url.includes('/grace-period-alerts')) return route.fulfill(json({ data: [] }));
    if (url.includes('/gap-risk')) {
      return route.fulfill(json({ status: 'ok', data: { flagged: false, reasons: [], avg_gap_pct: null, event_count: 0, insufficient_history: false } }));
    }
    return route.fulfill(json(state.open));
  });
  await page.route('**/positions/pos-brc/exit', (route) => {
    exitRequests.push({ method: route.request().method(), body: route.request().postDataJSON() });
    state.open = state.open.filter((p) => p.id !== 'pos-brc');
    return route.fulfill(json({ status: 'ok', data: { position_id: 'pos-brc', exit_price: 136, shares: 10 } }));
  });
  await page.route('**/portfolio/drawdown-status', (r) => r.fulfill(json({ status: 'ok', data: { threshold_breached: false } })));
  await page.route('**/portfolio/concentration-status', (r) => r.fulfill(json({ status: 'ok', data: { any_breach: false } })));
  await page.route('**/watchlist**', (r) => r.fulfill(json({ items: [] })));
  await page.route('**/earnings/**', (r) => r.fulfill(json({ next_earnings_date: null, days_until_earnings: null })));
  await page.route('**/trades', (r) => r.fulfill(json({ trades: [] })));
}

const noSideScroll = (page) =>
  page.evaluate(() => Math.max(document.documentElement.scrollWidth, document.body.scrollWidth) <= window.innerWidth);

async function openFromTelegram(page) {
  await page.addInitScript(() => window.localStorage.setItem('command-palette-tooltip-seen', 'true'));
  await page.goto('/#/Dashboard');
  await expect(page).toHaveURL(/#\/$/, { timeout: 15000 });
  await expect(page.getByTestId('today-list')).toBeVisible({ timeout: 15000 });
}

test('SC-PDL-01: a Telegram link opens the Dashboard with Due today on the first screen', async ({ page }) => {
  expect(page.viewportSize()).toEqual({ width: 320, height: 640 });
  const state = { open: [OK_POS, BREACHED] };
  await mockApp(page, state, []);
  await openFromTelegram(page);

  const dueToday = page.getByRole('heading', { name: 'Due today' });
  await expect(dueToday).toBeInViewport();
  const exits = page.getByTestId('today-group-exits');
  await expect(exits.getByTestId('today-item-exits-BRCH')).toContainText('STOP REACHED', { timeout: 10000 });
  await expect(exits.getByTestId('today-item-exits-MSFT')).toHaveCount(0);
  expect(await noSideScroll(page)).toBe(true);
});

test('SC-PDL-02: "Review exit" reaches the exit dialog, which fits the screen and submits', async ({ page }) => {
  const state = { open: [OK_POS, BREACHED] };
  const exitRequests = [];
  await mockApp(page, state, exitRequests);
  await openFromTelegram(page);

  const review = page.getByRole('link', { name: 'Review exit for BRCH' });
  await review.scrollIntoViewIfNeeded();
  await review.tap();
  await expect(page).toHaveURL(/#\/Positions/, { timeout: 15000 });

  const dialog = page.getByRole('dialog', { name: 'Exit Position' });
  await expect(dialog).toBeVisible({ timeout: 15000 });
  await expect(dialog).toContainText('BRCH');
  // The dialog fits the 320 px screen: no part of it is off to either side.
  const box = await dialog.boundingBox();
  expect(box.x).toBeGreaterThanOrEqual(0);
  expect(box.x + box.width).toBeLessThanOrEqual(320);

  const price = dialog.getByLabel(/Exit Price/i);
  await price.scrollIntoViewIfNeeded();
  await price.tap();
  await price.fill('136');
  await expect(price).toHaveValue('136');

  const confirm = dialog.getByRole('button', { name: 'Confirm Exit' });
  await confirm.scrollIntoViewIfNeeded();
  await expect(confirm).toBeInViewport();
  await confirm.tap();

  await expect(dialog).toBeHidden({ timeout: 10000 });
  expect(exitRequests).toHaveLength(1);
  expect(exitRequests[0].method).toBe('POST');
  expect(exitRequests[0].body).toMatchObject({ shares: 10, exit_price: 136 });
  expect(await noSideScroll(page)).toBe(true);
});

test('SC-PDL-03: Back from Positions returns to the Dashboard, not the redirect', async ({ page }) => {
  const state = { open: [OK_POS, BREACHED] };
  await mockApp(page, state, []);
  await openFromTelegram(page);
  await page.getByRole('link', { name: 'Review exit for BRCH' }).tap();
  await expect(page.getByRole('dialog', { name: 'Exit Position' })).toBeVisible({ timeout: 15000 });
  await page.keyboard.press('Escape');
  await expect(page.getByRole('dialog', { name: 'Exit Position' })).toBeHidden();
  await page.goBack();
  await expect(page).toHaveURL(/#\/$/, { timeout: 10000 });
  await expect(page.getByTestId('today-list')).toBeVisible({ timeout: 15000 });
});
