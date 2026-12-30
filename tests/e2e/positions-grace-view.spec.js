/**
 * Single grace view — ST-04 (BLG-FE-257, EPIC-01, v9.17)
 *
 * Specs: docs/specs/frontend/pages/positions.md v2.26 §Grace Period View;
 *        dashboard.md v4.2 Card 3; risk_dashboard.md v0.1.16 §5.2
 * Design: docs/design/2026-11-11__release-v9.17/positions-decision-first/decision_record.md §5, §10
 *
 * AC (stage4_backlog_slice.md#ST-04): grace detail renders in one component on
 * one page; the other surfaces link to it.
 *
 *   SC-POSGV-01  GracePeriodView lists exactly the positions in grace (not only ≤ 2 days
 *                left; an alert whose grace has ended is dropped, ST-09 v9.22), ordered by
 *                grace_days_remaining then ticker, with the day label, body sentence,
 *                trade plan block or "No trade plan linked." and View Trade Plan. Since
 *                ST-30 (v9.20) the page asks for ?all=true, so a row with more than 2
 *                days left has its plan line too (DEV-EPIC01-ST04-01 resolved)
 *   SC-POSGV-02  Rows with ≤ 2 days left keep the amber accent; others are neutral
 *   SC-POSGV-03  No dismiss control; a leftover grace_alert_dismissed_* key hides nothing
 *   SC-POSGV-04  A row's ticker links to /Positions?position={id}
 *   SC-POSGV-05  Dashboard Card 3 links to /Positions?grace=open, which opens the grace view
 *   SC-POSGV-06  The Risk Dashboard panel links to /Positions?grace=open and lists no rows
 *   SC-POSGV-07  Visiting Dashboard, Risk Dashboard and Positions, per-position
 *                "Day n of 10" text appears only inside grace-period-view
 *   SC-POSGV-08  axe colour contrast of the Risk Dashboard grace panel, light and dark
 *   SC-POSGV-09  (v9.20 ST-30, BLG-BE-215) The grace view requests ?all=true; a position with 6 days
 *                left and a linked plan shows the Thesis, Stop and R-target block and View Trade
 *                Plan; one with 5 days left and no plan shows "No trade plan linked."
 *   SC-POSGV-10  (v9.20 ST-30, code review) After an exit the grace alerts are fetched again, so the
 *                closed position leaves the grace view at once, not after the 60 s cache
 *   SC-POSGV-11  (v9.22 ST-13) Card 3 ignores a closed position and equals the grace view's rows
 *   SC-POSGV-12  (v9.22 ST-08) Two in-grace positions with one ticker have their own rows
 *
 * Mock layer: page.route(). HashRouter: navigate with '/#/…'.
 */

'use strict';

const { test, expect } = require('./fixtures/api-status-guard');
const AxeBuilder = require('@axe-core/playwright').default;
const { makePosition, openPositionsWarning } = require('./fixtures/positions-table');
const { TD_07 } = require('./mocks/portfolio-mock-data');

const API = 'http://localhost:8000';
const json = (body) => ({ status: 200, contentType: 'application/json', body: JSON.stringify(body) });

const inGrace = (id, ticker, days) => makePosition({
  id, ticker, grace_period: true, grace_days_remaining: days, holding_days: 10 - days,
  lifecycle_state: 'GRACE', position_state: 'GRACE',
});
// Expected order: BBBB (1), CCCC (1), DDDD (2), AAAA (6); OTHR is not in grace, and
// EEEE is an alert only: its grace has ended, so it is not listed.
const POSITIONS = [
  inGrace('pos-a', 'AAAA', 6),
  inGrace('pos-c', 'CCCC', 1),
  makePosition({ id: 'pos-oth', ticker: 'OTHR' }),
  inGrace('pos-b', 'BBBB', 1),
  inGrace('pos-d', 'DDDD', 2),
];
const ALERTS = [
  {
    position_id: 'pos-b', ticker: 'BBBB', market: 'US', days_in_state: 9, grace_days_remaining: 1,
    trade_plan_id: 'tp-9', trade_plan_summary: { setup_thesis: 'Breakout over the 50-day high', stop_level: 95, r_target: 3 },
  },
  { position_id: 'pos-c', ticker: 'CCCC', market: 'US', days_in_state: 9, grace_days_remaining: 1, trade_plan_id: null, trade_plan_summary: null },
  { position_id: 'pos-d', ticker: 'DDDD', market: 'US', days_in_state: 8, grace_days_remaining: 2, trade_plan_id: null, trade_plan_summary: null },
  { position_id: 'pos-e', ticker: 'EEEE', market: 'US', days_in_state: 10, grace_days_remaining: 0, trade_plan_id: null, trade_plan_summary: null },
  // ST-30 (v9.20): ?all=true also returns rows with more than 2 days left.
  {
    position_id: 'pos-a', ticker: 'AAAA', market: 'US', days_in_state: 4, grace_days_remaining: 6,
    trade_plan_id: 'tp-4', trade_plan_summary: { setup_thesis: 'Base breakout on volume', stop_level: 88.5, r_target: 2.5 },
  },
];
const PORTFOLIO = {
  ...TD_07,
  positions: POSITIONS.map((p) => ({ ...p, display_status: p.grace_period ? 'GRACE' : 'PROFITABLE' })),
};

async function stubAll(page) {
  await page.route(new RegExp(`${API}/`), (r) => r.fulfill(json({ status: 'ok', data: [] })));
  await page.route(`${API}/market/status`, (r) =>
    r.fulfill(json({ data: { spy: { price: 500, ma200: 480, is_risk_on: true }, ftse: { price: 7800, ma200: 7600, is_risk_on: true }, fx_rate: 1.27 } })));
  await page.route(`${API}/positions`, (r) => r.fulfill(json(POSITIONS)));
  await page.route(`${API}/positions?*`, (r) => r.fulfill(json(POSITIONS)));
  await page.route(`${API}/positions/grace-period-alerts*`, (r) => r.fulfill(json({ status: 'ok', data: ALERTS })));
  await page.route(`${API}/portfolio`, (r) => r.fulfill(json(PORTFOLIO)));
  await page.route(`${API}/portfolio/drawdown-status`, (r) => r.fulfill(json({ status: 'ok', data: { threshold_breached: false } })));
  await page.route(`${API}/portfolio/concentration-status`, (r) => r.fulfill(json({ status: 'ok', data: { any_breach: false } })));
  await page.route(`${API}/analytics/metrics*`, (r) => r.fulfill(json({ status: 'ok', data: { last_sync_at: null } })));
}

async function gotoGraceView(page) {
  await stubAll(page);
  await page.goto('/#/Positions?grace=open');
  const view = page.getByTestId('grace-period-view');
  await expect(view).toBeVisible({ timeout: 10000 });
  return view;
}

test.describe('Single grace view (ST-04, BLG-FE-257)', () => {
  test('SC-POSGV-01 — lists every in-grace position in order, with the existing copy', async ({ page }) => {
    const view = await gotoGraceView(page);
    const tickers = await view.locator('[data-testid^="grace-row-"]').evaluateAll(
      (els) => els.filter((el) => el.tagName === 'LI').map((el) => el.getAttribute('data-testid').replace('grace-row-', '')));
    expect(tickers).toEqual(['pos-b', 'pos-c', 'pos-d', 'pos-a']);

    const b = view.getByTestId('grace-row-pos-b');
    await expect(b.getByTestId('grace-alert-day-label')).toHaveText('Day 10 of 10');
    await expect(b).toContainText('Your grace period ends today. The trailing stop applies from the next session.');
    await expect(b.getByTestId('grace-row-plan')).toContainText('Breakout over the 50-day high');
    await expect(b.getByTestId('grace-row-plan')).toContainText('R-target: 3R');
    await expect(b.getByRole('link', { name: /View Trade Plan/ })).toHaveAttribute('href', '#/TradePlan?edit=tp-9&ticker=BBBB');

    const d = view.getByTestId('grace-row-pos-d');
    await expect(d).toContainText('Your grace period ends in 1 day. Review your original thesis before the window closes.');
    await expect(d).toContainText('No trade plan linked.');

    // More than 2 days left: since ST-30 (?all=true) the row has its plan line.
    const a = view.getByTestId('grace-row-pos-a');
    await expect(a.getByTestId('grace-alert-day-label')).toHaveText('Day 5 of 10');
    await expect(a).toContainText('Your grace period ends in 5 days.');
    await expect(a.getByTestId('grace-row-plan')).toContainText('Base breakout on volume');
    await expect(a.getByRole('link', { name: /View Trade Plan/ })).toHaveAttribute('href', '#/TradePlan?edit=tp-4&ticker=AAAA');
    await expect(view.getByTestId('grace-row-pos-oth')).toHaveCount(0);

    // The strip counts the four rows, as the Risk Dashboard panel does (SC-POSGV-06).
    await expect(page.getByTestId('warning-entry-grace').getByTestId('warning-summary')).toHaveText(/^4 positions in grace · next ends /);
  });

  test('SC-POSGV-02 — ≤ 2 days left keeps the amber accent; more is neutral', async ({ page }) => {
    const view = await gotoGraceView(page);
    for (const t of ['pos-b', 'pos-c', 'pos-d']) {
      await expect(view.getByTestId(`grace-row-${t}`)).toHaveClass(/border-l-amber-500/);
      await expect(view.getByTestId(`grace-row-${t}`).getByTestId('grace-alert-day-label')).toHaveClass(/text-app-warning/);
    }
    await expect(view.getByTestId('grace-row-pos-a')).not.toHaveClass(/border-l-amber-500/);
    await expect(view.getByTestId('grace-row-pos-a').getByTestId('grace-alert-day-label')).toHaveClass(/text-app-muted/);
  });

  test('SC-POSGV-03 — no dismiss; an old dismiss key hides nothing', async ({ page }) => {
    await page.addInitScript(() => window.sessionStorage.setItem('grace_alert_dismissed_pos-b', '1'));
    const view = await gotoGraceView(page);
    await expect(view.getByTestId('grace-row-pos-b')).toBeVisible();
    await expect(view.getByRole('button')).toHaveCount(0);
  });

  test('SC-POSGV-04 — a row\'s ticker links to the position', async ({ page }) => {
    const view = await gotoGraceView(page);
    const link = view.getByRole('link', { name: 'Open DDDD on Positions' });
    await expect(link).toHaveAttribute('href', '#/Positions?position=pos-d');
    await link.click();
    await expect(page.locator('[data-position-id="pos-d"]')).toHaveAttribute('data-highlighted', 'true', { timeout: 8000 });
  });

  test('SC-POSGV-05 — Dashboard Card 3 opens the grace view', async ({ page }) => {
    await stubAll(page);
    await page.goto('/#/DashboardHome');
    const card = page.locator('a', { has: page.getByText('In Grace Today', { exact: true }) }).first();
    await expect(card).toHaveAttribute('href', '#/Positions?grace=open', { timeout: 15000 });
    await card.click();
    await expect(page.getByTestId('grace-period-view')).toBeVisible({ timeout: 10000 });
    await expect(page.getByTestId('warning-entry-grace')).toBeInViewport();
  });

  test('SC-POSGV-06 — the Risk Dashboard panel links to the grace view and lists no rows', async ({ page }) => {
    await stubAll(page);
    await page.goto('/#/RiskDashboard');
    const link = page.getByTestId('grace-panel-link');
    await expect(link).toBeVisible({ timeout: 15000 });
    await expect(page.getByText('4 positions in grace period', { exact: true })).toBeVisible();
    await expect(page.getByTestId('grace-panel-next-ends')).toHaveText('Ends today');
    await expect(page.getByRole('link', { name: /^Open .* on Positions$/ })).toHaveCount(0);
    await link.click();
    await expect(page.getByTestId('grace-period-view')).toBeVisible({ timeout: 10000 });
  });

  test('SC-POSGV-07 — "Day n of 10" appears only inside the grace view', async ({ page }) => {
    await stubAll(page);
    const DAY = /Day \d+ of 10/;
    await page.goto('/#/DashboardHome');
    await expect(page.locator('a', { has: page.getByText('In Grace Today', { exact: true }) }).first()).toBeVisible({ timeout: 15000 });
    await expect(page.getByText(DAY)).toHaveCount(0);

    await page.goto('/#/RiskDashboard');
    await expect(page.getByTestId('grace-panel-link')).toBeVisible({ timeout: 15000 });
    await expect(page.getByText(DAY)).toHaveCount(0);

    await page.goto('/#/Positions?grace=open');
    const view = page.getByTestId('grace-period-view');
    await expect(view).toBeVisible({ timeout: 10000 });
    // A retrying assertion, not a one-off count(): the cards can still be
    // rendering when the view first shows (failed once on CI, run 49245013050).
    const inView = 4;
    await expect(view.getByText(DAY)).toHaveCount(inView);
    await expect(page.getByText(DAY)).toHaveCount(inView);
    // Table view, rows collapsed: still only the grace view.
    await page.getByRole('button', { name: 'Table view' }).click();
    await expect(page.getByTestId('position-row').first()).toBeVisible();
    await expect(page.getByText(DAY)).toHaveCount(inView);
  });

  for (const theme of ['light', 'dark']) {
    test(`SC-POSGV-08 — Risk Dashboard grace panel colour contrast (${theme})`, async ({ page }) => {
      await page.addInitScript((t) => window.localStorage.setItem('theme', t), theme);
      await stubAll(page);
      await page.goto('/#/RiskDashboard');
      await expect(page.getByTestId('grace-panel-link')).toBeVisible({ timeout: 15000 });
      const panel = page.locator('div.rounded-2xl', { has: page.getByTestId('grace-panel-link') });
      await expect(panel).toHaveCount(1);
      const results = await new AxeBuilder({ page })
        .include('[data-testid="grace-panel-link"]')
        .include('[data-testid="grace-panel-next-ends"]')
        .withRules(['color-contrast']).analyze();
      expect(results.violations).toEqual([]);
      // axe cannot rate text over a translucent or gradient background and
      // reports it as "incomplete", not as a violation. Require a definite
      // pass for both lines.
      expect(results.incomplete).toEqual([]);
      // Both lines (the next-end text and the link text) were rated and passed.
      expect(results.passes.flatMap((r) => r.nodes).length).toBeGreaterThanOrEqual(2);
    });
  }
});

// ST-30 (BLG-BE-215, EPIC-05, v9.20): every in-grace position has its plan line.
test('SC-POSGV-09 — the grace view asks for every in-grace position and shows each plan line', async ({ page }) => {
  const positions = [inGrace('pos-p', 'PLAN', 6), inGrace('pos-n', 'NOPL', 5)];
  const alertUrls = [];
  await stubAll(page);
  await page.route(`${API}/positions`, (r) => r.fulfill(json(positions)));
  await page.route(`${API}/positions?*`, (r) => r.fulfill(json(positions)));
  await page.route(`${API}/positions/grace-period-alerts*`, (r) => {
    alertUrls.push(r.request().url());
    return r.fulfill(json({ status: 'ok', data: [
      { position_id: 'pos-p', ticker: 'PLAN', market: 'US', days_in_state: 4, grace_days_remaining: 6, trade_plan_id: 'tp-6',
        trade_plan_summary: { setup_thesis: 'Higher low after the earnings gap', entry_rationale: 'Volume confirmed', stop_level: 91.2, r_target: 2 } },
      { position_id: 'pos-n', ticker: 'NOPL', market: 'US', days_in_state: 5, grace_days_remaining: 5, trade_plan_id: null, trade_plan_summary: null },
    ] }));
  });
  await page.goto('/#/Positions?grace=open');
  const view = page.getByTestId('grace-period-view');
  await expect(view).toBeVisible({ timeout: 10000 });
  expect(alertUrls.length).toBeGreaterThan(0);
  expect(alertUrls.every((u) => new URL(u).searchParams.get('all') === 'true')).toBe(true);

  const p = view.getByTestId('grace-row-pos-p');
  await expect(p.getByTestId('grace-alert-day-label')).toHaveText('Day 5 of 10');
  const plan = p.getByTestId('grace-row-plan');
  await expect(plan).toContainText('Higher low after the earnings gap');
  await expect(plan).toContainText('Thesis:');
  await expect(plan).toContainText('Stop: 91.2');
  await expect(plan).toContainText('R-target: 2R');
  await expect(p.getByRole('link', { name: /View Trade Plan/ })).toHaveAttribute('href', '#/TradePlan?edit=tp-6&ticker=PLAN');

  const n = view.getByTestId('grace-row-pos-n');
  await expect(n).toContainText('No trade plan linked.');
  await expect(n.getByRole('link', { name: /View Trade Plan/ })).toHaveCount(0);
});

test('SC-POSGV-10 — an exited position leaves the grace view at once', async ({ page }) => {
  const state = { open: [inGrace('pos-x', 'EXIT', 6), inGrace('pos-k', 'KEEP', 5)] };
  const alertFor = (p) => ({ position_id: p.id, ticker: p.ticker, market: 'US', days_in_state: 4,
    grace_days_remaining: p.grace_days_remaining, trade_plan_id: null, trade_plan_summary: null });
  let alertFetches = 0;
  await stubAll(page);
  await page.route(`${API}/positions`, (r) => r.fulfill(json(state.open)));
  await page.route(`${API}/positions?*`, (r) => r.fulfill(json(state.open)));
  await page.route(`${API}/positions/grace-period-alerts*`, (r) => {
    alertFetches += 1;
    return r.fulfill(json({ status: 'ok', data: state.open.map(alertFor) }));
  });
  await page.route(`${API}/positions/*/gap-risk`, (r) =>
    r.fulfill(json({ status: 'ok', data: { flagged: false, reasons: [], avg_gap_pct: null, event_count: 0, insufficient_history: false } })));
  await page.route(`${API}/positions/pos-x/exit`, (r) => {
    state.open = state.open.filter((p) => p.id !== 'pos-x');
    return r.fulfill(json({ status: 'ok', data: { position_id: 'pos-x', exit_price: 110, shares: 10 } }));
  });
  await page.route(`${API}/trades`, (r) => r.fulfill(json({ trades: [] })));

  await page.goto('/#/Positions?grace=open');
  const view = page.getByTestId('grace-period-view');
  await expect(view.getByTestId('grace-row-pos-x')).toBeVisible({ timeout: 10000 });
  const before = alertFetches;

  await page.locator('[aria-label="Table view"]').click();
  await page.getByRole('button', { name: 'Exit EXIT', exact: true }).click();
  const modal = page.getByRole('dialog', { name: 'Exit Position' });
  await modal.getByRole('button', { name: 'Confirm Exit' }).click();
  await expect(modal).toBeHidden({ timeout: 5000 });

  await expect.poll(() => alertFetches).toBeGreaterThan(before);
  await expect(page.getByTestId('warning-entry-grace').getByTestId('warning-summary')).toHaveText(/^1 position in grace/);
});

// ST-13 (BLG-FE-291, EPIC-01, v9.22): Card 3 counts by the grace view's rule, on open positions.
test('SC-POSGV-11 — Card 3 ignores a closed position with a grace_end_date and equals the grace view', async ({ page }) => {
  const positions = [
    inGrace('pos-o', 'OPEN', 4),
    makePosition({ id: 'pos-z', ticker: 'SHUT', status: 'closed', grace_period: true, grace_days_remaining: 1, grace_end_date: '2026-12-31' }),
  ];
  await stubAll(page);
  await page.route(`${API}/positions`, (r) => r.fulfill(json(positions)));
  await page.route(`${API}/positions?*`, (r) => r.fulfill(json(positions)));
  await page.route(`${API}/positions/grace-period-alerts*`, (r) => r.fulfill(json({ status: 'ok', data: [] })));
  await page.goto('/#/DashboardHome');
  const card = page.locator('a', { has: page.getByText('In Grace Today', { exact: true }) }).first();
  await expect(card.locator('p.text-4xl')).toHaveText('1', { timeout: 15000 });
  await expect(card.getByTestId('dashboard-grace-next-ends')).toHaveText('Next ends in 3 days');
  await card.click();
  const view = page.getByTestId('grace-period-view');
  await expect(view.locator('li')).toHaveCount(1, { timeout: 10000 });
  await expect(view).toContainText('Your grace period ends in 3 days.');
});

// ST-08 (BLG-SPEC-234, v9.22): two positions can share a ticker.
test('SC-POSGV-12 — two in-grace positions with one ticker have their own rows', async ({ page }) => {
  const positions = [inGrace('pos-1', 'SAME', 3), inGrace('pos-2', 'SAME', 7)];
  await stubAll(page);
  await page.route(`${API}/positions`, (r) => r.fulfill(json(positions)));
  await page.route(`${API}/positions?*`, (r) => r.fulfill(json(positions)));
  await page.goto('/#/Positions?grace=open');
  await expect(page.getByTestId('grace-row-pos-1').getByTestId('grace-alert-day-label')).toHaveText('Day 8 of 10', { timeout: 10000 });
  await expect(page.getByTestId('grace-row-pos-2').getByTestId('grace-alert-day-label')).toHaveText('Day 4 of 10');
});
