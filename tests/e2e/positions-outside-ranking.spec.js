/**
 * Positions month-end ranking: "Outside ranking" marker, header date and expanded-row line
 * ST-01 (BLG-FEAT-105, EPIC-01, v9.21). Spec: positions.md v2.37 §Month-End Ranking
 *
 *   SC-POR-01: the table, grid and narrow card mark only the outside holding
 *   SC-POR-02: the marker is reachable by keyboard and explains the ranking and the date
 *   SC-POR-03: the header shows the next month-end rebalance, and not with no open position
 *   SC-POR-04: the expanded row's Momentum ranking line, including the governing condition
 *   SC-POR-05: axe finds no violation in the table with a marker (dark and light)
 *
 * Infrastructure: page.route() network interception. No live backend.
 */

'use strict';

const { test, expect } = require('./fixtures/api-status-guard');
const AxeBuilder = require('@axe-core/playwright').default;
const { expandPositionRow, makePosition, stubPositionsPage } = require('./fixtures/positions-table');
const { waitForEntranceAnimations } = require('./fixtures/entrance-animations');

const RANKING = { ranking_run_date: '2026-12-29', next_rebalance_date: '2026-12-31', trading_days_to_rebalance: 2 };
const row = (ticker, overrides) => makePosition({ id: `pos-${ticker}`, ticker, ...RANKING, ...overrides });
const OUTSIDE = row('OUTS', { in_top_ranking: false, momentum_rank: null });
const RANKED = row('RNKD', { in_top_ranking: true, momentum_rank: 2 });
const RISK_OFF = row('RISK', { in_top_ranking: false, momentum_rank: null, risk_off_exit: true });
const NO_RUN = row('NORN', { in_top_ranking: null, momentum_rank: null, ranking_run_date: null });
const ALL = [OUTSIDE, RANKED, RISK_OFF, NO_RUN];
const EXPLANATION =
  'Not in the latest momentum ranking (29 Dec 2026 run): the top 5 tickers by 12-month momentum that are above their ' +
  '200-day average in a risk-on market. If it is still outside on 31 Dec 2026, it meets the month-end rebalance exit condition.';

async function openPositions(page, positions, view) {
  await stubPositionsPage(page, positions);
  await page.goto('/#/Positions');
  if (view) await page.locator(`[aria-label="${view} view"]`).click();
}

const markers = (page) => page.locator('[data-testid^="outside-ranking-"]');

async function expectOnlyOutsideMarked(page) {
  const marker = page.getByTestId('outside-ranking-OUTS');
  await expect(marker).toBeVisible({ timeout: 10000 });
  await expect(marker).toHaveText('Outside ranking');
  await expect(markers(page)).toHaveCount(1);
}

test('SC-POR-01a: the table marks only the outside holding', async ({ page }) => {
  await openPositions(page, ALL, 'Table');
  await expectOnlyOutsideMarked(page);
  await expect(page.getByRole('row').filter({ hasText: 'OUTS' }).getByTestId('outside-ranking-OUTS')).toBeVisible();
});

test('SC-POR-01b: the grid marks only the outside holding', async ({ page }) => {
  await openPositions(page, ALL, 'Grid');
  await expectOnlyOutsideMarked(page);
});

test('SC-POR-01c: at 375px the decision card marks only the outside holding, with no sideways scroll', async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 900 });
  await openPositions(page, ALL);
  await expectOnlyOutsideMarked(page);
  expect(await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth)).toBeLessThanOrEqual(0);
});

test('SC-POR-02: the marker takes keyboard focus and explains the ranking and the date', async ({ page }) => {
  await openPositions(page, ALL, 'Table');
  const marker = page.getByTestId('outside-ranking-OUTS');
  await expect(marker).toHaveAccessibleDescription(EXPLANATION);
  for (let i = 0; i < 80 && !(await marker.evaluate((el) => el === document.activeElement)); i += 1) {
    await page.keyboard.press('Tab');
  }
  await expect(marker).toBeFocused();
  // The previous control's tooltip can still be closing, so match only the open one.
  await expect(page.locator('[role="tooltip"]:not([data-state="closed"])')).toContainText('it meets the month-end rebalance exit condition');
});

test('SC-POR-03: the header shows the next month-end rebalance, and not with no open position', async ({ page }) => {
  await openPositions(page, ALL, 'Table');
  await expect(page.getByTestId('next-rebalance-date')).toHaveText('Next month-end rebalance: Thu 31 Dec 2026', { timeout: 10000 });
  await expect(page.getByText('4 active positions · Next month-end rebalance: Thu 31 Dec 2026')).toBeVisible();
  await page.unrouteAll({ behavior: 'ignoreErrors' });
  await stubPositionsPage(page, []);
  await page.reload();
  await expect(page.getByText('0 active positions', { exact: true })).toBeVisible({ timeout: 10000 });
  await expect(page.getByTestId('next-rebalance-date')).toHaveCount(0);
});

test('SC-POR-04: the expanded row states the ranking and the condition that governs', async ({ page }) => {
  await openPositions(page, ALL, 'Table');
  for (const [ticker, text] of [
    ['OUTS', 'Outside ranking (29 Dec run)'],
    ['RNKD', 'In ranking (29 Dec run)'],
    ['RISK', 'Outside ranking — risk-off applies'],
    ['NORN', 'Not available'],
  ]) {
    const detail = await expandPositionRow(page, ticker);
    await expect(detail.getByText('Momentum ranking', { exact: true }).locator('xpath=..')).toContainText(text);
  }
});

for (const theme of ['dark', 'light']) {
  test(`SC-POR-05 (${theme}): no axe violation in the table with a marker`, async ({ page }) => {
    await page.addInitScript((t) => window.localStorage.setItem('theme', t), theme);
    await openPositions(page, ALL, 'Table');
    await expectOnlyOutsideMarked(page);
    await waitForEntranceAnimations(page);
    const { violations } = await new AxeBuilder({ page }).include('[data-testid="outside-ranking-OUTS"]').analyze();
    expect(violations).toEqual([]);
  });
}
