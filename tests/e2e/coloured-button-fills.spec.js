/**
 * E2E: Coloured Button fills render as authored — ST-25 (EPIC-04, v9.13, BLG-FE-221)
 *
 * cn() now merges classes with tailwind-merge, so a <Button>'s colour
 * className replaces the default variant's bg-primary instead of racing it in
 * CSS order. Each listed site renders its authored fill in both themes, and a
 * scoped axe color-contrast check passes on it.
 *
 * Scenarios (each runs in dark and light theme):
 *   SC-CBF-01  Screener "Add to Watchlist" confirm — emerald-700
 *   SC-CBF-02  Screener empty-state "Run Screener" — emerald-700
 *   SC-CBF-03  Trade Plans delete confirm — rose-600
 *   SC-CBF-04  Trade Plan "Abandon Plan" submit — amber-700
 *
 * v9.20 ST-08 (EPIC-01, BLG-QA-232): the ST-25 decision record §2.2 states no
 * test covered. Each runs in both themes with a scoped axe color-contrast check
 * at rest and while hovered:
 *   SC-CBF-05  Hover on the seven rose-600 confirm buttons is rose-700
 *              rgb(190, 18, 60): (a) Trade Plans delete, (b) Exit dialog Confirm
 *              Exit, (c) Daily Monitor Exit Selected, (d) Trade Plans Bulk
 *              Delete confirm, (e) Trade History saved-filter Delete, (f)
 *              Watchlist Remove, (g) custom price alert Delete
 *   SC-CBF-06  Cash Management "Add Funds" emerald-700 (hover emerald-800) and
 *              "Withdraw Funds" rose-600 (hover rose-700), white text
 *   SC-CBF-07  System Status "Refresh Health" text is white in dark theme
 *              (text-app-fg, --app-fg #ffffff since v9.19; was text-white)
 *
 * Design source: docs/design/2026-10-16__release-v9.13/coloured-button-fills/decision_record.md §5
 * Infrastructure: page.route() network interception — no live backend required.
 * ROUTING NOTE: App uses HashRouter. ALL navigation via page.goto('/#/<Page>')
 */

'use strict';

const { test, expect } = require('./fixtures/api-status-guard');
const AxeBuilder = require('@axe-core/playwright').default;
const routed = require('./fixtures/routed-pages-populated');
const { priceAlertsListOk, priceAlert } = require('./fixtures/api-mocks');

const API = 'http://localhost:8000';
const EMERALD_700 = 'rgb(4, 120, 87)';
const ROSE_600 = 'rgb(225, 29, 72)';
const AMBER_700 = 'rgb(180, 83, 9)';
const ROSE_700 = 'rgb(190, 18, 60)';
const EMERALD_800 = 'rgb(6, 95, 70)';
const WHITE = 'rgb(255, 255, 255)';

const json = (body, status = 200) => ({ status, contentType: 'application/json', body: JSON.stringify(body) });

async function stubCommon(page) {
  // Catch-all registered FIRST (LIFO — specific mocks registered after take precedence)
  await page.route(new RegExp(`${API}/`), (r) => r.fulfill(json({ status: 'ok', data: [] })));
  await page.route(`${API}/alerts/history`, (r) => r.fulfill(json({ data: { evaluations: [] } })));
  await page.route(`${API}/portfolio/**`, (r) => r.fulfill(json({ ok: true, data: {} })));
  await page.route(`${API}/notifications**`, (r) => r.fulfill(json({ data: [] })));
}

async function expectContrast(button) {
  const page = button.page();
  // Wait out finite animations (dialog open, colour transitions) so axe reads settled colours.
  await page.waitForFunction(() => document.getAnimations()
    .every((a) => a.playState !== 'running' || a.effect?.getTiming().iterations === Infinity));
  // Fixed wait: lets colours and layout settle; no DOM event marks the end.
  await page.waitForTimeout(200);
  await button.evaluate((el) => el.setAttribute('data-cbf-target', ''));
  const results = await new AxeBuilder({ page }).include('[data-cbf-target]').withRules(['color-contrast']).analyze();
  expect(results.violations).toEqual([]);
  await button.evaluate((el) => el.removeAttribute('data-cbf-target'));
}

async function expectFillAndContrast(button, colour) {
  await expect(button).toBeVisible({ timeout: 8000 });
  await expect(button).toHaveCSS('background-color', colour);
  await expect(button).toHaveCSS('color', WHITE);
  await expectContrast(button);
}

/** Rest fill and contrast, then hover: the hover fill, white text and contrast while hovered. */
async function expectRestAndHover(button, rest, hover) {
  await expectFillAndContrast(button, rest);
  await button.hover();
  await expect(button).toHaveCSS('background-color', hover);
  await expect(button).toHaveCSS('color', WHITE);
  await expectContrast(button);
}

const SCREENER_ROW = {
  ticker: 'AAPL', market: 'US', price: 175.5, currency: 'USD', atr: 3.2, atr_pct: 1.83,
  regime_status: 'risk_on', signal_score: 0.82, sector: 'Technology',
  proximity_to_entry_zone: 'near_entry', news_headline_count: 0,
};
const PLANS = [
  { id: 'plan-1', ticker: 'AAPL', market: 'US', status: 'draft', r_target: 2.5, setup_thesis: 'Breakout above resistance', updated_at: new Date().toISOString() },
];

for (const theme of ['dark', 'light']) {
  test.describe(`Coloured Button fills (ST-25) — ${theme} theme`, () => {
    test.beforeEach(async ({ page }) => {
      await page.addInitScript((t) => window.localStorage.setItem('theme', t), theme);
      await stubCommon(page);
    });

    test(`SC-CBF-01 (${theme}): Screener "Add to Watchlist" renders emerald-700`, async ({ page }) => {
      await page.route(`${API}/screener/results**`, (r) =>
        r.fulfill(json({ results: [SCREENER_ROW], run_id: 'r1', run_timestamp: new Date().toISOString(), total: 1, limit: 200, offset: 0 })));
      await page.route(`${API}/watchlist`, (r) => r.fulfill(json({ items: [] })));
      await page.goto('/#/Screener');
      await expect(page.getByText('AAPL')).toBeVisible({ timeout: 8000 });
      await page.getByRole('button', { name: /add.*watchlist|watchlist/i }).first().click();
      await expectFillAndContrast(page.getByRole('button', { name: 'Add to Watchlist', exact: true }).last(), EMERALD_700);
    });

    test(`SC-CBF-02 (${theme}): Screener empty-state "Run Screener" renders emerald-700`, async ({ page }) => {
      await page.route(`${API}/screener/results**`, (r) =>
        r.fulfill(json({ results: [], run_id: null, run_timestamp: null, total: 0, limit: 200, offset: 0 })));
      await page.goto('/#/Screener');
      await expectFillAndContrast(page.getByRole('button', { name: 'Run Screener', exact: true }).last(), EMERALD_700);
    });

    test(`SC-CBF-03 (${theme}): Trade Plans delete confirm renders rose-600`, async ({ page }) => {
      await page.route(`${API}/trade-plans`, (r) => r.fulfill(json({ data: PLANS })));
      await page.goto('/#/TradePlans');
      const row = page.locator('tr').filter({ hasText: 'AAPL' });
      await expect(row).toBeVisible({ timeout: 8000 });
      await row.getByRole('button').last().click();
      await expectFillAndContrast(page.getByRole('button', { name: 'Delete', exact: true }), ROSE_600);
    });

    test(`SC-CBF-04 (${theme}): Trade Plan "Abandon Plan" renders amber-700`, async ({ page }) => {
      await page.route(`${API}/trade-plans/plan-1`, (r) => r.fulfill(json({ data: PLANS[0] })));
      await page.route(`${API}/trade-plans/by-position/**`, (r) => r.fulfill(json({ data: [] })));
      await page.goto('/#/TradePlan?edit=plan-1&ticker=AAPL&market=US');
      await page.getByRole('button', { name: /abandon plan/i }).click();
      await page.getByPlaceholder(/min 10 characters/i).fill('Setup invalidated by market conditions shift');
      await expectFillAndContrast(page.getByRole('button', { name: /^abandon plan$/i }).last(), AMBER_700);
    });

    // ---- v9.20 ST-08 (BLG-QA-232) --------------------------------------------------

    test(`SC-CBF-05a (${theme}): Trade Plans delete confirm hovers rose-700`, async ({ page }) => {
      await page.route(`${API}/trade-plans`, (r) => r.fulfill(json({ data: PLANS })));
      await page.goto('/#/TradePlans');
      await page.getByRole('button', { name: 'Delete trade plan for AAPL' }).click();
      await expectRestAndHover(page.getByRole('button', { name: 'Delete', exact: true }), ROSE_600, ROSE_700);
    });

    test(`SC-CBF-05b/c (${theme}): Daily Monitor "Exit Selected" and the Exit dialog "Confirm Exit" hover rose-700`, async ({ page }) => {
      await routed.mockDailyMonitor(page);
      await page.goto('/#/Positions');
      await page.getByTestId('daily-monitor-button').click();
      const monitor = page.getByRole('dialog');
      await expect(monitor.getByRole('heading', { name: 'Daily Position Monitor' })).toBeVisible({ timeout: 10000 });
      await monitor.getByText('STOP', { exact: true }).click();
      const exitSelected = page.getByRole('button', { name: 'Exit Selected' });
      await expectRestAndHover(exitSelected, ROSE_600, ROSE_700);
      await exitSelected.click();
      const confirm = page.getByRole('button', { name: 'Confirm Exit' });
      await expect(confirm).toBeEnabled({ timeout: 8000 });
      await expectRestAndHover(confirm, ROSE_600, ROSE_700);
    });

    test(`SC-CBF-05d (${theme}): Trade Plans "Bulk Delete" confirm hovers rose-700`, async ({ page }) => {
      await routed.mockTradePlans(page);
      await page.goto('/#/TradePlans');
      await page.getByRole('checkbox', { name: 'Select AAA' }).click();
      await page.getByRole('button', { name: 'Bulk Delete', exact: true }).click();
      await expectRestAndHover(page.getByRole('button', { name: 'Bulk Delete', exact: true }).last(), ROSE_600, ROSE_700);
    });

    test(`SC-CBF-05e (${theme}): Trade History saved-filter "Delete" hovers rose-700`, async ({ page }) => {
      await page.route(`${API}/trades`, (r) => r.fulfill(json({ status: 'ok', data: [] })));
      await page.route(`${API}/saved-filters`, (r) => r.fulfill(json({ status: 'ok', data: [
        { id: 'sf-1', name: 'UK Only', filter_state: { market: 'UK', result: 'all', dateFrom: '', dateTo: '', tags: [] },
          created_at: '2026-07-20T10:00:00Z', updated_at: '2026-07-20T10:00:00Z' },
      ] })));
      await page.goto('/#/TradeHistory');
      await page.getByRole('combobox', { name: 'Saved filters' }).click();
      await page.getByRole('button', { name: 'Delete preset UK Only' }).click();
      // v9.20 ST-31: the list now closes itself when the confirm opens (no Escape needed).
      await expect(page.getByText("Delete preset 'UK Only'?")).toBeVisible();
      await expectRestAndHover(page.getByRole('button', { name: 'Delete', exact: true }), ROSE_600, ROSE_700);
    });

    test(`SC-CBF-05f (${theme}): Watchlist "Remove" confirm hovers rose-700`, async ({ page }) => {
      await routed.mockWatchlist(page);
      await page.goto('/#/Watchlist');
      await page.locator('main').getByRole('button', { name: /AAPL/ }).first().click();
      await page.getByRole('button', { name: 'Remove from Watchlist' }).click();
      await expectRestAndHover(page.getByRole('button', { name: 'Remove', exact: true }), ROSE_600, ROSE_700);
    });

    test(`SC-CBF-05g (${theme}): custom price alert "Delete" hovers rose-700`, async ({ page }) => {
      // Preferences page payloads as custom-price-alerts.spec.js mockCommon.
      await page.route(/\/notifications\?page=/, (r) => r.fulfill(json({ status: 'ok', data: { notifications: [], has_more: false } })));
      await page.route(/\/notifications\/preferences/, (r) => r.fulfill(json({ status: 'ok', data: { preferences: [
        { alert_type: 'stop_loss_approach', email_enabled: true },
        { alert_type: 'grace_period_warning', email_enabled: true },
        { alert_type: 'market_regime_change', email_enabled: true },
        { alert_type: 'daily_portfolio_summary', email_enabled: true },
      ] } })));
      await page.route(/\/alerts\/rules$/, (r) => r.fulfill(json({ status: 'ok', data: [] })));
      await page.route(/\/price-alerts$/, (r) => r.fulfill(json(priceAlertsListOk([
        priceAlert({ id: 'pa-1', ticker: 'AAPL', condition: 'above', threshold_price: 150.0, active: true, triggered_at: null,
          created_at: '2026-07-17T12:00:00Z', updated_at: '2026-07-17T12:00:00Z' }),
      ]))));
      await page.goto('/#/notifications/preferences');
      const row = page.locator('div.flex.items-center.justify-between').filter({ hasText: 'AAPL' });
      await expect(row.first()).toBeVisible({ timeout: 8000 });
      await row.last().getByRole('button').last().click();
      await expect(page.getByText('Delete price alert for AAPL?')).toBeVisible();
      await expectRestAndHover(page.getByRole('button', { name: 'Delete', exact: true }), ROSE_600, ROSE_700);
    });

    test(`SC-CBF-06 (${theme}): Cash Management "Add Funds" and "Withdraw Funds" fills, hovers and white text`, async ({ page }) => {
      await routed.mockCashManagement(page);
      await page.goto('/#/Positions');
      await page.getByTestId('cash-management-trigger-desktop').click();
      const dialog = page.getByRole('dialog');
      await dialog.getByLabel('Amount (£)').fill('250');
      await expectRestAndHover(dialog.getByRole('button', { name: 'Add Funds' }), EMERALD_700, EMERALD_800);
      await dialog.getByRole('tab', { name: 'Withdraw' }).click();
      await dialog.getByLabel('Amount (£)').fill('100');
      await expectRestAndHover(dialog.getByRole('button', { name: 'Withdraw Funds' }), ROSE_600, ROSE_700);
    });

    if (theme === 'dark') {
      test('SC-CBF-07 (dark): System Status "Refresh Health" text is white', async ({ page }) => {
        await routed.mockSystemStatus(page);
        await page.goto('/#/SystemStatus');
        const refresh = page.getByRole('button', { name: 'Refresh Health' });
        await expect(refresh).toBeVisible({ timeout: 8000 });
        await expect(refresh).toHaveCSS('color', WHITE);
        await expectContrast(refresh);
      });
    }
  });
}
