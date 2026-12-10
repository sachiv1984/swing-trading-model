/**
 * v9.15 ST-11 (BLG-FE-248, EPIC-02) — one name per page across sidebar, heading and palette.
 *
 * Spec: docs/reference/glossary.md §UI Labels (v1.3); rule: site-structure-phase1/decision_record.md §3.1
 * Label source in code: src/lib/pageLabels.js
 *
 *   SC-PL-01  For each page with a sidebar entry, the sidebar link text equals the page heading (AC 1)
 *   SC-PL-02  The command palette lists each palette page under the same label (AC 1), including
 *             the new Replay and Notifications entries
 *   SC-PL-02b The palette opens Strategy vs backtest (alias "Strategy Benchmark") and Ticker Universe at their new routes (ST-08, v9.18)
 *   SC-PL-03  The keyboard-shortcut legend uses "New position", not "New trade" (glossary trade/position rule)
 *
 * Infrastructure: page.route() network interception — no live backend required.
 * ROUTING NOTE: App uses HashRouter — navigate via page.goto('/#/PageKey').
 */

'use strict';

const { test, expect } = require('./fixtures/api-status-guard');

const API = 'http://localhost:8000';

// [route hash, canonical label] for every page with a sidebar entry
// (navigation.md v2.3 §Page Placement — 20 entries; ST-01, BLG-FE-250, v9.16
// added Research and Trade Plans; ST-05, BLG-FE-258, v9.17 replaced Trade
// Reflections and Red Flag Journal with Journal; ST-06, BLG-FE-259, v9.17
// replaced Analytics and Reports with Performance — 19 entries; ST-08, BLG-FE-323,
// v9.18 moved Strategy Benchmark and Ticker Universe out of the sidebar — 17).
const SIDEBAR_PAGES = [
  ['/#/', 'Dashboard'],
  ['/#/Positions', 'Positions'],
  ['/#/TradeEntry', 'Trade Entry'],
  ['/#/TradeHistory', 'Trade History'],
  ['/#/Journal', 'Journal'],
  ['/#/Performance', 'Performance'],
  ['/#/Replay', 'Replay'],
  ['/#/RiskDashboard', 'Risk Dashboard'],
  ['/#/Signals', 'Signals'],
  ['/#/Screener', 'Screener'],
  ['/#/Watchlist', 'Watchlist'],
  ['/#/Research', 'Research'],
  ['/#/TradePlans', 'Trade Plans'],
  ['/#/Settings', 'Settings'],
  ['/#/SystemStatus', 'System Status'],
  ['/#/WeeklyDigest', 'Weekly Digest'],
  ['/#/notifications', 'Notifications'],
];

const PALETTE_ONLY_PAGES = [
  ['TradePlan', 'Trade Plan'],
  // navigation.md v2.5 (ST-08, v9.18): no sidebar entry, still in the palette.
  ['TickerUniverse', 'Ticker Universe'],
  ['StrategyVsBacktest', 'Strategy vs backtest'],
  // navigation.md v2.8 (ST-01, v9.19): reached from the sidebar footer, not a sidebar area item.
  ['Help', 'How this works'],
];

test.beforeEach(async ({ page }) => {
  await page.route(new RegExp(`${API}/`), (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: [] }) })
  );
  await page.route(`${API}/positions`, (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify([]) })
  );
  await page.route(/localhost:8000\/notifications\?page=/, (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: { notifications: [], has_more: false } }) })
  );
});

for (const [hash, label] of SIDEBAR_PAGES) {
  test(`SC-PL-01: ${label} — sidebar label equals page heading`, async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 900 });
    await page.goto(hash);
    await expect(page.getByRole('heading', { level: 1, name: label, exact: true })).toBeVisible({ timeout: 15000 });
    const sidebar = page.getByRole('complementary');
    const link = sidebar.getByRole('link', { name: label, exact: true }).first();
    // navigation.md v2.0 §Default Expansion: the active area is always expanded,
    // so the current page's own entry is visible without expanding anything.
    await expect(link).toBeVisible();
  });
}

test('SC-PL-02: the palette lists every palette page under its canonical label', async ({ page }) => {
  await page.goto('/#/Positions');
  await page.waitForLoadState('domcontentloaded');
  await page.keyboard.press('Control+k');
  const input = page.getByTestId('command-palette-input');
  await expect(input).toBeVisible();
  const all = [...SIDEBAR_PAGES.map(([, label]) => label), ...PALETTE_ONLY_PAGES.map(([, label]) => label)];
  for (const label of all) {
    await input.fill(label);
    await expect(page.getByRole('option', { name: label, exact: true })).toHaveCount(1);
  }
  // Superseded labels are gone (ST-05, v9.17: journal.md JA-14).
  for (const old of ['Trade Reflection', 'Trade Reflections', 'Red Flag Journal', 'Analytics', 'Reports']) {
    await input.fill(old);
    await expect(page.getByRole('option', { name: old, exact: true })).toHaveCount(0);
  }
});

test('SC-PL-02b: the palette opens the moved pages at their new homes; "Strategy Benchmark" is a search alias', async ({ page }) => {
  await page.goto('/#/Positions');
  await page.waitForLoadState('domcontentloaded');
  await page.keyboard.press('Control+k');
  const input = page.getByTestId('command-palette-input');
  await input.fill('Strategy Benchmark');
  await expect(page.getByRole('option', { name: 'Strategy vs backtest', exact: true })).toHaveCount(1);
  await page.getByRole('option', { name: 'Strategy vs backtest', exact: true }).click();
  await expect(page).toHaveURL(/#\/Performance\?section=strategy-vs-backtest$/);
  await expect(page.locator('#strategy-vs-backtest > h2')).toBeVisible({ timeout: 15000 });

  await page.keyboard.press('Control+k');
  await page.getByTestId('command-palette-input').fill('Ticker Universe');
  await page.getByRole('option', { name: 'Ticker Universe', exact: true }).click();
  await expect(page).toHaveURL(/#\/settings\/ticker-universe$/);
  await expect(page.getByRole('heading', { level: 1, name: 'Ticker Universe', exact: true })).toBeVisible({ timeout: 15000 });
});

test('SC-PL-03: the shortcut legend says "New position"', async ({ page }) => {
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.goto('/#/Positions');
  await expect(page.getByText('New position', { exact: true })).toBeVisible({ timeout: 10000 });
  await expect(page.getByText('New trade', { exact: true })).toHaveCount(0);
});
