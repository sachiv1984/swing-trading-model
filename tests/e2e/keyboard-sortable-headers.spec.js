/**
 * Keyboard-operable sortable column headers — ST-01 (EPIC-01, v9.20, BLG-FE-345).
 *
 * Every sortable header in the four tables BLG-FE-345 lists is a button inside
 * the header cell (shared SortableHeader). Tab reaches it; Enter and Space sort;
 * the sorted column's header cell carries aria-sort, and no other cell does.
 *
 * Design: docs/design/2026-12-17__release-v9.20/keyboard-and-reflow/decision_record.md §2
 * Specs:  pages/trade_history.md §Keyboard Sorting and Row Expansion;
 *         pages/screener_results.md §Keyboard Sorting; pages/performance.md §Keyboard Sorting
 * Ruling: Trade History sorts one column at a time (Product Owner, 2026-12-17).
 *
 * Coverage:
 *   SC-KSH-01  Trade History: Tab walks the 8 sortable headers in order; Enter
 *              and Space sort each; aria-sort follows; rows reorder
 *   SC-KSH-02  Trade History: choosing a column clears the previous one (single sort)
 *   SC-KSH-03  Screener: Price, ATR and Signal by Tab, Enter and Space
 *   SC-KSH-04  Performance Reports trade table: every column by Tab, Enter and Space
 *   SC-KSH-05  Performance Tag Performance: Count, Win Rate and Total P&L
 *
 * ROUTING NOTE: App uses HashRouter. ALL navigation must use page.goto('/#/…')
 */

'use strict';

const { test, expect } = require('./fixtures/api-status-guard');
const { JOURNEY_PAGES } = require('./fixtures/wcag22-journeys');

const API = 'http://localhost:8000';

const journey = (name) => JOURNEY_PAGES.find(([, n]) => n === name);

async function openJourneyPage(page, name) {
  const [, , route, mock, ready] = journey(name);
  await page.addInitScript(() => window.localStorage.setItem('command-palette-tooltip-seen', 'true'));
  await mock(page);
  await page.goto(route);
  await ready(page);
}

/** Presses Tab until `target` has focus; fails after `max` presses. */
async function tabTo(page, target, max = 80) {
  for (let i = 0; i < max; i += 1) {
    if (await target.evaluate((el) => el === document.activeElement)) return;
    await page.keyboard.press('Tab');
  }
  await expect(target, 'not reachable with Tab').toBeFocused();
}

const headerCell = (scope, label) => scope.locator('th').filter({ has: scope.page().getByRole('button', { name: label, exact: true }) });
const headerButton = (scope, label) => scope.locator('th').getByRole('button', { name: label, exact: true });

/** The header cell's aria-sort, or "none" when the attribute is absent. */
async function ariaSort(cell) {
  return (await cell.getAttribute('aria-sort')) || 'none';
}

/**
 * Walks `labels` in order with Tab (the first is reached from the top of the
 * page, each next one with Tab from the previous), and on each presses Enter
 * then Space, checking aria-sort against `expected(label)` = [afterEnter, afterSpace].
 * Also checks that at most one header cell in `table` carries aria-sort.
 */
async function walkHeaders(page, table, labels, expected) {
  for (const [i, label] of labels.entries()) {
    const button = headerButton(table, label);
    const cell = headerCell(table, label);
    if (i === 0) await tabTo(page, button);
    else {
      await page.keyboard.press('Tab');
      await expect(button, `Tab from the previous sortable header reaches "${label}"`).toBeFocused();
    }
    const [afterEnter, afterSpace] = expected(label);
    await page.keyboard.press('Enter');
    await expect.poll(() => ariaSort(cell), `"${label}" after Enter`).toBe(afterEnter);
    await expect(table.locator('th[aria-sort]')).toHaveCount(afterEnter === 'none' ? 0 : 1);
    await page.keyboard.press('Space');
    await expect.poll(() => ariaSort(cell), `"${label}" after Space`).toBe(afterSpace);
    await expect(table.locator('th[aria-sort]')).toHaveCount(afterSpace === 'none' ? 0 : 1);
    await expect(button).toBeFocused();
  }
}

const firstTicker = (table) => table.locator('tbody tr').first().locator('td').first();

test.describe('Keyboard sortable headers (ST-01, BLG-FE-345)', () => {
  test('SC-KSH-01: Trade History headers sort from the keyboard and reorder the rows', async ({ page }) => {
    await openJourneyPage(page, 'Trade History');
    const table = page.locator('main table').first();

    // Default: Exit Date descending is the only sorted column.
    await expect(headerCell(table, 'Exit Date')).toHaveAttribute('aria-sort', 'descending');
    await expect(table.locator('th[aria-sort]')).toHaveCount(1);

    const labels = ['Entry Date', 'Exit Date', 'P&L', '% P&L', 'Days', 'Slippage', 'Fee Drag %', 'R-Multiple'];
    // A newly chosen column starts ascending; Space on it again gives descending.
    await walkHeaders(page, table, labels, () => ['ascending', 'descending']);

    // Row order follows the keyboard choice (fixture: AAPL entered 1 Oct, exited 20 Oct,
    // P&L +1400, slippage -0.25; VOD entered 5 Oct, exited 12 Oct, P&L -1000, slippage 0.5).
    const orders = [
      ['Entry Date', 'AAPL', 'VOD'],
      ['Exit Date', 'VOD', 'AAPL'],
      ['P&L', 'VOD', 'AAPL'],
      ['% P&L', 'VOD', 'AAPL'],
      ['Slippage', 'AAPL', 'VOD'],
    ];
    for (const [label, ascFirst, descFirst] of orders) {
      const button = headerButton(table, label);
      await button.focus();
      await page.keyboard.press('Enter'); // ascending (a different column was sorted)
      await expect(headerCell(table, label)).toHaveAttribute('aria-sort', 'ascending');
      await expect(firstTicker(table)).toContainText(ascFirst);
      await page.keyboard.press('Space'); // descending
      await expect(headerCell(table, label)).toHaveAttribute('aria-sort', 'descending');
      await expect(firstTicker(table)).toContainText(descFirst);
    }
  });

  test('SC-KSH-02: Trade History sorts one column at a time', async ({ page }) => {
    await openJourneyPage(page, 'Trade History');
    const table = page.locator('main table').first();

    // Entry Date used to be overridden by the default Exit Date sort; now it decides the order.
    await headerButton(table, 'Entry Date').focus();
    await page.keyboard.press('Enter');
    await expect(headerCell(table, 'Entry Date')).toHaveAttribute('aria-sort', 'ascending');
    await expect(headerCell(table, 'Exit Date')).not.toHaveAttribute('aria-sort', /.*/);
    await expect(firstTicker(table)).toContainText('AAPL');

    // Third press clears the sort: no header carries aria-sort, rows return to the API order.
    await page.keyboard.press('Enter');
    await page.keyboard.press('Enter');
    await expect(table.locator('th[aria-sort]')).toHaveCount(0);
    await expect(firstTicker(table)).toContainText('AAPL'); // API order: exit date newest first
  });

  test('SC-KSH-03: Screener Price, ATR and Signal sort from the keyboard', async ({ page }) => {
    await openJourneyPage(page, 'Screener');
    const table = page.locator('main table').first();
    await expect(headerCell(table, 'Signal')).toHaveAttribute('aria-sort', 'descending');
    // Price and ATR start ascending when chosen; Signal is already sorted descending, so Enter flips it.
    await walkHeaders(page, table, ['Price', 'ATR', 'Signal'], (label) =>
      (label === 'Signal' ? ['descending', 'ascending'] : ['ascending', 'descending']));
  });

  test('SC-KSH-04: Reports trade table columns sort from the keyboard', async ({ page }) => {
    await page.route(new RegExp(`${API}/`), (route) =>
      route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: [] }) }));
    const trade = (ticker, exit, pnl) => ({
      ticker, market: 'US', entry_date: '2026-05-01', exit_date: exit, holding_days: 19,
      entry_price_native: 180.0, exit_price_native: 195.0, shares: 10, total_cost_gbp: 1440.0,
      exit_proceeds_gbp: 1560.0, realised_pnl_gbp: pnl, pnl_pct: 8.33, tags: [],
    });
    await page.route(new RegExp(`${API}/reports/tax-year`), (route) => route.fulfill({
      status: 200, contentType: 'application/json',
      body: JSON.stringify({ status: 'ok', data: {
        tax_year_label: '2026/27',
        summary: { total_realised_pnl: 20, total_gross_profit: 120, total_gross_loss: -100, win_rate: 50,
          total_closed_trades: 2, estimated_unrealised_pnl: null, unrealised_note: '' },
        trades: [trade('AAPL', '2026-05-20', 120.0), trade('MSFT', '2026-06-02', -100.0)],
      } }),
    }));
    await page.addInitScript(() => window.localStorage.setItem('command-palette-tooltip-seen', 'true'));
    await page.goto('/#/Performance?section=reports');
    await page.getByRole('tab', { name: 'Tax year' }).click();
    const table = page.locator('main table').filter({ has: page.getByRole('button', { name: 'Realised P&L', exact: true }) });
    await expect(table).toBeVisible({ timeout: 10000 });
    await expect(headerCell(table, 'Exit Date')).toHaveAttribute('aria-sort', 'ascending');

    const labels = ['Ticker', 'Market', 'Entry Date', 'Exit Date', 'Days', 'Entry Price', 'Exit Price', 'Shares',
      'Total Cost', 'Exit Proceeds', 'Realised P&L', 'P&L %', 'Tags'];
    // The walk chooses Ticker first, so every column, Exit Date included, is new when
    // reached: it starts ascending, and Space flips it to descending.
    await walkHeaders(page, table, labels, () => ['ascending', 'descending']);
  });

  test('SC-KSH-05: Tag Performance Count, Win Rate and Total P&L sort from the keyboard', async ({ page }) => {
    await openJourneyPage(page, 'Performance analytics');
    const table = page.locator('main table').filter({ has: page.getByRole('button', { name: 'Win Rate', exact: true }) });
    await expect(table).toBeVisible({ timeout: 10000 });
    await expect(headerCell(table, 'Total P&L')).toHaveAttribute('aria-sort', 'descending');
    // A new column starts descending (Total P&L too: Win Rate was chosen before it).
    await walkHeaders(page, table, ['Count', 'Win Rate', 'Total P&L'], () => ['descending', 'ascending']);
  });
});

