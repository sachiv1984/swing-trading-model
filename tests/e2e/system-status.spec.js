/**
 * System Status Page — Playwright Tests
 * ST-07 (v2.7 EPIC-03 test gap closure)
 *
 * Covers frontend behaviour of SystemStatus.js:
 *   SC-SS-01: Pre-run state shows Run Tests button and "26 endpoints" placeholder
 *   SC-SS-02: Clicking Run Tests triggers POST /test/endpoints
 *   SC-SS-03: Alerts category section visible after tests run
 *   SC-SS-04: Notifications category section visible after tests run
 *   SC-SS-05: Digest category section visible after tests run
 *   SC-SS-06: Total endpoint count ≥ 26 shown after tests run
 *   SC-SS-07: Alerts/Notifications/Digest/price-alerts/saved-filters/changelog
 *             endpoints do NOT appear under "Other" (ST-18, EPIC-05, v7.10,
 *             BLG-FE-123 added the last 3)
 *   SC-SS-10: every /reports/* endpoint (the six in backend/routers/test.py) groups under Analytics,
 *             never "Other" (ST-28, EPIC-04, v9.14, BLG-FE-217; system_status.md v1.4)
 *   SC-SS-09: Stop Freshness panel (ST-10, EPIC-02, v9.13, BLG-SPEC-188) — formatted figures from
 *             GET /positions/stop-freshness, never-recalculated line only when m > 0, no-open-positions
 *             and unavailable states, Retry, Refresh Health and Auto-refresh (ST-04, EPIC-01, v9.21, BLG-FE-233), placement between Component Health Checks and Endpoint Tests
 *   SC-SS-11: skipped checks have their own count, note, row and category badge, and no part in the
 *             success rate; "—" when all are skipped (ST-40, EPIC-03, v9.22; system_status.md v1.6)
 *
 * Infrastructure:
 * - Playwright page.route() network interception. No live backend required.
 * - ROUTING NOTE: App uses HashRouter — navigate via page.goto('/#/SystemStatus').
 * - GET /health/detailed via useQuery (auto-run on mount)
 * - POST /test/endpoints via useMutation (triggered by "Run Tests" button click)
 *   Response: { summary: { total, passed, failed, errors, success_rate }, results: [...] }
 * - categorizeEndpoint() routes endpoint names to category labels:
 *   /alerts → Alerts, /notifications → Notifications, /digest → Digest
 * - apiFetch (raw fetch) is used — no { status, data } envelope detection.
 * - LIFO ordering: catch-all registered FIRST so specific mocks take precedence.
 */

'use strict';

const { test, expect } = require('./fixtures/api-status-guard');

const API = 'http://localhost:8000';

// ---------------------------------------------------------------------------
// Mock data
// ---------------------------------------------------------------------------

/** Minimal health response — causes page to show "Unknown" status (not a crash) */
const HEALTH_RESPONSE = {
  status: 'healthy',
  response_time_ms: 5.2,
  timestamp: '2026-04-15T10:00:00Z',
  checks: {},
};

/** 28-endpoint test results — satisfies ≥26 requirement.
 *  Includes at least one endpoint per targeted category
 *  (Alerts, Notifications, Digest) plus other categories.
 */
const TEST_RESULTS_RESPONSE = {
  summary: {
    total: 32,
    passed: 32,
    failed: 0,
    errors: 0,
    success_rate: 100.0,
  },
  results: [
    // Core (3) — includes GET /changelog/latest (ST-18, EPIC-05, v7.10, BLG-FE-123)
    { endpoint: 'GET /',                          status: 'pass', status_code: 200, response_time_ms: 3.1 },
    { endpoint: 'GET /health/detailed',           status: 'pass', status_code: 200, response_time_ms: 4.8 },
    { endpoint: 'GET /changelog/latest',          status: 'pass', status_code: 200, response_time_ms: 4.2 },
    // Analytics (3) — includes POST /replay/run (ST-04, EPIC-01, v9.8, BLG-FE-191:
    // categorizeEndpoint() previously had no /replay case, so it silently fell into "Other")
    { endpoint: 'GET /analytics/metrics',         status: 'pass', status_code: 200, response_time_ms: 12.3 },
    { endpoint: 'GET /analytics/summary',         status: 'pass', status_code: 200, response_time_ms: 9.7 },
    { endpoint: 'POST /replay/run',               status: 'pass', status_code: 200, response_time_ms: 15.0 },
    // Alerts (4) — includes GET /price-alerts (ST-18, EPIC-05, v7.10, BLG-FE-123)
    { endpoint: 'GET /alerts/rules',              status: 'pass', status_code: 200, response_time_ms: 7.2 },
    { endpoint: 'POST /alerts/rules',             status: 'pass', status_code: 201, response_time_ms: 8.5 },
    { endpoint: 'DELETE /alerts/rules/1',         status: 'pass', status_code: 200, response_time_ms: 6.1 },
    { endpoint: 'GET /price-alerts',              status: 'pass', status_code: 200, response_time_ms: 6.9 },
    // Notifications (3)
    { endpoint: 'GET /notifications',             status: 'pass', status_code: 200, response_time_ms: 5.9 },
    { endpoint: 'POST /notifications',            status: 'pass', status_code: 201, response_time_ms: 7.4 },
    { endpoint: 'PUT /notifications/1',           status: 'pass', status_code: 200, response_time_ms: 6.8 },
    // Digest (3)
    { endpoint: 'GET /digest/weekly',             status: 'pass', status_code: 200, response_time_ms: 11.2 },
    { endpoint: 'POST /digest/weekly',            status: 'pass', status_code: 201, response_time_ms: 9.3 },
    { endpoint: 'GET /digest/monthly',            status: 'pass', status_code: 200, response_time_ms: 10.5 },
    // Portfolio (3)
    { endpoint: 'GET /positions',                 status: 'pass', status_code: 200, response_time_ms: 8.1 },
    { endpoint: 'POST /positions',                status: 'pass', status_code: 201, response_time_ms: 9.6 },
    { endpoint: 'DELETE /positions/1',            status: 'pass', status_code: 200, response_time_ms: 7.3 },
    // Trading (4) — includes GET /saved-filters (ST-18, EPIC-05, v7.10, BLG-FE-123)
    { endpoint: 'GET /trades',                    status: 'pass', status_code: 200, response_time_ms: 6.5 },
    { endpoint: 'POST /trades',                   status: 'pass', status_code: 201, response_time_ms: 8.9 },
    { endpoint: 'PUT /trades/1',                  status: 'pass', status_code: 200, response_time_ms: 7.8 },
    { endpoint: 'GET /saved-filters',             status: 'pass', status_code: 200, response_time_ms: 7.1 },
    // Cash Management (3)
    { endpoint: 'GET /cash/summary',              status: 'pass', status_code: 200, response_time_ms: 5.4 },
    { endpoint: 'POST /cash/deposit',             status: 'pass', status_code: 201, response_time_ms: 6.2 },
    { endpoint: 'POST /cash/withdrawal',          status: 'pass', status_code: 201, response_time_ms: 6.7 },
    // Market Data (2)
    { endpoint: 'GET /signals',                   status: 'pass', status_code: 200, response_time_ms: 13.1 },
    { endpoint: 'GET /market/data',               status: 'pass', status_code: 200, response_time_ms: 14.2 },
    // Configuration (2)
    { endpoint: 'GET /settings',                  status: 'pass', status_code: 200, response_time_ms: 4.3 },
    { endpoint: 'PUT /settings',                  status: 'pass', status_code: 200, response_time_ms: 5.1 },
    // Validation (2)
    { endpoint: 'POST /validate/calculations',    status: 'pass', status_code: 200, response_time_ms: 18.4 },
    { endpoint: 'GET /validate/status',           status: 'pass', status_code: 200, response_time_ms: 7.6 },
  ],
};

// ---------------------------------------------------------------------------
// Shared setup helpers
// ---------------------------------------------------------------------------

/**
 * Mock GET /health/detailed to return a healthy status response.
 * apiFetch is raw fetch — response must be parseable as JSON by the component.
 */
async function mockHealth(page, payload = HEALTH_RESPONSE) {
  await page.route(`${API}/health/detailed`, (route) =>
    route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify(payload),
    })
  );
}

/**
 * Mock POST /test/endpoints to return the given test results payload.
 */
async function mockTestEndpoints(page, payload = TEST_RESULTS_RESPONSE) {
  await page.route(`${API}/test/endpoints`, (route) => {
    if (route.request().method() === 'POST') {
      route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify(payload),
      });
    } else {
      route.continue();
    }
  });
}

/** Catch-all: prevent unmocked endpoints from hanging tests.
 *  Must be registered FIRST (Playwright LIFO) so specific mocks take precedence.
 */
async function mockFallback(page) {
  await page.route(new RegExp(`${API}/`), (route) =>
    route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({ status: 'ok', data: [] }),
    })
  );
}

/**
 * Standard setup: catch-all first, health second, test endpoint third.
 * LIFO means test endpoint mock is checked first, health second, catch-all last.
 */
async function mockBaseEndpoints(page) {
  // Catch-all registered FIRST — Playwright routes are LIFO (last-registered wins),
  // so registering the catch-all first ensures specific mocks below take precedence.
  await mockFallback(page);
  await mockHealth(page);
  await mockTestEndpoints(page);
}

// ---------------------------------------------------------------------------
// SC-SS-01 — Pre-run state shows Run Tests button and placeholder text
// ---------------------------------------------------------------------------

test.describe('SC-SS-01 — Pre-run state', () => {
  test.beforeEach(async ({ page }) => {
    await mockBaseEndpoints(page);
    await page.goto('/#/SystemStatus');
  });

  test('SC-SS-01a: System Status page renders with Run Tests button', async ({ page }) => {
    await expect(page.getByRole('button', { name: /run tests/i })).toBeVisible({ timeout: 8000 });
  });

  test('SC-SS-01b: Pre-run state shows "133 endpoints" placeholder', async ({ page }) => {
    // Before running tests, the page shows: "Tests 133 endpoints"
    // (totalTests || '115' → '115' before any test run). Baseline corrected v7.7
    // EPIC-11 ST-11 (BLG-QA-102): an AST-verified count of backend/routers/test.py's
    // test_cases list was 98, not the previously-recorded 103 — 5 entries had
    // drifted out of sync with the fallback constant at some point after
    // v7.6 (no CI gate existed to catch this until this story). See
    // .github/workflows/quality_gate.yml's "Endpoint Count Drift Check (ST-11)"
    // job, which now enforces this count stays in sync going forward.
    // +1 (98 -> 99) from v7.7 EPIC-01 ST-01, which added
    // GET /analytics/strategy-version-comparison (BLG-FEAT-75) concurrently
    // with EPIC-11's correction — reconciled at EPIC-11 branch merge.
    // +1 (99 -> 100) from v7.8 EPIC-01 ST-01, which added GET /changelog/latest.
    // +1 (100 -> 101) from v7.8 EPIC-06 ST-06, which added GET /ai/spend-trend.
    // Both counted independently on branches cut before either merged --
    // reconciled to 101 at EPIC-06 branch merge (CLAUDE.md §8).
    // +1 (101 -> 102) from v7.9 EPIC-02 ST-02, which added
    // GET /portfolio/sector-regime-trend (BLG-FEAT-67).
    // +7 (102 -> 109) from v7.10 EPIC-03 ST-11 (BLG-QA-133) endpoint test
    // suite coverage audit — added GET /health/database, GET
    // /portfolio/prospective-heat, GET /positions/search/tags, GET
    // /reports/tax-year, GET /trades/export/csv, POST /portfolio/size, POST
    // /trade-plans/generate-plan (all confirmed read-only or side-effect-safe;
    // see docs/ops/endpoint_test_coverage_audit_2026-07-29.md for the full
    // audit and the endpoints deliberately excluded as unsafe to add).
    // +1 (109 -> 110) from v8.2 EPIC-01 ST-01 (BLG-FEAT-88), which added
    // GET /reports/reconciliation.
    // +1 (110 -> 111) from v8.5 EPIC-06 ST-21 (BLG-FEAT-29), which added
    // GET /screener/regime-distribution.
    // +1 (111 -> 112) from v8.6 EPIC-01 ST-01 (BLG-FEAT-32), which added
    // GET /analytics/trade-plan-completion-rate.
    // +3 (112 -> 115) from v8.9 EPIC-02 ST-07 (BLG-FEAT-89), which added
    // POST /strategy/backtest-rule-change/run, GET /strategy/backtest-rule-change/runs,
    // GET /strategy/backtest-rule-change/runs/{run_id}.
    // +2 (115 -> 117) from v8.9 EPIC-02 ST-06 (BLG-FEAT-90), which added
    // GET /trades/{trade_id}/debrief, POST /trades/{trade_id}/debrief.
    // +1 (117 -> 118) — an untracked increment predating this comment (found
    // as a fait accompli: the assertion below already read 118 with no
    // corresponding log entry when this session picked the file up; not
    // re-derived, since the current 121 count was independently confirmed via
    // AST parse regardless of this one historical gap).
    // +3 (118 -> 121) from v9.3 EPIC-03 ST-11/ST-12/ST-14 (BLG-OPS-17,
    // BLG-OPS-20, BLG-OPS-96), which added GET /ops/alpaca-call-report,
    // GET /ops/research-session-report, GET /ai/monthly-cost-by-feature.
    // +1 (121 -> 122) from v9.3 EPIC-03 ST-13 (BLG-OPS-94), which added
    // POST /ops/purge-audit-logs.
    // +1 (122 -> 123) from v9.4 EPIC-03 ST-09 (BLG-OPS-151), which added
    // POST /ai/check-endpoint-anomalies.
    // +1 (123 -> 124) from v9.5 EPIC-02 ST-06 (BLG-OPS-153), which added
    // GET /ai/spend-trend-by-feature.
    // +1 (124 -> 125) from v9.7 EPIC-01 ST-01b (BLG-FEAT-74), which added
    // POST /replay/run.
    // +3 (125 -> 128) in v9.11: EPIC-03 ST-19 (BLG-BE-140) added GET /market/regime
    // (+1); EPIC-04 ST-25 (BLG-FEAT-59) added GET and POST
    // /reports/monthly-pnl/narrative (+2). Re-derived by AST count of
    // backend/routers/test.py at the EPIC-03 -> EPIC-04 merge (CLAUDE.md §8).
    // +1 (128 -> 129) from v9.12 EPIC-03 ST-17 (BLG-BE-146), which added
    // GET /market/atr/{ticker}. Re-derived by AST count of backend/routers/test.py.
    // +1 (129 -> 130) from v9.13 EPIC-02 ST-10 (BLG-SPEC-188), which added
    // GET /positions/stop-freshness.
    // +1 (130 -> 131) from v9.13 EPIC-03 ST-22 (BLG-FE-208), which added
    // POST /ai/chat/{answer_id}/rating. Re-derived by AST count of backend/routers/test.py.
    // +1 (131 -> 132) from v9.13 EPIC-05 ST-31 (BLG-OPS-19), which added
    // GET /ops/api-call-attribution.
    // -1 (132 -> 131) from v9.14 EPIC-03 ST-22 (BLG-BE-163), which retired
    // POST /trade-plans/{plan_id}/generate-thesis.
    // +1 (131 -> 132) from v9.18 EPIC-05 ST-27 (BLG-BE-223), which added
    // POST /positions/{position_id}/split-adjustment/confirm.
    // +1 (132 -> 133) from v9.18 EPIC-03 ST-17 (BLG-FEAT-103), which added
    // POST /digest/events (registered with dry_run: true).
    await expect(page.getByText(/tests 133 endpoints/i)).toBeVisible({ timeout: 8000 });
  });

  test('SC-SS-01c: Pre-run state shows prompt to click Run Tests', async ({ page }) => {
    await expect(page.getByText(/click.*run tests/i)).toBeVisible({ timeout: 8000 });
  });
});

// ---------------------------------------------------------------------------
// SC-SS-02 — Clicking Run Tests triggers POST /test/endpoints
// ---------------------------------------------------------------------------

test.describe('SC-SS-02 — Run Tests button triggers POST /test/endpoints', () => {
  test('SC-SS-02a: POST /test/endpoints is called when Run Tests is clicked', async ({ page }) => {
    const requests = [];
    page.on('request', (req) => {
      if (req.url().includes('/test/endpoints') && req.method() === 'POST') {
        requests.push(req.url());
      }
    });

    // Catch-all first — LIFO order ensures specific mocks below take precedence.
    await mockBaseEndpoints(page);
    await page.goto('/#/SystemStatus');

    await page.getByRole('button', { name: /run tests/i }).click();

    await expect.poll(() => requests.length).toBeGreaterThan(0);
    expect(requests[0]).toContain('/test/endpoints');
  });
});

// ---------------------------------------------------------------------------
// SC-SS-03 through SC-SS-07 — Post-run state assertions
// Shared setup: mock endpoints, navigate, click Run Tests, wait for results.
// ---------------------------------------------------------------------------

test.describe('Post-run state — SC-SS-03 through SC-SS-07', () => {
  test.beforeEach(async ({ page }) => {
    await mockBaseEndpoints(page);
    await page.goto('/#/SystemStatus');
    await page.getByRole('button', { name: /run tests/i }).click();
  });

  // SC-SS-03 — Alerts category
  test('SC-SS-03a: Alerts category section header is visible after tests run', async ({ page }) => {
    await expect(page.getByRole('button', { name: /^alerts/i })).toBeVisible({ timeout: 8000 });
  });

  test('SC-SS-03b: Alerts section shows the correct endpoint count badge', async ({ page }) => {
    // TEST_RESULTS_RESPONSE has 4 /alerts endpoints (incl. GET /price-alerts,
    // ST-18, EPIC-05, v7.10) — badge shows "4/4"
    await expect(page.getByRole('button', { name: /^alerts.*4\/4/i })).toBeVisible({ timeout: 8000 });
  });

  // SC-SS-04 — Notifications category
  test('SC-SS-04a: Notifications category section header is visible after tests run', async ({ page }) => {
    await expect(page.getByRole('button', { name: /^notifications/i })).toBeVisible({ timeout: 8000 });
  });

  test('SC-SS-04b: Notifications section shows the correct endpoint count badge', async ({ page }) => {
    await expect(page.getByRole('button', { name: /^notifications.*3\/3/i })).toBeVisible({ timeout: 8000 });
  });

  // SC-SS-05 — Digest category
  test('SC-SS-05a: Digest category section header is visible after tests run', async ({ page }) => {
    await expect(page.getByRole('button', { name: /^digest/i })).toBeVisible({ timeout: 8000 });
  });

  test('SC-SS-05b: Digest section shows the correct endpoint count badge', async ({ page }) => {
    await expect(page.getByRole('button', { name: /^digest.*3\/3/i })).toBeVisible({ timeout: 8000 });
  });

  // SC-SS-06 — Total endpoint count display
  test('SC-SS-06a: Total count of 32 is shown in the summary bar after tests run', async ({ page }) => {
    const totalLabel = page.locator('span').filter({ hasText: /^total:$/i });
    await expect(totalLabel).toBeVisible({ timeout: 8000 });
    await expect(totalLabel.locator('xpath=following-sibling::span[1]')).toHaveText('32', { timeout: 8000 });
  });

  test('SC-SS-06b: Endpoint count in sub-header updates to actual count after tests run', async ({ page }) => {
    await expect(page.getByText(/testing 32 endpoints/i)).toBeVisible({ timeout: 8000 });
  });

  // SC-SS-07 — Targeted endpoints absent from "Other" category
  test('SC-SS-07a: "Other" category section is NOT rendered (all endpoints are categorised)', async ({ page }) => {
    // The categories render together, so wait for one before checking Other is absent.
    await expect(page.getByRole('button', { name: /^alerts/i })).toBeVisible({ timeout: 8000 });
    await expect(page.getByRole('button', { name: /^other/i })).toHaveCount(0);
  });

  test('SC-SS-07b: /alerts/rules endpoint appears under Alerts, not Other', async ({ page }) => {
    const alertsBtn = page.getByRole('button', { name: /^alerts/i });
    await expect(alertsBtn).toBeVisible({ timeout: 8000 });
    await expect(page.getByText('GET /alerts/rules')).toBeVisible({ timeout: 8000 });
  });

  test('SC-SS-07c: /notifications endpoint appears under Notifications, not Other', async ({ page }) => {
    await expect(page.getByText('GET /notifications')).toBeVisible({ timeout: 8000 });
  });

  test('SC-SS-07d: /digest/weekly endpoint appears under Digest, not Other', async ({ page }) => {
    await expect(page.getByText('GET /digest/weekly')).toBeVisible({ timeout: 8000 });
  });

  // ST-18 (EPIC-05, v7.10, BLG-FE-123): SystemStatus.js's categorizeEndpoint()
  // gained /price-alerts, /saved-filters, and /changelog branches — confirm
  // each renders under its assigned category, not "Other".
  test('SC-SS-07e: /price-alerts endpoint appears under Alerts, not Other', async ({ page }) => {
    await expect(page.getByText('GET /price-alerts')).toBeVisible({ timeout: 8000 });
  });

  test('SC-SS-07f: /saved-filters endpoint appears under Trading, not Other', async ({ page }) => {
    // Anchored with the count badge (4/4) — a plain /^trading/i match also
    // resolves to an unrelated page-nav button literally named "Trading",
    // causing a Playwright strict-mode violation (2 elements).
    const tradingBtn = page.getByRole('button', { name: /^trading.*4\/4/i });
    await expect(tradingBtn).toBeVisible({ timeout: 8000 });
    await expect(page.getByText('GET /saved-filters')).toBeVisible({ timeout: 8000 });
  });

  test('SC-SS-07g: /changelog/latest endpoint appears under Core, not Other', async ({ page }) => {
    const coreBtn = page.getByRole('button', { name: /^core/i });
    await expect(coreBtn).toBeVisible({ timeout: 8000 });
    await expect(page.getByText('GET /changelog/latest')).toBeVisible({ timeout: 8000 });
  });

  // ST-04 (EPIC-01, v9.8, BLG-FE-191): categorizeEndpoint() gained a /replay branch —
  // confirm it renders under Analytics (folded in per src/Layout.js's own nav taxonomy),
  // not Other.
  test('SC-SS-07h: /replay/run endpoint appears under Analytics, not Other', async ({ page }) => {
    const analyticsBtn = page.getByRole('button', { name: /^analytics.*3\/3/i });
    await expect(analyticsBtn).toBeVisible({ timeout: 8000 });
    await expect(page.getByText('POST /replay/run')).toBeVisible({ timeout: 8000 });
  });
});

// ---------------------------------------------------------------------------
// SC-SS-10 — /reports endpoints group under Analytics (ST-28, EPIC-04, v9.14, BLG-FE-217)
// Own payload, so the shared TEST_RESULTS_RESPONSE counts asserted above are unchanged.
// ---------------------------------------------------------------------------

const REPORTS_ENDPOINTS = [
  'GET /reports/monthly-pnl',
  'GET /reports/monthly-pnl/narrative',
  'POST /reports/monthly-pnl/narrative',
  'GET /reports/daily-pnl',
  'GET /reports/tax-year',
  'GET /reports/reconciliation',
];

test('SC-SS-10: every /reports endpoint appears under Analytics and none under Other', async ({ page }) => {
  const results = [
    { endpoint: 'GET /health/detailed', status: 'pass', status_code: 200, response_time_ms: 4.8 },
    { endpoint: 'GET /analytics/metrics', status: 'pass', status_code: 200, response_time_ms: 12.3 },
    { endpoint: 'POST /replay/run', status: 'pass', status_code: 200, response_time_ms: 15.0 },
    ...REPORTS_ENDPOINTS.map((endpoint) => ({ endpoint, status: 'pass', status_code: 200, response_time_ms: 9.0 })),
  ];
  await mockFallback(page);
  await mockHealth(page);
  await mockTestEndpoints(page, {
    summary: { total: results.length, passed: results.length, failed: 0, errors: 0, success_rate: 100.0 },
    results,
  });
  await page.goto('/#/SystemStatus');
  await page.getByRole('button', { name: /run tests/i }).click();

  // Analytics holds /analytics, /replay and the six /reports endpoints: 8/8.
  const analyticsBtn = page.getByRole('button', { name: /^analytics.*8\/8/i });
  await expect(analyticsBtn).toBeVisible({ timeout: 8000 });
  const analyticsGroup = page.locator('div.rounded-xl').filter({ has: analyticsBtn });
  for (const endpoint of REPORTS_ENDPOINTS) {
    await expect(analyticsGroup.getByText(endpoint, { exact: true })).toBeVisible();
  }
  await expect(page.getByRole('button', { name: /^other/i })).toHaveCount(0);
});

// ---------------------------------------------------------------------------
// SC-SS-08 — Tailwind token registration (ST-04, EPIC-03, v8.6, BLG-FE-147)
//
// `bg-primary` and `bg-input` (and the sibling shadcn tokens registered in
// the same commit — card, popover, secondary, accent, destructive, border,
// ring) previously compiled to empty CSS rules because tailwind.config.js
// never registered them in theme.extend.colors, even though the underlying
// --primary/--input CSS custom properties are defined in src/index.css. The
// Auto-refresh Switch on this page (src/pages/SystemStatus.js) is a
// confirmed live consumer of both tokens (data-[state=checked]:bg-primary,
// data-[state=unchecked]:bg-input — src/components/ui/switch.js). Remaining
// untested call-site families (card, popover, secondary, accent,
// destructive, border, ring) are out of scope here — filed as BLG-FE-157
// per CLAUDE.md's frontend hard gate (mirrors the v8.5/ST-06 -> BLG-FE-148
// precedent).
// ---------------------------------------------------------------------------

test.describe('SC-SS-08 — Tailwind token registration (bg-primary / bg-input)', () => {
  test.beforeEach(async ({ page }) => {
    await mockBaseEndpoints(page);
    await page.goto('/#/SystemStatus');
  });

  test('SC-SS-08a: unchecked auto-refresh switch resolves bg-input to a real, non-transparent colour', async ({ page }) => {
    const toggle = page.locator('#auto-refresh');
    await expect(toggle).toBeVisible({ timeout: 8000 });
    await expect(toggle).toHaveAttribute('aria-checked', 'false');
    const bg = await toggle.evaluate((el) => getComputedStyle(el).backgroundColor);
    expect(bg).not.toBe('rgba(0, 0, 0, 0)');
    expect(bg).not.toBe('transparent');
  });

  test('SC-SS-08b: checking the switch resolves bg-primary to a distinct, non-transparent colour', async ({ page }) => {
    // switch.js has `transition-colors`, so the colour changes over 150 ms after
    // the click. Wait for the change itself, not a fixed time: a slow CI runner
    // can still show the old colour after 300 ms (PR #2505, 2026-12-23).
    const toggle = page.locator('#auto-refresh');
    await expect(toggle).toBeVisible({ timeout: 8000 });
    const uncheckedBg = await toggle.evaluate((el) => getComputedStyle(el).backgroundColor);

    await toggle.click();
    await expect(toggle).toHaveAttribute('aria-checked', 'true');
    // bg-primary (checked) must render as a genuinely different colour from
    // bg-input (unchecked) -- both compiled to the *same* empty rule before
    // this token registration fix, which this regression guards against.
    await expect(toggle).not.toHaveCSS('background-color', uncheckedBg);
    const checkedBg = await toggle.evaluate((el) => getComputedStyle(el).backgroundColor);

    expect(checkedBg).not.toBe('rgba(0, 0, 0, 0)');
    expect(checkedBg).not.toBe('transparent');
  });
});

// ---------------------------------------------------------------------------
// SC-SS-09 — Stop Freshness panel (ST-10, EPIC-02, v9.13, BLG-SPEC-188)
// Spec: docs/specs/frontend/pages/system_status.md v1.3 §Stop Freshness Panel.
// Figures come from GET /positions/stop-freshness (backend: tests/test_stop_freshness_service.py).
// ---------------------------------------------------------------------------

const STOP_FRESHNESS = {
  as_of: '2026-10-17T09:00:00+00:00',
  open_positions: 5,
  recalculated_positions: 4,
  never_recalculated: 1,
  median_age_hours: 18.43,
  max_age_hours: 78.2,
  oldest_ticker: 'AAPL',
  oldest_stop_calculated_at: '2026-10-14T02:48:00+00:00',
};

async function mockStopFreshness(page, { status = 200, data = STOP_FRESHNESS } = {}) {
  await page.route(`${API}/positions/stop-freshness`, (route) =>
    route.fulfill({
      status,
      contentType: 'application/json',
      body: JSON.stringify(status === 200 ? { status: 'ok', data } : { status: 'error', message: 'Internal server error' }),
    })
  );
}

test.describe('SC-SS-09 — Stop Freshness panel', () => {
  test('SC-SS-09a: median, oldest (with ticker and exact timestamp), coverage and never-recalculated render as formatted', async ({ page }) => {
    await mockBaseEndpoints(page);
    await mockStopFreshness(page);
    await page.goto('/#/SystemStatus');

    const panel = page.getByTestId('stop-freshness-panel');
    await expect(panel.getByRole('heading', { name: 'Stop Freshness' })).toBeVisible({ timeout: 8000 });
    await expect(page.getByTestId('stop-freshness-median')).toHaveText('18.4 h');
    await expect(page.getByTestId('stop-freshness-max')).toHaveText('3 d 6 h · AAPL');
    await expect(page.getByTestId('stop-freshness-max')).toHaveAttribute('title', STOP_FRESHNESS.oldest_stop_calculated_at);
    await expect(page.getByTestId('stop-freshness-coverage')).toHaveText('4 of 5 open positions');
    await expect(page.getByTestId('stop-freshness-never')).toHaveText('1 never recalculated');
    await expect(page.getByTestId('stop-freshness-never-hint')).toHaveText(
      "A stop is first recalculated after the position's grace period ends, by the nightly job or when Positions loads."
    );
    await expect(panel.getByText(/^As of /)).toBeVisible();
  });

  test('SC-SS-09h2: "As of" and the health check time keep their formats (ST-35, BLG-TECH-31, v9.22)', async ({ page }) => {
    await mockBaseEndpoints(page);
    // Offset-less, so it reads as local time and the text is the same in every zone.
    await mockStopFreshness(page, { data: { ...STOP_FRESHNESS, as_of: '2026-10-07T09:05:00' } });
    await page.clock.setFixedTime(new Date('2026-04-15T10:05:00Z')); // health timestamp is 10:00Z
    await page.goto('/#/SystemStatus');
    await expect(page.getByTestId('stop-freshness-panel').getByText(/^As of /)).toHaveText('As of 09:05, 7 Oct 2026', { timeout: 8000 });
    await expect(page.getByText('5 minutes ago', { exact: true })).toBeVisible();
  });

  test('SC-SS-09b: never-recalculated line and hint are absent when every open position has a stamp; 47.96 h and a negative age format', async ({ page }) => {
    await mockBaseEndpoints(page);
    await mockStopFreshness(page, { data: { ...STOP_FRESHNESS, recalculated_positions: 5, never_recalculated: 0, median_age_hours: -0.4, max_age_hours: 47.96 } });
    await page.goto('/#/SystemStatus');

    await expect(page.getByTestId('stop-freshness-coverage')).toHaveText('5 of 5 open positions', { timeout: 8000 });
    await expect(page.getByTestId('stop-freshness-max')).toHaveText('2 d 0 h · AAPL'); // rounds to 48.0, so days
    await expect(page.getByTestId('stop-freshness-median')).toHaveText('0.0 h'); // clamped
    await expect(page.getByTestId('stop-freshness-never')).toHaveCount(0);
    await expect(page.getByTestId('stop-freshness-never-hint')).toHaveCount(0);
  });

  test('SC-SS-09c: no open positions shows the muted empty line', async ({ page }) => {
    await mockBaseEndpoints(page);
    await mockStopFreshness(page, {
      data: { ...STOP_FRESHNESS, open_positions: 0, recalculated_positions: 0, never_recalculated: 0,
        median_age_hours: null, max_age_hours: null, oldest_ticker: null, oldest_stop_calculated_at: null },
    });
    await page.goto('/#/SystemStatus');

    await expect(page.getByTestId('stop-freshness-panel').getByText('No open positions.')).toBeVisible({ timeout: 8000 });
    await expect(page.getByTestId('stop-freshness-median')).toHaveCount(0);
  });

  test('SC-SS-09d: source failure shows "Stop freshness unavailable." and the rest of the page still renders', async ({ page }) => {
    await mockBaseEndpoints(page);
    await mockStopFreshness(page, { status: 500 });
    await page.goto('/#/SystemStatus');

    await expect(page.getByTestId('stop-freshness-unavailable')).toHaveText('Stop freshness unavailable.', { timeout: 8000 });
    await expect(page.getByRole('heading', { name: 'Component Health Checks' })).toBeVisible();
    await expect(page.getByRole('heading', { name: 'Endpoint Tests' })).toBeVisible();
  });

  test('SC-SS-09f: Retry refetches the panel only', async ({ page }) => {
    await mockBaseEndpoints(page);
    await mockStopFreshness(page, { status: 500 });
    let health = 0;
    page.on('request', (r) => { if (r.url().includes('/health/detailed')) health += 1; });
    await page.goto('/#/SystemStatus');
    const retry = page.getByTestId('stop-freshness-retry');
    await expect(retry).toBeVisible({ timeout: 8000 });
    const before = health;
    await mockStopFreshness(page);
    await retry.click();
    await expect(page.getByTestId('stop-freshness-median')).toHaveText('18.4 h');
    await expect(retry).toHaveCount(0);
    expect(health).toBe(before);
  });

  // The figures come from the response, so "As of" moves with each refetch.
  async function mockChangingStopFreshness(page) {
    const state = { calls: 0 };
    await page.route(`${API}/positions/stop-freshness`, (route) => {
      state.calls += 1;
      const minute = String(state.calls).padStart(2, '0');
      return route.fulfill({
        status: 200, contentType: 'application/json',
        body: JSON.stringify({ status: 'ok', data: { ...STOP_FRESHNESS, as_of: `2026-10-17T09:${minute}:00+00:00` } }),
      });
    });
    return state;
  }

  test('SC-SS-09g: Refresh Health refetches the panel and updates "As of"', async ({ page }) => {
    await mockBaseEndpoints(page);
    const state = await mockChangingStopFreshness(page);
    await page.goto('/#/SystemStatus');
    const asOf = page.getByTestId('stop-freshness-panel').getByText(/^As of /);
    await expect(asOf).toBeVisible({ timeout: 8000 });
    const first = await asOf.textContent();
    const before = state.calls;
    await page.getByRole('button', { name: 'Refresh Health' }).click();
    await expect.poll(() => state.calls).toBe(before + 1);
    await expect(asOf).not.toHaveText(first);
  });

  test('SC-SS-09h: Auto-refresh refetches the panel every 5 s, and stops when off', async ({ page }) => {
    await page.clock.install();
    await mockBaseEndpoints(page);
    const state = await mockChangingStopFreshness(page);
    await page.goto('/#/SystemStatus');
    const asOf = page.getByTestId('stop-freshness-panel').getByText(/^As of /);
    await expect(asOf).toBeVisible({ timeout: 8000 });
    const first = await asOf.textContent();
    const before = state.calls;
    const toggle = page.getByRole('switch', { name: 'Auto-refresh' });
    await toggle.click();
    await page.clock.runFor(5100);
    await expect.poll(() => state.calls).toBeGreaterThan(before);
    await expect(asOf).not.toHaveText(first);
    await toggle.click();
    const stopped = state.calls;
    await page.clock.runFor(11000);
    expect(state.calls).toBe(stopped);
  });

  test('SC-SS-09e: the panel sits after Component Health Checks and before Endpoint Tests', async ({ page }) => {
    await mockBaseEndpoints(page);
    await mockStopFreshness(page);
    await page.goto('/#/SystemStatus');

    const health = page.getByRole('heading', { name: 'Component Health Checks' });
    const freshness = page.getByRole('heading', { name: 'Stop Freshness' });
    const endpoints = page.getByRole('heading', { name: 'Endpoint Tests' });
    await expect(freshness).toBeVisible({ timeout: 8000 });
    const [h, f, e] = await Promise.all([health, freshness, endpoints].map((l) => l.boundingBox()));
    expect(h.y).toBeLessThan(f.y);
    expect(f.y).toBeLessThan(e.y);
  });
});

test.describe('SC-SS-11 — Skipped checks', () => {
  const skipped = (endpoint) => ({ endpoint, critical: false, status: 'skipped', skip_reason: 'changes_data', status_code: null, response_time_ms: null, error: null });
  const passed = (endpoint, status_code = 200) => ({ endpoint, critical: false, status: 'pass', status_code, response_time_ms: 8, error: null });

  async function run(page, summary, results) {
    await mockFallback(page);
    await mockHealth(page);
    await mockTestEndpoints(page, { status: 'ok', summary: { failed: 0, errors: 0, ...summary }, results, timestamp: '2026-12-29T10:00:00Z' });
    await page.goto('/#/SystemStatus');
    await page.getByRole('button', { name: /run tests/i }).click();
  }

  test('SC-SS-11a: the count, note, row and badge show what was not run', async ({ page }) => {
    await run(page, { total: 5, passed: 3, skipped: 2, success_rate: 100.0 }, [
      passed('GET /cash/summary'), passed('DELETE /alerts/rules/x', 404), passed('GET /alerts/rules'),
      skipped('POST /digest/weekly'), skipped('POST /alerts/rules'),
    ]);

    await expect(page.getByTestId('tests-skipped')).toHaveText('Skipped:2');
    await expect(page.getByTestId('tests-skipped-note')).toHaveText('2 checks change data, so they are not run on the live app.');
    await expect(page.getByTestId('tests-success-rate')).toHaveText('100.0%');
    await expect(page.getByText('Not run on the live app', { exact: true })).toHaveCount(2);
    await expect(page.getByRole('button', { name: /^Digest/ })).toContainText('Skipped');
    await expect(page.getByRole('button', { name: /^Alerts/ })).toContainText('2/2');
    await expect(page.getByText('404', { exact: true })).toBeVisible(); // an expected refusal shows its code
  });

  test('SC-SS-11b: one skipped check reads in the singular', async ({ page }) => {
    await run(page, { total: 2, passed: 1, skipped: 1, success_rate: 100.0 }, [passed('GET /cash/summary'), skipped('POST /digest/weekly')]);
    await expect(page.getByTestId('tests-skipped-note')).toHaveText('1 check changes data, so it is not run on the live app.');
  });

  test('SC-SS-11c: no rate when every check was skipped', async ({ page }) => {
    await run(page, { total: 1, passed: 0, skipped: 1, success_rate: null }, [skipped('POST /digest/weekly')]);
    await expect(page.getByTestId('tests-success-rate')).toHaveText('—');
  });

  test('SC-SS-11d: nothing about skipped checks when none were', async ({ page }) => {
    await run(page, { total: 1, passed: 1, skipped: 0, success_rate: 100.0 }, [passed('GET /cash/summary')]);
    await expect(page.getByTestId('tests-success-rate')).toHaveText('100.0%');
    await expect(page.getByTestId('tests-skipped')).toHaveCount(0);
    await expect(page.getByTestId('tests-skipped-note')).toHaveCount(0);
  });
});
