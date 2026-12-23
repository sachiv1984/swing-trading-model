/**
 * Positions-page Exit Modal Submit
 * ST-29 (BLG-QA-237, EPIC-05, v9.14)
 *
 * Inventory: docs/testing/state_changing_action_coverage.md row 2
 * ("Confirm exit (Positions page Exit modal)", POST /positions/{id}/exit).
 * Contract: docs/specs/api_contracts/position_endpoints.md §POST /positions/{position_id}/exit
 *
 * Coverage:
 *   SC-PEM-01  Confirm Exit sends POST /positions/{id}/exit with the expected body; the modal
 *              closes and the position leaves the open list
 *   SC-PEM-02  A failed exit (400 "Position already closed", ST-10's documented error) keeps the
 *              modal open and shows the inline exit-error block, with no window.alert; the
 *              position stays in the open list (ST-21, v9.19: closes BLG-FE-241); a retry
 *              from the same open sends the same idempotency_key
 *   SC-PEM-03  While the exit request is in flight the button reads "Exiting…" and is disabled,
 *              so a second click sends nothing: one POST (ST-21, BLG-BE-228, the INTC double exit)
 *   SC-PEM-04  One idempotency_key (a UUID) per dialog open: a retry after an uncertain (5xx)
 *              failure, whose copy says the exit may have been recorded, reuses it; a 4xx
 *              after that keeps the uncertain copy; the next open sends a new one (ST-21, DS-44)
 *   SC-PEM-05  A 409 for a key that already recorded a different exit shows the ruled
 *              "already recorded" line, without the API detail, and keeps the key
 *   SC-PEM-06  (v9.20 ST-28, BLG-SPEC-206) The Exit Reason select lists the seven reasons with
 *              Rebalance Exit after Risk-Off Signal; choosing it posts exit_reason "Rebalance Exit"
 *
 * The Daily Position Monitor's exit path is covered separately by monitor-exit-queue.spec.js.
 *
 * Infrastructure: Playwright page.route() network interception, under the suite's
 * API status guard. No live backend.
 * ROUTING NOTE: App uses HashRouter — navigate via page.goto('/#/Positions').
 */

'use strict';

const { test, expect } = require('./fixtures/api-status-guard');

const POSITION = {
  id: 'pos-pem-01',
  ticker: 'AAPL',
  market: 'US',
  entry_price: 150.00,
  current_price: 155.00,
  current_price_native: 160.00,
  stop_price: 140.00,
  stop_price_native: 145.00,
  live_fx_rate: 1.25,
  fx_rate: 1.27,
  shares: 10,
  pnl: 50.00,
  pnl_percent: 3.3,
  holding_days: 30,
  grace_days_remaining: null,
  status: 'open',
  entry_date: new Date().toISOString(),
  initial_stop: 130.00,
  current_trailing_stop: 135.00,
  risk_off_exit: false,
  lifecycle_state: 'PROFITABLE',
  position_state: 'PROFITABLE',
  days_in_state: 20,
  tags: null,
  last_reviewed_at: new Date().toISOString(),
};

// The browser and this test run in the same timezone here, so the local date matches.
function localToday() {
  const d = new Date();
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
}

const json = (body, status = 200) => ({ status, contentType: 'application/json', body: JSON.stringify(body) });

// state.open is the list GET /positions returns; a successful exit empties it.
async function stubPositionsPage(page, state) {
  await page.route('**/positions*', (route) => {
    const url = route.request().url();
    if (url.includes('/compliance') || url.includes('/grace-period-alerts') || url.includes('/gap-risk') || url.includes('/exit')) {
      return route.fallback();
    }
    return route.fulfill(json(state.open));
  });
  await page.route('**/positions/*/gap-risk', (route) =>
    route.fulfill(json({ status: 'ok', data: { flagged: false, reasons: [], avg_gap_pct: null, event_count: 0, insufficient_history: false } }))
  );
  await page.route('**/positions/compliance*', (route) => route.fulfill(json({ status: 'ok', data: [] })));
  await page.route('**/positions/grace-period-alerts*', (route) => route.fulfill(json({ data: [] })));
  await page.route('**/portfolio/drawdown-status', (route) => route.fulfill(json({ status: 'ok', data: { threshold_breached: false } })));
  await page.route('**/portfolio/concentration-status', (route) => route.fulfill(json({ status: 'ok', data: { any_breach: false } })));
  await page.route('**/portfolio*', (route) => route.fulfill(json({ status: 'ok', data: { cash: 10000, initial_cash: 50000 } })));
  await page.route('**/analytics/**', (route) => route.fulfill(json({ status: 'ok', data: { last_sync_at: null } })));
  await page.route('**/alerts/history**', (route) => route.fulfill(json({ data: { evaluations: [] } })));
  await page.route('**/watchlist**', (route) => route.fulfill(json({ items: [] })));
  await page.route('**/earnings/**', (route) => route.fulfill(json({ next_earnings_date: null, days_until_earnings: null })));
  // After a successful exit the page fetches the latest trade for the reflection modal; none here.
  await page.route('**/trades', (route) => route.fulfill(json({ trades: [] })));
}

async function openExitModal(page) {
  await page.goto('/#/Positions');
  await page.waitForSelector('text=AAPL', { timeout: 8000 });
  await page.locator('[aria-label="Table view"]').click();
  await page.waitForSelector('table', { timeout: 5000 });
  await page.getByRole('button', { name: 'Exit AAPL' }).click();
  const modal = page.getByRole('dialog', { name: 'Exit Position' });
  await expect(modal).toBeVisible({ timeout: 5000 });
  return modal;
}

test('SC-PEM-01: Confirm Exit posts the exit, closes the modal and removes the position', async ({ page }) => {
  const state = { open: [POSITION] };
  const exitRequests = [];
  await stubPositionsPage(page, state);
  await page.route('**/positions/pos-pem-01/exit', (route) => {
    exitRequests.push({ method: route.request().method(), body: route.request().postDataJSON() });
    state.open = [];
    return route.fulfill(json({ status: 'ok', data: { position_id: 'pos-pem-01', exit_price: 160, shares: 10 } }));
  });

  const modal = await openExitModal(page);
  await modal.getByRole('button', { name: 'Confirm Exit' }).click();

  await expect(modal).toBeHidden({ timeout: 5000 });
  expect(exitRequests).toHaveLength(1);
  const { method, body } = exitRequests[0];
  expect(method).toBe('POST');
  expect(body).toMatchObject({
    shares: 10,
    exit_price: 160,
    exit_fx_rate: 1.25,
    // ST-04 (BLG-FE-243, v9.15): the exit date defaults to the user's local date.
    exit_date: localToday(),
  });
  expect(typeof body.exit_reason).toBe('string');
  expect(body.exit_reason.length).toBeGreaterThan(0);

  await expect(page.getByText('0 active positions')).toBeVisible({ timeout: 5000 });
  await expect(page.getByRole('button', { name: 'Exit AAPL' })).toHaveCount(0);
});

test('SC-PEM-02: a failed exit keeps the modal open and shows the error', async ({ page }) => {
  const state = { open: [POSITION] };
  let exitCalls = 0;
  const keys = [];
  await stubPositionsPage(page, state);
  await page.route('**/positions/pos-pem-01/exit', (route) => {
    exitCalls += 1;
    keys.push(route.request().postDataJSON().idempotency_key);
    return route.fulfill(json({ detail: 'Position already closed' }, 400));
  });
  const alerts = [];
  page.on('dialog', async (dialog) => {
    alerts.push(dialog.message());
    await dialog.dismiss();
  });

  const modal = await openExitModal(page);
  await modal.getByLabel('Shares to Exit').fill('4');
  await modal.getByLabel(/^Exit Price/).fill('155.5');
  await modal.getByRole('button', { name: 'Confirm Exit' }).click();

  const error = modal.getByTestId('exit-error');
  await expect(error).toBeVisible();
  await expect(error).toHaveAttribute('role', 'alert');
  await expect(error).toContainText('Could not record the exit for AAPL. Nothing was changed for this position.');
  await expect(error).toContainText('Position already closed');
  expect(alerts).toEqual([]);
  expect(exitCalls).toBe(1);
  await expect(modal).toBeVisible();
  await expect(modal.getByRole('button', { name: 'Confirm Exit' })).toBeEnabled();
  await expect(page.getByText('1 active position', { exact: true })).toBeVisible();

  // ST-03 (BLG-FE-232, v9.21): the entered values are kept.
  await expect(modal.getByLabel('Shares to Exit')).toHaveValue('4');
  await expect(modal.getByLabel(/^Exit Price/)).toHaveValue('155.5');

  // ST-21: a retry from the same open sends the same key.
  await modal.getByRole('button', { name: 'Confirm Exit' }).click();
  await expect.poll(() => exitCalls).toBe(2);
  expect(keys[1]).toBe(keys[0]);
});

test('SC-PEM-03: Confirm Exit is disabled while the exit is in flight, so a second click sends nothing', async ({ page }) => {
  const state = { open: [POSITION] };
  let exitCalls = 0;
  let release;
  const held = new Promise((resolve) => { release = resolve; });
  await stubPositionsPage(page, state);
  await page.route('**/positions/pos-pem-01/exit', async (route) => {
    exitCalls += 1;
    await held;
    state.open = [];
    return route.fulfill(json({ status: 'ok', data: { position_id: 'pos-pem-01', exit_price: 160, shares: 10 } }));
  });

  const modal = await openExitModal(page);
  await modal.getByRole('button', { name: 'Confirm Exit' }).click();

  const exiting = modal.getByRole('button', { name: 'Exiting…' });
  await expect(exiting).toBeDisabled();
  await exiting.click({ force: true });
  await expect.poll(() => exitCalls).toBe(1);

  release();
  await expect(modal).toBeHidden({ timeout: 5000 });
  expect(exitCalls).toBe(1);
});

test('SC-PEM-04: one idempotency_key per dialog open, reused on a retry', async ({ page }) => {
  const state = { open: [POSITION] };
  const keys = [];
  let fail = true;
  await stubPositionsPage(page, state);
  await page.route('**/positions/pos-pem-01/exit', (route) => {
    const body = route.request().postDataJSON();
    keys.push(body.idempotency_key);
    // First a 502 (may have been recorded), then a 400 for the retry.
    if (fail && keys.length === 1) return route.fulfill(json({ detail: 'Bad gateway' }, 502));
    if (fail) return route.fulfill(json({ detail: 'Position already closed' }, 400));
    // A partial exit: the position stays open with fewer shares.
    state.open = [{ ...POSITION, shares: 10 - body.shares }];
    return route.fulfill(json({ status: 'ok', data: { position_id: 'pos-pem-01', exit_price: 160, shares: body.shares } }));
  });

  const modal = await openExitModal(page);
  await modal.getByLabel('Shares to Exit').fill('4');
  await modal.getByRole('button', { name: 'Confirm Exit' }).click();
  const error = modal.getByTestId('exit-error');
  await expect(error).toContainText('The exit for AAPL may not have been recorded. Confirm again to finish it: an exit already recorded will not be recorded twice.');
  await expect(error).toContainText('Bad gateway');
  await modal.getByRole('button', { name: 'Confirm Exit' }).click();
  await expect.poll(() => keys.length).toBe(2);
  // A 4xx after an uncertain failure in the same open may follow a recorded
  // exit, so the copy stays uncertain rather than "Nothing was changed".
  await expect(error).toContainText('Position already closed');
  await expect(error).toContainText('may not have been recorded');
  await expect(error).not.toContainText('Nothing was changed');

  // Close and reopen: a new open sends a new key.
  await page.keyboard.press('Escape');
  await expect(modal).toBeHidden();
  fail = false;
  await page.getByRole('button', { name: 'Exit AAPL' }).click();
  await expect(modal).toBeVisible();
  await modal.getByLabel('Shares to Exit').fill('4');
  await modal.getByRole('button', { name: 'Confirm Exit' }).click();
  await expect(modal).toBeHidden({ timeout: 5000 });

  const uuid = /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/;
  expect(keys).toHaveLength(3);
  keys.forEach((key) => expect(key).toMatch(uuid));
  expect(keys[1]).toBe(keys[0]);
  expect(keys[2]).not.toBe(keys[0]);
});

test('SC-PEM-05: a key that already recorded a different exit shows the "already recorded" line', async ({ page }) => {
  const state = { open: [POSITION] };
  const keys = [];
  const reused = 'An exit was already recorded from this dialog with different details. Reload Positions and check it before recording another exit.';
  await stubPositionsPage(page, state);
  await page.route('**/positions/pos-pem-01/exit', (route) => {
    keys.push(route.request().postDataJSON().idempotency_key);
    return route.fulfill(json({ detail: reused }, 409));
  });

  const modal = await openExitModal(page);
  await modal.getByRole('button', { name: 'Confirm Exit' }).click();
  const error = modal.getByTestId('exit-error');
  await expect(error).toContainText('An exit for AAPL was already recorded from this dialog, with different details. Close this dialog and check Positions before recording another exit.');
  await expect(error).not.toContainText('Reload Positions');
  await expect(error).not.toContainText('Nothing was changed');
  await modal.getByRole('button', { name: 'Confirm Exit' }).click();
  await expect.poll(() => keys.length).toBe(2);
  expect(keys[1]).toBe(keys[0]);
});

// ST-28 (BLG-SPEC-206, v9.20): §8.4 month-end rebalance exit (exit_modal.md v1.4; design record §4).
test('SC-PEM-06: Exit Reason lists Rebalance Exit after Risk-Off Signal, and choosing it posts that value', async ({ page }) => {
  const state = { open: [POSITION] };
  const exitRequests = [];
  await stubPositionsPage(page, state);
  await page.route('**/positions/pos-pem-01/exit', (route) => {
    exitRequests.push(route.request().postDataJSON());
    state.open = [];
    return route.fulfill(json({ status: 'ok', data: { position_id: 'pos-pem-01', exit_price: 160, shares: 10 } }));
  });

  const modal = await openExitModal(page);
  await modal.getByTestId('exit-reason-select').click();
  const options = page.getByRole('option');
  await expect(options).toHaveCount(7);
  expect((await options.allTextContents()).map((t) => t.trim())).toEqual([
    'Manual Exit', 'Stop Loss Hit', 'Target Reached', 'Risk-Off Signal',
    'Rebalance Exit', 'Trailing Stop', 'Partial Profit Taking',
  ]);
  await page.getByRole('option', { name: 'Rebalance Exit', exact: true }).click();
  await expect(modal.getByTestId('exit-reason-select')).toHaveText('Rebalance Exit');
  // Not pre-selected from anywhere yet, so no pre-selection note (ST-28 narrowed AC).
  await expect(modal.getByTestId('exit-reason-preselect-note')).toHaveCount(0);

  await modal.getByRole('button', { name: 'Confirm Exit' }).click();
  await expect(modal).toBeHidden({ timeout: 5000 });
  expect(exitRequests).toHaveLength(1);
  expect(exitRequests[0].exit_reason).toBe('Rebalance Exit');
});
