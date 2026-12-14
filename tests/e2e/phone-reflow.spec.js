/**
 * Phone reflow: every route at 320 × 640 — Playwright, project "phone-320"
 * ST-20 (EPIC-02, v9.19, BLG-QA-272). WCAG 2.2 SC 1.4.10 Reflow: content at
 * 320 CSS px wide must not need horizontal page scrolling.
 *
 * Covers:
 *   SC-PHR-01  Each route (every page route, the notification views, Research
 *              landing and ticker, ticker universe, and the not-found page), with
 *              populated data, has no horizontal page scroll at 320 × 640.
 *
 * Redirect routes (/Dashboard, /Reports, /PerformanceAnalytics, /StrategyBenchmark,
 * /TradeReflection, /RedFlagJournal, /TickerUniverse, /NotificationPreferences)
 * land on pages in this list and are not repeated.
 *
 * Known failures at introduction are marked test.fail() with their backlog item
 * in KNOWN_FAILURES, so they run and are reported, not skipped. When a fix lands
 * the test passes, test.fail() turns that into a failure, and the entry is removed.
 *
 * "No horizontal page scroll": the document's scrollWidth is not wider than the
 * 320 px viewport. Scrolling inside a table's own overflow container is allowed
 * (SC 1.4.10 exempts content that needs two dimensions, such as data tables); the
 * page itself must not scroll sideways. On failure the message lists the widest
 * elements that reach past the right edge.
 *
 * Data: fixtures/routed-pages-populated.js (each payload copied from the page's
 * own spec) and fixtures/positions-table.js.
 */

'use strict';

const { test, expect } = require('./fixtures/api-status-guard');
const routed = require('./fixtures/routed-pages-populated');
const { makePosition, stubPositionsPage } = require('./fixtures/positions-table');

const API = 'http://localhost:8000';
const json = (body, status = 200) => ({ status, contentType: 'application/json', body: JSON.stringify(body) });
const day = (n) => new Date(Date.now() - n * 86400000).toISOString().slice(0, 10);

const OPEN = [
  makePosition({ id: 'pos-a', ticker: 'AAPL', market: 'US' }),
  makePosition({ id: 'pos-b', ticker: 'BARC.L', market: 'UK', fx_rate: 1, live_fx_rate: 1 }),
];

async function mockDashboard(page) {
  await routed.catchAll(page);
  await page.route(`${API}/positions`, (r) => r.fulfill(json(OPEN)));
  await page.route(`${API}/signals`, (r) => r.fulfill(json([{ id: 'sig-1', ticker: 'MSFT', market: 'US', status: 'new', signal_date: day(0), rank: 1 }])));
}

async function mockPositions(page) {
  await routed.catchAll(page);
  await stubPositionsPage(page, OPEN);
}

const TRADE = (id, ticker, market) => ({
  id, ticker, market, entry_date: day(30), exit_date: day(10), shares: 10, entry_price: 100, exit_price: 120,
  pnl: 114.08, pnl_pct: 14.19, pnl_percent: 14.19, holding_days: 20, exit_reason: 'Target Reached', entry_note: null,
  exit_note: null, tags: ['breakout'], fill_price: 100.2, slippage_pct: 0.2, fee_drag_pct: 0.54, commission_gbp: null,
  spread_cost_gbp: null, net_r_multiple: null, rules_followed: true, rules_broken: [],
  price_effect_gbp: null, fx_effect_gbp: null, fees_gbp: 9.0,
});

async function mockTradeHistory(page) {
  await routed.catchAll(page);
  const trades = [TRADE('t1', 'AAPL', 'US'), TRADE('t2', 'BARC.L', 'UK'), TRADE('t3', 'MSFT', 'US')];
  await page.route(/localhost:8000\/trades(\?|$)/, (r) =>
    r.fulfill(json({ status: 'ok', data: { total_trades: 3, win_rate: 100, total_pnl: 342.24, avg_slippage_pct: 0.2, avg_fee_drag_pct: 0.54, trades } })));
}

// GET /notifications/preferences → data.preferences; GET /alerts/history →
// data.evaluations (shapes from custom-price-alerts.spec.js and alert-nav-badge.spec.js).
// The catch-all's data: [] crashes both views (no page error boundary yet, BLG-FE-324).
async function mockNotificationPreferences(page) {
  await routed.catchAll(page);
  await page.route(`${API}/notifications/preferences`, (r) => r.fulfill(json({
    status: 'ok',
    data: { preferences: [{ alert_type: 'stop_loss_approach', email_enabled: true }, { alert_type: 'grace_period_warning', email_enabled: false }] },
  })));
}

async function mockNotificationsHistory(page) {
  await routed.mockNotifications(page);
  const ev = (id, rule_type, symbol, hoursAgo) => ({
    id, evaluation_timestamp: new Date(Date.now() - hoursAgo * 3600000).toISOString(),
    rule_type, symbol, triggered: true, notification_sent: true, values_compared: {},
  });
  await page.route(/localhost:8000\/alerts\/history/, (r) => r.fulfill(json({
    status: 'ok',
    data: { evaluations: [ev('e1', 'stop_loss_approach', 'AAPL', 1), ev('e2', 'grace_period_warning', 'BARC.L', 30)], total: 2 },
  })));
}

// [name, route, mock]
const ROUTES = [
  ['Dashboard', '/#/', mockDashboard],
  ['Positions', '/#/Positions', mockPositions],
  ['Signals', '/#/Signals', routed.mockSignals],
  ['TradeEntry', '/#/TradeEntry', routed.catchAll],
  ['TradePlan', '/#/TradePlan?ticker=AAPL&market=US', routed.mockWhatIfSizing],
  ['TradePlans', '/#/TradePlans', routed.mockTradePlans],
  ['TradeHistory', '/#/TradeHistory', mockTradeHistory],
  ['Performance', '/#/Performance', routed.mockPerformance],
  ['RiskDashboard', '/#/RiskDashboard', routed.mockRiskDashboard],
  ['Watchlist', '/#/Watchlist', routed.mockWatchlist],
  ['Screener', '/#/Screener', routed.mockScreener],
  ['Journal', '/#/Journal', routed.mockJournal],
  ['WeeklyDigest', '/#/WeeklyDigest', routed.catchAll],
  ['Replay', '/#/Replay', routed.catchAll],
  ['Research', '/#/Research', routed.catchAll],
  ['ResearchTicker', '/#/research/AAPL', routed.mockResearch],
  ['Settings', '/#/Settings', routed.catchAll],
  ['TickerUniverse', '/#/settings/ticker-universe', routed.mockTickerUniverse],
  ['SystemStatus', '/#/SystemStatus', routed.mockSystemStatus],
  ['Notifications', '/#/notifications', routed.mockNotifications],
  ['NotificationPreferences', '/#/notifications/preferences', mockNotificationPreferences],
  ['NotificationsHistory', '/#/notifications/history', mockNotificationsHistory],
  ['Help', '/#/Help', routed.catchAll],
  ['NotFound', '/#/no-such-page', routed.catchAll],
];

// Routes that scroll sideways at 320 px when this spec was introduced (ST-20,
// 2026-12-11), each with the backlog item that fixes it. Remove an entry when
// its fix lands.
const KNOWN_FAILURES = {
  Signals: 'BLG-FE-357: a new signal card\'s action row (Add to Watchlist, Dismiss) does not wrap',
  Performance: 'BLG-FE-357: the Tax year PDF/CSV button row and the Monthly heatmap legend do not wrap',
};

test.beforeEach(async ({ page }) => {
  await page.addInitScript(() => window.localStorage.setItem('command-palette-tooltip-seen', 'true'));
});

for (const [name, route, mock] of ROUTES) {
  test(`SC-PHR-01 ${name}: no horizontal page scroll at 320 px (${route})`, async ({ page }) => {
    if (KNOWN_FAILURES[name]) {
      test.info().annotations.push({ type: 'known-failure', description: KNOWN_FAILURES[name] });
      test.fail(true, KNOWN_FAILURES[name]);
    }
    expect(page.viewportSize()).toEqual({ width: 320, height: 640 });
    // An uncaught render error blanks the app; fail on it rather than racing the measurement.
    const pageErrors = [];
    page.on('pageerror', (e) => pageErrors.push(e.message));
    await mock(page);
    await page.goto(route);
    // The page is a lazy chunk: wait for its content, not just the shell.
    await expect(page.locator('h1').first()).toBeVisible({ timeout: 15000 });
    await page.waitForLoadState('networkidle');
    // Let entrance animations and late data settle before measuring.
    await page.waitForTimeout(500);

    const result = await page.evaluate((width) => {
      const scrollWidth = Math.max(document.documentElement.scrollWidth, document.body.scrollWidth);
      const reachesPast = (el) => {
        const r = el.getBoundingClientRect();
        return r.width > 0 && r.right > width + 1;
      };
      // Inside a container that scrolls or clips on its own (allowed), or fixed
      // to the viewport (it widens with the layout viewport; not a cause).
      const excluded = (el) => {
        for (let p = el; p && p !== document.body; p = p.parentElement) {
          const cs = getComputedStyle(p);
          if (cs.position === 'fixed') return true;
          if (p !== el && ['auto', 'scroll', 'hidden', 'clip'].includes(cs.overflowX)) return true;
        }
        return false;
      };
      const offenders = [];
      for (const el of document.querySelectorAll('body *')) {
        if (!reachesPast(el) || excluded(el)) continue;
        // Report the innermost cause: skip an element whose child also reaches past.
        if ([...el.children].some((c) => reachesPast(c))) continue;
        const id = el.getAttribute('data-testid');
        const cls = typeof el.className === 'string' ? el.className.split(/\s+/).slice(0, 4).join('.') : '';
        offenders.push({
          el: `${el.tagName.toLowerCase()}${id ? `[data-testid=${id}]` : ''}${cls ? `.${cls}` : ''}`,
          right: Math.round(el.getBoundingClientRect().right),
          text: (el.textContent || '').trim().slice(0, 40),
        });
      }
      offenders.sort((a, b) => b.right - a.right);
      return { width, scrollWidth, offenders: offenders.slice(0, 5) };
    }, page.viewportSize().width);
    expect(pageErrors, `${name} threw while rendering`).toEqual([]);
    expect(result.scrollWidth, `${name} scrolls sideways at 320 px; widest: ${JSON.stringify(result.offenders)}`)
      .toBeLessThanOrEqual(result.width);
  });
}
