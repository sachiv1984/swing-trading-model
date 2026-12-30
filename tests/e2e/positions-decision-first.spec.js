/**
 * Decision-first Positions table — ST-01 (BLG-FE-260, EPIC-01, v9.17)
 *
 * Spec: docs/specs/frontend/pages/positions.md v2.25 §Decision-First Table
 * Design: docs/design/2026-11-11__release-v9.17/positions-decision-first/decision_record.md §2–§3, §10
 *
 * AC (stage4_backlog_slice.md#ST-01): the default view shows about 6 columns in
 * urgency order; expanding a row shows the rest.
 *
 *   SC-POSDF-01  Rows render in urgency tier order (exit condition → stop reached →
 *                near stop → other), with the in-grace breach first in tier 4
 *   SC-POSDF-02  Header has the expand column, 6 data columns and Actions; caption shown
 *   SC-POSDF-03  "To stop" reads "{x.x}R · {y.y}%" with the Risk Dashboard colour bands;
 *                in grace it reads "Not enforced (grace)"
 *   SC-POSDF-04  "Action needed" shows RISK OFF / STOP REACHED / Near stop /
 *                Grace ends today / —
 *   SC-POSDF-05  Expanding a row shows every §3.2 field; collapsed by default;
 *                several rows may be open; the chevron toggles aria-expanded
 *   SC-POSDF-06  A ?position= deep link opens that row's details
 *   SC-POSDF-07  Within a tier, ties sort by distance then ticker A–Z
 *   SC-POSDF-13  (v9.22 ST-07) In-grace positions at or below their stop lead tier 4
 *   SC-POSDF-14  (v9.22 ST-05) The BREACH badge and the tier agree when grace_period is null
 *   SC-POSDF-15  (v9.22 ST-05) A position that closes leaves the expanded set
 *   SC-POSDF-16  (v9.22 ST-06) Positions and Risk Dashboard show the same stop distance
 *
 * Mock layer: page.route(). HashRouter: navigate with '/#/…'.
 */

'use strict';

const { test, expect } = require('./fixtures/api-status-guard');

const {
  makePosition, stubPositionsPage, DECISION_FIXTURES,
} = require('./fixtures/positions-table');

const {
  ALL,
} = DECISION_FIXTURES;

async function gotoTable(page, positions = ALL, hash = '/#/Positions') {
  await stubPositionsPage(page, positions);
  await page.goto(hash);
  const tableBtn = page.locator('[aria-label="Table view"]');
  await tableBtn.waitFor({ state: 'visible', timeout: 10000 });
  await tableBtn.click();
  await page.waitForSelector('[data-testid="position-row"]', { timeout: 8000 });
}

const row = (page, ticker) => page.getByTestId('position-row').filter({ hasText: ticker });

async function tickerOrder(page) {
  const rows = page.getByTestId('position-row');
  const n = await rows.count();
  const out = [];
  for (let i = 0; i < n; i += 1) {
    out.push(((await rows.nth(i).locator('td').nth(1).innerText()).split(/\s/)[0]).trim());
  }
  return out;
}

test.describe('Decision-first Positions table (ST-01, BLG-FE-260)', () => {
  test('SC-POSDF-01 — rows render in urgency tier order; the in-grace breach is tier 4', async ({ page }) => {
    await gotoTable(page);
    // Tier 1 RISK, tier 2 BRCH, tier 3 NEAR, then tier 4: GRCB first, in grace with its
    // price below the stop (ST-07, v9.22), then by distance %: WARN 10.0, OTHR 16.7.
    expect(await tickerOrder(page)).toEqual(['RISK', 'BRCH', 'NEAR', 'GRCB', 'WARN', 'OTHR']);
  });

  test('SC-POSDF-02 — header has expand, seven data columns and Actions; caption shown', async ({ page }) => {
    await gotoTable(page);
    const headers = page.locator('thead th');
    await expect(headers).toHaveCount(9);
    const texts = (await headers.allInnerTexts()).map((t) => t.trim().toUpperCase());
    expect(texts.slice(1)).toEqual(['TICKER', 'PRICE', 'STOP', 'TO STOP', 'P&L %', 'OPEN R', 'ACTION NEEDED', 'ACTIONS']);
    await expect(page.getByTestId('urgency-caption')).toHaveText('Sorted by what needs attention first');
    // Fields moved to the expanded row are not table columns any more.
    await expect(page.getByRole('columnheader', { name: 'Entry Price' })).toHaveCount(0);
    await expect(page.getByRole('columnheader', { name: 'Last Reviewed' })).toHaveCount(0);
  });

  test('SC-POSDF-03 — To stop shows R and %, colour bands, and the grace wording', async ({ page }) => {
    await gotoTable(page);
    const near = row(page, 'NEAR').getByTestId('stop-distance');
    await expect(near).toHaveText('0.4R · 3.9%');
    await expect(near).toHaveClass(/text-app-negative/);
    const warn = row(page, 'WARN').getByTestId('stop-distance');
    await expect(warn).toHaveText('1.1R · 10.0%');
    await expect(warn).toHaveClass(/text-app-warning/);
    const other = row(page, 'OTHR').getByTestId('stop-distance');
    await expect(other).toHaveText('2.0R · 16.7%');
    await expect(other).toHaveClass(/text-app-fg/);
    const grace = row(page, 'GRCB').getByTestId('stop-distance');
    await expect(grace).toHaveText('Not enforced (grace)');
    await expect(grace).toHaveClass(/text-app-muted/);
    await expect(row(page, 'GRCB').getByTestId('stop-value')).toHaveText('Not enforced (grace)');
    // The in-grace row shows no breach badge.
    await expect(row(page, 'GRCB').getByTestId('breach-badge')).toHaveCount(0);
    await expect(row(page, 'BRCH').getByTestId('breach-badge')).toBeVisible();
  });

  // ST-02 (BLG-FEAT-106, v9.21): positions.md §Open R; the cases are in src/lib/openR.test.js.
  test('SC-POSDF-12 — Open R shows the native R with its colour, or "—" and the reason', async ({ page }) => {
    const base = { entry_price: 200, initial_stop: 180, current_price_native: 178, open_r: null };
    await stubPositionsPage(page, [
      makePosition({ id: 'r1', ticker: 'UKUP', market: 'UK', entry_price: 1000, initial_stop: 900, current_price_native: 1085, open_r: 0.85 }),
      makePosition({ id: 'r2', ticker: 'USDN', ...base, open_r: -1.1, entry_fx_rate: null }),
      makePosition({ id: 'r3', ticker: 'NOST', ...base, initial_stop: null }),
      makePosition({ id: 'r4', ticker: 'HIST', ...base, initial_stop: 200 }),
      makePosition({ id: 'r5', ticker: 'NOPR', ...base, current_price_native: null }),
    ]);
    await page.goto('/#/Positions');
    for (const view of ['Table', 'Grid']) {
      await page.locator(`[aria-label="${view} view"]`).click();
      const openR = (ticker) => (view === 'Table' ? row(page, ticker)
        : page.locator('[data-position-id]').filter({ hasText: ticker })).getByTestId('open-r');
      await expect(openR('UKUP')).toHaveText('+0.85R', { timeout: 8000 });
      await expect(openR('UKUP')).toHaveClass(/text-app-positive/);
      await expect(openR('USDN')).toHaveText('−1.10R');
      await expect(openR('USDN')).toHaveClass(/text-app-negative/);
      await expect(openR('NOST')).toHaveText('—No initial stop');
      await expect(openR('HIST')).toHaveText('—Stop at or above entry');
      await expect(openR('NOPR')).toHaveText('—No price');
      if (view === 'Table') { // the row's actions stay on screen at 1280px
        const hidden = await page.locator('table').evaluate((t) => t.scrollWidth - t.parentElement.clientWidth);
        expect(hidden).toBeLessThanOrEqual(0);
      }
    }
  });

  test('SC-POSDF-04 — Action needed reuses the existing copy by tier', async ({ page }) => {
    await gotoTable(page);
    await expect(row(page, 'RISK').getByTestId('action-needed')).toHaveText('RISK OFF');
    await expect(row(page, 'BRCH').getByTestId('action-needed')).toHaveText('STOP REACHED');
    await expect(row(page, 'NEAR').getByTestId('action-needed')).toHaveText('Near stop');
    await expect(row(page, 'GRCB').getByTestId('action-needed')).toHaveText('Grace ends today: price at or below stop');
    await expect(row(page, 'OTHR').getByTestId('action-needed')).toHaveText('—');
  });

  test('SC-POSDF-05 — expanding a row shows every remaining field', async ({ page }) => {
    await gotoTable(page);
    await expect(page.getByTestId('position-detail')).toHaveCount(0);
    const chevron = page.getByRole('button', { name: 'Show details for BRCH' });
    await expect(chevron).toHaveAttribute('aria-expanded', 'false');
    await expect(chevron).toHaveAttribute('aria-controls', 'position-detail-pos-brc');
    await chevron.click();
    await expect(chevron).toHaveAttribute('aria-expanded', 'true');
    const detail = page.locator('#position-detail-pos-brc');
    await expect(detail).toBeVisible();
    for (const label of ['Entry price', 'Initial stop', 'Shares', 'P&L (GBP)', 'Days held', 'State', 'Grace', 'Earnings', 'Alerts', 'Last reviewed', 'Momentum ranking', 'Stop provenance']) {
      await expect(detail.locator('dt', { hasText: new RegExp(`^${label.replace(/[()&]/g, '\\$&')}$`) })).toHaveCount(1);
    }
    await expect(detail.getByTestId('lifecycle-badge')).toHaveText('LOSING');
    await expect(detail.getByTestId('last-reviewed-cell')).toBeVisible();
    // Several rows may be open at once.
    await page.getByRole('button', { name: 'Show details for OTHR' }).click();
    await expect(page.getByTestId('position-detail')).toHaveCount(2);
    // Toggling closes it again.
    await chevron.click();
    await expect(page.locator('#position-detail-pos-brc')).toHaveCount(0);
  });

  test('SC-POSDF-06 — a ?position= deep link opens that row', async ({ page }) => {
    await stubPositionsPage(page, ALL);
    await page.goto('/#/Positions');
    await page.locator('[aria-label="Table view"]').click();
    await page.waitForSelector('[data-testid="position-row"]');
    await page.goto('/#/Positions?position=pos-oth');
    await expect(page.locator('#position-detail-pos-oth')).toBeVisible();
    await expect(page.getByRole('button', { name: 'Show details for OTHR' })).toHaveAttribute('aria-expanded', 'true');
    // The order is unchanged by the deep link.
    expect((await tickerOrder(page))[5]).toBe('OTHR');
  });

  test('SC-POSDF-07 — ties within a tier sort by distance, then ticker A–Z', async ({ page }) => {
    const a = makePosition({ id: 'pos-a', ticker: 'BBBB' });
    const b = makePosition({ id: 'pos-b', ticker: 'AAAA' });
    const c = makePosition({ id: 'pos-c', ticker: 'CCCC', current_trailing_stop: null, current_trailing_stop_native: null });
    await gotoTable(page, [c, a, b]);
    expect(await tickerOrder(page)).toEqual(['AAAA', 'BBBB', 'CCCC']);
    await expect(row(page, 'CCCC').getByTestId('stop-distance')).toHaveText('—');
  });

  // ST-07 (BLG-SPEC-233, v9.22): positions.md §Urgency Order.
  test('SC-POSDF-13 — in-grace positions below their stop lead tier 4, by grace days left', async ({ page }) => {
    const below = (id, ticker, days, extra = {}) => makePosition({
      id, ticker, current_price: 98, current_price_native: 98, grace_period: true, grace_days_remaining: days,
      holding_days: 10 - days, lifecycle_state: 'GRACE', position_state: 'GRACE', ...extra,
    });
    await gotoTable(page, [
      makePosition({ id: 'g0', ticker: 'OKAY' }),
      below('g1', 'FIVE', 5),
      below('g2', 'ZLST', 1),
      below('g3', 'ABOV', 1, { current_price: 105, current_price_native: 105 }),
      below('g4', 'ATST', 5, { current_price: 100, current_price_native: 100 }),
    ]);
    expect(await tickerOrder(page)).toEqual(['ZLST', 'ATST', 'FIVE', 'OKAY', 'ABOV']);
    const action = (t) => row(page, t).getByTestId('action-needed');
    await expect(action('ZLST')).toHaveText('Grace ends today: price at or below stop');
    await expect(action('ATST')).toHaveText('In grace: stop not enforced');
    await expect(action('FIVE')).toHaveText('In grace: stop not enforced');
    await expect(action('ABOV')).toHaveText('Grace ends today');
    // Order and wording only: no breach badge and no exit condition (§13).
    await expect(row(page, 'FIVE').getByTestId('breach-badge')).toHaveCount(0);
    await expect(page.getByText('STOP REACHED')).toHaveCount(0);
  });

  // ST-06 (BLG-SPEC-232, v9.22): bought at 1.05, now 1.35. The GBP fields would give a
  // different percentage on each page; both show the server's native figure.
  test('SC-POSDF-16 — a US position whose exchange rate moved shows one stop distance on both pages', async ({ page }) => {
    const native = { current_price_native: 100, current_trailing_stop_native: 92 };
    const position = makePosition({ id: 'fx1', ticker: 'FXMV', ...native, current_price: 74.07, current_trailing_stop: 68.15 });
    expect(position.stop_distance_pct).toBe(8);
    await stubPositionsPage(page, [position]);
    await page.route(/\/portfolio(\?.*)?$/, (r) => r.fulfill({
      status: 200, contentType: 'application/json',
      body: JSON.stringify({ status: 'ok', data: {
        portfolio_heat_percent: 5, current_drawdown_percent: 0, peak_portfolio_value: 10000, position_risks: [],
        positions: [{
          id: 'fx1', ticker: 'FXMV', market: 'US', status: 'open', entry_price: 95.24, current_price: 74.07, current_stop: 87.62,
          shares: 10, grace_period: false, grace_days_remaining: null, display_status: 'PROFITABLE', holding_days: 30,
          entry_date: '2026-02-01', stop_distance_pct: position.stop_distance_pct,
        }],
      } }),
    }));
    await page.goto('/#/Positions');
    await page.locator('[aria-label="Table view"]').click();
    await expect(row(page, 'FXMV').getByTestId('stop-distance')).toHaveText('0.8R · 8.0%');
    await page.goto('/#/RiskDashboard');
    await expect(page.locator('tr', { hasText: 'FXMV' })).toContainText('8.0%', { timeout: 15000 });
  });

  // ST-05 (BLG-FE-289, v9.22): the badge and the tier use one breach test, and an
  // unknown grace state is not read as past grace.
  test('SC-POSDF-14 — the BREACH badge and "Stop reached" agree when grace_period is null', async ({ page }) => {
    await gotoTable(page, [makePosition({ id: 'n1', ticker: 'NULG', current_price: 95, current_price_native: 95, grace_period: null })]);
    await expect(row(page, 'NULG').getByTestId('breach-badge')).toHaveCount(0);
    await expect(row(page, 'NULG').getByTestId('action-needed')).toHaveText('—');
  });

  // ST-05: an expanded position that closes leaves the expanded set.
  test('SC-POSDF-15 — a position that closes and returns is not still expanded', async ({ page }) => {
    const keep = makePosition({ id: 'k1', ticker: 'KEEP' });
    const gone = makePosition({ id: 'k2', ticker: 'GONE' });
    const state = { rows: [keep, gone] };
    await stubPositionsPage(page, state.rows);
    await page.route(/\/positions(\?.*)?$/, (r) =>
      r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(state.rows) }));
    await page.route('**/positions/*/mark-reviewed', (r) =>
      r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: {} }) }));
    await page.goto('/#/Positions');
    await page.locator('[aria-label="Table view"]').click();
    await page.getByRole('button', { name: 'Show details for GONE' }).click();
    await page.getByRole('button', { name: 'Show details for KEEP' }).click();
    // Mark reviewed refetches GET /positions.
    const refresh = () => page.locator('#position-detail-k1').getByTestId('mark-reviewed-button').click();
    state.rows = [keep];
    await refresh();
    await expect(row(page, 'GONE')).toHaveCount(0);
    state.rows = [keep, gone];
    await refresh();
    await expect(row(page, 'GONE')).toBeVisible();
    await expect(page.locator('#position-detail-k2')).toHaveCount(0);
    await expect(page.locator('#position-detail-k1')).toBeVisible();
  });
});
