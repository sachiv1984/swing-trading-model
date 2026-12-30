/**
 * Dashboard "Today" list — ST-06 (BLG-FE-254, EPIC-02, v9.16)
 *
 * Spec: docs/specs/frontend/pages/dashboard.md v4.0 §1B (TL-01..TL-29); TL-30 (v4.4); TL-31 (v4.8, ST-17);
 *       TL-32..TL-34 and the Split to confirm group in TL-02/15/24/26 (v4.14, ST-32, EPIC-05, v9.19, BLG-BE-231)
 *       SC-TL-35..38: the Month-end rebalance group (v4.16, ST-01, EPIC-01, v9.21, BLG-FEAT-105)
 *       SC-TL-39/40: an answer without the expected shape is a failed source (ST-15, EPIC-01, v9.22, BLG-FE-280)
 * Design brief: docs/design/2026-11-03__release-v9.15/site-structure-phase1/decision_record.md §2.2
 *
 * Every scenario runs in the dark and the light theme. TL-09 and TL-10 (Stops moved) were added by
 * ST-10 (BLG-FE-254, EPIC-04, v9.17) once ST-09 (BLG-BE-205) put stop_last_moved_date and
 * previous_stop on GET /positions: SC-TL-09, SC-TL-09b and SC-TL-10. SC-TL-STOPS asserts the
 * group does not render, with no placeholder, while no position has those fields (TL-13).
 * TL-20 is the CI copy check scripts/check_ui_copy_forbidden_phrases.py, not a Playwright scenario.
 *
 * Infrastructure: page.route() network interception, clock fixed at NOW. No live backend.
 * ROUTING NOTE: App uses HashRouter — navigate via page.goto('/#/…').
 *
 * SC-TL-09d/09e (ST-92, BLG-QA-263, EPIC-07, v9.22): the Stops moved window on Tuesday, Saturday
 * and Sunday clocks, and on clocks where the local date is not the UTC date. One theme only.
 */

'use strict';

const { test, expect } = require('./fixtures/api-status-guard');

const API = 'http://localhost:8000';
const NOW = new Date('2026-11-09T12:00:00');
const TODAY = '2026-11-09';
const YESTERDAY = '2026-11-08';
// NOW is a Monday: the Stops moved window is today and the previous weekday, Friday (DEV-EPIC04-ST10-01).
const PREV_WEEKDAY = '2026-11-06';
const US_EXPLANATION =
  'US market regime could not be measured: index data is unavailable. New entries in this market are blocked until it is measured.';

const MARKET_ON = {
  status: 'ok',
  data: {
    spy: { price: 500, ma200: 480, is_risk_on: true, regime_status: 'risk_on' },
    ftse: { price: 7800, ma200: 7600, is_risk_on: true, regime_status: 'risk_on' },
    fx_rate: 1.27,
  },
};
const MARKET_US_UNKNOWN = {
  status: 'ok',
  data: {
    spy: { price: null, ma200: null, is_risk_on: null, regime_status: 'unknown' },
    ftse: { price: 7800, ma200: 7600, is_risk_on: false, regime_status: 'risk_off' },
    fx_rate: 1.27,
  },
};

function pos(overrides = {}) {
  return {
    id: `pos-${overrides.ticker || 'ORD'}`, ticker: 'ORD', market: 'US', status: 'open',
    entry_price: 100, current_price: 110, current_price_native: 110,
    current_trailing_stop: 90, current_trailing_stop_native: 90,
    stop_price: 90, stop_price_native: 90, shares: 10, fx_rate: 1, live_fx_rate: 1,
    holding_days: 20, grace_period: false, grace_days_remaining: null,
    risk_off_exit: false, entry_date: '2026-09-01', pnl: 100, pnl_percent: 10,
    position_state: 'PROFITABLE', days_in_state: 3,
    ...overrides,
  };
}
const riskOff = (ticker) => pos({ ticker, risk_off_exit: true });
const breached = (ticker) => pos({ ticker, current_price: 85, current_price_native: 85 });
const inGraceBreached = (ticker) => pos({ ticker, current_price: 85, current_price_native: 85, grace_period: true, grace_days_remaining: 4 });
const moved = (ticker, date, previous, current, market = 'US') => pos({
  ticker, market, stop_last_moved_date: date, previous_stop: previous,
  current_trailing_stop_native: current, stop_price_native: current,
});
// GET /positions split_pending (split_service.split_preview shape). ST-32.
const splitPending = (ticker, ratioLabel = '2:1', effective = '2026-11-06', overrides = {}) => pos({
  ticker,
  split_pending: {
    id: `split-${ticker}`, ratio: 2, ratio_label: ratioLabel, effective_date: effective, source: 'yahoo',
    detected_at: '2026-11-06T22:30:00+00:00', shares_before: 10, shares_after: 20, shares_after_exact: 20,
    shares_after_is_whole: true, entry_before: 200, entry_after: 100, stop_before: 180, stop_after: 90,
    cost_before: 2000, cost_after: 2000,
  },
  split_adjustments: [],
  ...overrides,
});
// GET /positions month-end ranking fields (ST-01, v9.21); the ranking is Friday's.
const outside = (ticker, overrides = {}) => pos({
  ticker, in_top_ranking: false, momentum_rank: null, ranking_run_date: PREV_WEEKDAY,
  next_rebalance_date: '2026-11-11', trading_days_to_rebalance: 2, ...overrides,
});
const graceLeft = (ticker, n) => pos({ ticker, grace_period: n != null, grace_days_remaining: n });
const signal = (ticker, overrides = {}) => ({
  id: `sig-${ticker}`, ticker, market: 'US', status: 'new', signal_date: TODAY, rank: 1, ...overrides,
});

const json = (body, status = 200) => ({ status, contentType: 'application/json', body: JSON.stringify(body) });

/**
 * Mocks the three Today-list sources. Each source is { body } or { fail: true }, optionally
 * with delayMs. Returns live request counters per source.
 */
async function mockSources(page, { market = { body: MARKET_ON }, positions = { body: [] }, signals = { body: [] } } = {}) {
  const counts = { market: 0, positions: 0, signals: 0 };
  await page.route(new RegExp(`${API}/`), (r) => r.fulfill(json({ status: 'ok', data: [] })));
  const handler = (name, src) => async (route) => {
    counts[name] += 1;
    if (src.delayMs) await new Promise((res) => setTimeout(res, src.delayMs));
    if (src.fail) return route.fulfill(json({ status: 'error', message: 'boom' }, 500));
    return route.fulfill(json(src.body));
  };
  await page.route(`${API}/market/status`, handler('market', market));
  await page.route(`${API}/positions`, handler('positions', positions));
  await page.route(`${API}/signals`, handler('signals', signals));
  return counts;
}

async function gotoDashboard(page) {
  await page.goto('/#/DashboardHome');
  await expect(page.getByTestId('today-list')).toBeVisible({ timeout: 10000 });
}

const list = (page) => page.getByTestId('today-list');
const group = (page, g) => page.getByTestId(`today-group-${g}`);

for (const theme of ['dark', 'light']) {
  test.describe(`Today list (${theme} theme)`, () => {
    test.beforeEach(async ({ page }) => {
      await page.addInitScript((t) => window.localStorage.setItem('theme', t), theme);
      await page.clock.setFixedTime(NOW);
    });

    test(`SC-TL-01 (${theme}): the Today list is the first element after the page title`, async ({ page }) => {
      await mockSources(page, { signals: { body: [signal('AAA')] } });
      await gotoDashboard(page);
      if (theme === 'dark') await expect(page.locator('html')).toHaveClass(/\bdark\b/);
      else await expect(page.locator('html')).not.toHaveClass(/\bdark\b/);
      await expect(list(page)).toHaveText(/Due today/);
      const firstAfterTitle = await page.evaluate(() => {
        const h1 = document.querySelector('main h1') || document.querySelector('h1');
        const todayList = document.querySelector('[data-testid="today-list"]');
        const others = [...document.querySelectorAll('[data-testid="morning-briefing"], [data-testid="today-list"] ~ *')];
        const titleBlock = h1.parentElement;
        return {
          followsTitle: titleBlock.nextElementSibling === todayList,
          beforeBriefing: others.every((el) => el === todayList || (todayList.compareDocumentPosition(el) & Node.DOCUMENT_POSITION_FOLLOWING)),
        };
      });
      expect(firstAfterTitle).toEqual({ followsTitle: true, beforeBriefing: true });
    });

    test(`SC-TL-02 (${theme}): the groups render in the order regime, splits, exits, rebalance, grace, stops, signals`, async ({ page }) => {
      await mockSources(page, {
        positions: { body: [riskOff('RSK'), graceLeft('GRC', 1), moved('MOV', TODAY, 80, 85), splitPending('SPL'), outside('OUT')] },
        signals: { body: [signal('SIG')] },
      });
      await gotoDashboard(page);
      await expect(group(page, 'signals')).toBeVisible();
      const order = await list(page).locator('[data-testid^="today-group-"]').evaluateAll(
        (els) => els.map((e) => e.getAttribute('data-testid'))
      );
      expect(order).toEqual(['today-group-regime', 'today-group-splits', 'today-group-exits', 'today-group-rebalance', 'today-group-grace', 'today-group-stops', 'today-group-signals']);
    });

    test(`SC-TL-03/04 (${theme}): regime shows US then UK with badges; UNKNOWN keeps its description; rows link to Signals`, async ({ page }) => {
      await mockSources(page, { market: { body: MARKET_US_UNKNOWN }, signals: { body: [signal('SIG')] } });
      await gotoDashboard(page);
      const rows = group(page, 'regime').getByRole('link');
      await expect(rows).toHaveCount(2);
      await expect(rows.nth(0)).toContainText('US (SPY)');
      await expect(rows.nth(1)).toContainText('UK (FTSE)');
      const unknown = page.getByTestId('regime-unknown-SPY');
      await expect(unknown).toHaveText('UNKNOWN ?');
      await expect(unknown).toHaveAccessibleDescription(US_EXPLANATION);
      await expect(page.getByTestId('today-item-regime-US')).toHaveAccessibleDescription(US_EXPLANATION);
      await expect(page.getByTestId('today-item-regime-UK')).toContainText('RISK-OFF ✗');
      await expect(page.getByTestId('today-item-regime-US')).toHaveAttribute('href', '#/Signals');
      await page.getByTestId('today-item-regime-UK').click();
      await expect(page).toHaveURL(/#\/Signals/);
    });

    test(`SC-TL-05/06/21/22 (${theme}): exits due lists the predicate's positions, risk-off first then A–Z, with header count and sub-line`, async ({ page }) => {
      await mockSources(page, {
        positions: { body: [breached('ZBR'), riskOff('YRO'), inGraceBreached('GRB'), pos({ ticker: 'OKK' }), breached('ABR'), riskOff('BRO')] },
      });
      await gotoDashboard(page);
      const exits = group(page, 'exits');
      await expect(exits.getByTestId('today-header')).toHaveText('Exits due · 4');
      // dashboard.md v4.1 TL-21: the Market regime header has no count.
      await expect(group(page, 'regime').getByTestId('today-header')).toHaveText('Market regime');
      await expect(exits).toContainText('These positions meet a strategy exit condition. Nothing is exited automatically.');
      const tickers = await exits.locator('[data-testid^="today-item-exits-"]').evaluateAll(
        (els) => els.map((e) => e.getAttribute('data-testid').replace('today-item-exits-', ''))
      );
      expect(tickers).toEqual(['BRO', 'YRO', 'ABR', 'ZBR']);
      await expect(exits.getByTestId('today-item-exits-BRO')).toContainText('RISK OFF');
      await expect(exits.getByTestId('today-item-exits-ABR')).toContainText('STOP REACHED');
      await expect(exits.getByTestId('today-item-exits-GRB')).toHaveCount(0);
    });

    test(`SC-TL-07 (${theme}): "Review exit" opens that position's exit dialog`, async ({ page }) => {
      await mockSources(page, { positions: { body: [pos({ ticker: 'OKK' }), breached('BRC')] } });
      await page.route(`${API}/positions/grace-period-alerts*`, (r) => r.fulfill(json({ status: 'ok', data: [] })));
      await gotoDashboard(page);
      const link = list(page).getByRole('link', { name: 'Review exit for BRC' });
      await expect(link).toHaveAttribute('href', '#/Positions?exit=pos-BRC');
      await link.click();
      await expect(page.getByRole('dialog')).toBeVisible({ timeout: 8000 });
      await expect(page.getByRole('dialog')).toContainText('BRC');
    });

    test(`SC-TL-08 (${theme}): more than 5 exits shows 5 rows and "+N more" to Positions`, async ({ page }) => {
      await mockSources(page, { positions: { body: ['A', 'B', 'C', 'D', 'E', 'F', 'G'].map((t) => breached(`X${t}`)) } });
      await gotoDashboard(page);
      const exits = group(page, 'exits');
      await expect(exits.locator('[data-testid^="today-item-exits-"]')).toHaveCount(5);
      await expect(exits.getByTestId('today-overflow-exits')).toHaveText('+2 more');
      await expect(exits.getByTestId('today-overflow-exits')).toHaveAttribute('href', '#/Positions');
    });

    test(`SC-TL-11/12 (${theme}): new signals keep API order, show no rank, and link to Research`, async ({ page }) => {
      await mockSources(page, { signals: { body: [signal('ZZZ', { rank: 1 }), signal('AAA', { rank: 2 }), signal('MMM', { rank: 3 })] } });
      await gotoDashboard(page);
      const signals = group(page, 'signals');
      const tickers = await signals.locator('[data-testid^="today-item-signals-"]').evaluateAll(
        (els) => els.map((e) => e.getAttribute('data-testid').replace('today-item-signals-', ''))
      );
      expect(tickers).toEqual(['ZZZ', 'AAA', 'MMM']);
      const digitOnly = await signals.locator('li *').evaluateAll(
        (els) => els.filter((e) => /^\d+$/.test(e.textContent.trim())).length
      );
      expect(digitOnly).toBe(0);
      const research = signals.getByRole('link', { name: 'Research AAA' });
      await expect(research).toHaveAttribute('href', '#/research/AAA');
    });

    test(`SC-TL-13 (${theme}): an empty group other than regime is not rendered`, async ({ page }) => {
      await mockSources(page, { positions: { body: [riskOff('RSK')] } });
      await gotoDashboard(page);
      await expect(group(page, 'exits')).toBeVisible();
      await expect(group(page, 'regime')).toBeVisible();
      await expect(group(page, 'signals')).toHaveCount(0);
      await expect(group(page, 'grace')).toHaveCount(0);
    });

    test(`SC-TL-14 (${theme}): a quiet day shows only the one-line summary with both regime badges`, async ({ page }) => {
      await mockSources(page, {
        market: { body: MARKET_US_UNKNOWN },
        positions: { body: [pos({ ticker: 'OKK' })] },
        signals: { body: [signal('OLD', { signal_date: YESTERDAY })] },
      });
      await gotoDashboard(page);
      const quiet = page.getByTestId('today-quiet');
      await expect(quiet).toBeVisible();
      await expect(quiet).toHaveText('Nothing due today · US UNKNOWN ? · UK RISK-OFF ✗');
      await expect(quiet.getByTestId('regime-unknown-SPY')).toHaveAccessibleDescription(US_EXPLANATION);
      await expect(list(page).locator('[data-testid^="today-group-"]')).toHaveCount(0);
    });

    test(`SC-TL-15 (${theme}): loading shows one skeleton row per group; resolved groups render while others load`, async ({ page }) => {
      await mockSources(page, {
        positions: { body: [riskOff('RSK')] },
        signals: { body: [signal('SIG')], delayMs: 3000 },
      });
      await page.goto('/#/DashboardHome');
      await expect(group(page, 'exits')).toContainText('RSK', { timeout: 10000 });
      await expect(page.getByTestId('today-skeleton-signals')).toHaveCount(1);
      await expect(list(page).locator('.animate-spin')).toHaveCount(0);
      await expect(group(page, 'signals')).toContainText('SIG', { timeout: 10000 });
      await expect(page.getByTestId('today-skeleton-signals')).toHaveCount(0);
    });

    test(`SC-TL-15b (${theme}): before any source resolves, each group shows one skeleton row`, async ({ page }) => {
      await mockSources(page, {
        market: { body: MARKET_ON, delayMs: 4000 },
        positions: { body: [riskOff('RSK')], delayMs: 4000 },
        signals: { body: [signal('SIG')], delayMs: 4000 },
      });
      await page.goto('/#/DashboardHome');
      await expect(list(page)).toBeVisible({ timeout: 10000 });
      for (const g of ['regime', 'splits', 'exits', 'rebalance', 'grace', 'stops', 'signals']) {
        await expect(page.getByTestId(`today-skeleton-${g}`)).toHaveCount(1);
      }
      await expect(page.getByTestId('today-quiet')).toHaveCount(0);
      await expect(group(page, 'exits')).toContainText('RSK', { timeout: 10000 });
    });

    test(`SC-TL-16/25 (${theme}): a failed source shows its error line with Retry, no quiet line, and Retry refetches only that source`, async ({ page }) => {
      const counts = await mockSources(page, { signals: { fail: true } });
      await gotoDashboard(page);
      const error = page.getByTestId('today-error-signals');
      await expect(error).toContainText("Couldn't load New signals.", { timeout: 10000 });
      await expect(group(page, 'regime')).toBeVisible();
      await expect(page.getByTestId('today-quiet')).toHaveCount(0);
      const before = { ...counts };
      await error.getByRole('button', { name: 'Retry' }).click();
      await expect.poll(() => counts.signals).toBeGreaterThan(before.signals);
      expect(counts.positions).toBe(before.positions);
      expect(counts.market).toBe(before.market);
    });

    test(`SC-TL-17 (${theme}): all sources failing shows "Today's list is unavailable." with Retry`, async ({ page }) => {
      await mockSources(page, { market: { fail: true }, positions: { fail: true }, signals: { fail: true } });
      await gotoDashboard(page);
      const unavailable = page.getByTestId('today-unavailable');
      await expect(unavailable).toContainText("Today's list is unavailable.", { timeout: 15000 });
      await expect(unavailable.getByRole('button', { name: 'Retry' })).toBeVisible();
    });

    test(`SC-TL-18/19 (${theme}): Card 4 and the Exit Conditions Met row are gone; the list has no data-changing buttons`, async ({ page }) => {
      await mockSources(page, {
        positions: { body: [riskOff('RSK'), graceLeft('GRC', 1)] },
        signals: { body: [signal('SIG')] },
      });
      await gotoDashboard(page);
      await expect(group(page, 'signals')).toBeVisible();
      await expect(page.getByTestId('exit-conditions-card')).toHaveCount(0);
      await expect(page.getByText('Signal Status', { exact: true })).toHaveCount(0);
      await expect(list(page).getByRole('button')).toHaveCount(0);
    });

    test(`SC-TL-23 (${theme}): grace ends today lists only remaining = 1, A–Z, linking to the position`, async ({ page }) => {
      await mockSources(page, { positions: { body: [graceLeft('ZGR', 1), graceLeft('TWO', 2), graceLeft('NUL', null), graceLeft('AGR', 1)] } });
      await gotoDashboard(page);
      const grace = group(page, 'grace');
      await expect(grace.getByTestId('today-header')).toHaveText('Grace ends today · 2');
      const rows = grace.getByRole('link');
      await expect(rows).toHaveCount(2);
      await expect(rows.nth(0)).toContainText('AGR');
      await expect(rows.nth(1)).toContainText('ZGR');
      await expect(rows.nth(0)).toContainText('Grace ends today — the trailing stop applies from the next session');
      await expect(rows.nth(0)).toHaveAttribute('href', '#/Positions?position=pos-AGR');
    });

    test(`SC-TL-24 (${theme}): grace and signals cap at 5 with "+N more"`, async ({ page }) => {
      const letters = ['A', 'B', 'C', 'D', 'E', 'F', 'G'];
      await mockSources(page, {
        positions: { body: letters.map((t) => graceLeft(`G${t}`, 1)) },
        signals: { body: letters.map((t) => signal(`S${t}`)) },
      });
      await gotoDashboard(page);
      await expect(group(page, 'grace').locator('[data-testid^="today-item-grace-"]')).toHaveCount(5);
      await expect(page.getByTestId('today-overflow-grace')).toHaveText('+2 more');
      await expect(page.getByTestId('today-overflow-grace')).toHaveAttribute('href', '#/Positions');
      await expect(group(page, 'signals').locator('[data-testid^="today-item-signals-"]')).toHaveCount(5);
      await expect(page.getByTestId('today-overflow-signals')).toHaveText('+2 more');
      await expect(page.getByTestId('today-overflow-signals')).toHaveAttribute('href', '#/Signals');
    });

    test(`SC-TL-32 (${theme}): split to confirm lists pending splits A–Z with the split, the paused stop and "Review split"; never in exits due`, async ({ page }) => {
      // NVDA's split is pending with its live price below the stored (pre-split) stop: no exit.
      await mockSources(page, {
        positions: { body: [
          splitPending('NVDA', '10:1', '2026-11-05', { current_price: 85, current_price_native: 85 }),
          pos({ ticker: 'OKK' }),
          splitPending('AAPL'),
        ] },
      });
      await gotoDashboard(page);
      const splits = group(page, 'splits');
      await expect(splits.getByTestId('today-header')).toHaveText('Split to confirm · 2');
      const rows = splits.locator('[data-testid^="today-item-splits-"]');
      await expect(rows).toHaveCount(2);
      await expect(rows.nth(0)).toHaveAttribute('data-testid', 'today-item-splits-AAPL');
      await expect(rows.nth(0)).toContainText('2:1 split on 6 Nov 2026 — stop paused');
      await expect(rows.nth(1)).toHaveAttribute('data-testid', 'today-item-splits-NVDA');
      await expect(rows.nth(1)).toContainText('10:1 split on 5 Nov 2026 — stop paused');
      const link = splits.getByRole('link', { name: 'Review split for AAPL' });
      await expect(link).toHaveAttribute('href', '#/Positions?split=pos-AAPL');
      await expect(splits.getByTestId('today-split-NVDA')).toHaveAttribute('href', '#/Positions?split=pos-NVDA');
      await expect(group(page, 'exits')).toHaveCount(0);
      await expect(page.getByTestId('today-quiet')).toHaveCount(0);
    });

    test(`SC-TL-33 (${theme}): once the split is confirmed the item is gone and the day can be quiet`, async ({ page }) => {
      await mockSources(page, { positions: { body: [pos({ ticker: 'AAPL', split_pending: null, split_adjustments: [{ id: 'split-AAPL' }] })] } });
      await gotoDashboard(page);
      await expect(page.getByTestId('today-quiet')).toBeVisible();
      await expect(group(page, 'splits')).toHaveCount(0);
    });

    test(`SC-TL-34 (${theme}): "Review split" opens Positions' split dialog for that position`, async ({ page }) => {
      await mockSources(page, { positions: { body: [splitPending('AAPL')] } });
      await page.route(`${API}/positions/grace-period-alerts*`, (r) => r.fulfill(json({ status: 'ok', data: [] })));
      await gotoDashboard(page);
      await list(page).getByRole('link', { name: 'Review split for AAPL' }).click();
      const dialog = page.getByTestId('split-confirm-dialog');
      await expect(dialog.getByRole('heading', { name: 'Confirm AAPL 2:1 split' })).toBeVisible({ timeout: 8000 });
    });

    test(`SC-TL-24b (${theme}): split to confirm caps at 5 with "+N more" to Positions`, async ({ page }) => {
      await mockSources(page, { positions: { body: ['A', 'B', 'C', 'D', 'E', 'F', 'G'].map((t) => splitPending(`P${t}`)) } });
      await gotoDashboard(page);
      await expect(group(page, 'splits').locator('[data-testid^="today-item-splits-"]')).toHaveCount(5);
      await expect(page.getByTestId('today-overflow-splits')).toHaveText('+2 more');
      await expect(page.getByTestId('today-overflow-splits')).toHaveAttribute('href', '#/Positions');
    });

    test(`SC-TL-26 (${theme}): a failed GET /positions and a failed GET /market/status show their error lines`, async ({ page }) => {
      await mockSources(page, { market: { fail: true }, positions: { fail: true }, signals: { body: [signal('SIG')] } });
      await gotoDashboard(page);
      await expect(page.getByTestId('today-error-splits')).toContainText("Couldn't load Split to confirm.", { timeout: 15000 });
      await expect(page.getByTestId('today-error-exits')).toContainText("Couldn't load Exits due.");
      await expect(page.getByTestId('today-error-rebalance')).toContainText("Couldn't load Month-end rebalance.");
      await expect(page.getByTestId('today-error-grace')).toContainText("Couldn't load Grace ends today.");
      await expect(page.getByTestId('today-error-stops')).toContainText("Couldn't load Stops moved.");
      await expect(page.getByTestId('today-error-regime')).toContainText("Couldn't load Market regime.");
      await expect(group(page, 'signals')).toContainText('SIG');
    });

    test(`SC-TL-39 (${theme}): an answer that is not a list is a failed source, not a quiet day`, async ({ page }) => {
      const counts = await mockSources(page, { positions: { body: {} } });
      await gotoDashboard(page);
      for (const [g, name] of [['splits', 'Split to confirm'], ['exits', 'Exits due'], ['rebalance', 'Month-end rebalance'], ['grace', 'Grace ends today'], ['stops', 'Stops moved']]) {
        await expect(page.getByTestId(`today-error-${g}`)).toContainText(`Couldn't load ${name}.`, { timeout: 15000 });
      }
      await expect(page.getByTestId('today-quiet')).toHaveCount(0);
      await expect(page.getByTestId('today-error-regime')).toHaveCount(0);
      const before = counts.positions;
      await page.getByTestId('today-error-exits').getByRole('button', { name: 'Retry' }).click();
      await expect.poll(() => counts.positions).toBeGreaterThan(before);
    });

    test(`SC-TL-40 (${theme}): GET /signals and GET /market/status without their expected shape are failed sources`, async ({ page }) => {
      await mockSources(page, { market: { body: {} }, signals: { body: {} } });
      await gotoDashboard(page);
      await expect(page.getByTestId('today-error-signals')).toContainText("Couldn't load New signals.", { timeout: 15000 });
      await expect(page.getByTestId('today-error-regime')).toContainText("Couldn't load Market regime.");
      await expect(page.getByTestId('today-quiet')).toHaveCount(0);
      await expect(page.getByTestId('today-error-exits')).toHaveCount(0);
    });

    test(`SC-TL-27 (${theme}): at 375px the groups stack full width in order`, async ({ page }) => {
      await page.setViewportSize({ width: 375, height: 900 });
      await mockSources(page, {
        positions: { body: [riskOff('RSK'), graceLeft('GRC', 1)] },
        signals: { body: [signal('SIG')] },
      });
      await gotoDashboard(page);
      await expect(group(page, 'signals')).toBeVisible();
      const boxes = await list(page).locator('[data-testid^="today-group-"]').evaluateAll((els) =>
        els.map((e) => { const r = e.getBoundingClientRect(); return { top: r.top, width: r.width, parent: e.parentElement.getBoundingClientRect().width }; })
      );
      expect(boxes).toHaveLength(4);
      for (let i = 1; i < boxes.length; i += 1) expect(boxes[i].top).toBeGreaterThan(boxes[i - 1].top);
      for (const b of boxes) expect(Math.abs(b.width - b.parent)).toBeLessThan(1);
    });

    test(`SC-TL-28 (${theme}): with Card 4 removed, Recent Activity spans its row at 1440px`, async ({ page }) => {
      await page.setViewportSize({ width: 1440, height: 900 });
      await mockSources(page);
      // ST-09 (v9.18): an empty Recent Activity card folds into the "Nothing to
      // show" line (dashboard.md §3A), so the card is given one trade here.
      await page.route(/localhost:8000\/trades(\?|$)/, (route) =>
        route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: { trades: [
          { id: 't1', ticker: 'AAPL', status: 'closed', entry_date: '2026-11-01', exit_date: '2026-11-20', r_multiple: 1.2 },
        ] } }) })
      );
      await gotoDashboard(page);
      const card = page.getByText('Recent Activity', { exact: true }).locator('xpath=ancestor::a[1]');
      await expect(card).toBeVisible();
      const widths = await card.evaluate((a) => ({ card: a.getBoundingClientRect().width, row: a.parentElement.getBoundingClientRect().width }));
      expect(Math.abs(widths.card - widths.row)).toBeLessThan(1);
    });

    test(`SC-TL-29 (${theme}): new signals use the local-date filter and count every status`, async ({ page }) => {
      await mockSources(page, {
        signals: {
          body: [
            signal('NEW', { status: 'new' }),
            signal('WAT', { status: 'watchlisted' }),
            signal('DIS', { status: 'dismissed' }),
            signal('ENT', { status: 'entered' }),
            signal('CRE', { signal_date: null, created_date: `${TODAY}T08:00:00` }),
            signal('OLD', { signal_date: YESTERDAY }),
          ],
        },
      });
      await gotoDashboard(page);
      const signals = group(page, 'signals');
      await expect(signals.getByTestId('today-header')).toHaveText('New signals · 5');
      await expect(signals.getByTestId('today-item-signals-OLD')).toHaveCount(0);
      await expect(signals.getByTestId('today-item-signals-DIS')).toBeVisible();
    });

    // ST-11 (EPIC-02, v9.18, BLG-UX-13): dashboard.md v4.4 §1B, TL-30.
    // SC-TL-31 (dashboard.md v4.8 TL-31; ST-17, EPIC-03, v9.18): each of the item links
    // writes one due_today_action event and still navigates; regime rows and overflow links write none.
    test(`SC-TL-31 (${theme}): Today list item links record one Due today action each`, async ({ page }) => {
      await mockSources(page, {
        positions: {
          body: [
            breached('BRC'), outside('OUT'), graceLeft('GRC', 1), moved('MOV', TODAY, 80, 85),
            ...['A', 'B', 'C', 'D', 'E'].map((t) => breached(`X${t}`)),
          ],
        },
        signals: { body: [signal('NEWA', { status: 'new', current_price: 182.3 })] },
      });
      const events = [];
      await page.route(`${API}/digest/events`, async (route) => {
        events.push(route.request().postDataJSON());
        await route.fulfill(json({ status: 'ok', data: { event_type: 'due_today_action', written: true } }));
      });
      // [link, its href, where the click lands]. Positions consumes ?exit= and ?position=
      // once it acts on them, so the landing check is the path (and the exit dialog).
      const clicks = [
        [(p) => group(p, 'exits').getByRole('link', { name: 'Review exit for BRC' }), '#/Positions?exit=pos-BRC', /#\/Positions/, (p) => p.getByRole('dialog')],
        [(p) => group(p, 'rebalance').getByRole('link', { name: 'Month-end rebalance on 11 Nov: 1 holding outside the ranking' }), '#/Positions', /#\/Positions$/],
        [(p) => group(p, 'grace').getByTestId('today-item-grace-GRC'), '#/Positions?position=pos-GRC', /#\/Positions/],
        [(p) => group(p, 'stops').getByTestId('today-item-stops-MOV'), '#/Positions?position=pos-MOV', /#\/Positions/],
        [(p) => group(p, 'signals').getByRole('link', { name: 'Research NEWA' }), '#/research/NEWA', /#\/research\/NEWA/],
        [(p) => group(p, 'signals').getByRole('link', { name: 'Plan this: NEWA' }), /#\/TradePlan\?ticker=NEWA/, /#\/TradePlan\?ticker=NEWA/],
      ];
      for (const [i, [target, href, url, landed]] of clicks.entries()) {
        await gotoDashboard(page);
        await expect(target(page)).toHaveAttribute('href', href);
        await target(page).click();
        await expect(page).toHaveURL(url);
        if (landed) await expect(landed(page)).toBeVisible({ timeout: 8000 });
        await expect.poll(() => events.length).toBe(i + 1);
      }
      expect(events.every((e) => e.event_type === 'due_today_action')).toBe(true);

      // A regime row and a "+N more" link record nothing.
      await gotoDashboard(page);
      await group(page, 'exits').getByTestId('today-overflow-exits').click();
      await expect(page).toHaveURL(/#\/Positions$/);
      await gotoDashboard(page);
      await group(page, 'regime').getByTestId('today-item-regime-US').click();
      await expect(page).toHaveURL(/#\/Signals$/);
      // Fixed wait: proves nothing happens in this window, so there is no event to wait for.
      await page.waitForTimeout(300);
      expect(events).toHaveLength(clicks.length);
    });

    test(`SC-TL-30 (${theme}): "Plan this" shows on new and watchlisted rows and opens a pre-filled Trade Plan`, async ({ page }) => {
      await mockSources(page, {
        signals: {
          body: [
            signal('NEWA', { status: 'new', current_price: 182.3 }),
            signal('ENTB', { status: 'entered', current_price: 50 }),
            signal('WATC', { status: 'watchlisted', market: 'UK', current_price: null }),
          ],
        },
      });
      await gotoDashboard(page);
      const signals = group(page, 'signals');
      await expect(signals.getByTestId('today-plan-NEWA')).toBeVisible();
      await expect(signals.getByTestId('today-plan-ENTB')).toHaveCount(0);
      await expect(signals.getByTestId('today-item-signals-ENTB').getByRole('link', { name: 'Research ENTB' })).toBeVisible();
      await expect(signals.getByTestId('today-plan-WATC')).toHaveAttribute('href', '#/TradePlan?ticker=WATC&market=UK&signal_id=sig-WATC');
      // TL-19 still holds: "Plan this" is a link, not a button.
      await expect(signals.getByRole('link', { name: 'Plan this: NEWA' })).toHaveAttribute(
        'href', '#/TradePlan?ticker=NEWA&market=US&entry_price=182.3&signal_id=sig-NEWA'
      );
      await signals.getByTestId('today-plan-NEWA').click();
      await expect(page).toHaveURL(/#\/TradePlan\?ticker=NEWA&market=US/);
      await expect(page.getByTestId('planned-entry-price-input')).toHaveValue('182.3', { timeout: 10000 });
      await expect(page.getByText(/NEWA — US/)).toBeVisible();

      // A UK row with no price opens Trade Plan for the UK market with no entry price.
      await page.goBack();
      await group(page, 'signals').getByTestId('today-plan-WATC').click({ timeout: 15000 });
      await expect(page).toHaveURL(/#\/TradePlan\?ticker=WATC&market=UK&signal_id=sig-WATC$/);
      await expect(page.getByText(/WATC — UK/)).toBeVisible({ timeout: 10000 });
      await expect(page.getByTestId('planned-entry-price-input')).toHaveValue('');
    });

    test(`SC-TL-09 (${theme}): stops moved lists today's and the previous weekday's moves A–Z, "Stop moved from {previous} to {current}" in native currency`, async ({ page }) => {
      await mockSources(page, {
        positions: {
          body: [
            moved('ZUS', TODAY, 85, 90.5),
            moved('OLD', '2026-11-05', 70, 75),
            moved('SUN', YESTERDAY, 70, 75),
            moved('LOW', TODAY, 90, 88),
            moved('AUK.L', PREV_WEEKDAY, 1.2, 1.25, 'UK'),
            pos({ ticker: 'NVR' }),
          ],
        },
      });
      await gotoDashboard(page);
      const stops = group(page, 'stops');
      await expect(stops.getByTestId('today-header')).toHaveText('Stops moved · 2');
      const rows = stops.getByRole('link');
      await expect(rows).toHaveCount(2);
      await expect(rows.nth(0)).toHaveText('AUK.LStop moved from £1.20 to £1.25');
      await expect(rows.nth(1)).toHaveText('ZUSStop moved from $85.00 to $90.50');
      await expect(stops.getByTestId('today-item-stops-OLD')).toHaveCount(0);
      await expect(stops.getByTestId('today-item-stops-NVR')).toHaveCount(0);
      await expect(stops.getByTestId('today-item-stops-LOW')).toHaveCount(0);
      await expect(page.getByTestId('today-quiet')).toHaveCount(0);
    });

    test(`SC-TL-09c (${theme}): a move older than the previous weekday does not show and leaves the quiet-day line`, async ({ page }) => {
      await mockSources(page, { positions: { body: [moved('OLD', '2026-11-05', 70, 75)] } });
      await gotoDashboard(page);
      await expect(page.getByTestId('today-quiet')).toBeVisible();
      await expect(group(page, 'stops')).toHaveCount(0);
    });

    test(`SC-TL-09b (${theme}): more than 5 stops moved show 5 rows and "+N more" to Positions`, async ({ page }) => {
      const tickers = ['A', 'B', 'C', 'D', 'E', 'F', 'G'];
      await mockSources(page, { positions: { body: tickers.map((t) => moved(`MV${t}`, TODAY, 80, 85)) } });
      await gotoDashboard(page);
      const stops = group(page, 'stops');
      await expect(stops.getByTestId('today-header')).toHaveText('Stops moved · 7');
      await expect(stops.locator('[data-testid^="today-item-stops-"]')).toHaveCount(5);
      await expect(page.getByTestId('today-overflow-stops')).toHaveText('+2 more');
      await expect(page.getByTestId('today-overflow-stops')).toHaveAttribute('href', '#/Positions');
    });

    test(`SC-TL-10 (${theme}): a stops moved row links to /Positions?position={id}`, async ({ page }) => {
      await mockSources(page, { positions: { body: [moved('MOV', TODAY, 80, 85)] } });
      await gotoDashboard(page);
      const row = page.getByTestId('today-item-stops-MOV');
      await expect(row).toHaveAttribute('href', '#/Positions?position=pos-MOV');
      await row.click();
      await expect(page).toHaveURL(/#\/Positions\?position=pos-MOV$/);
    });

    test(`SC-TL-STOPS (${theme}): the Stops moved group and any placeholder are absent while no position has stop_last_moved_date`, async ({ page }) => {
      await mockSources(page, {
        positions: { body: [riskOff('RSK'), graceLeft('GRC', 1)] },
        signals: { body: [signal('SIG')] },
      });
      await gotoDashboard(page);
      await expect(group(page, 'signals')).toBeVisible();
      await expect(group(page, 'stops')).toHaveCount(0);
      await expect(page.getByTestId('today-skeleton-stops')).toHaveCount(0);
      await expect(list(page)).not.toContainText(/stops? moved/i);
    });

    test(`SC-TL-35 (${theme}): the month-end row counts the outside holdings, under a header with no count`, async ({ page }) => {
      await mockSources(page, {
        positions: { body: [outside('OUA'), outside('OUB'), outside('INR', { in_top_ranking: true, momentum_rank: 2 })] },
      });
      await gotoDashboard(page);
      const rebalance = group(page, 'rebalance');
      await expect(rebalance.getByTestId('today-header')).toHaveText('Month-end rebalance');
      const row = rebalance.getByTestId('today-item-rebalance');
      await expect(row).toHaveText('Month-end rebalance on 11 Nov: 2 holdings outside the ranking');
      await expect(row).toHaveAttribute('href', '#/Positions');
      await expect(rebalance.getByRole('link')).toHaveCount(1);
      await expect(rebalance.getByRole('button')).toHaveCount(0);
    });

    test(`SC-TL-36 (${theme}): a ranking older than the previous weekday says so`, async ({ page }) => {
      await mockSources(page, { positions: { body: [outside('OUT', { ranking_run_date: '2026-11-05', trading_days_to_rebalance: 0, next_rebalance_date: TODAY })] } });
      await gotoDashboard(page);
      await expect(page.getByTestId('today-item-rebalance'))
        .toHaveText('Month-end rebalance on 9 Nov: 1 holding outside the ranking (ranking from 5 Nov)');
    });

    test(`SC-TL-37 (${theme}): no month-end row outside the window, with no ranking, or when exits due covers the holding`, async ({ page }) => {
      await mockSources(page, {
        positions: {
          body: [
            outside('FAR', { trading_days_to_rebalance: 3 }),
            outside('NUL', { in_top_ranking: null, ranking_run_date: null }),
            outside('RSK', { risk_off_exit: true }),
          ],
        },
      });
      await gotoDashboard(page);
      await expect(group(page, 'exits')).toContainText('RSK');
      await expect(group(page, 'rebalance')).toHaveCount(0);
      await expect(page.getByTestId('today-skeleton-rebalance')).toHaveCount(0);
    });

    test(`SC-TL-38 (${theme}): a due month-end row alone is not a quiet day; outside the window it is`, async ({ page }) => {
      const body = [outside('OUT')];
      await mockSources(page, { positions: { body } });
      await gotoDashboard(page);
      await expect(group(page, 'rebalance')).toBeVisible();
      await expect(page.getByTestId('today-quiet')).toHaveCount(0);
      body[0] = outside('OUT', { trading_days_to_rebalance: 3 });
      await page.reload();
      await expect(page.getByTestId('today-quiet')).toBeVisible();
      await expect(group(page, 'rebalance')).toHaveCount(0);
    });
  });
}

// ST-92 (BLG-QA-263, v9.22): the window is today and the previous weekday, by UTC date.
const WINDOW_DATES = ['2026-11-05', '2026-11-06', '2026-11-07', '2026-11-08', '2026-11-09', '2026-11-10', '2026-11-11', '2026-11-12', '2026-11-13', '2026-11-14', '2026-11-15'];

async function expectStopsShown(page, clock, dates) {
  await page.clock.setFixedTime(new Date(clock));
  await mockSources(page, { positions: { body: WINDOW_DATES.map((d) => moved(`D${d.slice(5)}`, d, 80, 85)) } });
  await gotoDashboard(page);
  const rows = group(page, 'stops').locator('[data-testid^="today-item-stops-"]');
  // Exact set: every dated move that is not listed is asserted absent.
  await expect(rows).toHaveCount(dates.length);
  expect(await rows.evaluateAll((els) => els.map((el) => el.dataset.testid))).toEqual(
    dates.map((d) => `today-item-stops-D${d.slice(5)}`)
  );
}

for (const [day, clock, dates] of [
  ['Tuesday: Monday and today, not Friday', '2026-11-10T12:00:00Z', ['2026-11-09', '2026-11-10']],
  ['Saturday: Friday and today, not Thursday', '2026-11-14T12:00:00Z', ['2026-11-13', '2026-11-14']],
  ['Sunday: Friday and today, not Saturday', '2026-11-15T12:00:00Z', ['2026-11-13', '2026-11-15']],
]) {
  test(`SC-TL-09d: stops moved on a ${day}`, async ({ page }) => {
    await expectStopsShown(page, clock, dates);
  });
}

for (const [timezoneId, clock, localDay, dates] of [
  // UTC is already Wednesday 11 Nov while New York is still on Tuesday 10.
  ['America/New_York', '2026-11-11T00:30:00Z', 10, ['2026-11-10', '2026-11-11']],
  // UTC is still Tuesday 10 Nov while Tokyo is already on Wednesday 11.
  ['Asia/Tokyo', '2026-11-10T23:30:00Z', 11, ['2026-11-09', '2026-11-10']],
]) {
  test.describe(`near UTC midnight in ${timezoneId}`, () => {
    test.use({ timezoneId });

    test(`SC-TL-09e (${timezoneId}): stops moved uses the UTC date, not the local one`, async ({ page }) => {
      await expectStopsShown(page, clock, dates);
      expect(await page.evaluate(() => new Date().getDate())).toBe(localDay);
    });
  });
}
