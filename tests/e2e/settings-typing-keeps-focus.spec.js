/**
 * Hotfix (BLG-FE-371): Settings used to rebuild its cards on every change, so a
 * field lost the cursor after each character and the cards replayed their
 * entrance animation.
 *
 *   SC-SET-TYP-01  Typing a decimal key by key keeps the cursor and saves the whole value
 *   SC-SET-TYP-02  Changing one field leaves every card in place
 *   SC-SET-TYP-03  ".5" and an emptied field save as typed, not as 5 or 1020
 *   SC-SET-TYP-04  An empty number is not saved; its field says so until it is edited
 *
 * Infrastructure: page.route() network interception — no live backend required.
 */

'use strict';

const { test, expect } = require('./fixtures/api-status-guard');

const API = 'http://localhost:8000';

test.beforeEach(async ({ page }) => {
  await page.route(new RegExp(`${API}/`), (r) =>
    r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: [] }) })
  );
  await page.route(new RegExp(`${API}/settings`), (r) =>
    r.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({ status: 'ok', data: [{ id: 'settings-1', uk_commission: 9.95 }] }),
    })
  );
  await page.goto('/#/Settings');
  await expect(page.locator('#settings-uk-commission')).toHaveValue('9.95');
});

test('SC-SET-TYP-01: typing a decimal key by key keeps the cursor and saves the whole value', async ({ page }) => {
  const field = page.locator('#settings-uk-commission');
  await field.selectText();
  // The page's own keyboard, not the locator: typing on a locator would refocus a rebuilt field.
  await page.keyboard.type('12.5', { delay: 40 });
  await expect(field).toBeFocused();
  await expect(field).toHaveValue('12.5');

  const save = page.waitForRequest((r) => r.url().startsWith(`${API}/settings`) && r.method() !== 'GET');
  await page.getByRole('button', { name: 'Save Settings' }).click();
  expect((await save).postDataJSON().uk_commission).toBe(12.5);
});

test('SC-SET-TYP-02: changing one field leaves every card in place', async ({ page }) => {
  const headings = page.locator('h2');
  await expect(headings.filter({ hasText: 'Commission & Fees' })).toBeVisible();
  const count = await headings.count();
  await headings.evaluateAll((els) => els.forEach((el) => { el.dataset.original = 'yes'; }));
  await page.locator('#settings-uk-commission').fill('8');
  await expect(page.locator('#settings-uk-commission')).toHaveValue('8');
  await expect(page.locator('h2[data-original="yes"]')).toHaveCount(count);
});

async function retype(page, id, text) {
  await page.locator(id).selectText();
  await page.keyboard.press('Backspace');
  await page.keyboard.type(text, { delay: 40 });
}

test('SC-SET-TYP-03: numbers are saved as typed', async ({ page }) => {
  await retype(page, '#settings-default-risk-percent', '.5');
  await retype(page, '#settings-stamp-duty-rate', '.005');
  await retype(page, '#settings-min-trades-for-analytics', '20');
  await expect(page.locator('#settings-min-trades-for-analytics')).toHaveValue('20');

  const save = page.waitForRequest((r) => r.url().startsWith(`${API}/settings`) && r.method() !== 'GET');
  await page.getByRole('button', { name: 'Save Settings' }).click();
  expect((await save).postDataJSON()).toMatchObject({
    default_risk_percent: 0.5,
    stamp_duty_rate: 0.005,
    min_trades_for_analytics: 20,
    uk_commission: 9.95, // not edited
  });
});

test('SC-SET-TYP-04: an empty number is not saved and its field says so', async ({ page }) => {
  const writes = [];
  page.on('request', (r) => {
    if (r.url().startsWith(`${API}/settings`) && r.method() !== 'GET') writes.push(r.url());
  });
  await page.locator('#settings-fx-fee-rate').fill('');
  await page.getByRole('button', { name: 'Save Settings' }).click();
  await expect(page.getByText('Enter a number.', { exact: true })).toHaveCount(1);
  expect(writes).toEqual([]);

  await page.locator('#settings-fx-fee-rate').fill('0.002');
  await expect(page.getByText('Enter a number.', { exact: true })).toHaveCount(0);
});
