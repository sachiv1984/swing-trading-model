/**
 * Modal Theming Token Conversion — ST-06 (BLG-FE-156, EPIC-01, v8.7)
 *
 * WatchlistModal.js, ExportModal.js, WidgetLibrary.js converted from
 * hardcoded bg-slate-900/text-white to the theme-aware bg-background/
 * text-foreground (WidgetLibrary: bg-popover/text-popover-foreground)
 * token pair, per design_system.md "Modal / Dialog Theming" (v1.9).
 *
 * PositionEntryModal.js (the 4th file named in the AC) has no reachable
 * mount point in the current app (dead import — nothing under src/
 * renders <PositionEntryModal>), so it cannot be driven via e2e
 * navigation. Code-reviewed only; backlog item filed for the
 * unreachability gap (see qa_evidence_EPIC-01.md).
 *
 * Navigation/trigger sequences for WidgetLibrary and ExportModal reuse the
 * proven working paths from dialog-classname-override-fixes.spec.js
 * (SC-DCO-01/02, SC-DCO-04, SC-DCO-07).
 *
 * Covers observable AC:
 *   SC-MTC-01  WatchlistModal — dark theme: background resolves to the dark
 *              --background token (unchanged from pre-fix visual)
 *   SC-MTC-02  WatchlistModal — light theme: background resolves to the
 *              light --background token, not slate-900 (fixed)
 *   SC-MTC-03  ExportModal — dark theme: background resolves to the dark
 *              --background token (unchanged)
 *   SC-MTC-04  ExportModal — light theme: background resolves to the light
 *              --background token, not slate-900 (fixed)
 *   SC-MTC-07  WatchlistModal and ExportModal, dark and light: the dialog's border
 *              and background resolve to the --border and --popover tokens and are
 *              not transparent (ST-85, BLG-QA-246, v9.22; replaces the coverage lost
 *              with WidgetLibrary.js, SC-MTC-05/06 and SC-TOK-04). Both dialogs use
 *              `bg-background`; --background and --popover hold one value in each
 *              theme, so this also fails if the two are ever set apart.
 *   SC-MTC-05/06  (WidgetLibrary) v9.15 ST-12 (BLG-FE-247): removed with the legacy widget Dashboard and WidgetLibrary.js.
 *
 * Infrastructure: Playwright page.route() network interception. No live backend.
 * ROUTING NOTE: App uses HashRouter — navigate via page.goto('/#/PageKey').
 */

'use strict';

const { test, expect } = require('./fixtures/api-status-guard');

const API = 'http://localhost:8000';

const SLATE_900_RGB = 'rgb(15, 23, 42)';

async function mockFallback(page) {
  await page.route(new RegExp(`${API}/`), (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: [] }) })
  );
}

async function mockDashboardPositions(page) {
  await page.route(`${API}/positions`, (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify([]) })
  );
}

async function setTheme(page, theme) {
  if (theme === 'light') {
    await page.addInitScript(() => window.localStorage.setItem('theme', 'light'));
  }
}

async function dialogBackgroundColor(page) {
  const dialog = page.getByRole('dialog');
  await expect(dialog).toBeVisible({ timeout: 10000 });
  return dialog.evaluate((el) => window.getComputedStyle(el).backgroundColor);
}

async function openWatchlistModal(page) {
  await page.route(`${API}/watchlist`, (route) => {
    if (route.request().method() === 'GET') {
      return route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: [] }) });
    }
    return route.continue();
  });
  await page.goto('/#/Watchlist');
  await expect(page.getByText('Your watchlist is empty')).toBeVisible({ timeout: 10000 });
  await page.getByRole('button', { name: 'Add Ticker' }).first().click();
  await expect(page.getByRole('heading', { name: 'Add Ticker to Watchlist' })).toBeVisible({ timeout: 5000 });
}

async function openExportModal(page) {
  await page.goto('/#/Performance?section=reports');
  await page.getByRole('button', { name: 'Export', exact: true }).click();
  await expect(page.getByRole('heading', { name: 'Export Report' })).toBeVisible({ timeout: 10000 });
}

test.describe('WatchlistModal theming (SC-MTC-01/02)', () => {
  test('SC-MTC-01: dark theme background unchanged from pre-fix visual', async ({ page }) => {
    await setTheme(page, 'dark');
    await mockFallback(page);
    await openWatchlistModal(page);
    const bg = await dialogBackgroundColor(page);
    expect(bg).not.toBe('rgba(0, 0, 0, 0)');
    expect(bg).not.toBe('transparent');
  });

  test('SC-MTC-02: light theme background is not the hardcoded dark slate-900 value', async ({ page }) => {
    await setTheme(page, 'light');
    await mockFallback(page);
    await openWatchlistModal(page);
    const bg = await dialogBackgroundColor(page);
    expect(bg).not.toContain(SLATE_900_RGB);
  });
});

test.describe('ExportModal theming (SC-MTC-03/04)', () => {
  test('SC-MTC-03: dark theme background unchanged from pre-fix visual', async ({ page }) => {
    await setTheme(page, 'dark');
    await mockFallback(page);
    await openExportModal(page);
    const bg = await dialogBackgroundColor(page);
    expect(bg).not.toBe('rgba(0, 0, 0, 0)');
    expect(bg).not.toBe('transparent');
  });

  test('SC-MTC-04: light theme background is not the hardcoded dark slate-900 value', async ({ page }) => {
    await setTheme(page, 'light');
    await mockFallback(page);
    await openExportModal(page);
    const bg = await dialogBackgroundColor(page);
    expect(bg).not.toContain(SLATE_900_RGB);
  });
});

test.describe('Dialog border and background tokens (SC-MTC-07)', () => {
  const DIALOGS = [['WatchlistModal', openWatchlistModal], ['ExportModal', openExportModal]];
  const EXPECTED = {
    // src/index.css: --border and --popover, light (:root) and dark (.dark)
    dark: { border: 'rgb(38, 38, 38)', popover: 'rgb(10, 10, 10)' },
    light: { border: 'rgb(229, 229, 229)', popover: 'rgb(255, 255, 255)' },
  };

  for (const [name, open] of DIALOGS) {
    for (const theme of ['dark', 'light']) {
      test(`SC-MTC-07 (${name}, ${theme}): border and background resolve to --border and --popover`, async ({ page }) => {
        await page.addInitScript((t) => window.localStorage.setItem('theme', t), theme);
        await mockFallback(page);
        await open(page);
        const seen = await page.getByRole('dialog').evaluate((el) => {
          // The browser resolves each token itself. EXPECTED pins the values, so
          // update it when src/index.css changes a token on purpose.
          const probe = document.createElement('div');
          el.appendChild(probe);
          const resolve = (token) => {
            probe.style.backgroundColor = '';
            probe.style.backgroundColor = `hsl(var(${token}))`;
            return window.getComputedStyle(probe).backgroundColor;
          };
          const tokens = { border: resolve('--border'), popover: resolve('--popover') };
          probe.remove();
          const style = window.getComputedStyle(el);
          return { tokens, border: style.borderTopColor, width: style.borderTopWidth, background: style.backgroundColor };
        });
        expect(seen.tokens).toEqual(EXPECTED[theme]);
        expect(seen.border).toBe(seen.tokens.border);
        expect(seen.width).toBe('1px');
        expect(seen.background).toBe(seen.tokens.popover);
      });
    }
  }
});
