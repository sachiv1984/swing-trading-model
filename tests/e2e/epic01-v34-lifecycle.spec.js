/**
 * EPIC-01 v3.4 — Position Lifecycle, Grace Period, Stop Trail Tests
 *
 * ST-01 (IT-01) — Position lifecycle state badge
 *   SC-LS-01  Lifecycle "State" column header present in table view
 *   SC-LS-02  GRACE badge renders calendar days of grace left "GRACE — Nd left" (v9.10 ST-12)
 *   SC-LS-03  PROFITABLE, EXIT ZONE, LOSING, UNKNOWN badges render in correct colours
 *   SC-LS-04  No badge rendered when lifecycle_state is null (flag off / legacy position)
 *
 * ST-02 (IT-02) — Grace period alert card
 *   SC-GP-01  Alert card renders when position is GRACE ≥ day 8
 *   SC-GP-02  Alert card shows "Day N of 10" label and contextual body text
 *   SC-GP-04  (v9.11 ST-14) day 8 since entry, state_entered_at today -> "Day 9 of 10", 2 days left
 *   SC-GP-05  (v9.11 ST-14) grace_days_remaining 0 -> "Day 10 of 10" and the ended body
 *   SC-GP-03  Alert card dismissed on ✕ click and removed from view
 *
 * ST-03 (IT-03) — Trail Stop modal
 *   SC-TS-01  Trail Stop button visible for PROFITABLE position
 *   SC-TS-02  View Trail modal shows its heading and trail calculation data (heading per ST-17, v9.15)
 *   SC-TS-03  Trail Stop button absent for GRACE/LOSING/UNKNOWN states
 * ST-10 (BLG-BE-159, EPIC-02, v9.12) — read-only "View Trail" modal (ruling ESC-EXEC-20261013-06)
 *   SC-TS-04  Positive difference: no apply control, read-only note, no stop-write request; row label "Difference vs current stop" (ST-17, v9.15)
 *   SC-TS-05  Negative difference: no-raise note, no "Lower stop" label
 *   SC-TS-06  Close button and Escape dismiss the modal
 *   SC-TS-07  Zero difference (trail_difference = 0): no-raise note shown (spec: <= 0)
 *
 * Infrastructure: page.route() network interception — no live backend required.
 * ROUTING NOTE: App uses HashRouter. ALL navigation via page.goto('/#/Positions')
 */

'use strict';

const { test, expect } = require('./fixtures/api-status-guard');
// ST-03 (BLG-FE-262, v9.17): the grace alert content renders inside the warning strip's grace entry.
const { expandAllPositionRows, openPositionsWarning } = require('./fixtures/positions-table');

const API = 'http://localhost:8000';

// ---------------------------------------------------------------------------
// Shared setup
// ---------------------------------------------------------------------------

async function stubCommon(page) {
  await page.route(new RegExp(`${API}/`), (r) =>
    r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: [] }) })
  );
  await page.route(`${API}/alerts/history`, (r) =>
    r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ data: { evaluations: [] } }) })
  );
  await page.route(`${API}/market/status`, (r) =>
    r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ data: { spy: { price: 500, ma200: 480, is_risk_on: true }, ftse: { price: 7800, ma200: 7600, is_risk_on: true }, fx_rate: 1.27 } }) })
  );
  await page.route(`${API}/portfolio**`, (r) =>
    r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ ok: true, data: { total_value: 10000, positions: [] } }) })
  );
  await page.route(`${API}/positions/grace-period-alerts*`, (r) =>
    r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: [] }) })
  );
  await page.route(`${API}/metrics**`, (r) =>
    r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ ok: true, data: {} }) })
  );
  await page.route(`${API}/notifications**`, (r) =>
    r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ data: [] }) })
  );
}

function makePosition(overrides = {}) {
  return {
    id: 'pos-001',
    ticker: 'NVDA',
    market: 'US',
    entry_price: 800.00,
    current_price: 850.00,
    current_price_native: 850.00,
    stop_price: 760.00,
    stop_price_native: 760.00,
    current_stop: 760.00,
    shares: 10,
    pnl: 500.00,
    pnl_percent: 6.25,
    holding_days: 5,
    grace_days_remaining: null,
    status: 'open',
    entry_date: '2026-04-01',
    lifecycle_state: null,
    days_in_state: null,
    ...overrides,
  };
}

async function setupPositions(page, positions) {
  await page.route(`${API}/positions**`, (r) =>
    r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(positions) })
  );
}

async function goToTableView(page) {
  await page.goto('/#/Positions');
  await page.waitForLoadState('domcontentloaded');
  // Switch to table view
  const tableBtn = page.locator('[aria-label="Table view"]');
  if (await tableBtn.waitFor({ state: 'visible', timeout: 10000 }).then(() => true, () => false)) {
    await tableBtn.click();
    // ST-01 (BLG-FE-260, v9.17): State lives in the expanded row.
    await expandAllPositionRows(page);
  }
}

// ---------------------------------------------------------------------------
// ST-01 — Lifecycle state badge
// ---------------------------------------------------------------------------

test.describe('ST-01 — Position lifecycle state badge', () => {
  // ST-01 (BLG-FE-260, v9.17): State moved from a column to the expanded row.
  test('SC-LS-01: "State" field present in the table view expanded row', async ({ page }) => {
    await stubCommon(page);
    await setupPositions(page, [makePosition({ lifecycle_state: 'PROFITABLE', days_in_state: 3 })]);
    await goToTableView(page);
    await expect(page.getByText('NVDA')).toBeVisible({ timeout: 8000 });
    await expect(page.getByTestId('position-detail').locator('dt', { hasText: /^State$/ })).toBeVisible();
  });

  test('SC-LS-02: GRACE badge renders calendar days of grace left', async ({ page }) => {
    // v9.10 ST-12 (BLG-FE-196): days left from grace_days_remaining, not days_in_state.
    await stubCommon(page);
    await setupPositions(page, [makePosition({ lifecycle_state: 'GRACE', days_in_state: 5, holding_days: 5, grace_days_remaining: 5 })]);
    await goToTableView(page);
    await expect(page.getByText('NVDA')).toBeVisible({ timeout: 8000 });
    await expect(page.getByText('GRACE — 5d left')).toBeVisible();
  });

  test('SC-LS-03: PROFITABLE badge renders', async ({ page }) => {
    await stubCommon(page);
    await setupPositions(page, [makePosition({ lifecycle_state: 'PROFITABLE', days_in_state: 10 })]);
    await goToTableView(page);
    await expect(page.getByText('NVDA')).toBeVisible({ timeout: 8000 });
    await expect(page.getByText('PROFITABLE')).toBeVisible();
  });

  test('SC-LS-04: No lifecycle badge when lifecycle_state is null', async ({ page }) => {
    await stubCommon(page);
    await setupPositions(page, [makePosition({ lifecycle_state: null, days_in_state: null })]);
    await goToTableView(page);
    await expect(page.getByText('NVDA')).toBeVisible({ timeout: 8000 });
    // The lifecycle badge is a span with specific bg colour classes — none should be present
    await expect(page.locator('span.bg-blue-600')).not.toBeVisible();   // GRACE
    await expect(page.locator('span.bg-green-700')).not.toBeVisible();  // PROFITABLE
    await expect(page.locator('span.bg-violet-600')).not.toBeVisible(); // EXIT ZONE
    await expect(page.locator('span.bg-red-600')).not.toBeVisible();    // LOSING
  });
});

// ---------------------------------------------------------------------------
// ST-02 — Grace period alert card
// ---------------------------------------------------------------------------

test.describe('ST-02 — Grace period alert card', () => {
  function makeAlert(overrides = {}) {
    return {
      position_id: 'pos-001',
      ticker: 'NVDA',
      market: 'US',
      days_in_state: 8,
      grace_days_remaining: 2,
      trade_plan_id: null,
      trade_plan_summary: null,
      ...overrides,
    };
  }

  test('SC-GP-01: Alert card renders when position is GRACE ≥ day 8', async ({ page }) => {
    await stubCommon(page);
    await setupPositions(page, [makePosition({ lifecycle_state: 'GRACE', days_in_state: 8, grace_period: true, grace_days_remaining: 2 })]);
    await page.route(`${API}/positions/grace-period-alerts*`, (r) =>
      r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: [makeAlert()] }) })
    );
    await page.goto('/#/Positions');
    await openPositionsWarning(page, 'grace');
    // ST-04 (BLG-FE-257, v9.17): the alert cards became GracePeriodView rows.
    await expect(page.getByTestId('grace-period-view').getByTestId('grace-row-pos-001')).toBeVisible({ timeout: 8000 });
  });

  test('SC-GP-02: Alert card shows "Day N of 10" label and contextual body text', async ({ page }) => {
    await stubCommon(page);
    await setupPositions(page, [makePosition({ lifecycle_state: 'GRACE', days_in_state: 8, grace_period: true, grace_days_remaining: 2 })]);
    await page.route(`${API}/positions/grace-period-alerts*`, (r) =>
      r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: [makeAlert({ days_in_state: 8 })] }) })
    );
    await page.goto('/#/Positions');
    await openPositionsWarning(page, 'grace');
    // v9.11 ST-14 (BLG-BE-147): Day min(11 − grace_days_remaining, 10); 2 left = Day 9.
    await expect(page.getByText(/day 9 of 10/i)).toBeVisible({ timeout: 8000 });
    // v9.10 ST-12: calendar days from grace_days_remaining; "trading" removed.
    await expect(page.getByText(/grace period ends in 1 day\./i)).toBeVisible();
  });

  test('SC-GP-04: day 8 since entry with state_entered_at today still shows "Day 9 of 10" (v9.11 ST-14)', async ({ page }) => {
    await stubCommon(page);
    await setupPositions(page, [makePosition({ lifecycle_state: 'GRACE', days_in_state: 0, grace_period: true, grace_days_remaining: 2 })]);
    await page.route(`${API}/positions/grace-period-alerts*`, (r) =>
      r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: [makeAlert({ days_in_state: 0, grace_days_remaining: 2 })] }) })
    );
    await page.goto('/#/Positions');
    await openPositionsWarning(page, 'grace');
    await expect(page.getByTestId('grace-alert-day-label')).toHaveText('Day 9 of 10', { timeout: 8000 });
    await expect(page.getByText(/grace period ends in 1 day\./i)).toBeVisible();
  });

  // ST-09 (BLG-SPEC-235, v9.22): only positions in grace now are listed. The alert can
  // outlive grace, because it reads the stored state.
  test('SC-GP-05: a position whose grace has ended is not listed, even with an alert', async ({ page }) => {
    await stubCommon(page);
    await setupPositions(page, [makePosition({ lifecycle_state: 'GRACE', days_in_state: 3, grace_period: false, grace_days_remaining: null })]);
    const alerts = page.waitForResponse(/grace-period-alerts/);
    await page.route(`${API}/positions/grace-period-alerts*`, (r) =>
      r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: [makeAlert({ days_in_state: 3, grace_days_remaining: 0 })] }) })
    );
    await page.goto('/#/Positions?grace=open');
    await alerts;
    await expect(page.locator('[data-position-id="pos-001"]').first()).toBeVisible({ timeout: 8000 });
    await expect(page.getByTestId('warning-entry-grace')).toHaveCount(0);
    await expect(page.getByText(/grace period has ended/i)).toHaveCount(0);
  });

  // ST-04 (BLG-FE-257, v9.17): GracePeriodView has no dismiss (positions.md
  // §Grace Period View), and a grace_alert_dismissed_* key no longer hides a row.
  test('SC-GP-03: the grace view has no dismiss, and old dismiss keys are ignored', async ({ page }) => {
    await stubCommon(page);
    await setupPositions(page, [makePosition({ lifecycle_state: 'GRACE', days_in_state: 8, grace_period: true, grace_days_remaining: 2 })]);
    await page.route(`${API}/positions/grace-period-alerts*`, (r) =>
      r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: [makeAlert()] }) })
    );
    await page.addInitScript(() => window.sessionStorage.setItem('grace_alert_dismissed_pos-001', '1'));
    await page.goto('/#/Positions');
    const view = await openPositionsWarning(page, 'grace');
    await expect(view.getByTestId('grace-row-pos-001')).toBeVisible({ timeout: 8000 });
    await expect(view.getByRole('button', { name: /dismiss/i })).toHaveCount(0);
  });
});

// ---------------------------------------------------------------------------
// ST-03 — Trail Stop modal
// ---------------------------------------------------------------------------

test.describe('ST-03 — Trail Stop modal', () => {
  const TRAIL_DATA = {
    current_stop: 760.00,
    atr_trail_stop: 810.50,
    trail_difference: 50.50,
    trail_r_terms: 1.3,
  };

  test('SC-TS-01: View Trail button visible for PROFITABLE position with stop set', async ({ page }) => {
    await stubCommon(page);
    await setupPositions(page, [makePosition({ lifecycle_state: 'PROFITABLE', days_in_state: 10, current_stop: 760 })]);
    await goToTableView(page);
    await expect(page.getByText('NVDA')).toBeVisible({ timeout: 8000 });
    // ArrowUpDown icon button (View Trail, renamed from Trail Stop at ST-10) should be visible
    const trailBtn = page.locator('[title="View Trail"]');
    await expect(trailBtn).toBeVisible({ timeout: 5000 });
  });

  test('SC-TS-02: View Trail modal shows its heading and trail calculation data', async ({ page }) => {
    await stubCommon(page);
    await setupPositions(page, [makePosition({ lifecycle_state: 'PROFITABLE', days_in_state: 10, current_stop: 760 })]);
    await page.route(`${API}/positions/pos-001/stop-trail`, (r) =>
      r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: TRAIL_DATA }) })
    );
    await goToTableView(page);
    await expect(page.getByText('NVDA')).toBeVisible({ timeout: 8000 });
    await page.locator('[title="View Trail"]').click();
    await expect(page.getByRole('dialog')).toBeVisible({ timeout: 5000 });
    // ST-17 (BLG-FE-218, v9.15): heading reads "View Trail — {TICKER}" (positions.md v2.22).
    await expect(page.getByRole('heading', { name: 'View Trail — NVDA' })).toBeVisible();
    await expect(page.getByText(/trail stop — NVDA/i)).toHaveCount(0);
    // The ATR trail stop value appears in the dd element (not the button)
    await expect(page.locator('dd').filter({ hasText: '$810.50' })).toBeVisible({ timeout: 5000 });
    // ST-14 (BLG-FE-270, v9.22): the footnote covers a position at a profit or a loss.
    await expect(page.getByRole('dialog')).toContainText(
      'ATR trail stop = current price − (ATR multiplier × 14-day ATR). The multiplier depends on whether the position is in profit or at a loss. In profit, the stop is never below your entry price.'
    );
  });

  test('SC-TS-03: View Trail button absent for GRACE state', async ({ page }) => {
    await stubCommon(page);
    await setupPositions(page, [makePosition({ lifecycle_state: 'GRACE', days_in_state: 3, current_stop: 760 })]);
    await goToTableView(page);
    await expect(page.getByText('NVDA')).toBeVisible({ timeout: 8000 });
    await expect(page.locator('[title="View Trail"]')).not.toBeVisible();
  });

  async function openTrailModal(page, trailData) {
    await stubCommon(page);
    await setupPositions(page, [makePosition({ lifecycle_state: 'PROFITABLE', days_in_state: 10, current_stop: 760 })]);
    await page.route(`${API}/positions/pos-001/stop-trail`, (r) =>
      r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: trailData }) })
    );
    await goToTableView(page);
    await expect(page.getByText('NVDA')).toBeVisible({ timeout: 8000 });
    await page.locator('[title="View Trail"]').click();
    const dialog = page.getByRole('dialog');
    await expect(dialog).toBeVisible({ timeout: 5000 });
    // .first(): with a zero difference the Current Stop and ATR Trail Stop cells show the same value.
    await expect(dialog.locator('dd').filter({ hasText: '$' + trailData.atr_trail_stop.toFixed(2) }).first()).toBeVisible({ timeout: 5000 });
    return dialog;
  }

  test('SC-TS-04: positive difference shows no apply control and sends no stop write', async ({ page }) => {
    const writes = [];
    page.on('request', (req) => {
      if (['PATCH', 'PUT'].includes(req.method()) && req.url().includes('/positions/')) writes.push(req.url());
    });
    const dialog = await openTrailModal(page, TRAIL_DATA);
    await expect(dialog.getByTestId('trail-stop-readonly-note')).toHaveText(
      'The system updates stops automatically when positions load and each night. This view is for reference only.'
    );
    await expect(dialog.getByTestId('trail-stop-no-raise-note')).toHaveCount(0);
    await expect(dialog.getByRole('button', { name: /raise stop|update stop|lower stop/i })).toHaveCount(0);
    // ST-17 (BLG-FE-218, v9.15): the row is "Difference vs current stop", not "Raise by".
    await expect(dialog.getByText('Difference vs current stop', { exact: true })).toBeVisible();
    await expect(dialog.getByText('Raise by')).toHaveCount(0);
    await dialog.getByRole('button', { name: 'Close', exact: true }).last().click();
    await expect(dialog).not.toBeVisible();
    expect(writes).toEqual([]);
  });

  test('SC-TS-05: negative difference shows the no-raise note and never offers a lower stop', async ({ page }) => {
    const dialog = await openTrailModal(page, { current_stop: 760.00, atr_trail_stop: 740.25, trail_difference: -19.75, trail_r_terms: -0.5 });
    await expect(dialog.getByTestId('trail-stop-no-raise-note')).toHaveText(
      'The ATR trail stop is at or below your current stop. Stops never move down, so there is nothing to apply.'
    );
    await expect(dialog.getByText(/lower stop/i)).toHaveCount(0);
    await expect(dialog.getByRole('button', { name: /raise stop|update stop|lower stop/i })).toHaveCount(0);
  });

  test('SC-TS-07: zero difference shows the no-raise note', async ({ page }) => {
    const dialog = await openTrailModal(page, { current_stop: 760.00, atr_trail_stop: 760.00, trail_difference: 0, trail_r_terms: 0 });
    await expect(dialog.getByTestId('trail-stop-no-raise-note')).toBeVisible();
    await expect(dialog.getByRole('button', { name: /raise stop|update stop|lower stop/i })).toHaveCount(0);
  });

  test('SC-TS-06: Escape dismisses the modal', async ({ page }) => {
    const dialog = await openTrailModal(page, TRAIL_DATA);
    await page.keyboard.press('Escape');
    await expect(dialog).not.toBeVisible();
  });
});
