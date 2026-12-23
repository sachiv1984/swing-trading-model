/**
 * SI-02 Gate Status Section — Reports Page, Tax Year P&L tab (ST-06, BLG-FEAT-71, EPIC-02, v6.8)
 *
 * Design source: docs/design/2026-07-08__release-v6.8/si02-gate-visibility-indicator/ux_spec.md
 * Spec: docs/specs/frontend/pages/reports.md §SI-02 Gate Status
 *
 * Covers observable AC (ST-06 AC-05):
 *   SC-SI02-01  Section renders collapsed by default; expands on toggle click; the toggle reports
 *               aria-expanded and names the body in aria-controls (ST-11, v9.21, BLG-FE-238)
 *   SC-SI02-02  Total closed trades and linked-to-a-trade-plan counts displayed
 *   SC-SI02-03  3 gate condition badges render MET/NOT MET per live data
 *   SC-SI02-04  Values sourced live — not hardcoded (reflects ST-01/BLG-BE-46 finding as-is)
 *   SC-SI02-05  Error state does not block rest of Reports page
 *   SC-SI02-09  Insufficient-data streak stat cards shown when applicable (ST-05, EPIC-01, v8.2, BLG-FEAT-86)
 *   SC-SI02-10  Streak stat cards omitted when not applicable
 *   SC-SI02-11  Streak displays "+" suffix when capped
 *
 * Infrastructure: Playwright page.route() network interception. No live backend required.
 * ROUTING NOTE: App uses HashRouter — navigate via page.goto('/#/Performance?section=reports'), then click
 * the "Tax Year P&L" tab (default tab is "Performance").
 */

'use strict';

const { test, expect } = require('./fixtures/api-status-guard');

const API = 'http://localhost:8000';

const TAX_YEAR_REPORT_EMPTY = {
  status: 'ok',
  data: {
    tax_year_label: '2026/27',
    summary: {
      total_realised_pnl: 0,
      total_gross_profit: 0,
      total_gross_loss: 0,
      win_rate: 0,
      total_closed_trades: 0,
      estimated_unrealised_pnl: null,
      unrealised_note: '',
    },
    trades: [],
  },
};

async function mockFallback(page) {
  await page.route(new RegExp(`${API}/`), (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: [] }) })
  );
}

async function mockTaxYearReport(page) {
  await page.route(new RegExp(`${API}/reports/tax-year`), (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(TAX_YEAR_REPORT_EMPTY) })
  );
}

async function mockTrades(page, totalTrades) {
  await page.route(`${API}/trades`, (route) =>
    route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({ status: 'ok', data: { total_trades: totalTrades, win_rate: 0, total_pnl: 0, trades: [] } }),
    })
  );
}

async function mockTradePlans(page, plans) {
  await page.route(`${API}/trade-plans`, (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: plans }) })
  );
}

async function mockArc5Compliance(page, tradePlanAdherenceRate) {
  await page.route(new RegExp(`${API}/analytics/arc5-compliance`), (route) =>
    route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({
        status: 'ok',
        data: {
          period: '7d',
          validation_pass_rate_by_rule: {},
          events_per_week: 0,
          override_rate: null,
          top_rule_breach: null,
          trade_plan_adherence_rate: tradePlanAdherenceRate,
        },
      }),
    })
  );
}

async function mockBehaviouralDrift(page, data) {
  await page.route(new RegExp(`${API}/analytics/behavioural-drift`), (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data }) })
  );
}

async function gotoTaxYearTab(page) {
  await page.goto('/#/Performance?section=reports');
  await page.getByRole('tab', { name: 'Tax year' }).click();
  await expect(page.getByTestId('si02-gate-status-section')).toBeVisible({ timeout: 10000 });
}

test('SC-SI02-01: Section renders collapsed by default; expands on toggle click', async ({ page }) => {
  await mockFallback(page);
  await mockTaxYearReport(page);
  await mockTrades(page, 20);
  await mockTradePlans(page, []);
  await mockArc5Compliance(page, 0);
  await gotoTaxYearTab(page);

  await expect(page.getByText('Total Closed Trades', { exact: true })).not.toBeVisible();

  const toggle = page.getByTestId('si02-gate-status-toggle');
  await expect(toggle).toHaveAttribute('aria-expanded', 'false');
  await toggle.click();
  await expect(toggle).toHaveAttribute('aria-expanded', 'true');
  const body = page.locator(`[id="${await toggle.getAttribute('aria-controls')}"]`);
  await expect(body.getByText('Total Closed Trades', { exact: true })).toBeVisible({ timeout: 5000 });
  await toggle.click();
  await expect(toggle).toHaveAttribute('aria-expanded', 'false');
  await expect(body).toHaveCount(0);
});

test('SC-SI02-02: Total and linked closed-trade counts displayed live (BLG-BE-46 pre-fix: 20 total, 0 linked)', async ({ page }) => {
  await mockFallback(page);
  await mockTaxYearReport(page);
  await mockTrades(page, 20);
  await mockTradePlans(page, [
    { id: 'p1', ticker: 'AAPL', position_id: null },
    { id: 'p2', ticker: 'MSFT', position_id: null },
  ]);
  await mockArc5Compliance(page, 0);
  await gotoTaxYearTab(page);
  await page.getByTestId('si02-gate-status-toggle').click();

  await expect(page.getByText('20 total closed trades')).toBeVisible({ timeout: 5000 });
  await expect(page.getByText('0 linked to a trade plan')).toBeVisible();
});

test('SC-SI02-03: All 3 conditions show NOT MET when 0 trades are linked', async ({ page }) => {
  await mockFallback(page);
  await mockTaxYearReport(page);
  await mockTrades(page, 20);
  await mockTradePlans(page, [{ id: 'p1', ticker: 'AAPL', position_id: null }]);
  await mockArc5Compliance(page, 0);
  await gotoTaxYearTab(page);
  await page.getByTestId('si02-gate-status-toggle').click();

  await expect(page.getByText('20 total closed trades')).toBeVisible({ timeout: 5000 });
  const notMetBadges = page.getByText('NOT MET');
  await expect(notMetBadges).toHaveCount(2); // condition 2 (linked<20) and condition 3 (adherence=0)
  await expect(page.getByText('MET', { exact: true })).toHaveCount(1); // condition 1 (total>=20)
});

test('SC-SI02-04: Conditions show MET once trades are linked and adherence is positive', async ({ page }) => {
  await mockFallback(page);
  await mockTaxYearReport(page);
  await mockTrades(page, 20);
  const linkedPlans = Array.from({ length: 20 }, (_, i) => ({ id: `p${i}`, ticker: 'AAPL', status: 'closed', position_id: `pos-${i}` }));
  await mockTradePlans(page, linkedPlans);
  await mockArc5Compliance(page, 1.0);
  await gotoTaxYearTab(page);
  await page.getByTestId('si02-gate-status-toggle').click();

  await expect(page.getByText('20 total closed trades')).toBeVisible({ timeout: 5000 });
  await expect(page.getByText('20 linked to a trade plan')).toBeVisible();
  await expect(page.getByText('MET', { exact: true })).toHaveCount(3);
});

test('SC-SI02-06: An active (not closed) plan with position_id set is not counted as linked', async ({ page }) => {
  await mockFallback(page);
  await mockTaxYearReport(page);
  await mockTrades(page, 20);
  await mockTradePlans(page, [
    // Linked to a position but still "active" — must NOT count per reports.md
    // §SI-02 Gate Status: "GET /trade-plans closed, position_id non-null count".
    { id: 'p1', ticker: 'AAPL', status: 'active', position_id: 'pos-1' },
    { id: 'p2', ticker: 'MSFT', status: 'closed', position_id: 'pos-2' },
  ]);
  await mockArc5Compliance(page, 0.5);
  await gotoTaxYearTab(page);
  await page.getByTestId('si02-gate-status-toggle').click();

  await expect(page.getByText('20 total closed trades')).toBeVisible({ timeout: 5000 });
  await expect(page.getByText('1 linked to a trade plan')).toBeVisible();
});

test('SC-SI02-07: Condition 3 (trade plan adherence) is NOT MET just below the 50% threshold (ST-14, BLG-SPEC-72)', async ({ page }) => {
  await mockFallback(page);
  await mockTaxYearReport(page);
  await mockTrades(page, 20);
  const linkedPlans = Array.from({ length: 20 }, (_, i) => ({ id: `p${i}`, ticker: 'AAPL', status: 'closed', position_id: `pos-${i}` }));
  await mockTradePlans(page, linkedPlans);
  await mockArc5Compliance(page, 0.49);
  await gotoTaxYearTab(page);
  await page.getByTestId('si02-gate-status-toggle').click();

  await expect(page.getByText('20 total closed trades')).toBeVisible({ timeout: 5000 });
  // Conditions 1 and 2 both MET (20 total, 20 linked); condition 3 NOT MET (0.49 < 0.50)
  await expect(page.getByText('MET', { exact: true })).toHaveCount(2);
  await expect(page.getByText('NOT MET')).toHaveCount(1);
});

test('SC-SI02-08: Condition 3 (trade plan adherence) is MET at exactly the 50% threshold (ST-14, BLG-SPEC-72)', async ({ page }) => {
  await mockFallback(page);
  await mockTaxYearReport(page);
  await mockTrades(page, 20);
  const linkedPlans = Array.from({ length: 20 }, (_, i) => ({ id: `p${i}`, ticker: 'AAPL', status: 'closed', position_id: `pos-${i}` }));
  await mockTradePlans(page, linkedPlans);
  await mockArc5Compliance(page, 0.50);
  await gotoTaxYearTab(page);
  await page.getByTestId('si02-gate-status-toggle').click();

  await expect(page.getByText('20 total closed trades')).toBeVisible({ timeout: 5000 });
  // All 3 conditions MET (0.50 >= 0.50, inclusive threshold)
  await expect(page.getByText('MET', { exact: true })).toHaveCount(3);
});

test('SC-SI02-05: Error state shown without blocking rest of Reports page', async ({ page }) => {
  await mockFallback(page);
  await mockTaxYearReport(page);
  await page.route(`${API}/trades`, (route) => route.fulfill({ status: 500, contentType: 'application/json', body: JSON.stringify({ status: 'error', message: 'fail' }) }));
  await mockTradePlans(page, []);
  await mockArc5Compliance(page, 0);
  await gotoTaxYearTab(page);
  await page.getByTestId('si02-gate-status-toggle').click();

  await expect(page.getByText(/unable to load gate status/i)).toBeVisible({ timeout: 5000 });
  // Rest of the page (Scope Note) still renders
  await expect(page.getByText(/UK tax year only/i)).toBeVisible();
});

test('SC-SI02-09: Insufficient-data streak stat cards shown when behavioural-drift status is insufficient_data (ST-05, EPIC-01, v8.2, BLG-FEAT-86)', async ({ page }) => {
  await mockFallback(page);
  await mockTaxYearReport(page);
  await mockTrades(page, 4);
  await mockTradePlans(page, []);
  await mockArc5Compliance(page, 0);
  await mockBehaviouralDrift(page, {
    status: 'insufficient_data',
    analysis_window_days: 90,
    trade_count_in_window: 4,
    metrics: [],
    computed_at: '2026-08-04T12:00:00Z',
    insufficient_data_streak_days: 11,
    streak_capped: false,
    trade_count_trend: 'flat',
  });
  await gotoTaxYearTab(page);
  await page.getByTestId('si02-gate-status-toggle').click();

  await expect(page.getByTestId('si02-insufficient-data-streak')).toBeVisible({ timeout: 5000 });
  await expect(page.getByTestId('si02-streak-days')).toHaveText('11 days');
  await expect(page.getByTestId('si02-trend')).toHaveText('flat');
});

test('SC-SI02-10: Streak stat cards omitted when behavioural-drift status is not insufficient_data', async ({ page }) => {
  await mockFallback(page);
  await mockTaxYearReport(page);
  await mockTrades(page, 20);
  await mockTradePlans(page, []);
  await mockArc5Compliance(page, 0.5);
  await mockBehaviouralDrift(page, {
    status: 'no_drift',
    analysis_window_days: 90,
    trade_count_in_window: 20,
    metrics: [],
    computed_at: '2026-08-04T12:00:00Z',
  });
  await gotoTaxYearTab(page);
  await page.getByTestId('si02-gate-status-toggle').click();

  await expect(page.getByText('20 total closed trades')).toBeVisible({ timeout: 5000 });
  await expect(page.getByTestId('si02-insufficient-data-streak')).not.toBeVisible();
});

test('SC-SI02-11: Streak displays "+" suffix when capped', async ({ page }) => {
  await mockFallback(page);
  await mockTaxYearReport(page);
  await mockTrades(page, 0);
  await mockTradePlans(page, []);
  await mockArc5Compliance(page, 0);
  await mockBehaviouralDrift(page, {
    status: 'insufficient_data',
    analysis_window_days: 90,
    trade_count_in_window: 0,
    metrics: [],
    computed_at: '2026-08-04T12:00:00Z',
    insufficient_data_streak_days: 180,
    streak_capped: true,
    trade_count_trend: 'flat',
  });
  await gotoTaxYearTab(page);
  await page.getByTestId('si02-gate-status-toggle').click();

  await expect(page.getByTestId('si02-streak-days')).toHaveText('180+ days');
});
