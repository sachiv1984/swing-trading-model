/**
 * Trade History rows expand from the keyboard — ST-02 (EPIC-01, v9.20, BLG-FE-351).
 *
 * Each expandable row's chevron is a disclosure button (the Alert History
 * pattern): Tab reaches it, Enter and Space open and close the Trade Journal
 * row, aria-expanded follows, and aria-controls names the detail row's id. The
 * mouse row click still toggles, once per click.
 *
 * Design: docs/design/2026-12-17__release-v9.20/keyboard-and-reflow/decision_record.md §3
 * Spec:   pages/trade_history.md §Keyboard Sorting and Row Expansion
 * Label ruling (Product Owner, 2026-12-17): "Show trade journal for {TICKER}, exited {date}".
 *
 * Coverage:
 *   SC-THK-01  Tab reaches each expandable row's toggle, after the sort headers,
 *              and the Research link follows it in the row
 *   SC-THK-02  Enter and Space expand and collapse each row; aria-expanded and
 *              aria-controls follow the detail row
 *   SC-THK-03  A mouse click on the chevron toggles once; a click on the row still toggles
 *
 * ROUTING NOTE: App uses HashRouter. ALL navigation must use page.goto('/#/…')
 */

'use strict';

const { test, expect } = require('./fixtures/api-status-guard');
const { JOURNEY_PAGES } = require('./fixtures/wcag22-journeys');

async function openTradeHistory(page) {
  const [, , route, mock, ready] = JOURNEY_PAGES.find(([, n]) => n === 'Trade History');
  await page.addInitScript(() => window.localStorage.setItem('command-palette-tooltip-seen', 'true'));
  await mock(page);
  await page.goto(route);
  await ready(page);
}

// Fixture rows (fixtures/wcag22-journeys.js TRADES): AAPL exited 2026-10-20, VOD.L exited 2026-10-12.
const ROWS = [
  { ticker: 'AAPL', label: 'Show trade journal for AAPL, exited 20 Oct 26', id: 'trade-history-detail-trade-wcag-win' },
  { ticker: 'VOD', label: 'Show trade journal for VOD, exited 12 Oct 26', id: 'trade-history-detail-trade-wcag-loss' },
];

const toggle = (page, label) => page.locator('main').getByRole('button', { name: label, exact: true });

test.describe('Trade History row toggle (ST-02, BLG-FE-351)', () => {
  test('SC-THK-01: Tab reaches each row toggle, then the row\'s Research link', async ({ page }) => {
    await openTradeHistory(page);
    // Start from the last sortable header, then walk forward.
    await page.locator('main th').getByRole('button', { name: 'R-Multiple', exact: true }).focus();
    for (const row of ROWS) {
      await page.keyboard.press('Tab');
      await expect(toggle(page, row.label)).toBeFocused();
      await page.keyboard.press('Tab');
      await expect(page.locator('main').getByRole('link', { name: `Research ${row.ticker}` })).toBeFocused();
    }
  });

  test('SC-THK-02: Enter and Space expand and collapse each row; aria-expanded follows', async ({ page }) => {
    await openTradeHistory(page);
    for (const row of ROWS) {
      const button = toggle(page, row.label);
      await expect(button).toHaveAttribute('aria-expanded', 'false');
      await expect(button).toHaveAttribute('aria-controls', row.id);
      await expect(page.locator(`#${row.id}`)).toHaveCount(0);

      await button.focus();
      await page.keyboard.press('Enter');
      await expect(button).toHaveAttribute('aria-expanded', 'true');
      await expect(page.locator(`#${row.id}`)).toBeVisible();
      await expect(page.locator(`#${row.id}`).getByRole('heading', { name: 'Trade Journal' })).toBeVisible();
      await expect(button).toBeFocused();

      await page.keyboard.press('Enter');
      await expect(button).toHaveAttribute('aria-expanded', 'false');
      await expect(page.locator(`#${row.id}`)).toHaveCount(0);

      await page.keyboard.press('Space');
      await expect(button).toHaveAttribute('aria-expanded', 'true');
      await expect(page.locator(`#${row.id}`)).toBeVisible();

      await page.keyboard.press('Space');
      await expect(button).toHaveAttribute('aria-expanded', 'false');
      await expect(page.locator(`#${row.id}`)).toHaveCount(0);
    }
  });

  test('SC-THK-03: a chevron click toggles once; a row click still toggles', async ({ page }) => {
    await openTradeHistory(page);
    const row = ROWS[0];
    const button = toggle(page, row.label);
    await button.click();
    await expect(button).toHaveAttribute('aria-expanded', 'true');
    await expect(page.locator(`#${row.id}`)).toBeVisible();

    // Clicking the ticker text (row click) closes it again.
    await page.locator('main tbody tr').filter({ has: page.getByRole('button', { name: row.label, exact: true }) })
      .getByText(row.ticker, { exact: true }).click();
    await expect(button).toHaveAttribute('aria-expanded', 'false');
    await expect(page.locator(`#${row.id}`)).toHaveCount(0);
  });
});
