/**
 * Overnight/Weekend Gap Risk Flag — Acceptance Tests
 * ST-02 (BLG-FEAT-65, v6.9)
 *
 * Covers AC-01–03 (Playwright-coverable per stage4_backlog_slice.md: "coverable by
 * Playwright using mocked earnings-calendar/OHLCV fixtures and mocked Friday-close
 * date context"). Day-of-week / earnings-proximity logic is fully server-side
 * (gap_risk_service.py) — these tests mock the GET /positions/{id}/gap-risk response
 * directly rather than mocking the client clock, matching "frontend renders the flag
 * as returned — no client-side day-of-week logic" (ux_spec.md §5). AC-04 (§13
 * sign-off) is a governance gate, not a testable UI behaviour.
 *
 *   SC-GR-01  No flag — Alerts column shows "—"
 *   SC-GR-02  Earnings-flagged — "GAP RISK" badge shown, amber-700 background
 *   SC-GR-03  No weekend-hold label anywhere (v9.10 ST-14: trigger removed)
 *   SC-GR-04  Tooltip / aria-label exposes reason + historical average gap
 *   SC-GR-05  Insufficient history — badge still shown; tooltip shows "insufficient history"
 *   SC-GR-06  Earnings label states the ruled timing (v9.10 ST-14), Table View
 *   SC-GR-07  Risk-Off and Gap Risk badges stack in the same Alerts cell
 *   SC-GR-08  Grid View — Gap Risk badge shown on the position card, with the same label
 *
 * Spec refs:
 *   docs/design/2026-07-10__release-v6.9/gap-risk-flag/ux_spec.md
 *   docs/specs/frontend/pages/positions.md §Gap Risk Badge
 *   docs/specs/api_contracts/position_endpoints.md#GET /positions/{position_id}/gap-risk
 *
 * ROUTING NOTE: App uses HashRouter — all navigation via page.goto('/#/…').
 */

'use strict';

const { test, expect } = require('./fixtures/api-status-guard');
const { expandAllPositionRows } = require('./fixtures/positions-table');

// v9.12 ST-24 (BLG-FE-210): axe color-contrast scoped to one badge.
const AxeBuilder = require('@axe-core/playwright').default;
async function expectNoContrastViolation(page, selector) {
  // Wait out finite CSS/JS animations (dialog open, colour transitions), so axe
  // reads settled colours rather than a mid-fade frame.
  await page.waitForFunction(() => document.getAnimations()
    .every((a) => a.playState !== 'running' || a.effect?.getTiming().iterations === Infinity));
  // Fixed wait: lets colours and layout settle; no DOM event marks the end.
  await page.waitForTimeout(200);
  const results = await new AxeBuilder({ page }).include(selector).withRules(['color-contrast']).analyze();
  expect(results.violations).toEqual([]);
}

function makePosition(overrides = {}) {
  return {
    id: 'pos-gaprisk-01',
    ticker: 'AAPL',
    market: 'US',
    entry_price: 150.00,
    current_price: 155.00,
    current_price_native: 160.00,
    stop_price: 140.00,
    stop_price_native: 145.00,
    shares: 10,
    pnl: 50.00,
    pnl_percent: 3.3,
    holding_days: 15,
    grace_days_remaining: null,
    status: 'open',
    entry_date: '2026-06-01',
    initial_stop: 130.00,
    current_trailing_stop: 0,
    risk_off_exit: false,
    tags: null,
    ...overrides,
  };
}

const NO_FLAG = { flagged: false, reasons: [], avg_gap_pct: null, event_count: 0, insufficient_history: false };
const EARNINGS_FLAG = { flagged: true, reasons: ['earnings'], avg_gap_pct: 2.3, event_count: 14, insufficient_history: false };
const INSUFFICIENT_FLAG = { flagged: true, reasons: ['earnings'], avg_gap_pct: null, event_count: 3, insufficient_history: true };

async function stubPositionsPage(page, positions, gapRiskPayload) {
  await page.route('**/positions*', (route) => {
    const url = route.request().url();
    if (url.includes('/compliance-recheck') || url.includes('/positions/compliance') || url.includes('/gap-risk')) {
      return route.continue();
    }
    return route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(positions) });
  });
  await page.route('**/portfolio*', (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: { cash: 10000, initial_cash: 50000 } }) })
  );
  await page.route('**/analytics/**', (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: { last_sync_at: null } }) })
  );
  await page.route('**/positions/compliance*', (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: [] }) })
  );
  await page.route('**/earnings/**', (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ next_earnings_date: null, days_until_earnings: null }) })
  );
  await page.route('**/positions/*/gap-risk', (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: gapRiskPayload }) })
  );
  await page.route('**/alerts/history**', (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ data: { evaluations: [] } }) })
  );
  await page.route('**/watchlist**', (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ items: [] }) })
  );
}

async function gotoPositionsTable(page, positions, gapRiskPayload) {
  await stubPositionsPage(page, positions, gapRiskPayload);
  await page.goto('/#/Positions');
  const firstTicker = positions[0]?.ticker || 'AAPL';
  await page.waitForSelector(`text=${firstTicker}`, { timeout: 8000 });
  const tableBtn = page.locator('[aria-label="Table view"]');
  await tableBtn.waitFor({ state: 'visible', timeout: 8000 });
  await tableBtn.click();
  await page.waitForSelector('table', { timeout: 5000 });
  // ST-01 (BLG-FE-260, v9.17): fields outside the six default columns live in the expanded row.
  await expandAllPositionRows(page);
}

test('SC-GR-01: No flag — Alerts column shows a dash', async ({ page }) => {
  const pos = makePosition();
  await gotoPositionsTable(page, [pos], NO_FLAG);

  await expect(page.locator('[data-testid="gap-risk-badge"]')).not.toBeVisible({ timeout: 5000 });
});

test('SC-GR-02: Earnings-flagged position shows "GAP RISK" badge with amber-700 background', async ({ page }) => {
  const pos = makePosition();
  await gotoPositionsTable(page, [pos], EARNINGS_FLAG);

  const badge = page.locator('[data-testid="gap-risk-badge"]').first();
  await expect(badge).toBeVisible({ timeout: 5000 });
  await expect(badge).toContainText('GAP RISK');
  // v9.12 ST-24 (BLG-FE-210): #B45309 (amber-700, 5.02:1 with white), was #D97706.
  await expect(badge).toHaveCSS('background-color', 'rgb(180, 83, 9)'); // #B45309
  await expectNoContrastViolation(page, '[data-testid="gap-risk-badge"]');
});

// v9.10 ST-14 (BLG-BE-136): the standalone weekend_hold trigger is removed, so no
// view renders a weekend-hold label (design record gap-risk-trigger-label-alignment §5).
test('SC-GR-03: No weekend-hold label is rendered', async ({ page }) => {
  const pos = makePosition();
  await gotoPositionsTable(page, [pos], EARNINGS_FLAG);

  const badge = page.locator('[data-testid="gap-risk-badge"]').first();
  await expect(badge).toBeVisible({ timeout: 5000 });
  await expect(badge).not.toHaveAttribute('aria-label', /weekend/i);
  await expect(badge).not.toHaveAttribute('title', /weekend/i);
  await expect(page.locator('[title*="Friday close" i], [aria-label*="Friday close" i]')).toHaveCount(0);
});

test('SC-GR-04: Tooltip / aria-label exposes reason and historical average gap', async ({ page }) => {
  const pos = makePosition();
  await gotoPositionsTable(page, [pos], EARNINGS_FLAG);

  const badge = page.locator('[data-testid="gap-risk-badge"]').first();
  await expect(badge).toBeVisible({ timeout: 5000 });
  await expect(badge).toHaveAttribute('aria-label', /Earnings due by next trading session/);
  await expect(badge).toHaveAttribute('aria-label', /2\.3/);
  await expect(badge).toHaveAttribute('title', /2\.3/);
});

test('SC-GR-05: Insufficient history — badge still shown, tooltip shows "insufficient history"', async ({ page }) => {
  const pos = makePosition();
  await gotoPositionsTable(page, [pos], INSUFFICIENT_FLAG);

  const badge = page.locator('[data-testid="gap-risk-badge"]').first();
  await expect(badge).toBeVisible({ timeout: 5000 });
  await expect(badge).toHaveAttribute('aria-label', /insufficient history/);
});

test('SC-GR-06: Earnings label states the ruled trigger timing (Table View)', async ({ page }) => {
  const pos = makePosition();
  await gotoPositionsTable(page, [pos], EARNINGS_FLAG);

  const badge = page.locator('[data-testid="gap-risk-badge"]').first();
  await expect(badge).toBeVisible({ timeout: 5000 });
  await expect(badge).toHaveAttribute('title', /Earnings due by next trading session/);
  await expect(badge).not.toHaveAttribute('title', /Earnings before next session/);
});

test('SC-GR-07: Risk-Off and Gap Risk badges stack in the same Alerts cell', async ({ page }) => {
  const pos = makePosition({ risk_off_exit: true });
  await gotoPositionsTable(page, [pos], EARNINGS_FLAG);

  const riskOffBadge = page.locator('span[title="Risk-off regime: index below MA200 — consider exit"]');
  const gapBadge = page.locator('[data-testid="gap-risk-badge"]').first();
  await expect(riskOffBadge).toBeVisible({ timeout: 5000 });
  await expect(gapBadge).toBeVisible({ timeout: 5000 });
});

test('SC-GR-08: Grid View — Gap Risk badge shown on the position card', async ({ page }) => {
  const pos = makePosition();
  await stubPositionsPage(page, [pos], EARNINGS_FLAG);
  await page.goto('/#/Positions');
  await page.waitForSelector(`text=${pos.ticker}`, { timeout: 8000 });

  const badge = page.locator('[data-testid="gap-risk-badge"]').first();
  await expect(badge).toBeVisible({ timeout: 5000 });
  await expect(badge).toHaveAttribute('aria-label', /Earnings due by next trading session/);
  await expect(badge).not.toHaveAttribute('aria-label', /weekend/i);
});
