/**
 * "Start Trade from Plan" right after a new plan is saved (ST-22, BLG-FE-284, EPIC-02, v9.22)
 *
 * trade_plan.md §10.1: the action shows as soon as the new plan is saved and loaded, under the
 * edit page's rules, and hands Trade Entry the saved values.
 *
 *   SC-STAS-01  New plan → no button; Save Plan → button → Trade Entry pre-filled and linked
 *   SC-STAS-02  Unsaved edits are not carried; after Update Plan the updated values are
 *   SC-STAS-03  The saved plan cannot be loaded → no button, and the form still updates it
 *   SC-STAS-04  Edit page: after Update Plan the button carries the updated values
 *
 * Infrastructure: page.route() network interception — no live backend.
 * ROUTING NOTE: App uses HashRouter — navigate via page.goto('/#/…').
 */

'use strict';

const { test, expect } = require('./fixtures/api-status-guard');

const API = 'http://localhost:8000';
const PLAN_ID = 'plan-stas';
const json = (body, status = 200) => ({ status, contentType: 'application/json', body: JSON.stringify(body) });

// An in-memory plan row, written the way POST and PUT write it.
async function mockApp(page, { stored = null, getFails = false } = {}) {
  const db = { plan: stored, puts: 0 };
  await page.route(new RegExp(`${API}/`), (r) => r.fulfill(json({ status: 'ok', data: [] })));
  await page.route(`${API}/market/status`, (r) =>
    r.fulfill(json({ status: 'ok', data: { spy: { price: 521, ma200: 480, is_risk_on: true }, ftse: { price: 7800, ma200: 7200, is_risk_on: true }, fx_rate: 1.27 } }))
  );
  await page.route(`${API}/trade-plans`, (r) => {
    if (r.request().method() !== 'POST') return r.fulfill(json({ status: 'ok', data: db.plan ? [db.plan] : [] }));
    db.plan = { position_id: null, status: 'draft', ...r.request().postDataJSON(), id: PLAN_ID };
    return r.fulfill(json({ status: 'ok', data: db.plan }, 201));
  });
  await page.route(`${API}/trade-plans/${PLAN_ID}`, (r) => {
    if (r.request().method() === 'PUT') {
      db.puts += 1;
      const changes = Object.fromEntries(Object.entries(r.request().postDataJSON()).filter(([, v]) => v !== null));
      db.plan = { ...db.plan, ...changes };
      return r.fulfill(json({ status: 'ok', data: db.plan }));
    }
    return getFails ? r.fulfill(json({ status: 'error' }, 500)) : r.fulfill(json({ status: 'ok', data: db.plan }));
  });
  return db;
}

const startButton = (page) => page.getByTestId('start-trade-from-plan-btn');
const shares = (page) => page.getByTestId('planned-quantity-input');

async function createPlan(page) {
  await page.goto('/#/TradePlan?ticker=LGEN&market=UK');
  await page.getByTestId('planned-entry-price-input').fill('100');
  await page.getByTestId('planned-stop-price-input').fill('90');
  await shares(page).fill('25');
  await expect(startButton(page)).toHaveCount(0);
  await page.getByRole('button', { name: /save plan/i }).click();
  await expect(page.getByRole('button', { name: /update plan/i })).toBeVisible({ timeout: 8000 });
}

async function expectTradeEntry(page, { quantity }) {
  await expect(page).toHaveURL(/#\/TradeEntry/, { timeout: 5000 });
  await expect(page.getByPlaceholder('e.g., AAPL or VOD.L')).toHaveValue('LGEN', { timeout: 8000 });
  await expect(page.getByPlaceholder('0.00').first()).toHaveValue('100');
  await expect(page.getByPlaceholder('0', { exact: true })).toHaveValue(quantity);
  await expect(page.getByText(/Linked to trade plan/i).first()).toBeVisible();
}

test('SC-STAS-01: saving a new plan offers Start Trade from Plan, which opens a linked Trade Entry', async ({ page }) => {
  await mockApp(page);
  await createPlan(page);
  await startButton(page).click();
  await expectTradeEntry(page, { quantity: '25' });
});

test('SC-STAS-02: the saved values are carried, never unsaved edits', async ({ page }) => {
  const db = await mockApp(page);
  await createPlan(page);
  await expect(startButton(page)).toBeVisible();
  await shares(page).fill('30');
  await page.getByRole('button', { name: /update plan/i }).click();
  await expect.poll(() => db.puts).toBe(1);
  await expect(page.getByRole('button', { name: /update plan/i })).toBeEnabled();
  await shares(page).fill('99'); // not saved
  await startButton(page).click();
  await expectTradeEntry(page, { quantity: '30' });
});

test('SC-STAS-03: no button when the saved plan cannot be loaded', async ({ page }) => {
  const db = await mockApp(page, { getFails: true });
  const failed = page.waitForResponse((res) => res.url().endsWith(`/trade-plans/${PLAN_ID}`) && res.status() === 500);
  await createPlan(page);
  await failed;
  await expect(startButton(page)).toHaveCount(0);
  await page.getByRole('button', { name: /update plan/i }).click();
  await expect.poll(() => db.puts).toBe(1);
});

test('SC-STAS-04: on the edit page the button carries the values just updated', async ({ page }) => {
  const db = await mockApp(page, { stored: {
    id: PLAN_ID, ticker: 'LGEN', market: 'UK', status: 'draft', position_id: null, checklist_items: [],
    planned_entry_price: 100, planned_stop_price: 90, planned_quantity: 25,
  } });
  await page.goto(`/#/TradePlan?edit=${PLAN_ID}`);
  await expect(shares(page)).toHaveValue('25', { timeout: 10000 });
  await shares(page).fill('40');
  await page.getByRole('button', { name: /update plan/i }).click();
  await expect.poll(() => db.puts).toBe(1);
  await expect(page.getByRole('button', { name: /update plan/i })).toBeEnabled();
  await startButton(page).click();
  await expectTradeEntry(page, { quantity: '40' });
});
