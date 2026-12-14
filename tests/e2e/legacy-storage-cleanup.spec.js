/**
 * v9.19 ST-17 (BLG-FE-319), EPIC-02 — the legacy placeholder data is no longer
 * written to localStorage, and keys left by earlier versions are removed on load.
 *
 *   SC-LSC-01  A browser holding the four legacy keys (as initializeData.js wrote them) has none
 *              of them after load; other keys (theme, palette tooltip) are kept
 *   SC-LSC-02  A fresh browser has none of the four keys after load and after a navigation
 *   SC-LSC-03  A key holding anything other than the seeded value (another app on the shared
 *              sachiv1984.github.io origin) is left alone (code review finding)
 *
 * Unit tests: src/lib/legacyStorage.test.js (key list, unrelated keys kept, storage that throws).
 *
 * Infrastructure: page.route() network interception — no live backend required.
 * ROUTING NOTE: App uses HashRouter — navigate via page.goto('/#/PageKey').
 */

'use strict';

const { test, expect } = require('./fixtures/api-status-guard');
const { catchAll } = require('./fixtures/routed-pages-populated');

const LEGACY_KEYS = ['portfolio_data', 'position_data', 'settings_data', 'marketregime_data'];
const readKeys = (page) => page.evaluate((keys) => keys.map((k) => localStorage.getItem(k)), LEGACY_KEYS);

test.beforeEach(async ({ page }) => {
  await catchAll(page);
});

test('SC-LSC-01: keys left by an earlier version are removed on load; other keys stay', async ({ page }) => {
  // Seed before the app's script runs, once only (addInitScript runs on every navigation).
  await page.addInitScript(() => {
    if (sessionStorage.getItem('lsc-seeded')) return;
    sessionStorage.setItem('lsc-seeded', '1');
    // The exact values src/utils/initializeData.js wrote before v9.19.
    localStorage.setItem('portfolio_data', JSON.stringify([{ id: '1', name: 'Main Portfolio', total_value: 10000, cash_balance: 5000, open_positions_value: 5000, total_pnl: 0, currency: 'GBP' }]));
    localStorage.setItem('position_data', '[]');
    localStorage.setItem('settings_data', '[]');
    localStorage.setItem('marketregime_data', JSON.stringify([{ id: '1', market: 'US', status: 'risk_on' }, { id: '2', market: 'UK', status: 'risk_on' }]));
    localStorage.setItem('theme', 'light');
    localStorage.setItem('command-palette-tooltip-seen', 'true');
  });
  await page.goto('/#/Help');
  await expect(page.locator('main h1')).toHaveText('How this works', { timeout: 15000 });

  expect(await readKeys(page)).toEqual([null, null, null, null]);
  expect(await page.evaluate(() => localStorage.getItem('theme'))).toBe('light');
  expect(await page.evaluate(() => localStorage.getItem('command-palette-tooltip-seen'))).toBe('true');
});

test('SC-LSC-02: a fresh browser gets none of the legacy keys', async ({ page }) => {
  await page.goto('/');
  await expect(page.locator('main h1')).toBeVisible({ timeout: 15000 });
  expect(await readKeys(page)).toEqual([null, null, null, null]);

  await page.goto('/#/Help');
  await expect(page.locator('main h1')).toHaveText('How this works', { timeout: 15000 });
  expect(await readKeys(page)).toEqual([null, null, null, null]);
});

test('SC-LSC-03: the same key holding other data is left alone', async ({ page }) => {
  await page.addInitScript(() => {
    if (sessionStorage.getItem('lsc-seeded')) return;
    sessionStorage.setItem('lsc-seeded', '1');
    localStorage.setItem('settings_data', '{"lang":"en"}');
    localStorage.setItem('position_data', '[]'); // the seeded value: removed
  });
  await page.goto('/#/Help');
  await expect(page.locator('main h1')).toHaveText('How this works', { timeout: 15000 });
  expect(await page.evaluate(() => localStorage.getItem('settings_data'))).toBe('{"lang":"en"}');
  expect(await page.evaluate(() => localStorage.getItem('position_data'))).toBeNull();
});
