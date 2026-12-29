/**
 * State-changing actions with no other Playwright coverage — ST-31 (BLG-QA-230, EPIC-05, v9.20)
 *
 * Inventory: docs/testing/state_changing_action_coverage.md (rows named per test).
 * Each test drives the real UI control and asserts the request's method, path and body,
 * answered by a page.route() mock, so a wrong route, method or body fails here (the
 * BLG-FE-226 class of defect: a call to a route that does not exist).
 *
 *   SC-SCA-01  Row 6  — Mark reviewed from a Grid view card: PATCH /positions/{id}/mark-reviewed
 *   SC-SCA-02  Row 7  — Save position note (Edit → Trade Journal): PATCH /positions/{id}/note {entry_note}
 *   SC-SCA-03  Row 8  — Save position tags (same dialog): PATCH /positions/{id}/tags {tags}
 *   SC-SCA-04  Row 11 — First Save Settings with no record: POST /settings (form values, no fixed strategy fields)
 *   SC-SCA-05  Row 16 — Add Ticker in the Watchlist modal: POST /watchlist {ticker, market, prices}
 *   SC-SCA-06  Row 17 — Edit a watchlist entry in the modal: PATCH /watchlist/{id} {prices}
 *   SC-SCA-07  Row 19 — Remove a watchlist entry after confirming: DELETE /watchlist/{id}
 *   SC-SCA-08  Row 24 — Abandon a trade plan with a reason: PUT /trade-plans/{id} {status, abandonment_reason}
 *   SC-SCA-09  Row 26 — Delete one trade plan after confirming: DELETE /trade-plans/{id}
 *   SC-SCA-10  Row 30 — Save Reflection: POST /trades/{id}/reflection {five fields, blanks as null}
 *   SC-SCA-11  Row 34 — Delete a saved filter preset after confirming: DELETE /saved-filters/{id}
 *              (also: the confirm takes focus, keeps Tab inside, closes on Escape, returns focus)
 *   SC-SCA-12  Row 39 — Edit an alert threshold rule: PATCH /alerts/rules/{id} {threshold_percent}
 *   SC-SCA-13  Row 46 — Reactivate an inactive ticker: POST /ticker-universe {ticker, market, sector, industry}
 *   SC-SCA-14  Row 52 — Run Validation on System Status: POST /validate/calculations
 *   SC-SCA-15  Row 55 — Opening a position from the watchlist removes the entry: DELETE /watchlist/{id}
 *
 * Infrastructure: page.route() network interception under the API status guard; no live backend.
 * ROUTING NOTE: HashRouter — navigate with '/#/…'. Playwright's "*" does not cross "/".
 */

'use strict';

const { test, expect } = require('./fixtures/api-status-guard');
const { makePosition } = require('./fixtures/positions-table');

const API = 'http://localhost:8000';
const json = (body, status = 200) => ({ status, contentType: 'application/json', body: JSON.stringify(body) });

// Records every request to `pattern` with the given method and answers it with `reply`.
async function capture(page, pattern, method, reply = { status: 'ok', data: {} }) {
  const calls = [];
  await page.route(pattern, (route) => {
    const req = route.request();
    if (req.method() !== method) return route.fallback();
    calls.push({ method: req.method(), path: new URL(req.url()).pathname, body: req.postDataJSON?.() ?? null });
    return route.fulfill(json(typeof reply === 'function' ? reply(req) : reply));
  });
  return calls;
}

// ---------------------------------------------------------------------------
// Positions (rows 6, 7, 8)
// ---------------------------------------------------------------------------

const POS = makePosition({ id: 'pos-sca-01', ticker: 'SCAP', entry_note: 'Old note', tags: ['breakout'] });

async function stubPositions(page, positions = [POS]) {
  await page.route(new RegExp(`${API}/`), (r) => r.fulfill(json({ status: 'ok', data: [] })));
  await page.route(`${API}/market/status`, (r) =>
    r.fulfill(json({ data: { spy: { price: 500, ma200: 480, is_risk_on: true }, ftse: { price: 7800, ma200: 7600, is_risk_on: true }, fx_rate: 1.27 } })));
  await page.route(`${API}/positions`, (r) => (r.request().method() === 'GET' ? r.fulfill(json(positions)) : r.fallback()));
  await page.route(`${API}/positions?*`, (r) => r.fulfill(json(positions)));
  await page.route(`${API}/positions/grace-period-alerts*`, (r) => r.fulfill(json({ status: 'ok', data: [] })));
  await page.route(`${API}/positions/compliance*`, (r) => r.fulfill(json({ status: 'ok', data: [] })));
  await page.route(`${API}/positions/*/gap-risk`, (r) =>
    r.fulfill(json({ status: 'ok', data: { flagged: false, reasons: [], avg_gap_pct: null, event_count: 0, insufficient_history: false } })));
  await page.route(`${API}/portfolio/drawdown-status`, (r) => r.fulfill(json({ status: 'ok', data: { threshold_breached: false } })));
  await page.route(`${API}/portfolio/concentration-status`, (r) => r.fulfill(json({ status: 'ok', data: { any_breach: false } })));
  await page.route(`${API}/trade-plans/tags`, (r) => r.fulfill(json({ status: 'ok', data: ['breakout', 'earnings'] })));
}

test.describe('Positions actions', () => {
  test('SC-SCA-01 — Row 6: a Grid view card marks the position reviewed', async ({ page }) => {
    await stubPositions(page);
    const calls = await capture(page, `${API}/positions/*/mark-reviewed`, 'PATCH',
      { status: 'ok', data: { id: POS.id, last_reviewed_at: new Date().toISOString() } });
    await page.goto('/#/Positions');
    // Grid is the default view (Positions.js viewMode "grid").
    const button = page.getByRole('button', { name: `Mark ${POS.ticker} as reviewed` });
    await expect(button).toBeVisible({ timeout: 10000 });
    await button.click();
    await expect.poll(() => calls.length).toBe(1);
    expect(calls[0]).toEqual({ method: 'PATCH', path: `/positions/${POS.id}/mark-reviewed`, body: null });
  });

  async function openJournalEdit(page) {
    await page.goto('/#/Positions');
    await page.locator('[aria-label="Table view"]').click();
    await page.getByRole('button', { name: `Edit ${POS.ticker}`, exact: true }).click();
    const dialog = page.getByRole('dialog');
    await expect(dialog).toBeVisible({ timeout: 5000 });
    await dialog.getByRole('button', { name: 'Edit', exact: true }).click();
    return dialog;
  }

  test('SC-SCA-02 / SC-SCA-03 — Rows 7 and 8: Save Changes sends the note and the tags', async ({ page }) => {
    await stubPositions(page);
    const notes = await capture(page, `${API}/positions/*/note`, 'PATCH');
    const tags = await capture(page, `${API}/positions/*/tags`, 'PATCH');
    const dialog = await openJournalEdit(page);

    await dialog.getByPlaceholder("Why are you entering this trade? What's your thesis?").fill('Base breakout, volume 2x average');
    const tagInput = dialog.getByPlaceholder('Type to add tags...');
    await tagInput.fill('earnings-gap');
    await tagInput.press('Enter');
    await dialog.getByRole('button', { name: 'Save Changes' }).click();

    await expect.poll(() => notes.length + tags.length).toBe(2);
    expect(notes[0]).toEqual({ method: 'PATCH', path: `/positions/${POS.id}/note`, body: { entry_note: 'Base breakout, volume 2x average' } });
    expect(tags[0]).toEqual({ method: 'PATCH', path: `/positions/${POS.id}/tags`, body: { tags: ['breakout', 'earnings-gap'] } });
    await expect(dialog).toHaveCount(0);
  });
});

// A fallback for every API call a page makes that a test does not care about.
async function fallback(page) {
  await page.route(new RegExp(`${API}/`), (r) => r.fulfill(json({ status: 'ok', data: [] })));
}

// ---------------------------------------------------------------------------
// Settings (row 11)
// ---------------------------------------------------------------------------

test('SC-SCA-04 — Row 11: the first Save Settings creates the record', async ({ page }) => {
  await fallback(page);
  await page.route(`${API}/settings`, (r) => (r.request().method() === 'GET' ? r.fulfill(json({ status: 'ok', data: [] })) : r.fallback()));
  const calls = [];
  await page.route(`${API}/settings`, (r) => {
    if (r.request().method() !== 'POST') return r.fallback();
    calls.push({ path: new URL(r.request().url()).pathname, body: r.request().postDataJSON(), source: r.request().headers()['x-request-source'] });
    return r.fulfill(json({ status: 'ok', data: { id: 'settings-new', ...r.request().postDataJSON() } }));
  });
  await page.goto('/#/Settings');
  await page.getByRole('button', { name: /save settings/i }).click();
  await expect.poll(() => calls.length).toBe(1);
  expect(calls[0].path).toBe('/settings');
  expect(calls[0].source).toBe('settings_page');
  expect(calls[0].body).toMatchObject({ default_risk_percent: 1, default_currency: 'GBP', concentration_position_threshold_pct: 15 });
  // The fixed strategy fields are never sent (Settings.js FIXED_STRATEGY_FIELDS).
  for (const f of ['min_hold_days', 'atr_period', 'atr_multiplier_initial', 'atr_multiplier_trailing']) {
    expect(calls[0].body).not.toHaveProperty(f);
  }
});

// ---------------------------------------------------------------------------
// Watchlist modal (rows 16, 17, 19)
// ---------------------------------------------------------------------------

const WL = {
  id: 'wl-sca-1', ticker: 'MSFT', market: 'US', company_name: 'Microsoft', signal_status: 'no_signal', tags: [],
  target_entry_price: null, initial_stop_price: null, current_stop_price: null,
  created_at: '2026-12-01T10:00:00Z', updated_at: '2026-12-01T10:00:00Z', added_at: '2026-12-01T10:00:00Z',
  days_on_watchlist: 3, is_stale: false,
};

async function stubWatchlist(page, entries) {
  await fallback(page);
  await page.route(`${API}/watchlist`, (r) => (r.request().method() === 'GET' ? r.fulfill(json({ status: 'ok', data: entries })) : r.fallback()));
  await page.route(`${API}/screener/results`, (r) => r.fulfill(json({ data: [] })));
}

test.describe('Watchlist modal', () => {
  test('SC-SCA-05 — Row 16: Add to Watchlist posts the ticker, market and prices', async ({ page }) => {
    await stubWatchlist(page, []);
    const calls = await capture(page, `${API}/watchlist`, 'POST', (req) => ({ status: 'ok', data: { ...WL, id: 'wl-new', ...req.postDataJSON() } }));
    await page.goto('/#/Watchlist');
    await page.getByRole('button', { name: 'Add Ticker' }).first().click();
    const dialog = page.getByRole('dialog');
    await dialog.getByPlaceholder('e.g. AAPL').fill('nvda');
    await dialog.getByRole('button', { name: 'US', exact: true }).click();
    await dialog.getByPlaceholder('Optional').first().fill('480.5');
    await dialog.getByRole('button', { name: 'Add to Watchlist' }).click();
    await expect.poll(() => calls.length).toBe(1);
    expect(calls[0]).toEqual({ method: 'POST', path: '/watchlist', body: {
      ticker: 'NVDA', market: 'US', target_entry_price: 480.5, initial_stop_price: null, current_stop_price: null,
    } });
  });

  test('SC-SCA-06 — Row 17: Save Changes patches the entry', async ({ page }) => {
    await stubWatchlist(page, [WL]);
    const calls = await capture(page, `${API}/watchlist/*`, 'PATCH', { status: 'ok', data: { ...WL, initial_stop_price: 395 } });
    await page.goto('/#/Watchlist');
    await page.getByRole('button', { name: 'MSFT', exact: false }).first().click();
    const dialog = page.getByRole('dialog');
    await dialog.getByPlaceholder('Optional').nth(1).fill('395');
    await dialog.getByRole('button', { name: 'Save Changes' }).click();
    await expect.poll(() => calls.length).toBe(1);
    expect(calls[0]).toEqual({ method: 'PATCH', path: `/watchlist/${WL.id}`, body: {
      target_entry_price: null, initial_stop_price: 395, current_stop_price: null,
    } });
  });

  test('SC-SCA-07 — Row 19: Remove sends DELETE only after the confirm step', async ({ page }) => {
    await stubWatchlist(page, [WL]);
    const calls = await capture(page, `${API}/watchlist/*`, 'DELETE');
    await page.goto('/#/Watchlist');
    await page.getByRole('button', { name: `Remove ${WL.ticker} from watchlist` }).click();
    const dialog = page.getByRole('dialog');
    await expect(dialog.getByText('from your watchlist?')).toBeVisible();
    expect(calls).toHaveLength(0);
    await dialog.getByRole('button', { name: 'Remove', exact: true }).click();
    await expect.poll(() => calls.length).toBe(1);
    expect(calls[0]).toEqual({ method: 'DELETE', path: `/watchlist/${WL.id}`, body: null });
  });
});

// ---------------------------------------------------------------------------
// Trade plans (rows 24, 26)
// ---------------------------------------------------------------------------

const PLAN = {
  id: 'tp-sca-1', ticker: 'AAPL', market: 'US', status: 'draft', setup_thesis: 'Breakout above 50d MA on volume',
  entry_rationale: 'Confirmed with signal', r_target: 2.0, checklist_items: [], tags: [],
  created_at: '2026-12-10T10:00:00Z', updated_at: '2026-12-10T10:00:00Z',
};

test('SC-SCA-08 — Row 24: Abandon Plan sends the status and the reason', async ({ page }) => {
  await fallback(page);
  await page.route(new RegExp(`${API}/trade-plans/${PLAN.id}$`), (r) =>
    (r.request().method() === 'GET' ? r.fulfill(json({ status: 'ok', data: PLAN })) : r.fallback()));
  const calls = await capture(page, new RegExp(`${API}/trade-plans/${PLAN.id}$`), 'PUT', { status: 'ok', data: { ...PLAN, status: 'abandoned' } });
  await page.goto(`/#/TradePlan?edit=${PLAN.id}&ticker=AAPL&market=US`);
  await page.getByRole('button', { name: 'Abandon Plan' }).click();
  const dialog = page.getByRole('dialog');
  await dialog.getByLabel(/Reason for abandoning/).fill('Setup failed: closed below the 50d MA');
  await dialog.getByRole('button', { name: 'Abandon Plan' }).click();
  await expect.poll(() => calls.length).toBe(1);
  expect(calls[0]).toEqual({ method: 'PUT', path: `/trade-plans/${PLAN.id}`,
    body: { status: 'abandoned', abandonment_reason: 'Setup failed: closed below the 50d MA' } });
});

test('SC-SCA-09 — Row 26: Delete sends DELETE for that one plan after confirming', async ({ page }) => {
  await fallback(page);
  await page.route(`${API}/trade-plans*`, (r) => (r.request().method() === 'GET' ? r.fulfill(json({ status: 'ok', data: [PLAN] })) : r.fallback()));
  await page.route(`${API}/trade-plans/tags`, (r) => r.fulfill(json({ status: 'ok', data: [] })));
  const calls = await capture(page, `${API}/trade-plans/*`, 'DELETE');
  await page.goto('/#/TradePlans');
  await page.getByRole('button', { name: `Delete trade plan for ${PLAN.ticker}` }).click();
  await expect(page.getByText(`Delete plan for ${PLAN.ticker}?`)).toBeVisible();
  expect(calls).toHaveLength(0);
  await page.getByRole('button', { name: 'Delete', exact: true }).click();
  await expect.poll(() => calls.length).toBe(1);
  expect(calls[0]).toEqual({ method: 'DELETE', path: `/trade-plans/${PLAN.id}`, body: null });
});

// ---------------------------------------------------------------------------
// Trade History (rows 30, 34)
// ---------------------------------------------------------------------------

const TRADE = {
  id: 'tr-sca-1', ticker: 'SHEL', market: 'UK', entry_date: '2026-11-01', exit_date: '2026-11-20',
  entry_price: 100, exit_price: 112, shares: 10, pnl: 120, pnl_pct: 12, pnl_percent: 12,
  fee_drag_pct: null, slippage_pct: null, commission_gbp: null, spread_cost_gbp: null, net_r_multiple: null,
  exit_reason: 'Manual Exit', tags: [],
};

async function stubTradeHistory(page) {
  await fallback(page);
  await page.route(`${API}/trades`, (r) => r.fulfill(json({ status: 'ok', data: {
    total_trades: 1, win_rate: 100, total_pnl: 120, avg_slippage_pct: null, avg_fee_drag_pct: null, trades: [TRADE],
  } })));
  await page.route(`${API}/trades/*/reflection`, (r) => (r.request().method() === 'GET' ? r.fulfill(json({ status: 'ok', data: null })) : r.fallback()));
}

test('SC-SCA-10 — Row 30: Save Reflection posts the five fields, blanks as null', async ({ page }) => {
  await stubTradeHistory(page);
  const calls = await capture(page, `${API}/trades/*/reflection`, 'POST');
  await page.goto(`/#/TradeHistory?reflect=${TRADE.id}`);
  const dialog = page.getByRole('dialog', { name: `Trade Reflection — ${TRADE.ticker}` });
  await expect(dialog).toBeVisible({ timeout: 10000 });
  const boxes = dialog.getByPlaceholder('Optional — write your thoughts here...');
  await boxes.nth(0).fill('Breakout on volume');
  await boxes.nth(4).fill('Hold winners to the trail');
  await dialog.getByRole('button', { name: 'Save Reflection' }).click();
  await expect.poll(() => calls.length).toBe(1);
  expect(calls[0]).toEqual({ method: 'POST', path: `/trades/${TRADE.id}/reflection`, body: {
    trade_rationale: 'Breakout on volume', what_worked: null, what_didnt_work: null,
    discipline_assessment: null, key_takeaway: 'Hold winners to the trail',
  } });
});

test('SC-SCA-11 — Row 34: deleting a saved filter preset needs the confirm step', async ({ page }) => {
  await stubTradeHistory(page);
  const PRESET = { id: 'sf-sca-1', name: 'UK winners', filter_state: {} };
  await page.route(`${API}/saved-filters`, (r) => (r.request().method() === 'GET' ? r.fulfill(json({ status: 'ok', data: [PRESET] })) : r.fallback()));
  const calls = await capture(page, `${API}/saved-filters/*`, 'DELETE');
  await page.goto('/#/TradeHistory');
  await page.getByRole('combobox', { name: 'Saved filters' }).click();
  await page.getByRole('button', { name: `Delete preset ${PRESET.name}` }).click();
  // The list closes and the confirm is a labelled alert dialog (fixed in ST-31).
  await expect(page.getByRole('listbox')).toHaveCount(0);
  const confirm = page.getByRole('alertdialog', { name: `Delete preset '${PRESET.name}'?` });
  await expect(confirm).toBeVisible();
  // Focus moves into the confirm; Escape closes it, sends nothing, and returns focus.
  await expect(confirm.getByRole('button', { name: 'Cancel' })).toBeFocused();
  await page.keyboard.press('Tab');
  await expect(confirm.getByRole('button', { name: 'Delete', exact: true })).toBeFocused();
  await page.keyboard.press('Tab');
  await expect(confirm.getByRole('button', { name: 'Cancel' })).toBeFocused();
  await page.keyboard.press('Escape');
  await expect(confirm).toHaveCount(0);
  await expect(page.getByRole('combobox', { name: 'Saved filters' })).toBeFocused();
  expect(calls).toHaveLength(0);
  // Open it again and delete.
  await page.getByRole('combobox', { name: 'Saved filters' }).click();
  await page.getByRole('button', { name: `Delete preset ${PRESET.name}` }).click();
  await confirm.getByRole('button', { name: 'Delete', exact: true }).click();
  await expect.poll(() => calls.length).toBe(1);
  expect(calls[0]).toEqual({ method: 'DELETE', path: `/saved-filters/${PRESET.id}`, body: null });
});

// ---------------------------------------------------------------------------
// Notification preferences (row 39), Ticker Universe (row 46), System Status (row 52)
// ---------------------------------------------------------------------------

test('SC-SCA-12 — Row 39: editing a threshold rule patches threshold_percent', async ({ page }) => {
  await fallback(page);
  const RULE = { id: 'rule-sca-1', type: 'stop_loss_approach', threshold_percent: 5, enabled: true };
  await page.route(`${API}/alerts/rules`, (r) => r.fulfill(json({ status: 'ok', data: [RULE] })));
  await page.route(`${API}/notifications/preferences`, (r) => r.fulfill(json({ status: 'ok', data: { preferences: [] } })));
  const calls = await capture(page, `${API}/alerts/rules/*`, 'PATCH', { status: 'ok', data: { ...RULE, threshold_percent: 3.5 } });
  await page.goto('/#/NotificationPreferences');
  await page.getByRole('button', { name: 'Edit Stop Loss Approach alert rule' }).click();
  const input = page.getByPlaceholder('5');
  await input.fill('3.5');
  await page.getByRole('button', { name: 'Save', exact: true }).click();
  await expect.poll(() => calls.length).toBe(1);
  expect(calls[0]).toEqual({ method: 'PATCH', path: `/alerts/rules/${RULE.id}`, body: { threshold_percent: 3.5 } });
});

test('SC-SCA-13 — Row 46: Reactivate posts the inactive ticker back', async ({ page }) => {
  await fallback(page);
  const ROW = { ticker: 'OLDT', company_name: 'Old Tech', market: 'US', sector: 'Technology', industry: 'Software', active: false };
  await page.route(`${API}/ticker-universe?*`, (r) => r.fulfill(json({ status: 'ok', data: [ROW] })));
  const calls = await capture(page, `${API}/ticker-universe`, 'POST', { status: 'ok', data: { ...ROW, active: true } });
  await page.goto('/#/TickerUniverse');
  await page.getByRole('button', { name: `Reactivate ${ROW.ticker}` }).click();
  await expect.poll(() => calls.length).toBe(1);
  expect(calls[0]).toEqual({ method: 'POST', path: '/ticker-universe',
    body: { ticker: 'OLDT', market: 'US', sector: 'Technology', industry: 'Software' } });
});

test('SC-SCA-14 — Row 52: Run Validation posts to /validate/calculations', async ({ page }) => {
  await fallback(page);
  const calls = await capture(page, `${API}/validate/calculations`, 'POST',
    { status: 'ok', data: { validations: [], summary: { total: 0, passed: 0, failed: 0 } } });
  await page.goto('/#/SystemStatus');
  await page.getByRole('button', { name: 'Run Validation' }).click();
  await expect.poll(() => calls.length).toBe(1);
  expect(calls[0]).toEqual({ method: 'POST', path: '/validate/calculations', body: null });
});

// ---------------------------------------------------------------------------
// Trade Entry opened from the watchlist (row 55)
// ---------------------------------------------------------------------------

test('SC-SCA-15 — Row 55: opening a position from the watchlist removes the entry', async ({ page }) => {
  await fallback(page);
  const ENTRY = { id: 'wl-sca-15', ticker: 'VOD', market: 'UK', company_name: 'Vodafone Group', signal_status: 'no_signal',
    tags: [], target_entry_price: 100, initial_stop_price: 90, current_stop_price: null, added_at: '2026-12-01T10:00:00Z',
    days_on_watchlist: 5, is_stale: false };
  await page.route(`${API}/watchlist`, (r) => r.fulfill(json({ status: 'ok', data: [ENTRY] })));
  const created = await capture(page, `${API}/portfolio/position`, 'POST',
    { status: 'ok', data: { ticker: 'VOD', trade_plan_linked: false, initial_stop: 90 } });
  const deleted = await capture(page, `${API}/watchlist/${ENTRY.id}`, 'DELETE');
  await page.goto('/#/Watchlist');
  await page.getByRole('button', { name: 'Add to Position' }).click();
  await expect(page).toHaveURL(/TradeEntry/);
  await page.getByPlaceholder('Fetched automatically if blank').fill('2');
  await page.getByPlaceholder('0', { exact: true }).fill('10');
  await page.getByRole('button', { name: 'Create Position' }).click();
  await expect.poll(() => created.length).toBe(1);
  await expect.poll(() => deleted.length).toBe(1);
  expect(deleted[0].path).toBe(`/watchlist/${ENTRY.id}`);
  await expect(page).toHaveURL(/Positions/);
});
