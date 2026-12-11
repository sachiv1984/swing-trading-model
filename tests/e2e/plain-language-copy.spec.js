/**
 * Plain-language copy fixes — Playwright tests
 * ST-05 (EPIC-01, v9.19, BLG-FE-310). Design record:
 * docs/design/2026-12-10__release-v9.19/plain-language-copy/decision_record.md §3 (rows 1–11).
 * Rows 3, 6, 9 and 11 are asserted in gate-progress, reports-theme-fix-si02-unrealised-pnl,
 * strategy-benchmark and performance specs; row 5 (regime label) in trade-plan.spec.js
 * SC-TP-03..03d and src/lib/regime.test.js.
 *
 * Covers:
 *   SC-PLC-01  Dashboard subtitle "What the strategy says to do today" (row 1)
 *   SC-PLC-02  AI briefing empty state "Regenerate to get today's summary." (row 2)
 *   SC-PLC-03  Trade Entry description "Record a new position" (row 4)
 *   SC-PLC-04  Risk Dashboard fallback note "…showing the last saved figures." (row 7)
 *   SC-PLC-05  Settings description (row 8)
 *   SC-PLC-06  Research description on the landing page; none on the ticker error state (row 10, ruling)
 * Each case also asserts the old string does not render.
 */

'use strict';

const { test, expect } = require('./fixtures/api-status-guard');

const API = 'http://localhost:8000';
const json = (body, status = 200) => ({ status, contentType: 'application/json', body: JSON.stringify(body) });

async function mockAll(page, overrides = {}) {
  await page.route(new RegExp(`${API}/`), (route) => {
    const url = route.request().url();
    for (const [re, fulfil] of Object.entries(overrides)) {
      if (new RegExp(re).test(url)) return route.fulfill(fulfil);
    }
    if (url.includes('/market/status')) {
      return route.fulfill(json({ status: 'ok', data: { spy: { is_risk_on: true }, ftse: { is_risk_on: true } } }));
    }
    if (/\/positions(\?|$)/.test(url)) return route.fulfill(json([]));
    return route.fulfill(json({ status: 'ok', data: [] }));
  });
}

const h1 = (page, name) => page.getByRole('heading', { level: 1, name, exact: true });

test('SC-PLC-01: Dashboard subtitle says what the page is for', async ({ page }) => {
  await mockAll(page);
  await page.goto('/#/');
  await expect(h1(page, 'Dashboard')).toBeVisible({ timeout: 15000 });
  await expect(page.getByText('What the strategy says to do today', { exact: true })).toBeVisible();
  await expect(page.getByText('Session summary — live data')).toHaveCount(0);
});

test("SC-PLC-02: the empty AI briefing says \"Regenerate to get today's summary.\"", async ({ page }) => {
  await mockAll(page);
  await page.goto('/#/');
  const entry = page.getByTestId('nothing-to-show-ai-briefing');
  await expect(entry).toBeVisible({ timeout: 15000 });
  await entry.click();
  const card = page.getByTestId('ai-daily-briefing-card');
  await expect(card).toContainText("Regenerate to get today's summary.");
  await expect(card).not.toContainText('Click Regenerate');
});

test('SC-PLC-03: Trade Entry description is "Record a new position"', async ({ page }) => {
  await mockAll(page);
  await page.goto('/#/TradeEntry');
  await expect(page.getByText('Record a new position', { exact: true })).toBeVisible({ timeout: 15000 });
  await expect(page.getByText('Add a new trade to your portfolio')).toHaveCount(0);
});

test('SC-PLC-04: Risk Dashboard fallback note names the last saved figures', async ({ page }) => {
  await mockAll(page, { '/portfolio(\\?|$)': json({ status: 'error', message: 'boom' }, 500) });
  await page.goto('/#/RiskDashboard');
  await expect(page.getByText('Live heat unavailable — showing the last saved figures.', { exact: true }))
    .toBeVisible({ timeout: 15000 });
  await expect(page.getByText(/entity data fallback/)).toHaveCount(0);
});

test('SC-PLC-05: Settings description', async ({ page }) => {
  await mockAll(page);
  await page.goto('/#/Settings');
  await expect(page.getByText('Set fees, risk limits and preferences. Strategy parameters are shown for reference.', { exact: true }))
    .toBeVisible({ timeout: 15000 });
  await expect(page.getByText('Configure your strategy parameters and preferences')).toHaveCount(0);
});

test('SC-PLC-06: Research description on the landing page, not on the ticker error state', async ({ page }) => {
  // Row 10 placed at the landing page by ruling (2026-12-10): the error state said it above
  // "Market data service is currently unavailable".
  await mockAll(page, { '/research/': json({ status: 'error', message: 'boom' }, 503) });
  await page.goto('/#/Research');
  await expect(page.getByText('Everything about one ticker in one place, before you plan a trade', { exact: true }))
    .toBeVisible({ timeout: 15000 });
  await expect(page.getByText('Pre-trade research', { exact: true })).toHaveCount(0);
  await page.goto('/#/research/AAPL');
  await expect(h1(page, 'AAPL — Research')).toBeVisible({ timeout: 15000 });
  await expect(page.getByText(/Unable to load research data|Market data service is currently unavailable/)).toBeVisible();
  await expect(page.getByText('Everything about one ticker in one place, before you plan a trade')).toHaveCount(0);
  await expect(page.getByText('Pre-trade research', { exact: true })).toHaveCount(0);
});
