/**
 * Shared focus ring and reduced motion — ST-08 (EPIC-01, v9.19, BLG-FE-314)
 *
 * Decision record docs/design/2026-12-10__release-v9.19/polish-and-motion/
 * decision_record.md §2–§3; design_system.md v1.31 §Hover & Focus States.
 *
 * Covers:
 *   SC-FRM-01  Signals: Top N and Lookback Days inputs show the shared ring on keyboard focus
 *   SC-FRM-02  Signals: the AI chat widget's question input shows the ring
 *   SC-FRM-03  Screener: the watchlist popover's Target entry input shows the ring
 *   SC-FRM-04  Ticker Universe: search, sector, industry and the Add Ticker form fields show the ring
 *   SC-FRM-05  Strategy vs backtest: Year filter, version From/To selects and a backtest input show the ring
 *   SC-FRM-06  Page not found: the Go Home button shows the ring on keyboard focus
 *   SC-FRM-07  Dashboard: the AI briefing's question input shows the ring
 *   SC-FRM-08  Journal red flags: event type and since filters show the ring
 *   SC-FRM-09  Reduced motion: a framer-motion fade-in (the Signals "New Signals" card) does not
 *              animate (09b: it fades in without). Retargeted in v9.19 ST-15: the page header no
 *              longer animates at all (page-header-no-motion.spec.js).
 *   SC-FRM-10  Reduced motion: a heatmap tile does not scale on hover (10b: it does without)
 *
 * "Shows the ring" means the element carries the FOCUS_RING classes and, once
 * focused after a key press, has a ring box-shadow and no border-only cue.
 */

'use strict';

const { test, expect } = require('./fixtures/api-status-guard');
const routed = require('./fixtures/routed-pages-populated');
const { mockAnalyticsMetrics } = require('./fixtures/analytics-metrics');
const { ALL_TRADES, ANALYTICS_SETTINGS } = require('./mocks/analytics-mock-data');

const API = 'http://localhost:8000';
const json = (body) => ({ status: 200, contentType: 'application/json', body: JSON.stringify(body) });

const RING_CLASSES = [
  'focus-visible:outline-none',
  'focus-visible:ring-2',
  'focus-visible:ring-ring',
  'focus-visible:ring-offset-2',
  'focus-visible:ring-offset-background',
];

// Keyboard focus: a key press first puts Chromium in keyboard modality, so
// :focus-visible matches for buttons as well as text fields.
async function expectFocusRing(page, locator) {
  await expect(locator).toBeVisible({ timeout: 15000 });
  const cls = await locator.getAttribute('class');
  for (const c of RING_CLASSES) expect(cls.split(/\s+/), `${c} on ${cls}`).toContain(c);
  expect(cls).not.toMatch(/(^|\s)focus:outline-none(\s|$)/);
  await page.keyboard.press('Shift');
  await locator.focus();
  await expect(locator).toBeFocused();
  const shadow = await locator.evaluate((el) => ({
    visible: el.matches(':focus-visible'),
    boxShadow: getComputedStyle(el).boxShadow,
  }));
  expect(shadow.visible).toBe(true);
  // ring-offset (2 px) + ring (2 px more) → two box-shadow layers, the outer one 4 px
  expect(shadow.boxShadow).not.toBe('none');
  expect(shadow.boxShadow).toMatch(/0px 0px 0px 4px/);
}

const BENCH_SUMMARY = {
  filters: { year: null, market: 'ALL' }, last_imported_at: null, available_years: [2025, 2026],
  backtest_stats: null, actual_stats: null, yearly_breakdown: [],
};
async function mockBenchmark(page) {
  await routed.catchAll(page);
  await page.route(/\/strategy\/benchmark\/summary/, (r) => r.fulfill(json(BENCH_SUMMARY)));
  await page.route(/\/strategy\/benchmark\/trades/, (r) =>
    r.fulfill(json({ filters: { year: null, market: 'ALL' }, backtest_trades: [], actual_trades: [] })));
  await page.route(/\/strategy\/benchmark\/open-positions/, (r) =>
    r.fulfill(json({ filters: { market: 'ALL' }, open_positions: [], summary: { count: 0, total_unrealized_pnl_gbp: null } })));
}

test('SC-FRM-01: Signals Top N and Lookback Days inputs show the shared focus ring', async ({ page }) => {
  await routed.mockSignals(page);
  await page.goto('/#/Signals');
  await expectFocusRing(page, page.getByLabel('Top N'));
  await expectFocusRing(page, page.getByLabel('Lookback Days'));
});

test('SC-FRM-02: the AI chat widget question input shows the shared focus ring', async ({ page }) => {
  await routed.mockSignals(page);
  await page.goto('/#/Signals');
  await page.getByTestId('ai-chat-open-btn').click({ timeout: 15000 });
  await expectFocusRing(page, page.getByTestId('ai-chat-panel').getByPlaceholder('Ask about your portfolio…'));
});

test('SC-FRM-03: Screener watchlist popover Target entry input shows the shared focus ring', async ({ page }) => {
  await routed.mockScreener(page);
  await page.goto('/#/Screener');
  await page.getByTitle('Add to watchlist').first().click({ timeout: 15000 });
  await expectFocusRing(page, page.getByLabel('Target entry'));
});

test('SC-FRM-04: Ticker Universe filters and Add Ticker form fields show the shared focus ring', async ({ page }) => {
  await routed.mockTickerUniverse(page);
  await page.goto('/#/TickerUniverse');
  await expectFocusRing(page, page.getByTestId('ticker-search-input'));
  await expectFocusRing(page, page.getByTestId('sector-filter'));
  await expectFocusRing(page, page.getByTestId('industry-filter'));
  await page.getByTestId('add-ticker-btn').click();
  // inputCls: every field of the add form shares one class string
  const form = page.locator('form').filter({ has: page.getByText('Add Ticker', { exact: true }) }).first();
  const fields = form.locator('input, select');
  expect(await fields.count()).toBeGreaterThan(0);
  for (let i = 0; i < await fields.count(); i++) await expectFocusRing(page, fields.nth(i));
});

test('SC-FRM-05: Strategy vs backtest controls show the shared focus ring', async ({ page }) => {
  await mockBenchmark(page);
  await page.goto('/#/Performance?section=strategy-vs-backtest');
  await expectFocusRing(page, page.getByTestId('benchmark-year-filter'));
  await page.getByTestId('benchmark-tab-version-comparison').click();
  const vc = page.getByTestId('version-comparison-tab');
  await expectFocusRing(page, vc.locator('select').first());
  await expectFocusRing(page, page.getByTestId('version-to-select'));
  await page.getByTestId('benchmark-tab-backtest-rule-change').click();
  await expectFocusRing(page, page.locator('[data-testid^="backtest-input-"]').first());
});

test('SC-FRM-06: Page not found Go Home button shows the shared focus ring on keyboard focus', async ({ page }) => {
  await routed.catchAll(page);
  await page.goto('/#/no-such-page-frm');
  const home = page.getByRole('button', { name: 'Go Home' });
  await expectFocusRing(page, home);
});

test('SC-FRM-07: the AI briefing question input shows the shared focus ring', async ({ page }) => {
  await routed.catchAll(page);
  await page.route('**/ai/daily-briefing', (r) => r.fulfill(json({
    summary: 'Markets are stable.', actions: [{ type: 'HOLD', ticker: 'AAPL', description: 'No action required today.' }],
    generated_at: '2026-12-10T08:30:00Z', advisory: true, model: 'claude-sonnet-4-6',
  })));
  await page.goto('/#/');
  await page.getByTestId('nothing-to-show-ai-briefing').click({ timeout: 15000 });
  await page.getByTestId('regenerate-briefing-btn').click();
  await expect(page.getByTestId('briefing-content')).toBeVisible({ timeout: 8000 });
  await expectFocusRing(page, page.getByTestId('briefing-chat-input'));
});

test('SC-FRM-08: Journal red flag filters show the shared focus ring', async ({ page }) => {
  await routed.mockJournal(page);
  await page.goto('/#/Journal?section=red-flags');
  await expectFocusRing(page, page.getByTestId('event-type-filter'));
  await expectFocusRing(page, page.locator('#red-flag-since-filter'));
});

test.describe('reduced motion', () => {
  test.use({ reducedMotion: 'reduce' });

  test('SC-FRM-09: with reduced motion a framer-motion fade-in does not animate', async ({ page }) => {
    // A jump from the initial style straight to 1 is not an animation; frames
    // part-way through a fade are.
    const seen = await fadeOpacities(page);
    expect(seen.length).toBeGreaterThan(0);
    expect(seen.filter((o) => o > 0 && o < 1)).toEqual([]);
    expect(seen[seen.length - 1]).toBe(1);
  });

  test('SC-FRM-10: with reduced motion a heatmap tile does not scale on hover', async ({ page }) => {
    await setupHeatmap(page);
    const tile = page.locator('[class*="aspect-square"]').filter({ hasText: '2026-01' }).first();
    await tile.hover();
    // Fixed wait: lets colours and layout settle; no DOM event marks the end.
    await page.waitForTimeout(300);
    const t = await tile.evaluate((el) => ({ transform: getComputedStyle(el).transform, property: getComputedStyle(el).transitionProperty }));
    expect(['none', 'matrix(1, 0, 0, 1, 0, 0)']).toContain(t.transform);
    expect(t.property).toBe('none'); // motion-reduce:transition-none
  });
});

test('SC-FRM-09b: without reduced motion the same card still fades in', async ({ page }) => {
  // Shows SC-FRM-09 can fail: the same measurement sees the fade.
  const seen = await fadeOpacities(page);
  expect(seen.filter((o) => o > 0 && o < 1).length).toBeGreaterThan(0);
});

// The Signals "New Signals" summary card is a motion.div that starts at opacity
// 0, y 20 (Signals.js). An init script samples it on every frame and returns the
// opacities seen, in order. (Until v9.19 ST-15 this measured PageHeader, which
// no longer animates.)
async function fadeOpacities(page) {
  await page.addInitScript(() => {
    window.__frmSeen = [];
    const tick = () => {
      const label = [...document.querySelectorAll('p')].find((p) => p.textContent === 'New Signals');
      const el = label && label.closest('.rounded-xl');
      if (el) window.__frmSeen.push(parseFloat(getComputedStyle(el).opacity));
      requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  });
  await routed.mockSignals(page);
  await page.goto('/#/Signals');
  await expect(page.getByRole('heading', { level: 1 }).first()).toBeVisible({ timeout: 15000 });
  // Fixed wait: proves nothing happens in this window, so there is no event to wait for.
  await page.waitForTimeout(800);
  return page.evaluate(() => window.__frmSeen);
}

test('SC-FRM-10b: without reduced motion a heatmap tile still scales on hover', async ({ page }) => {
  await setupHeatmap(page);
  const tile = page.locator('[class*="aspect-square"]').filter({ hasText: '2026-01' }).first();
  await tile.hover();
  await expect.poll(async () => tile.evaluate((el) => getComputedStyle(el).transform), { timeout: 3000 })
    .toMatch(/^matrix\(1\.05, 0, 0, 1\.05/);
});

async function setupHeatmap(page) {
  await page.route(new RegExp(`${API}/`), (r) => r.fulfill(json({ status: 'ok', data: [] })));
  await page.route(`${API}/trades`, (r) => r.fulfill(json(ALL_TRADES)));
  await page.route(`${API}/settings`, (r) => r.fulfill(json(ANALYTICS_SETTINGS)));
  await mockAnalyticsMetrics(page, { trades: ALL_TRADES });
  await page.goto('/#/Performance?section=analytics');
  await expect(page.locator('[class*="animate-spin"]')).toHaveCount(0, { timeout: 20000 });
  await page.locator('[class*="SelectTrigger"], button[role="combobox"]').first().click();
  await page.locator('[role="option"]').filter({ hasText: 'All Time' }).click();
  await expect(page.locator('[class*="aspect-square"]').filter({ hasText: '2026-01' }).first()).toBeVisible({ timeout: 10000 });
}
