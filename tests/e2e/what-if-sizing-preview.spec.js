/**
 * What-If Sizing Preview — Acceptance Tests (V-WHATIF-01..03)
 * ST-05 (BLG-FEAT-91, EPIC-02, v8.9) — Pre-commit "what-if" sizing/risk
 * simulator on the trade-plan form.
 *
 * AC-01: User can adjust stop distance/entry price on the trade-plan form
 *        and see position size, R at risk, and portfolio heat impact update
 *        live, before saving.
 * AC-03: No DB write occurs from interacting with the preview alone.
 *
 * (AC-02 — preview value matches what is actually saved — holds by
 * construction: the panel calls the identical POST /portfolio/size endpoint
 * PositionSizingWidget uses at order entry; covered by code reuse, not a
 * separate E2E assertion here.)
 *
 * Spec ref: docs/specs/frontend/pages/trade_plan.md §5d
 * Design source: docs/design/2026-08-17__release-v8.9/what-if-sizing-risk-simulator/ux_spec.md
 *
 * Infrastructure: Playwright page.route() network interception.
 * No live backend required.
 *
 * -------------------------------------------------------------------------
 * ROUTING NOTE: App uses HashRouter. ALL navigation must use page.goto('/#/…')
 */

'use strict';

const { test, expect } = require('./fixtures/api-status-guard');

const API = 'http://localhost:8000';

async function mockFallback(page) {
  await page.route(new RegExp(`${API}/`), (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: [] }) })
  );
}

async function mockMarketStatus(page) {
  await page.route(`${API}/market/status`, (route) =>
    route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({ status: 'ok', data: { spy: { is_risk_on: true }, ftse: { is_risk_on: true } } }),
    })
  );
}

async function mockSettings(page) {
  await page.route(`${API}/settings`, (route) => {
    if (route.request().method() === 'GET') {
      route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({ status: 'ok', data: [{ id: 'settings-1', default_risk_percent: 1.0 }] }),
      });
    } else {
      route.continue();
    }
  });
}

/** Mock POST /portfolio/size with a caller-supplied data payload. */
async function mockPortfolioSize(page, data) {
  await page.route(new RegExp(`${API}/portfolio/size`), (route) => {
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data }) });
  });
}

async function gotoTradePlan(page, params = { ticker: 'AAPL', market: 'US' }) {
  const qs = new URLSearchParams(params).toString();
  await page.goto(`/#/TradePlan?${qs}`);
  await expect(page.locator('h1, [class*="PageHeader"]').filter({ hasText: /Trade Plan/i })).toBeVisible({ timeout: 10000 });
}

test.describe('What-If Sizing Preview (V-WHATIF-01..03)', () => {
  test('V-WHATIF-01 — panel hidden until Stop Level is set', { tag: ['@smoke'] }, async ({ page }) => {
    await mockFallback(page);
    await mockMarketStatus(page);
    await mockSettings(page);

    await gotoTradePlan(page);

    await expect(page.getByTestId('what-if-sizing-preview-panel')).toHaveCount(0);

    // Setting a stop price reveals the panel (empty Planned Entry Price input).
    const stopInput = page.getByTestId('planned-stop-price-input');
    await stopInput.fill('142.00');

    await expect(page.getByTestId('what-if-sizing-preview-panel')).toBeVisible({ timeout: 5000 });
    await expect(page.getByTestId('what-if-entry-price-input')).toBeVisible();
  });

  test('V-WHATIF-02 — entering planned entry price shows live size/R/heat', { tag: ['@smoke'] }, async ({ page }) => {
    await mockFallback(page);
    await mockMarketStatus(page);
    await mockSettings(page);
    await mockPortfolioSize(page, {
      valid: true,
      suggested_shares: 17.8571,
      risk_amount: 125.0,
      stop_distance: 70.0,
      estimated_cost: 15178.57,
      estimated_fees: 0.0,
      fx_rate_used: 1.3642,
      cash_sufficient: true,
      available_cash: 20000.0,
      concentration_adjusted: false,
      concentration_reason: null,
      heat_impact_percent: 0.8,
    });

    await gotoTradePlan(page);

    await page.getByTestId('planned-stop-price-input').fill('780.00');
    await expect(page.getByTestId('what-if-sizing-preview-panel')).toBeVisible({ timeout: 5000 });

    await page.getByTestId('what-if-entry-price-input').fill('850.00');

    await page.waitForResponse(/\/portfolio\/size/, { timeout: 5000 });

    await expect(page.getByTestId('what-if-suggested-shares')).toHaveText('17.8571 shares', { timeout: 5000 });
    // (850-780)*17.8571 = 1250.00 native (USD); market=US -> GBP-converted via
    // fx_rate_used=1.3642, same convention as TradeEntry.js's Total Risk row.
    await expect(page.getByTestId('what-if-r-at-risk')).toHaveText('£916.29');
    await expect(page.getByTestId('what-if-heat-impact')).toHaveText('+0.8% heat');
  });

  test('V-WHATIF-02b — UK-market plan: R at Risk is already GBP, no conversion applied', { tag: ['@smoke'] }, async ({ page }) => {
    await mockFallback(page);
    await mockMarketStatus(page);
    await mockSettings(page);
    await mockPortfolioSize(page, {
      valid: true,
      suggested_shares: 20.0,
      risk_amount: 200.0,
      stop_distance: 10.0,
      estimated_cost: 2000.0,
      estimated_fees: 0.0,
      fx_rate_used: 1.0,
      cash_sufficient: true,
      available_cash: 20000.0,
      concentration_adjusted: false,
      concentration_reason: null,
      heat_impact_percent: 0.3,
    });

    await gotoTradePlan(page, { ticker: 'VOD.L', market: 'UK' });

    await page.getByTestId('planned-stop-price-input').fill('90.00');
    await expect(page.getByTestId('what-if-sizing-preview-panel')).toBeVisible({ timeout: 5000 });
    await page.getByTestId('what-if-entry-price-input').fill('100.00');
    await page.waitForResponse(/\/portfolio\/size/, { timeout: 5000 });

    // (100-90)*20 = 200.00 GBP (UK — fx_rate_used=1.0, no division applied).
    await expect(page.getByTestId('what-if-r-at-risk')).toHaveText('£200.00');
  });

  test('V-WHATIF-03 — interacting with the preview never fires a trade-plan write', { tag: ['@smoke'] }, async ({ page }) => {
    await mockFallback(page);
    await mockMarketStatus(page);
    await mockSettings(page);
    await mockPortfolioSize(page, {
      valid: true,
      suggested_shares: 10.0,
      risk_amount: 100.0,
      stop_distance: 10.0,
      estimated_cost: 1000.0,
      estimated_fees: 0.0,
      fx_rate_used: 1.0,
      cash_sufficient: true,
      available_cash: 20000.0,
      concentration_adjusted: false,
      concentration_reason: null,
      heat_impact_percent: 0.2,
    });

    let tradePlanWriteFired = false;
    await page.route(`${API}/trade-plans`, (route) => {
      if (route.request().method() === 'POST' || route.request().method() === 'PUT') {
        tradePlanWriteFired = true;
      }
      route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: [] }) });
    });

    await gotoTradePlan(page);

    await page.getByTestId('planned-stop-price-input').fill('90.00');
    await expect(page.getByTestId('what-if-sizing-preview-panel')).toBeVisible({ timeout: 5000 });
    await page.getByTestId('what-if-entry-price-input').fill('100.00');
    await page.waitForResponse(/\/portfolio\/size/, { timeout: 5000 });

    // Also adjust Risk % within the panel — still no write.
    await page.getByTestId('what-if-risk-percent-input').fill('2.0');
    await page.waitForTimeout(500); // debounce window + margin

    expect(tradePlanWriteFired).toBe(false);
  });

  test('V-WHATIF-04a — FX Rate override field shown for US-market plans', { tag: ['@smoke'] }, async ({ page }) => {
    await mockFallback(page);
    await mockMarketStatus(page);
    await mockSettings(page);

    await gotoTradePlan(page, { ticker: 'AAPL', market: 'US' });
    await page.getByTestId('planned-stop-price-input').fill('142.00');
    await expect(page.getByTestId('what-if-sizing-preview-panel')).toBeVisible({ timeout: 5000 });
    await expect(page.getByTestId('what-if-fx-rate-input')).toBeVisible();
  });

  test('V-WHATIF-04b — FX Rate override field hidden for UK-market plans', { tag: ['@smoke'] }, async ({ page }) => {
    await mockFallback(page);
    await mockMarketStatus(page);
    await mockSettings(page);

    await gotoTradePlan(page, { ticker: 'VOD.L', market: 'UK' });
    await page.getByTestId('planned-stop-price-input').fill('90.00');
    await expect(page.getByTestId('what-if-sizing-preview-panel')).toBeVisible({ timeout: 5000 });
    await expect(page.getByTestId('what-if-fx-rate-input')).toHaveCount(0);
  });

  test('V-WHATIF-05 — setting the FX Rate override sends it to POST /portfolio/size and the response reflects it', { tag: ['@smoke'] }, async ({ page }) => {
    await mockFallback(page);
    await mockMarketStatus(page);
    await mockSettings(page);

    let capturedBody = null;
    await page.route(new RegExp(`${API}/portfolio/size`), (route) => {
      capturedBody = route.request().postDataJSON();
      route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          status: 'ok',
          data: {
            valid: true,
            suggested_shares: 20.0,
            risk_amount: 125.0,
            stop_distance: 70.0,
            estimated_cost: 17000.0,
            estimated_fees: 0.0,
            fx_rate_used: 1.3,
            cash_sufficient: true,
            available_cash: 20000.0,
            concentration_adjusted: false,
            concentration_reason: null,
            heat_impact_percent: 0.8,
          },
        }),
      });
    });

    await gotoTradePlan(page, { ticker: 'AAPL', market: 'US' });
    await page.getByTestId('planned-stop-price-input').fill('780.00');
    await expect(page.getByTestId('what-if-sizing-preview-panel')).toBeVisible({ timeout: 5000 });
    await page.getByTestId('what-if-entry-price-input').fill('850.00');
    await page.getByTestId('what-if-fx-rate-input').fill('1.3');

    await page.waitForResponse(/\/portfolio\/size/, { timeout: 5000 });

    expect(capturedBody.fx_rate).toBe(1.3);
    // (850-780)*20 = 1400.00 native (USD) / fx_rate_used=1.3 = £1076.92, en-GB grouped
    // (ST-01, EPIC-01, v9.8: this cell now renders via the shared formatCurrency helper).
    await expect(page.getByTestId('what-if-r-at-risk')).toHaveText('£1,076.92');
  });

  test('V-WHATIF-07 — an FX Rate override of 0 is sent and its message shown (ST-46, v9.22)', async ({ page }) => {
    await mockFallback(page);
    await mockMarketStatus(page);
    await mockSettings(page);
    let sentRate;
    await page.route(new RegExp(`${API}/portfolio/size`), (route) => {
      sentRate = route.request().postDataJSON().fx_rate;
      const data = { valid: false, reason: 'INVALID_FX_RATE', reason_detail: 'fx_rate must be greater than 0' };
      route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data }) });
    });

    await gotoTradePlan(page, { ticker: 'AAPL', market: 'US' });
    await page.getByTestId('planned-stop-price-input').fill('780.00');
    await page.getByTestId('what-if-entry-price-input').fill('850.00');
    await page.getByTestId('what-if-fx-rate-input').fill('0');

    await expect(page.getByTestId('what-if-sizing-preview-panel').getByText('Enter an exchange rate above zero')).toBeVisible();
    expect(sentRate).toBe(0);
  });

  test('V-WHATIF-06 — leaving the FX Rate override empty omits fx_rate from the request (live rate used)', { tag: ['@smoke'] }, async ({ page }) => {
    await mockFallback(page);
    await mockMarketStatus(page);
    await mockSettings(page);

    let capturedBody = null;
    await page.route(new RegExp(`${API}/portfolio/size`), (route) => {
      capturedBody = route.request().postDataJSON();
      route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          status: 'ok',
          data: {
            valid: true,
            suggested_shares: 15.0,
            risk_amount: 125.0,
            stop_distance: 70.0,
            estimated_cost: 12750.0,
            estimated_fees: 0.0,
            fx_rate_used: 1.27,
            cash_sufficient: true,
            available_cash: 20000.0,
            concentration_adjusted: false,
            concentration_reason: null,
            heat_impact_percent: 0.6,
          },
        }),
      });
    });

    await gotoTradePlan(page, { ticker: 'AAPL', market: 'US' });
    await page.getByTestId('planned-stop-price-input').fill('780.00');
    await expect(page.getByTestId('what-if-sizing-preview-panel')).toBeVisible({ timeout: 5000 });
    await page.getByTestId('what-if-entry-price-input').fill('850.00');

    await page.waitForResponse(/\/portfolio\/size/, { timeout: 5000 });

    expect(capturedBody.fx_rate).toBeUndefined();
    expect(await page.getByTestId('what-if-fx-rate-input').inputValue()).toBe('');
  });
});
