/**
 * Trade History: a trade with no stored P&L — Playwright tests
 * BLG-BE-242 null-P&L half (v9.19 EPIC-02, PR #2361 review follow-up).
 * Specs: docs/specs/api_contracts/trade_endpoints.md (pnl, pnl_pct nullable);
 * docs/specs/frontend/pages/trade_history.md §P&L columns.
 *
 * Covers:
 *   SC-TNP-01  A row whose pnl and pnl_pct are null shows "—" in both cells, in the
 *              neutral tone with no up/down arrow (not as a profit), and the page loads
 *   SC-TNP-02  A known profit and a known loss keep their colours and arrows
 *   SC-TNP-03  Journal → Position notes: the card shows "—" with no arrow in the neutral
 *              tone, and the trade matches neither Winners nor Losers
 *   SC-TNP-04  Journal → Reflections: the card's P&L shows "—", not £0.00
 *
 * Fixture shape: GET /trades as backend/services/trade_service.py writes it for a
 * null trade_history.pnl (pnl, pnl_pct, pnl_percent, net_r_multiple all null; the row
 * is left out of total_pnl and win_rate).
 */

'use strict';

const { test, expect } = require('./fixtures/api-status-guard');

const API = 'http://localhost:8000';
const json = (body, status = 200) => ({ status, contentType: 'application/json', body: JSON.stringify(body) });
const day = (n) => new Date(Date.now() - n * 86400000).toISOString().slice(0, 10);

const trade = (id, ticker, extra = {}) => ({
  id, ticker, market: 'UK', entry_date: day(30), exit_date: day(10), shares: 10, entry_price: 100, exit_price: 110,
  pnl: 100, pnl_pct: 10, pnl_percent: 10, holding_days: 20, exit_reason: 'Target Reached', entry_note: null,
  exit_note: null, tags: [], fill_price: null, slippage_pct: null, fee_drag_pct: null, commission_gbp: null,
  spread_cost_gbp: null, net_r_multiple: null, rules_followed: true, rules_broken: [],
  price_effect_gbp: null, fx_effect_gbp: null, fees_gbp: null, ...extra,
});

// The table shows the ticker without its .L suffix, so rows are found by the base name.
const TRADES = [
  trade('t-win', 'WINNR.L'),
  trade('t-loss', 'LOSER.L', { pnl: -40, pnl_pct: -4, pnl_percent: -4 }),
  trade('t-null', 'NOPNL.L', { pnl: null, pnl_pct: null, pnl_percent: null }),
];

async function mockTrades(page) {
  await page.route(new RegExp(`${API}/`), (route) => route.fulfill(json({ status: 'ok', data: [] })));
  await page.route(`${API}/trades`, (route) =>
    route.fulfill(json({ status: 'ok', data: { total_trades: 3, win_rate: 33.3, total_pnl: 60, trades: TRADES } }))
  );
  await page.addInitScript(() => {
    window.localStorage.removeItem('tradeHistory.filters');
    window.localStorage.setItem('command-palette-tooltip-seen', 'true');
  });
}

test.beforeEach(async ({ page }, testInfo) => {
  await mockTrades(page);
  if (/SC-TNP-0[34]/.test(testInfo.title)) return;
  await page.goto('/#/TradeHistory');
  await expect(page.getByRole('heading', { level: 1, name: 'Trade History', exact: true })).toBeVisible({ timeout: 15000 });
  await expect(page.getByRole('row').filter({ hasText: 'NOPNL' }).first()).toBeVisible({ timeout: 15000 });
});

const rowOf = (page, ticker) => page.getByRole('row').filter({ hasText: ticker });
const pnlCell = (page, ticker) => rowOf(page, ticker).getByTestId('trade-pnl-cell');

test('SC-TNP-01: a trade with no P&L shows "—" in a neutral tone, not as a profit', async ({ page }) => {
  const cell = pnlCell(page, 'NOPNL');
  await expect(cell).toHaveText('—');
  await expect(cell.locator('svg')).toHaveCount(0);
  await expect(cell).not.toHaveClass(/text-emerald|text-rose/);
  await expect(cell).toHaveClass(/text-slate-600/);
  // The % cell shows "—" too, also neutral.
  const pctCell = rowOf(page, 'NOPNL').getByTestId('trade-pnl-pct-cell');
  await expect(pctCell).toHaveText('—');
  await expect(pctCell).toHaveClass(/text-slate-600/);
});

test('SC-TNP-02: a known profit and loss keep their colours and arrows', async ({ page }) => {
  const win = pnlCell(page, 'WINNR');
  await expect(win).toHaveClass(/text-emerald-700/);
  await expect(win.locator('svg')).toHaveCount(1);
  const loss = pnlCell(page, 'LOSER');
  await expect(loss).toHaveClass(/text-rose-700/);
  await expect(loss.locator('svg')).toHaveCount(1);
});

const noteCard = (page, ticker) => page.getByTestId('position-note-card').filter({ hasText: ticker });

test('SC-TNP-03: Journal position notes show no P&L as "—", neither a winner nor a loser', async ({ page }) => {
  await page.goto('/#/Journal?section=notes');
  const notes = page.getByTestId('journal-panel-notes');
  await expect(noteCard(page, 'NOPNL')).toHaveCount(1, { timeout: 15000 });
  const badge = noteCard(page, 'NOPNL').getByTestId('position-note-pnl');
  await expect(badge).toContainText('—');
  await expect(badge).not.toContainText('£0.00');
  await expect(badge.locator('svg')).toHaveCount(0);
  await expect(badge).not.toHaveClass(/emerald|rose/);
  await notes.getByLabel('Winners or losers').selectOption('win');
  await expect(noteCard(page, 'WINNR')).toHaveCount(1);
  await expect(noteCard(page, 'NOPNL')).toHaveCount(0);
  await notes.getByLabel('Winners or losers').selectOption('loss');
  await expect(noteCard(page, 'LOSER')).toHaveCount(1);
  await expect(noteCard(page, 'NOPNL')).toHaveCount(0);
});

test('SC-TNP-04: a Journal reflection card shows no P&L as "—", not £0.00', async ({ page }) => {
  await page.goto('/#/Journal?section=reflections');
  const card = page.getByTestId('reflection-card').filter({ hasText: 'NOPNL' });
  await expect(card).toHaveCount(1, { timeout: 15000 });
  const pnl = card.getByTestId('reflection-card-pnl');
  await expect(pnl).toHaveText('—');
  await expect(pnl).toHaveClass(/text-slate-700/);
});
