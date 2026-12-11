/**
 * Tabular (fixed-width) numerals — ST-10 (EPIC-01, v9.19, BLG-FE-322)
 *
 * Decision record docs/design/2026-12-10__release-v9.19/polish-and-motion/
 * decision_record.md §6, amended by ruling 2026-12-11: tabular-nums is set
 * app-wide on body (design_system.md v1.34 §Typography).
 *
 * Covers:
 *   SC-TAB-01  Positions: a table cell with a price renders tabular-nums; so does a grid-view card
 *   SC-TAB-02  Dashboard: a figure in a Dashboard card renders tabular-nums
 *   SC-TAB-03  Performance: a summary card value and a table cell render tabular-nums
 *   SC-TAB-04  Trade History: a table cell with a P&L renders tabular-nums
 *   SC-TAB-05  App-wide: body, a Signals card price outside any table or shared card, and a native
 *             button and input (the browser resets these; EPIC-01 DoQ review), render tabular-nums
 */

'use strict';

const { test, expect } = require('./fixtures/api-status-guard');
const { stubPositionsPage, makePosition } = require('./fixtures/positions-table');
const routed = require('./fixtures/routed-pages-populated');
const { mockAnalyticsMetrics } = require('./fixtures/analytics-metrics');
const { ALL_TRADES, ANALYTICS_SETTINGS } = require('./mocks/analytics-mock-data');

const API = 'http://localhost:8000';
const json = (body) => ({ status: 200, contentType: 'application/json', body: JSON.stringify(body) });
const numeric = (el) => getComputedStyle(el).fontVariantNumeric;

async function catchAll(page) {
  await page.route(new RegExp(`${API}/`), (r) => r.fulfill(json({ status: 'ok', data: [] })));
}

const POSITIONS = [
  makePosition({ id: 'p1', ticker: 'AAPL', entry_price: 101.11, current_price: 187.45, current_price_native: 187.45 }),
  makePosition({ id: 'p2', ticker: 'MSFT', entry_price: 311.0, current_price: 409.8, current_price_native: 409.8 }),
];

test('SC-TAB-01: Positions table cells and grid cards use tabular numerals', async ({ page }) => {
  await catchAll(page);
  await stubPositionsPage(page, POSITIONS);
  await page.goto('/#/Positions');
  const tableView = page.getByRole('button', { name: 'Table view' });
  await expect(tableView).toBeVisible({ timeout: 15000 });
  if ((await tableView.getAttribute('aria-pressed')) !== 'true') await tableView.click();
  const cell = page.locator('table td').filter({ hasText: /\d/ }).first();
  await expect(cell).toBeVisible({ timeout: 15000 });
  expect(await cell.evaluate(numeric)).toContain('tabular-nums');
  const grid = page.getByRole('button', { name: 'Grid view' });
  if ((await grid.getAttribute('aria-pressed')) !== 'true') await grid.click();
  const card = page.locator('[data-position-id="p1"]');
  await expect(card).toBeVisible({ timeout: 10000 });
  const figure = card.getByText(/\d/).first();
  expect(await figure.evaluate(numeric)).toContain('tabular-nums');
});

test('SC-TAB-02: a Dashboard card figure uses tabular numerals', async ({ page }) => {
  await catchAll(page);
  await stubPositionsPage(page, POSITIONS);
  await page.goto('/#/');
  const heading = page.getByRole('heading', { name: /open positions/i }).first();
  await expect(heading).toBeVisible({ timeout: 15000 });
  const card = heading.locator('xpath=..');
  const figure = card.getByText(/\d/).first();
  await expect(figure).toBeVisible();
  expect(await figure.evaluate(numeric)).toContain('tabular-nums');
});

test('SC-TAB-03: Performance summary card and table cell use tabular numerals', async ({ page }) => {
  await catchAll(page);
  await page.route(`${API}/trades`, (r) => r.fulfill(json(ALL_TRADES)));
  await page.route(`${API}/settings`, (r) => r.fulfill(json(ANALYTICS_SETTINGS)));
  await mockAnalyticsMetrics(page, { trades: ALL_TRADES });
  await page.goto('/#/Performance');
  const cards = page.getByTestId('performance-summary-cards');
  await expect(cards).toBeVisible({ timeout: 20000 });
  const value = cards.getByText(/\d/).first();
  expect(await value.evaluate(numeric)).toContain('tabular-nums');
  const cell = page.locator('table td').filter({ hasText: /\d/ }).first();
  await cell.scrollIntoViewIfNeeded();
  await expect(cell).toBeVisible({ timeout: 15000 });
  expect(await cell.evaluate(numeric)).toContain('tabular-nums');
});

test('SC-TAB-04: Trade History P&L cells use tabular numerals', async ({ page }) => {
  await catchAll(page);
  await page.route(`${API}/trades`, (r) => r.fulfill(json(ALL_TRADES)));
  await page.route(`${API}/settings`, (r) => r.fulfill(json(ANALYTICS_SETTINGS)));
  await page.goto('/#/TradeHistory');
  const cell = page.locator('table td').filter({ hasText: /[£$]\s?-?\d|\d+\.\d{2}/ }).first();
  await expect(cell).toBeVisible({ timeout: 15000 });
  expect(await cell.evaluate(numeric)).toContain('tabular-nums');
});

test('SC-TAB-05: tabular numerals apply app-wide, including a Signals card price', async ({ page }) => {
  await routed.mockSignals(page);
  await page.goto('/#/Signals');
  expect(await page.locator('body').evaluate(numeric)).toBe('tabular-nums');
  // A figure the per-element build missed (review, 2026-12-11): the signal card's price.
  const price = page.getByText(/^[£$]\s?\d[\d,]*\.\d{2}$/).first();
  await expect(price).toBeVisible({ timeout: 15000 });
  expect(await price.evaluate(numeric)).toContain('tabular-nums');
  // Form controls: the browser's own styles reset font-variant-numeric unless inherited.
  const control = page.locator('main button, main input').first();
  await expect(control).toBeAttached();
  expect(await control.evaluate(numeric)).toContain('tabular-nums');
  expect(
    await page.evaluate(() => {
      const i = document.createElement('input');
      document.querySelector('main').appendChild(i);
      const v = getComputedStyle(i).fontVariantNumeric;
      i.remove();
      return v;
    })
  ).toContain('tabular-nums');
});
