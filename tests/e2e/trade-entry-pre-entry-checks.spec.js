/**
 * Trade Entry — Pre-Entry Checks on every route
 * ST-01 (BLG-FE-244, EPIC-01, v9.15)
 *
 * Design source: docs/design/2026-11-03__release-v9.15/trade-entry-pre-entry-checks/decision_record.md
 * Frontend spec: docs/specs/frontend/components/position_form.md v1.13 §Pre-Entry Checks
 * Ruling: ESC-EXEC-20261104-01, Branch A (acknowledge to proceed); strategy_rules.md §4.2.6 / §4.2.1 v1.23
 *
 * Coverage:
 *   SC-TEPC-01  Sidebar route: the panel shows the check results before save (AC 1)
 *   SC-TEPC-02  Positions "New Position" route: the panel shows (AC 1)
 *   SC-TEPC-03  `n` shortcut from Positions: the panel shows (AC 1)
 *   SC-TEPC-04  Risk-off regime FAIL: Submit disabled with the helper line until acknowledged;
 *               the save then sends pre_entry_override_acknowledged: true (AC 2)
 *   SC-TEPC-05  Unknown regime FAILs (never a pass) and needs the acknowledgement (AC 2)
 *   SC-TEPC-06  Before Shares, the panel shows the waiting line
 *   SC-TEPC-07  Linked plan with stored checks: the panel is not shown; the on-plan line shows once (AC 3)
 *   SC-TEPC-08  Linked plan without stored checks: the panel shows exactly once (AC 3)
 *   SC-TEPC-09  Endpoint failure never disables Submit
 *   SC-TEPC-10  All checks pass: no acknowledgement, Submit enabled, no override flag sent
 *
 * ST-05 (BLG-FE-271, EPIC-02, v9.16) — plan-linked rows, position_form.md v1.14;
 * design: docs/design/2026-11-06__release-v9.16/plan-linked-pre-entry-checks/decision_record.md §6.
 * The clock is fixed at NOW so the 24-hour age is deterministic.
 *   SC-TEPC-07  (updated) Fresh pass snapshot: on-plan line, no panel
 *   SC-TEPC-11  Fresh FAIL snapshot, plan not acknowledged: panel once with the reason line,
 *               Submit disabled until ticked; the save sends pre_entry_override_acknowledged: true
 *   SC-TEPC-12  Fresh FAIL snapshot, plan acknowledged: on-plan line "acknowledged there", no panel
 *   SC-TEPC-13  Snapshot captured 25 hours earlier: panel with the stale reason line
 *   SC-TEPC-14  No snapshot: panel and no reason line (also SC-TEPC-08)
 *   SC-TEPC-15  Plan-linked by prefill ("Start Trade from Plan"): unacknowledged WARN shows the panel
 *
 * v9.22, EPIC-02 (position_form.md v1.19):
 *   SC-TEPC-16  (ST-18) A changed result clears the tick with the note, and the save is blocked with the
 *               message again; the same result with new detail keeps the tick
 *   SC-TEPC-17  (ST-18) The panel has no close button until the acknowledgement is ticked
 *   SC-TEPC-18  (ST-19) Numbers more than 5% from the linked plan show the panel and name the fields;
 *               exactly 5% does not, and going back hides it
 *   SC-TEPC-19  (v9.22 ST-18) Another ticker with the same result clears the tick and blocks the save
 *
 * Infrastructure: Playwright page.route() network interception. No live backend.
 * ROUTING NOTE: App uses HashRouter — navigate via page.goto('/#/TradeEntry').
 */

'use strict';

const { test, expect } = require('./fixtures/api-status-guard');

const API = 'http://localhost:8000';

const PASS_CHECKS = [
  { rule: 'regime_gate', status: 'pass', detail: 'UK market is risk-on' },
  { rule: 'cash_constraint', status: 'pass', detail: 'Sufficient cash' },
];
const RISK_OFF_CHECKS = [
  { rule: 'regime_gate', status: 'fail', detail: 'UK market is risk-off (FTSE below 200-day MA)' },
  { rule: 'cash_constraint', status: 'pass', detail: 'Sufficient cash' },
];
const UNKNOWN_CHECKS = [
  { rule: 'regime_gate', status: 'fail', detail: 'UK market regime is unknown: index data unavailable' },
  { rule: 'cash_constraint', status: 'pass', detail: 'Sufficient cash' },
];

async function mockFallback(page) {
  await page.route(new RegExp(`${API}/`), (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: [] }) })
  );
}

async function mockValidation(page, { checks, advisory, fail = false }) {
  await page.route(new RegExp(`${API}/portfolio/pre-entry-validation`), (route) => {
    if (fail) {
      route.fulfill({ status: 500, contentType: 'application/json', body: JSON.stringify({ status: 'error', message: 'boom' }) });
      return;
    }
    route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({ status: 'ok', data: { advisory_status: advisory, checks } }),
    });
  });
}

async function mockAddPosition(page, onRequest) {
  await page.route(`${API}/portfolio/position`, (route) => {
    const body = route.request().postDataJSON();
    if (onRequest) onRequest(body);
    route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({
        status: 'ok',
        data: { ticker: body.ticker, total_cost: 1000, fees_paid: 5, entry_price: body.entry_price, trade_plan_linked: false, initial_stop: 90, remaining_cash: 5000, position_id: 'new-pos-tepc' },
      }),
    });
  });
}

async function mockPlans(page, plan) {
  await page.route(`${API}/trade-plans`, (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: [plan] }) })
  );
  await page.route(`${API}/trade-plans/${plan.id}`, (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: plan }) })
  );
}

// The Positions page needs a market-status shape and a bare positions array
// (same stubs as exit-condition-surfacing.spec.js); the generic fallback crashes it.
async function mockPositionsPage(page) {
  await page.route(`${API}/market/status`, (r) =>
    r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ data: { spy: { price: 500, ma200: 480, is_risk_on: true }, ftse: { price: 7800, ma200: 7600, is_risk_on: true }, fx_rate: 1.27 } }) })
  );
  await page.route(`${API}/positions**`, (r) =>
    r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify([]) })
  );
  await page.route(`${API}/positions/grace-period-alerts*`, (r) =>
    r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: [] }) })
  );
}

const tickerInput = (page) => page.getByPlaceholder('e.g., AAPL or VOD.L');
const submit = (page) => page.getByRole('button', { name: /create position/i });

async function fillUkEntry(page, { shares = '10' } = {}) {
  await tickerInput(page).fill('LGEN');
  await page.getByPlaceholder('0.00').first().fill('100');
  await page.getByPlaceholder('Fetched automatically if blank').fill('2');
  if (shares !== null) await page.getByPlaceholder('0', { exact: true }).fill(shares);
}

async function expectPanelResults(page) {
  const panel = page.getByTestId('pre-entry-checks-panel');
  await expect(panel).toBeVisible({ timeout: 10000 });
  await expect(panel.getByTestId('pre-entry-check-regime_gate')).toBeVisible({ timeout: 10000 });
}

test('SC-TEPC-01: the sidebar route shows the pre-entry check results before save', async ({ page }) => {
  await mockFallback(page);
  await mockValidation(page, { checks: PASS_CHECKS, advisory: 'pass' });
  await mockPositionsPage(page);
  await page.goto('/#/Positions');
  await page.getByRole('link', { name: 'Trade Entry' }).first().click();
  await expect(page).toHaveURL(/#\/TradeEntry/);
  await expect(tickerInput(page)).toBeVisible({ timeout: 10000 });
  await fillUkEntry(page);
  await expectPanelResults(page);
});

test('SC-TEPC-02: the Positions "New Position" route shows the pre-entry checks', async ({ page }) => {
  await mockFallback(page);
  await mockValidation(page, { checks: PASS_CHECKS, advisory: 'pass' });
  await mockPositionsPage(page);
  await page.goto('/#/Positions');
  await page.getByRole('button', { name: /new position/i }).first().click();
  await expect(page).toHaveURL(/#\/TradeEntry/);
  await expect(tickerInput(page)).toBeVisible({ timeout: 10000 });
  await fillUkEntry(page);
  await expectPanelResults(page);
});

test('SC-TEPC-03: the n shortcut from Positions shows the pre-entry checks', async ({ page }) => {
  await mockFallback(page);
  await mockValidation(page, { checks: PASS_CHECKS, advisory: 'pass' });
  await mockPositionsPage(page);
  await page.goto('/#/Positions');
  await expect(page.getByRole('button', { name: /new position/i }).first()).toBeVisible({ timeout: 10000 });
  await page.keyboard.press('n');
  await expect(page).toHaveURL(/#\/TradeEntry/, { timeout: 5000 });
  await expect(tickerInput(page)).toBeVisible({ timeout: 10000 });
  await fillUkEntry(page);
  await expectPanelResults(page);
});

test('SC-TEPC-04: a risk-off FAIL blocks Submit until acknowledged, and the save records the override', async ({ page }) => {
  let body = null;
  await mockFallback(page);
  await mockValidation(page, { checks: RISK_OFF_CHECKS, advisory: 'fail' });
  await mockAddPosition(page, (b) => { body = b; });
  await page.goto('/#/TradeEntry');
  await fillUkEntry(page);

  const regime = page.getByTestId('pre-entry-check-regime_gate');
  await expect(regime).toHaveAttribute('data-status', 'fail', { timeout: 10000 });
  await expect(regime).toContainText('✗');

  // ST-05 (v9.20, position_form.md v1.17): Submit stays enabled; the hint
  // shows until a submit attempt, which names the acknowledgement instead.
  await expect(submit(page)).toBeEnabled();
  const helper = page.getByTestId('pre-entry-ack-required');
  await expect(helper).toHaveText('Tick the acknowledgement in Pre-Entry Checks to save.');
  await expect(submit(page)).toHaveAttribute('aria-describedby', 'pre-entry-ack-required');
  await submit(page).click();
  const summary = page.getByTestId('trade-entry-error-summary');
  await expect(summary).toBeFocused();
  await expect(summary.getByRole('link')).toHaveText(['Confirm you have read the pre-entry checks.']);
  const box = page.getByTestId('override-acknowledgement-checkbox');
  await expect(box).toHaveAttribute('aria-invalid', 'true');
  await summary.getByRole('link').click();
  await expect(box).toBeFocused();
  expect(body).toBeNull();

  await box.check();
  await expect(helper).toHaveCount(0);
  await expect(summary).toHaveCount(0);
  await expect(submit(page)).toBeEnabled();

  await submit(page).click();
  await expect.poll(() => body).not.toBeNull();
  expect(body.pre_entry_override_acknowledged).toBe(true);
});

test('SC-TEPC-05: an unknown regime FAILs, is never shown as a pass, and needs the acknowledgement', async ({ page }) => {
  await mockFallback(page);
  await mockValidation(page, { checks: UNKNOWN_CHECKS, advisory: 'fail' });
  await page.goto('/#/TradeEntry');
  await fillUkEntry(page);

  const regime = page.getByTestId('pre-entry-check-regime_gate');
  await expect(regime).toHaveAttribute('data-status', 'fail', { timeout: 10000 });
  await expect(regime).toContainText('unknown');
  await expect(regime).not.toContainText('✓');
  await expect(submit(page)).toBeEnabled(); // ST-05: blocked with a message, not disabled
  await expect(page.getByTestId('pre-entry-ack-required')).toBeVisible();

  await page.getByTestId('override-acknowledgement-checkbox').check();
  await expect(submit(page)).toBeEnabled();
});

test('SC-TEPC-06: before Shares is entered, the panel shows the waiting line', async ({ page }) => {
  await mockFallback(page);
  await mockValidation(page, { checks: RISK_OFF_CHECKS, advisory: 'fail' });
  await page.goto('/#/TradeEntry');
  await fillUkEntry(page, { shares: null });
  await expect(page.getByTestId('pre-entry-checks-panel')).toBeVisible({ timeout: 10000 });
  await expect(page.getByTestId('pre-entry-checks-waiting')).toHaveText('Enter shares to run the pre-entry checks.');
});

const NOW = new Date('2026-11-09T12:00:00Z');
const HOURS_AGO = (h) => new Date(NOW.getTime() - h * 3600 * 1000).toISOString();
const snapshot = (advisory, capturedAt = HOURS_AGO(1)) => ({
  captured_at: capturedAt,
  advisory_status: advisory,
  checks: advisory === 'pass' ? PASS_CHECKS : RISK_OFF_CHECKS,
  inputs: { quantity: 10, entry_price: 100, stop_price: 90 },
});
const STALE_REASON = "The linked plan's checks are more than a day old, so they have been run again.";
const UNACK_REASON = "The linked plan's checks had warnings that were not acknowledged.";

const PLAN_BASE = {
  ticker: 'LGEN', market: 'UK', status: 'draft', position_id: null, r_target: 2,
  setup_thesis: 'Breakout', updated_at: '2026-11-01T10:00:00Z',
  planned_entry_price: 100, planned_stop_price: 90, planned_quantity: 10,
};

async function linkPlan(page, plan) {
  await page.getByTestId('link-trade-plan-select').click();
  await page.getByRole('option', { name: new RegExp(plan.ticker) }).click();
}

test('SC-TEPC-07: a linked plan with a fresh passing snapshot hides the panel and shows the on-plan line once', async ({ page }) => {
  const plan = { ...PLAN_BASE, id: 'plan-tepc-snap', pre_entry_validation_snapshot: snapshot('pass') };
  await page.clock.setFixedTime(NOW);
  await mockFallback(page);
  await mockValidation(page, { checks: RISK_OFF_CHECKS, advisory: 'fail' });
  await mockPlans(page, plan);
  await page.goto('/#/TradeEntry');
  await expect(page.getByTestId('link-trade-plan-select')).toBeVisible({ timeout: 10000 });
  await fillUkEntry(page);
  await expect(page.getByTestId('pre-entry-checks-panel')).toHaveCount(1, { timeout: 10000 });

  await linkPlan(page, plan);
  await expect(page.getByTestId('pre-entry-checks-on-plan')).toHaveCount(1, { timeout: 10000 });
  await expect(page.getByTestId('pre-entry-checks-on-plan')).toHaveText('Pre-entry checks were run on the linked plan.');
  await expect(page.getByTestId('pre-entry-checks-panel')).toHaveCount(0);
  await expect(page.getByTestId('pre-entry-rerun-reason')).toHaveCount(0);
  await expect(submit(page)).toBeEnabled();
  // Form state survives the switch.
  await expect(page.getByPlaceholder('0', { exact: true })).toHaveValue('10');
});

test('SC-TEPC-08: a linked plan without stored checks shows the panel exactly once', async ({ page }) => {
  const plan = { ...PLAN_BASE, id: 'plan-tepc-nosnap', pre_entry_validation_snapshot: null };
  await mockFallback(page);
  await mockValidation(page, { checks: PASS_CHECKS, advisory: 'pass' });
  await mockPlans(page, plan);
  await page.goto('/#/TradeEntry');
  await expect(page.getByTestId('link-trade-plan-select')).toBeVisible({ timeout: 10000 });
  await fillUkEntry(page);
  await linkPlan(page, plan);
  await expect(page.getByTestId('pre-entry-check-regime_gate')).toBeVisible({ timeout: 10000 });
  await expect(page.getByTestId('pre-entry-checks-panel')).toHaveCount(1);
  await expect(page.getByTestId('pre-entry-checks-on-plan')).toHaveCount(0);
});

test('SC-TEPC-09: a validation endpoint failure never disables Submit', async ({ page }) => {
  await mockFallback(page);
  await mockValidation(page, { fail: true });
  await page.goto('/#/TradeEntry');
  await fillUkEntry(page);
  await expect(page.getByText('Validation unavailable — proceed with manual checks')).toBeVisible({ timeout: 10000 });
  await expect(page.getByTestId('pre-entry-ack-required')).toHaveCount(0);
  await expect(submit(page)).toBeEnabled();
});

test('SC-TEPC-10: when every check passes there is no acknowledgement and no override flag', async ({ page }) => {
  let body = null;
  await mockFallback(page);
  await mockValidation(page, { checks: PASS_CHECKS, advisory: 'pass' });
  await mockAddPosition(page, (b) => { body = b; });
  await page.goto('/#/TradeEntry');
  await fillUkEntry(page);
  await expect(page.getByTestId('pre-entry-check-regime_gate')).toHaveAttribute('data-status', 'pass', { timeout: 10000 });
  await expect(page.getByTestId('override-acknowledgement-checkbox')).toHaveCount(0);
  await expect(submit(page)).toBeEnabled();
  await submit(page).click();
  await expect.poll(() => body).not.toBeNull();
  expect(body.pre_entry_override_acknowledged).toBeUndefined();
});

async function gotoLinked(page, plan, validation) {
  await page.clock.setFixedTime(NOW);
  await mockFallback(page);
  await mockValidation(page, validation);
  await mockPlans(page, plan);
  await page.goto('/#/TradeEntry');
  await expect(page.getByTestId('link-trade-plan-select')).toBeVisible({ timeout: 10000 });
  await fillUkEntry(page);
  await linkPlan(page, plan);
}

test('SC-TEPC-11: a fresh FAIL snapshot the plan did not acknowledge re-runs the checks and needs the acknowledgement', async ({ page }) => {
  let body = null;
  const plan = { ...PLAN_BASE, id: 'plan-tepc-unack', pre_entry_validation_snapshot: snapshot('fail'), pre_entry_override_acknowledged: false };
  await gotoLinked(page, plan, { checks: RISK_OFF_CHECKS, advisory: 'fail' });
  // Registered after the fallback so it takes precedence.
  await mockAddPosition(page, (b) => { body = b; });

  await expect(page.getByTestId('pre-entry-rerun-reason')).toHaveText(UNACK_REASON, { timeout: 10000 });
  await expect(page.getByTestId('pre-entry-checks-panel')).toHaveCount(1);
  await expect(page.getByTestId('pre-entry-checks-on-plan')).toHaveCount(0);
  await expect(page.getByTestId('pre-entry-check-regime_gate')).toHaveAttribute('data-status', 'fail', { timeout: 10000 });
  await expect(submit(page)).toBeEnabled(); // ST-05: blocked with a message, not disabled
  await expect(page.getByTestId('pre-entry-ack-required')).toBeVisible();

  await page.getByTestId('override-acknowledgement-checkbox').check();
  await expect(submit(page)).toBeEnabled();
  await submit(page).click();
  await expect.poll(() => body).not.toBeNull();
  expect(body.trade_plan_id).toBe(plan.id);
  expect(body.pre_entry_override_acknowledged).toBe(true);
});

test('SC-TEPC-12: a fresh FAIL snapshot acknowledged on the plan shows the acknowledged on-plan line', async ({ page }) => {
  const plan = { ...PLAN_BASE, id: 'plan-tepc-ack', pre_entry_validation_snapshot: snapshot('fail'), pre_entry_override_acknowledged: true };
  await gotoLinked(page, plan, { checks: RISK_OFF_CHECKS, advisory: 'fail' });

  const line = page.getByTestId('pre-entry-checks-on-plan');
  await expect(line).toHaveText('Pre-entry checks were run on the linked plan, and their warnings were acknowledged there.', { timeout: 10000 });
  await expect(line).toHaveCount(1);
  await expect(page.getByTestId('pre-entry-checks-panel')).toHaveCount(0);
  await expect(page.getByTestId('pre-entry-rerun-reason')).toHaveCount(0);
  await expect(submit(page)).toBeEnabled();
});

test('SC-TEPC-13: a snapshot captured 25 hours earlier is stale and the checks run again', async ({ page }) => {
  const plan = { ...PLAN_BASE, id: 'plan-tepc-stale', pre_entry_validation_snapshot: snapshot('pass', HOURS_AGO(25)) };
  await gotoLinked(page, plan, { checks: RISK_OFF_CHECKS, advisory: 'fail' });

  await expect(page.getByTestId('pre-entry-rerun-reason')).toHaveText(STALE_REASON, { timeout: 10000 });
  await expect(page.getByTestId('pre-entry-checks-panel')).toHaveCount(1);
  await expect(page.getByTestId('pre-entry-checks-on-plan')).toHaveCount(0);
  await expect(page.getByTestId('pre-entry-check-regime_gate')).toHaveAttribute('data-status', 'fail', { timeout: 10000 });
  // ST-05: the acknowledgement is required, shown by the hint (Submit stays enabled).
  await expect(page.getByTestId('pre-entry-ack-required')).toBeVisible();
});

test('SC-TEPC-14: a linked plan with no snapshot shows the panel without a reason line', async ({ page }) => {
  const plan = { ...PLAN_BASE, id: 'plan-tepc-none', pre_entry_validation_snapshot: null };
  await gotoLinked(page, plan, { checks: PASS_CHECKS, advisory: 'pass' });

  await expect(page.getByTestId('pre-entry-check-regime_gate')).toBeVisible({ timeout: 10000 });
  await expect(page.getByTestId('pre-entry-checks-panel')).toHaveCount(1);
  await expect(page.getByTestId('pre-entry-rerun-reason')).toHaveCount(0);
  await expect(page.getByTestId('pre-entry-checks-on-plan')).toHaveCount(0);
});

test('SC-TEPC-15: a plan linked by prefill with an unacknowledged WARN shows the panel with the reason line', async ({ page }) => {
  const plan = { ...PLAN_BASE, id: 'plan-tepc-prefill', pre_entry_validation_snapshot: snapshot('warn'), pre_entry_override_acknowledged: null };
  await page.clock.setFixedTime(NOW);
  await mockFallback(page);
  await mockValidation(page, { checks: PASS_CHECKS, advisory: 'pass' });
  await mockPlans(page, plan);
  // The real "Start Trade" action on Trade Plans sets location.state (trade_plan_prefill).
  await page.goto('/#/TradePlans');
  await page.getByTestId(`start-trade-from-plan-${plan.id}`).click();
  await expect(page).toHaveURL(/#\/TradeEntry/, { timeout: 5000 });
  await expect(page.getByTestId('pre-entry-rerun-reason')).toHaveText(UNACK_REASON, { timeout: 10000 });
  await expect(page.getByTestId('pre-entry-checks-panel')).toHaveCount(1);
  await expect(page.getByTestId('pre-entry-checks-on-plan')).toHaveCount(0);
});

const ackBox = (page) => page.getByTestId('override-acknowledgement-checkbox');
const sharesInput = (page) => page.getByPlaceholder('0', { exact: true });

test('SC-TEPC-16: a changed result clears the tick and blocks the save again; new detail alone does not', async ({ page }) => {
  let body = null;
  await mockFallback(page);
  await mockAddPosition(page, (b) => { body = b; });
  // Up to 200 shares the cash check warns (its detail names the shares); above that it fails.
  await page.route(new RegExp(`${API}/portfolio/pre-entry-validation`), (route) => {
    const quantity = Number(new URL(route.request().url()).searchParams.get('quantity'));
    const status = quantity > 200 ? 'fail' : 'warn';
    route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({ status: 'ok', data: { advisory_status: status, checks: [
        PASS_CHECKS[0], { rule: 'cash_constraint', status, detail: `Cash check for ${quantity} shares` },
      ] } }),
    });
  });
  await page.goto('/#/TradeEntry');
  await fillUkEntry(page);
  const cash = page.getByTestId('pre-entry-check-cash_constraint');
  await expect(cash).toContainText('for 10 shares', { timeout: 10000 });
  await ackBox(page).check();

  await sharesInput(page).fill('11');
  await expect(cash).toContainText('for 11 shares');
  await expect(ackBox(page)).toBeChecked();
  await expect(page.getByTestId('acknowledgement-reset-note')).toHaveCount(0);

  await sharesInput(page).fill('500');
  await expect(cash).toHaveAttribute('data-status', 'fail');
  await expect(ackBox(page)).not.toBeChecked();
  await expect(page.getByTestId('acknowledgement-reset-note')).toHaveText(
    'The check results changed, so your tick was cleared. Review them and tick again to acknowledge.'
  );
  await expect(submit(page)).toBeEnabled();
  await submit(page).click();
  await expect(page.getByTestId('trade-entry-error-summary').getByRole('link')).toHaveText(['Confirm you have read the pre-entry checks.']);
  expect(body).toBeNull();

  await ackBox(page).check();
  await expect(page.getByTestId('acknowledgement-reset-note')).toHaveCount(0);
  await submit(page).click();
  await expect.poll(() => body).not.toBeNull();
  expect(body.pre_entry_override_acknowledged).toBe(true);
});

test('SC-TEPC-17: the panel cannot be closed until the acknowledgement is ticked', async ({ page }) => {
  await mockFallback(page);
  await mockValidation(page, { checks: RISK_OFF_CHECKS, advisory: 'fail' });
  await page.goto('/#/TradeEntry');
  await fillUkEntry(page);
  await expect(ackBox(page)).toBeVisible({ timeout: 10000 });
  await expect(page.getByTestId('pre-entry-panel-toggle')).toHaveCount(0);

  await ackBox(page).check();
  const toggle = page.getByTestId('pre-entry-panel-toggle');
  await expect(toggle).toHaveAttribute('aria-expanded', 'true');
  await expect(ackBox(page)).toBeVisible();
  await toggle.click();
  await expect(toggle).toHaveAttribute('aria-expanded', 'false');
  await expect(ackBox(page)).toHaveCount(0);
});

test('SC-TEPC-18: numbers more than 5% from the linked plan run the checks again and name the fields', async ({ page }) => {
  const plan = { ...PLAN_BASE, id: 'plan-tepc-diff', pre_entry_validation_snapshot: { ...snapshot('pass'), inputs: { quantity: 100, entry_price: 100, stop_price: 90 } } };
  await page.clock.setFixedTime(NOW);
  await mockFallback(page);
  await mockValidation(page, { checks: PASS_CHECKS, advisory: 'pass' });
  await mockPlans(page, plan);
  await page.goto('/#/TradeEntry');
  await expect(page.getByTestId('link-trade-plan-select')).toBeVisible({ timeout: 10000 });
  await fillUkEntry(page, { shares: '100' });
  await linkPlan(page, plan);
  const onPlan = page.getByTestId('pre-entry-checks-on-plan');
  const reason = page.getByTestId('pre-entry-rerun-reason');
  await expect(onPlan).toHaveCount(1, { timeout: 10000 });

  await sharesInput(page).fill('106');
  await expect(reason).toHaveText('Your shares differ from the linked plan by more than 5%, so the checks have been run again.');
  await expect(page.getByTestId('pre-entry-checks-panel')).toHaveCount(1);
  await expect(onPlan).toHaveCount(0);

  // Exactly 5% is not a difference.
  await sharesInput(page).fill('105');
  await expect(onPlan).toHaveCount(1);
  await expect(page.getByTestId('pre-entry-checks-panel')).toHaveCount(0);

  // The entry price moves the calculated stop too: 120 - 5 x 2 = 110, against 90.
  await page.getByPlaceholder('0.00').first().fill('120');
  await expect(reason).toHaveText('Your entry price and stop differ from the linked plan by more than 5%, so the checks have been run again.');
});

test('SC-TEPC-19: another ticker with the same result clears the tick and blocks the save', async ({ page }) => {
  let body = null;
  await mockFallback(page);
  await mockAddPosition(page, (b) => { body = b; });
  await mockValidation(page, { checks: RISK_OFF_CHECKS, advisory: 'fail' });
  await page.goto('/#/TradeEntry');
  await fillUkEntry(page);
  await expectPanelResults(page);
  await ackBox(page).check();

  await tickerInput(page).fill('BARC');
  await expect(ackBox(page)).not.toBeChecked();
  await expectPanelResults(page);
  await expect(page.getByTestId('acknowledgement-reset-note')).toHaveText('You changed the ticker or market, so your tick was cleared. Review the results and tick again to acknowledge.');
  await submit(page).click();
  await expect(page.getByTestId('trade-entry-error-summary').getByRole('link')).toHaveText(['Confirm you have read the pre-entry checks.']);
  expect(body).toBeNull();

  await ackBox(page).check();
  await expect(page.getByTestId('acknowledgement-reset-note')).toHaveCount(0);
});
