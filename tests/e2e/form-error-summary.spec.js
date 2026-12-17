/**
 * Form error summary — ST-05 (EPIC-01, v9.20, BLG-FE-342, P2 part)
 *
 * The Exit dialog, Trade Plan and Trade Entry meet design_system.md §Error
 * Messages 1–4 (decision record
 * docs/design/2026-12-17__release-v9.20/form-errors/decision_record.md):
 * the submit stays enabled; a blocked submit shows "There is a problem" with
 * one link per invalid field, focus moves to it, each link focuses its field,
 * and the field has aria-invalid="true" with its message linked; whole-form
 * failures show in the form, not only in a toast.
 *
 *   SC-FES-01  Exit dialog: blocked submit, summary focus, links, fields, no request
 *   SC-FES-02  Exit dialog: the summary updates as fields are fixed, then goes
 *   SC-FES-03  Exit dialog (US): an empty FX rate is named, after the FX hint
 *   SC-FES-04  Trade Entry: blocked submit, summary focus, each link focuses its field
 *   SC-FES-05  Trade Entry: a 5xx save failure shows in the form, not as a toast
 *   SC-FES-06  Trade Plan: a refused save shows "not saved", not the saved banner
 *
 * ROUTING NOTE: App uses HashRouter. ALL navigation must use page.goto('/#/…').
 */

'use strict';

const { test, expect } = require('./fixtures/api-status-guard');
const { mockCore } = require('./fixtures/wcag22-journeys');

const API = 'http://localhost:8000';

async function openExitDialog(page) {
  await mockCore(page);
  await page.goto('/#/positions');
  await page.locator('[aria-label="Table view"]').click();
  await page.getByRole('button', { name: 'Exit WDC' }).click();
  const dialog = page.getByRole('dialog', { name: 'Exit Position' });
  await expect(dialog).toBeVisible({ timeout: 10000 });
  return dialog;
}

test.describe('Form error summary (ST-05)', () => {
  test('SC-FES-01: Exit dialog — a blocked submit shows a focused summary whose links focus each field', async ({ page }) => {
    let exits = 0;
    const dialog = await openExitDialog(page);
    await page.route(/\/positions\/[^/]+\/exit/, (route) => { exits += 1; return route.fulfill({ status: 200, contentType: 'application/json', body: '{}' }); });
    const shares = dialog.getByLabel('Shares to Exit');
    const price = dialog.getByLabel(/Exit Price/);
    await shares.fill('11'); // held: 10
    await price.fill('');

    const confirm = dialog.getByRole('button', { name: 'Confirm Exit' });
    await expect(confirm).toBeEnabled();
    await confirm.click();

    const summary = dialog.getByTestId('exit-error-summary');
    await expect(summary).toBeFocused();
    await expect(summary).toHaveAttribute('role', 'alert');
    await expect(summary.getByRole('heading')).toHaveText('There is a problem');
    const links = summary.getByRole('link');
    await expect(links).toHaveText(['Enter between 0.01 and 10 shares.', 'Enter an exit price above 0.']);

    for (const [i, field, message] of [[0, shares, 'Enter between 0.01 and 10 shares.'], [1, price, 'Enter an exit price above 0.']]) {
      await expect(field).toHaveAttribute('aria-invalid', 'true');
      const describedBy = (await field.getAttribute('aria-describedby')).split(' ');
      const id = describedBy.find((x) => x.endsWith('-error'));
      await expect(page.locator(`[id="${id}"]`)).toHaveText(message);
      await links.nth(i).click();
      await expect(field).toBeFocused();
    }
    expect(exits).toBe(0);
    await expect(dialog).toBeVisible();
  });

  test('SC-FES-02: Exit dialog — the summary updates as fields are fixed, then goes', async ({ page }) => {
    const dialog = await openExitDialog(page);
    const shares = dialog.getByLabel('Shares to Exit');
    const price = dialog.getByLabel(/Exit Price/);
    await shares.fill('0');
    await price.fill('0');
    // No message before a submit attempt.
    await expect(shares).not.toHaveAttribute('aria-invalid', 'true');
    await expect(dialog.getByTestId('exit-error-summary')).toHaveCount(0);

    await dialog.getByRole('button', { name: 'Confirm Exit' }).click();
    const links = dialog.getByTestId('exit-error-summary').getByRole('link');
    await expect(links).toHaveCount(2);
    await shares.fill('10'); // boundary: all shares held
    await expect(links).toHaveText(['Enter an exit price above 0.']);
    await expect(shares).not.toHaveAttribute('aria-invalid', 'true');
    await price.fill('0.01'); // boundary: smallest price
    await expect(dialog.getByTestId('exit-error-summary')).toHaveCount(0);
    await expect(price).not.toHaveAttribute('aria-invalid', 'true');
  });

  test('SC-FES-03: Exit dialog (US) — an empty FX rate is named and linked after its hint', async ({ page }) => {
    const dialog = await openExitDialog(page);
    const fx = dialog.getByLabel(/FX rate — USD per £1/);
    await fx.fill('');
    await dialog.getByRole('button', { name: 'Confirm Exit' }).click();
    await expect(dialog.getByTestId('exit-error-summary').getByRole('link'))
      .toHaveText(['Enter the FX rate (USD per £1) to save a US exit.']);
    await expect(fx).toHaveAttribute('aria-invalid', 'true');
    const ids = (await fx.getAttribute('aria-describedby')).split(' ');
    expect(ids).toHaveLength(2);
    expect(ids[0]).toMatch(/-fx-rate-hint$/);
    expect(ids[1]).toMatch(/-fx-rate-error$/);
  });

  test('SC-FES-04: Trade Entry — a blocked submit shows a focused summary; each link focuses its field', async ({ page }) => {
    let posts = 0;
    await mockCore(page);
    await page.route(`${API}/portfolio/position`, (route) => { posts += 1; return route.fulfill({ status: 200, contentType: 'application/json', body: '{}' }); });
    await page.goto('/#/TradeEntry');
    const submit = page.getByRole('button', { name: 'Create Position' });
    await expect(submit).toBeEnabled({ timeout: 10000 });
    await submit.click();

    const summary = page.getByTestId('trade-entry-error-summary');
    await expect(summary).toBeFocused();
    const links = summary.getByRole('link');
    // Default market UK: no FX row. Order is the page's field order.
    await expect(links).toHaveText(['Enter a ticker.', 'Enter an entry price above 0.', 'Enter a number of shares above 0.']);
    for (const [i, id] of [[0, 'trade-entry-ticker'], [1, 'trade-entry-price'], [2, 'trade-entry-shares']]) {
      const field = page.locator(`#${id}`);
      await expect(field).toHaveAttribute('aria-invalid', 'true');
      await expect(field).toHaveAttribute('aria-describedby', `${id}-error`);
      await links.nth(i).click();
      await expect(field).toBeFocused();
    }
    expect(posts).toBe(0);

    await page.locator('#trade-entry-ticker').fill('VOD.L');
    await expect(links).toHaveText(['Enter an entry price above 0.', 'Enter a number of shares above 0.']);
  });

  test('SC-FES-05: Trade Entry — a 5xx save failure shows in the form, not as a toast', async ({ page }) => {
    await mockCore(page);
    await page.route(`${API}/portfolio/position`, (route) =>
      route.fulfill({ status: 500, contentType: 'application/json', body: JSON.stringify({ detail: 'Internal Server Error' }) }));
    await page.goto('/#/TradeEntry');
    await page.locator('#trade-entry-ticker').fill('VOD.L');
    await page.locator('#trade-entry-price').fill('100');
    await page.locator('#trade-entry-atr').fill('2');
    await page.locator('#trade-entry-shares').fill('10');
    await page.getByRole('button', { name: 'Create Position' }).click();

    const saveError = page.getByTestId('trade-entry-save-error');
    await expect(saveError).toHaveAttribute('role', 'alert');
    await expect(saveError).toHaveText('The position was not added. Try again in a moment.', { timeout: 8000 });
    await expect(page.locator('[data-sonner-toast]')).toHaveCount(0);
    await expect(page).toHaveURL(/#\/TradeEntry/);
    await expect(page.locator('#trade-entry-ticker')).toHaveValue('VOD.L');
  });

  test('SC-FES-06: Trade Plan — a refused save shows "not saved", not the saved banner', async ({ page }) => {
    await mockCore(page);
    await page.route(`${API}/trade-plans`, (route) =>
      (route.request().method() === 'POST'
        ? route.fulfill({ status: 500, contentType: 'application/json', body: JSON.stringify({ status: 'error' }) })
        : route.fallback()));
    await page.goto('/#/TradePlan');
    await page.locator('#trade-plan-ticker').fill('MSFT');
    await page.getByRole('button', { name: 'Save Plan' }).click();

    const saveError = page.getByTestId('trade-plan-save-error');
    await expect(saveError).toHaveAttribute('role', 'alert');
    await expect(saveError).toHaveText('The plan was not saved. Try again in a moment.', { timeout: 8000 });
    await expect(page.getByRole('button', { name: 'Save Plan' })).toBeEnabled();
    await expect(page.getByText('Trade plan saved successfully.')).toHaveCount(0);
    await expect(page.locator('#trade-plan-ticker')).toHaveValue('MSFT');
  });
});
