/**
 * One solid primary button — ST-09 (EPIC-01, v9.19, BLG-FE-321)
 *
 * Decision record docs/design/2026-12-10__release-v9.19/polish-and-motion/
 * decision_record.md §5; design_system.md v1.32 §Buttons (button variants,
 * selected state — ruling 2026-12-11).
 *
 * Covers:
 *   SC-PBT-01  Touched pages, light and dark: no button or link has a gradient background
 *   SC-PBT-02  Primary buttons render the --primary fill with --primary-foreground text, both themes
 *   SC-PBT-03  Positions grid/table view toggle: neutral selected state with aria-pressed
 *   SC-PBT-04  Watchlist market picker and price alert condition picker: neutral selected state with aria-pressed
 *   SC-PBT-05  Sidebar active page link: neutral fill, no gradient, aria-current
 *
 * Contrast on the touched pages is covered by accessibility-axe-scan.spec.js
 * (every routed page, both themes); SC-PBT-02 checks the button colours directly.
 */

'use strict';

const { test, expect } = require('./fixtures/api-status-guard');
const routed = require('./fixtures/routed-pages-populated');
const { TD_PREFS_ALL_ON } = require('./mocks/notifications-mock-data');

// The catch-all answers [] for preferences, which the page cannot render.
async function mockPreferences(page) {
  await routed.catchAll(page);
  await page.route(/\/notifications\/preferences/, (r) =>
    r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(TD_PREFS_ALL_ON) }));
}

// --primary / --primary-foreground (src/index.css): light 0 0% 9% on 0 0% 98%, dark the reverse.
const PRIMARY = { light: 'rgb(23, 23, 23)', dark: 'rgb(250, 250, 250)' };
const PRIMARY_FG = { light: 'rgb(250, 250, 250)', dark: 'rgb(23, 23, 23)' };

const PAGES = [
  { route: 'Settings', mock: routed.catchAll, primary: /^Save/ },
  { route: 'Positions', mock: routed.catchAll },
  { route: 'TradePlans', mock: routed.mockTradePlans },
  { route: 'Signals', mock: routed.mockSignals },
  { route: 'Watchlist', mock: routed.mockWatchlist, primary: /^Add Ticker$/ },
  { route: 'notifications/preferences', mock: mockPreferences, primary: /^Add price alert$/ },
  { route: 'SystemStatus', mock: routed.mockSystemStatus },
  { route: 'TradeEntry', mock: routed.catchAll },
  { route: 'Performance', mock: routed.mockPerformance },
];

async function setTheme(page, theme) {
  await page.addInitScript((t) => window.localStorage.setItem('theme', t), theme);
}

async function gradientControls(page) {
  return page.evaluate(() =>
    [...document.querySelectorAll('button, a, [role="button"], [role="tab"]')]
      .filter((el) => /gradient/.test(getComputedStyle(el).backgroundImage))
      .map((el) => `${el.tagName} "${(el.textContent || el.getAttribute('aria-label') || '').trim().slice(0, 40)}"`));
}

for (const theme of ['light', 'dark']) {
  for (const p of PAGES) {
    test(`SC-PBT-01: ${p.route} (${theme}) has no gradient button or link`, async ({ page }) => {
      await setTheme(page, theme);
      await p.mock(page);
      await page.goto(`/#/${p.route}`);
      await expect(page.getByRole('heading', { level: 1 }).first()).toBeVisible({ timeout: 15000 });
      await page.waitForLoadState('networkidle');
      expect(await gradientControls(page)).toEqual([]);
      if (p.primary) {
        const btn = page.getByRole('button', { name: p.primary }).first();
        await expect(btn).toBeVisible();
        const c = await btn.evaluate((el) => ({ bg: getComputedStyle(el).backgroundColor, fg: getComputedStyle(el).color }));
        expect(c.bg, 'SC-PBT-02 fill').toBe(PRIMARY[theme]);
        expect(c.fg, 'SC-PBT-02 text').toBe(PRIMARY_FG[theme]);
      }
    });
  }
}

test('SC-PBT-03: Positions view toggle shows the neutral selected state', async ({ page }) => {
  await routed.catchAll(page);
  await page.goto('/#/Positions');
  const grid = page.getByRole('button', { name: 'Grid view' });
  const table = page.getByRole('button', { name: 'Table view' });
  await expect(grid).toBeVisible({ timeout: 15000 });
  const pressed = (await grid.getAttribute('aria-pressed')) === 'true' ? grid : table;
  const other = pressed === grid ? table : grid;
  await expect(other).toHaveAttribute('aria-pressed', 'false');
  await expect(pressed).toHaveClass(/bg-secondary/);
  await expect(pressed).toHaveClass(/border-primary/);
  // Review fix: keyboard focus on the selected toggle adds a 2 px ring with an
  // offset, distinct from its 1 px selected border.
  const noFocus = await pressed.evaluate((el) => getComputedStyle(el).boxShadow);
  await page.keyboard.press('Shift');
  await pressed.focus();
  const focused = await pressed.evaluate((el) => getComputedStyle(el).boxShadow);
  expect(focused).not.toBe(noFocus);
  expect(focused).toMatch(/0px 0px 0px 4px/);
  await pressed.blur();
  await other.click();
  await expect(other).toHaveAttribute('aria-pressed', 'true');
  await expect(other).toHaveClass(/bg-secondary/);
  await expect(pressed).toHaveAttribute('aria-pressed', 'false');
});

test('SC-PBT-04: Watchlist market and price alert condition pickers show the neutral selected state', async ({ page }) => {
  await routed.mockWatchlist(page);
  await page.goto('/#/Watchlist');
  await page.getByRole('button', { name: 'Add Ticker' }).first().click({ timeout: 15000 });
  const dialog = page.getByRole('dialog');
  const us = dialog.getByRole('button', { name: 'US', exact: true });
  const uk = dialog.getByRole('button', { name: 'UK', exact: true });
  await expect(us).toBeVisible();
  await uk.click();
  await expect(uk).toHaveAttribute('aria-pressed', 'true');
  await expect(uk).toHaveClass(/bg-secondary/);
  await expect(uk).toHaveClass(/border-primary/);
  await expect(us).toHaveAttribute('aria-pressed', 'false');
  expect(await gradientControls(page)).toEqual([]);

  await page.unrouteAll({ behavior: 'ignoreErrors' });
  await mockPreferences(page);
  await page.goto('/#/notifications/preferences');
  await page.getByRole('button', { name: 'Add price alert' }).first().click({ timeout: 15000 });
  const below = page.getByRole('button', { name: /^below$/i });
  const above = page.getByRole('button', { name: /^above$/i });
  await below.click();
  await expect(below).toHaveAttribute('aria-pressed', 'true');
  await expect(below).toHaveClass(/bg-secondary/);
  await expect(above).toHaveAttribute('aria-pressed', 'false');
  expect(await gradientControls(page)).toEqual([]);
});

for (const theme of ['light', 'dark']) {
  test(`SC-PBT-05: sidebar active page link is neutral (${theme})`, async ({ page }) => {
    await setTheme(page, theme);
    await routed.mockSignals(page);
    await page.goto('/#/Signals');
    const active = page.locator('nav a[aria-current="page"]').first();
    await expect(active).toBeVisible({ timeout: 15000 });
    await expect(active).toHaveClass(/bg-secondary/);
    await expect(active).toHaveClass(/border-l-primary/);
    expect(await active.evaluate((el) => getComputedStyle(el).backgroundImage)).toBe('none');
  });
}
