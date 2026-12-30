/**
 * Trade Plan Acceptance Tests — ST-03 (EPIC-01, v3.1) + ST-09 (EPIC-03, v3.5)
 *
 * Covers observable AC for the Trade Plan creation/edit form:
 *   SC-TP-01  Form renders with all required fields
 *   SC-TP-02  Ticker/market pre-populated from query params
 *   SC-TP-03  Regime context auto-populated from GET /market/status, shown as a label (ST-05, v9.19)
 *   SC-TP-03b/c/d  Unknown regime label; failed market status shows "—"; stored value on edit (ST-05)
 *   SC-TP-04  Save button disabled when ticker is empty
 *   SC-TP-05  Existing plan banner shown when position already has a plan
 *   SC-TP-06  Success banner shown after saving
 *   SC-TP-07  No regression — Positions and Watchlist pages still render
 *   SC-TP-08  Edit mode: form pre-populated from GET /trade-plans/{id} (RQ v5 useEffect fix)
 *   SC-TP-29  Native form fields use the shared focus-visible:ring pattern (ST-04, EPIC-01, v8.2, BLG-FE-138)
 *   SC-TP-31  A plan saves while the pre-entry panel shows Fail or Warn — advisory checks never block
 *   SC-TP-32  Save sends a dated pre_entry_validation_snapshot when the panel holds a result, and null
 *             when it does not (ST-05, BLG-FE-271, v9.16; trade_plan.md v1.22 §5e); SC-TP-32c: an edited
 *             plan's PUT carries the new snapshot and the box's real acknowledgement state
 *             submission (strategy_rules.md §4.2.6; ST-13, EPIC-02, v9.13, BLG-QA-208)
 *
 * Spec refs: GitHub Issue #311 (ST-03 AC), GitHub Issue #394 (ST-09 AC)
 * Infrastructure: Playwright page.route() network interception.
 * No live backend required.
 *
 * -------------------------------------------------------------------------
 * ROUTING NOTE: App uses HashRouter. ALL navigation must use page.goto('/#/…')
 * — NOT page.goto('/path'). Path-based navigation loads the Dashboard silently.
 * -------------------------------------------------------------------------
 */

'use strict';

const { test, expect } = require('./fixtures/api-status-guard');
const AxeBuilder = require('@axe-core/playwright').default;

const API = 'http://localhost:8000';
const PLAN_ID = '00000000-0000-0000-0000-000000000001';
const POSITION_ID = '00000000-0000-0000-0000-000000000002';

// ---------------------------------------------------------------------------
// Mock data
// ---------------------------------------------------------------------------

const MARKET_STATUS_OK = {
  status: 'ok',
  data: { regime_status: 'risk_on' },
};

const TRADE_PLAN_SAVED = {
  status: 'ok',
  data: {
    id: PLAN_ID,
    ticker: 'AAPL',
    market: 'US',
    status: 'draft',
    setup_thesis: 'Test thesis',
    entry_rationale: 'Test rationale',
    regime_context_at_entry: 'risk_on',
    r_target: 2.5,
    early_exit_conditions: null,
    confirmation_criteria: null,
    checklist_completed: false,
    checklist_items: [],
  },
};

const PRE_ENTRY_VALIDATION_WARN = {
  status: 'ok',
  data: {
    ticker: 'AAPL',
    market: 'US',
    quantity: 10,
    advisory_status: 'warn',
    override_required: true,
    checks: [
      { rule: 'regime_gate', status: 'pass', detail: 'US market is Risk-On', severity: 'fail' },
      { rule: 'cash_constraint', status: 'pass', detail: 'Within available cash', severity: 'fail' },
      { rule: 'sector_concentration', status: 'warn', detail: 'Technology 32% > 30% limit', severity: 'warn' },
      { rule: 'earnings_proximity', status: 'pass', detail: 'Earnings 71 days away', severity: 'warn' },
      { rule: 'sizing_validity', status: 'pass', detail: 'Position sizing valid', severity: 'warn' },
    ],
  },
};

const PRE_ENTRY_VALIDATION_PASS = {
  status: 'ok',
  data: {
    ticker: 'AAPL',
    market: 'US',
    quantity: 10,
    advisory_status: 'pass',
    override_required: false,
    checks: [
      { rule: 'regime_gate', status: 'pass', detail: 'US market is Risk-On', severity: 'fail' },
      { rule: 'cash_constraint', status: 'pass', detail: 'Within available cash', severity: 'fail' },
      { rule: 'sector_concentration', status: 'pass', detail: 'Sector allocation within limits', severity: 'warn' },
      { rule: 'earnings_proximity', status: 'pass', detail: 'Earnings 71 days away', severity: 'warn' },
      { rule: 'sizing_validity', status: 'pass', detail: 'Position sizing valid', severity: 'warn' },
    ],
  },
};

const EXISTING_PLAN_FOR_POSITION = {
  status: 'ok',
  data: [
    {
      id: PLAN_ID,
      ticker: 'AAPL',
      market: 'US',
      position_id: POSITION_ID,
      status: 'active',
    },
  ],
};

const NO_PLAN_FOR_POSITION = { status: 'ok', data: null };

// ---------------------------------------------------------------------------
// Shared helpers
// ---------------------------------------------------------------------------

async function mockFallback(page) {
  await page.route(new RegExp(`${API}/`), (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: [] }) })
  );
}

async function mockMarketStatus(page, payload = MARKET_STATUS_OK) {
  await page.route(`${API}/market/status`, (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(payload) })
  );
}

async function mockTradePlansPost(page, payload = TRADE_PLAN_SAVED) {
  await page.route(`${API}/trade-plans`, (route) => {
    if (route.request().method() === 'POST') {
      route.fulfill({ status: 201, contentType: 'application/json', body: JSON.stringify(payload) });
    } else {
      route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: [] }) });
    }
  });
}

async function mockByPosition(page, payload) {
  await page.route(new RegExp(`${API}/trade-plans/by-position/`), (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(payload) })
  );
}

/** Navigate to the TradePlan page with optional query params. */
async function gotoTradePlan(page, params = {}) {
  const qs = new URLSearchParams(params).toString();
  const hash = qs ? `/#/TradePlan?${qs}` : '/#/TradePlan';
  await page.goto(hash);
  await expect(page.locator('h1, [class*="PageHeader"]').filter({ hasText: /Trade Plan/i })).toBeVisible({ timeout: 10000 });
}

// ---------------------------------------------------------------------------
// SC-TP-01 — Form renders with all required fields
// ---------------------------------------------------------------------------

test('SC-TP-01: Trade Plan form renders all required fields', async ({ page }) => {
  await mockFallback(page);
  await mockMarketStatus(page);
  await gotoTradePlan(page, { ticker: 'AAPL', market: 'US' });

  // Text areas for reasoning fields
  await expect(page.getByPlaceholder(/describe the setup/i)).toBeVisible({ timeout: 5000 });
  await expect(page.getByPlaceholder(/why enter now/i)).toBeVisible();
  await expect(page.getByPlaceholder(/what must be true/i)).toBeVisible();
  await expect(page.getByPlaceholder(/under what conditions/i)).toBeVisible();

  // Numeric and select fields
  await expect(page.getByPlaceholder(/e\.g\. 2\.5/i)).toBeVisible();
  await expect(page.locator('select').filter({ has: page.locator('option[value="US"]') })).toBeVisible();

  // Pre-entry checklist (replaced single checkbox with structured checklist in ST-05)
  await expect(page.getByText('Strategy signal confirmed')).toBeVisible();
  await expect(page.getByText('Stop level defined')).toBeVisible();

  // Save button present
  await expect(page.getByRole('button', { name: /save plan/i })).toBeVisible();
});

// ---------------------------------------------------------------------------
// SC-TP-29 — Native form fields use the shared focus-visible ring pattern
// (ST-04, EPIC-01, v8.2, BLG-FE-138)
// ---------------------------------------------------------------------------

test('SC-TP-29: Native form fields use the shared focus-visible:ring pattern, not the old focus:border-cyan-500', async ({ page }) => {
  await mockFallback(page);
  await mockMarketStatus(page);
  await gotoTradePlan(page, { ticker: 'AAPL', market: 'US' });

  const setupThesis = page.getByPlaceholder(/describe the setup/i);
  await expect(setupThesis).toHaveClass(/focus-visible:ring-1/);
  await expect(setupThesis).toHaveClass(/focus-visible:ring-ring/);
  await expect(setupThesis).not.toHaveClass(/focus:border-cyan-500/);

  const marketSelect = page.locator('select').filter({ has: page.locator('option[value="US"]') });
  await expect(marketSelect).toHaveClass(/focus-visible:ring-1/);
  await expect(marketSelect).not.toHaveClass(/focus:border-cyan-500/);
});

// ---------------------------------------------------------------------------
// SC-TP-02 — Ticker and market pre-populated from query params
// ---------------------------------------------------------------------------

test('SC-TP-02: Ticker and market pre-populated from query params', async ({ page }) => {
  await mockFallback(page);
  await mockMarketStatus(page);
  await gotoTradePlan(page, { ticker: 'TSLA', market: 'US' });

  await expect(page.locator('input[placeholder*="AAPL"]')).toHaveValue('TSLA', { timeout: 5000 });

  // Market select shows the passed value
  const marketSelect = page.locator('select').filter({ has: page.locator('option[value="US"]') }).first();
  await expect(marketSelect).toHaveValue('US');
});

// ---------------------------------------------------------------------------
// SC-TP-03 — Regime context auto-populated from GET /market/status
// ---------------------------------------------------------------------------

test('SC-TP-03: Regime context input auto-populated from market status API', async ({ page }) => {
  await mockFallback(page);
  await mockMarketStatus(page, { status: 'ok', data: { regime_status: 'risk_off' } });
  await gotoTradePlan(page, { ticker: 'AAPL', market: 'US' });

  // Regime at Entry is now a read-only display div (not an input) — auto-populated
  // from the market status API and not editable by the user to prevent bypass.
  const regimeField = page.locator('label').filter({ hasText: /regime at entry/i }).locator('xpath=../div');
  // ST-05 (BLG-FE-310): a label, not the stored code.
  await expect(regimeField).toHaveText('Risk-off (US)', { timeout: 5000 });
});

const regimeFieldOf = (page) => page.locator('label').filter({ hasText: /regime at entry/i }).locator('xpath=../div');

test('SC-TP-03b: an unknown regime shows "Unknown (UK)", not the stored code', async ({ page }) => {
  await mockFallback(page);
  await mockMarketStatus(page, { status: 'ok', data: { spy: { regime_status: 'unknown' }, ftse: { regime_status: 'unknown' } } });
  await gotoTradePlan(page, { ticker: 'VOD.L', market: 'UK' });
  await expect(regimeFieldOf(page)).toHaveText('Unknown (UK)', { timeout: 5000 });
});

test('SC-TP-03c: a failed market status shows "—", not a loading state that never ends', async ({ page }) => {
  await mockFallback(page);
  await page.route(`${API}/market/status`, (route) =>
    route.fulfill({ status: 500, contentType: 'application/json', body: JSON.stringify({ status: 'error' }) }));
  await gotoTradePlan(page, { ticker: 'AAPL', market: 'US' });
  await expect(regimeFieldOf(page)).toHaveText('—', { timeout: 10000 });
});

// ---------------------------------------------------------------------------
// SC-TP-04 — Save with an empty ticker shows the error summary (ST-05, v9.20)
// ---------------------------------------------------------------------------

test('SC-TP-04: Save Plan with an empty ticker shows the error summary and the ticker message', async ({ page }) => {
  await mockFallback(page);
  await mockMarketStatus(page);
  let posts = 0;
  await page.route(`${API}/trade-plans`, (route) => {
    if (route.request().method() === 'POST') posts += 1;
    return route.fallback();
  });
  await gotoTradePlan(page);

  // trade_plan.md v1.36 §Validation and Error Summary: Save stays enabled.
  const saveBtn = page.getByRole('button', { name: /save plan/i });
  await expect(saveBtn).toBeEnabled({ timeout: 5000 });
  await saveBtn.click();
  const summary = page.getByTestId('trade-plan-error-summary');
  await expect(summary).toBeFocused();
  await expect(summary.getByRole('link')).toHaveText(['Enter a ticker to save the plan.']);
  const ticker = page.locator('#trade-plan-ticker');
  await expect(ticker).toHaveAttribute('aria-invalid', 'true');
  await expect(ticker).toHaveAttribute('aria-describedby', 'trade-plan-ticker-error');
  await summary.getByRole('link').click();
  await expect(ticker).toBeFocused();
  expect(posts).toBe(0);

  // Typing a ticker clears the message and the summary.
  await ticker.fill('MSFT');
  await expect(summary).toHaveCount(0);
  await expect(ticker).not.toHaveAttribute('aria-invalid', 'true');
});

// ---------------------------------------------------------------------------
// SC-TP-05 — Existing plan banner when position already has a plan
// ---------------------------------------------------------------------------

test('SC-TP-05: Amber banner shown when position already has an existing trade plan', async ({ page }) => {
  await mockFallback(page);
  await mockMarketStatus(page);
  await mockByPosition(page, EXISTING_PLAN_FOR_POSITION);
  await gotoTradePlan(page, { ticker: 'AAPL', market: 'US', position_id: POSITION_ID });

  // Amber banner with "edit it instead" link
  await expect(page.locator('[class*="amber"]').filter({ hasText: /existing trade plan/i })).toBeVisible({ timeout: 5000 });
  await expect(page.getByRole('button', { name: /edit it instead/i })).toBeVisible();
});

// ---------------------------------------------------------------------------
// SC-TP-06 — Success banner shown after saving
// ---------------------------------------------------------------------------

test('SC-TP-06: Success banner shown after trade plan is saved', async ({ page }) => {
  await mockFallback(page);
  await mockMarketStatus(page);
  await mockByPosition(page, NO_PLAN_FOR_POSITION);
  await mockTradePlansPost(page);
  await gotoTradePlan(page, { ticker: 'AAPL', market: 'US' });

  await page.getByRole('button', { name: /save plan/i }).click();

  await expect(page.locator('[class*="emerald"]').filter({ hasText: /saved successfully/i })).toBeVisible({ timeout: 8000 });
});

// ---------------------------------------------------------------------------
// SC-TP-07 — No regression to Positions and Watchlist pages
// ---------------------------------------------------------------------------

test('SC-TP-07a: Positions page still renders after Trade Plan routes are registered', async ({ page }) => {
  await mockFallback(page);
  await page.route(`${API}/positions`, (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify([]) })
  );

  await page.goto('/#/Positions');

  // No crash — page heading is always present (h1 alone avoids strict-mode
  // violation when both the heading and empty-state text are simultaneously visible)
  await expect(page.locator('h1').filter({ hasText: /positions/i })).toBeVisible({ timeout: 8000 });
});

test('SC-TP-07b: Watchlist page still renders after Trade Plan routes are registered', async ({ page }) => {
  await mockFallback(page);
  await page.route(`${API}/watchlist`, (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ data: [] }) })
  );

  await page.goto('/#/Watchlist');

  await expect(page.locator('h1').filter({ hasText: /watchlist/i })).toBeVisible({ timeout: 8000 });
});

// ---------------------------------------------------------------------------
// SC-TP-08 — Edit mode: form pre-populated from existing plan (RQ v5 fix)
// ---------------------------------------------------------------------------

const EXISTING_PLAN_DETAIL = {
  status: 'ok',
  data: {
    id: PLAN_ID,
    ticker: 'AAPL',
    market: 'US',
    status: 'draft',
    setup_thesis: 'Breakout above 50d MA on volume',
    entry_rationale: 'Confirmed with signal',
    regime_context_at_entry: 'risk_on',
    r_target: 2.0,
    early_exit_conditions: 'Close below 50d MA',
    confirmation_criteria: 'Volume > 1.5x avg',
    checklist_items: [
      { id: 'signal_confirmed', label: 'Strategy signal confirmed', checked: true },
      { id: 'stop_defined', label: 'Stop level defined', checked: false },
    ],
  },
};

test('SC-TP-08: Edit mode pre-populates form fields from GET /trade-plans/{id}', async ({ page }) => {
  await mockFallback(page);
  await mockMarketStatus(page);
  await page.route(new RegExp(`${API}/trade-plans/${PLAN_ID}$`), (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(EXISTING_PLAN_DETAIL) })
  );

  const qs = new URLSearchParams({ edit: PLAN_ID, ticker: 'AAPL', market: 'US' }).toString();
  await page.goto(`/#/TradePlan?${qs}`);
  await expect(page.locator('h1, [class*="PageHeader"]').filter({ hasText: /Trade Plan/i })).toBeVisible({ timeout: 10000 });

  // Form fields should be pre-populated from the fetched plan
  await expect(page.getByPlaceholder(/describe the setup/i)).toHaveValue('Breakout above 50d MA on volume', { timeout: 5000 });
  await expect(page.getByPlaceholder(/why enter now/i)).toHaveValue('Confirmed with signal');
  await expect(page.getByPlaceholder(/e\.g\. 2\.5/i)).toHaveValue('2');
});

test('SC-TP-03d: an edited plan shows its stored regime as a label, not today\'s regime', async ({ page }) => {
  await mockFallback(page);
  await mockMarketStatus(page, { status: 'ok', data: { regime_status: 'risk_off' } });
  await page.route(new RegExp(`${API}/trade-plans/${PLAN_ID}$`), (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(EXISTING_PLAN_DETAIL) })
  );
  const qs = new URLSearchParams({ edit: PLAN_ID, ticker: 'AAPL', market: 'US' }).toString();
  await page.goto(`/#/TradePlan?${qs}`);
  await expect(page.getByPlaceholder(/describe the setup/i)).toHaveValue('Breakout above 50d MA on volume', { timeout: 10000 });
  // Stored risk_on (EXISTING_PLAN_DETAIL), market US; today's status is risk_off.
  await expect(page.locator('label').filter({ hasText: /regime at entry/i }).locator('xpath=../div')).toHaveText('Risk-on (US)');
  // Review fix: switching Market keeps the market the stored value was measured for.
  await page.locator('select').filter({ has: page.locator('option[value="UK"]') }).first().selectOption('UK');
  await expect(page.locator('label').filter({ hasText: /regime at entry/i }).locator('xpath=../div')).toHaveText('Risk-on (US)');
});

// ---------------------------------------------------------------------------
// SC-TP-09 through SC-TP-14 — ST-06, ST-07, ST-08 (v3.8 EPIC-03)
// ---------------------------------------------------------------------------

// ST-06 — Setup Type Classification Field

test('SC-TP-09: Setup type dropdown is present on the trade plan form', async ({ page }) => {
  await mockFallback(page);
  await mockMarketStatus(page);
  await page.goto('/#/TradePlan?ticker=AAPL&market=US');
  await expect(page.locator('h1, [class*="PageHeader"]').filter({ hasText: /Trade Plan/i })).toBeVisible({ timeout: 10000 });
  await expect(page.getByTestId('setup-type-select')).toBeVisible({ timeout: 8000 });
});

test('SC-TP-10: Setup type dropdown contains all six options', async ({ page }) => {
  await mockFallback(page);
  await mockMarketStatus(page);
  await page.goto('/#/TradePlan?ticker=AAPL&market=US');
  await expect(page.getByTestId('setup-type-select')).toBeVisible({ timeout: 8000 });

  const options = await page.getByTestId('setup-type-select').locator('option').allTextContents();
  const expected = ['Breakout', 'Pullback to MA', 'Momentum Continuation', 'Mean Reversion', 'Catalyst-driven', 'Other'];
  for (const opt of expected) {
    expect(options).toContain(opt);
  }
});

test('SC-TP-11: Setup type value is persisted in saved plan payload', async ({ page }) => {
  const posts = [];
  await mockFallback(page);
  await mockMarketStatus(page);
  await page.route(`${API}/trade-plans`, (route) => {
    if (route.request().method() === 'POST') {
      posts.push(JSON.parse(route.request().postData()));
      route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: { id: PLAN_ID } }) });
    } else { route.continue(); }
  });

  await page.goto('/#/TradePlan?ticker=AAPL&market=US');
  await expect(page.getByTestId('setup-type-select')).toBeVisible({ timeout: 8000 });
  await page.getByTestId('setup-type-select').selectOption('Breakout');
  await page.getByRole('button', { name: /save plan/i }).click();

  await expect.poll(() => posts.length).toBeGreaterThan(0);
  expect(posts[0].setup_type).toBe('Breakout');
});

// ST-07 — News Context Panel

test('SC-TP-12: News context panel renders for US ticker when news is available', async ({ page }) => {
  await mockFallback(page);
  await mockMarketStatus(page);
  await page.route(`${API}/news/AAPL`, (route) =>
    route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({ status: 'ok', data: [
        { title: 'Apple beats earnings', source: 'Reuters', created_at: new Date().toISOString() },
        { title: 'iPhone demand strong', source: 'Bloomberg', created_at: new Date().toISOString() },
      ]}),
    })
  );
  await page.route(new RegExp(`${API}/news/AAPL\\?limit=5`), (route) =>
    route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({ status: 'ok', data: [
        { title: 'Apple beats earnings', source: 'Reuters', created_at: new Date().toISOString() },
        { title: 'iPhone demand strong', source: 'Bloomberg', created_at: new Date().toISOString() },
      ]}),
    })
  );

  await page.goto('/#/TradePlan?ticker=AAPL&market=US');
  await expect(page.locator('h1, [class*="PageHeader"]').filter({ hasText: /Trade Plan/i })).toBeVisible({ timeout: 10000 });
  await expect(page.getByTestId('news-context-panel')).toBeVisible({ timeout: 8000 });
});

test('SC-TP-13: News panel is collapsible', async ({ page }) => {
  await mockFallback(page);
  await mockMarketStatus(page);
  await page.route(new RegExp(`${API}/news/AAPL`), (route) =>
    route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({ status: 'ok', data: [
        { title: 'Apple beats earnings', source: 'Reuters', created_at: new Date().toISOString() },
      ]}),
    })
  );

  await page.goto('/#/TradePlan?ticker=AAPL&market=US');
  await expect(page.getByTestId('news-context-panel')).toBeVisible({ timeout: 8000 });
  // Toggle should be clickable
  await page.getByTestId('news-panel-toggle').click();
  // Headline list should be hidden after collapse
  await expect(page.getByTestId('news-headline-list')).not.toBeVisible({ timeout: 3000 });
});

// ST-08 — AI-Assisted Thesis Generation

test('SC-TP-14: Generate thesis button is present on the trade plan form', async ({ page }) => {
  await mockFallback(page);
  await mockMarketStatus(page);
  await page.goto('/#/TradePlan?ticker=AAPL&market=US');
  await expect(page.locator('h1, [class*="PageHeader"]').filter({ hasText: /Trade Plan/i })).toBeVisible({ timeout: 10000 });
  await expect(page.getByTestId('generate-thesis-btn')).toBeVisible({ timeout: 8000 });
});

test('SC-TP-15: Clicking generate thesis populates the setup thesis textarea', async ({ page }) => {
  await mockFallback(page);
  await mockMarketStatus(page);
  await page.goto('/#/TradePlan?ticker=AAPL&market=US');
  await expect(page.getByTestId('generate-thesis-btn')).toBeVisible({ timeout: 8000 });

  // Select a setup type first
  await page.getByTestId('setup-type-select').selectOption('Breakout');
  await page.getByTestId('generate-thesis-btn').click();

  const textarea = page.getByTestId('setup-thesis-textarea');
  const value = await textarea.inputValue();
  expect(value.length).toBeGreaterThan(10);
});

test('SC-TP-16: AI draft badge appears after generating thesis and clears on user edit', async ({ page }) => {
  await mockFallback(page);
  await mockMarketStatus(page);
  await page.goto('/#/TradePlan?ticker=AAPL&market=US');
  await expect(page.getByTestId('generate-thesis-btn')).toBeVisible({ timeout: 8000 });

  await page.getByTestId('generate-thesis-btn').click();
  await expect(page.getByTestId('ai-draft-badge')).toBeVisible({ timeout: 3000 });

  // Editing the textarea should clear the badge
  await page.getByTestId('setup-thesis-textarea').click();
  await page.keyboard.press('End');
  await page.keyboard.type(' edited');
  await expect(page.getByTestId('ai-draft-badge')).not.toBeVisible({ timeout: 3000 });
});

// ST-16 (BLG-QA-137, EPIC-05, v8.6): SC-TP-16 above only exercises
// setNarrativeField("setup_thesis")'s own onChange. TradePlan.js's
// setNarrativeField() is a shared factory used identically by all 4
// narrative fields (setup_thesis, entry_rationale, confirmation_criteria,
// early_exit_conditions) -- editing ANY of them must clear the single
// shared `isAiDraft` badge, not just setup_thesis. These 3 tests close the
// gap for the other 3 fields.
test('SC-TP-16b: AI draft badge clears when editing Entry Rationale (not setup_thesis)', async ({ page }) => {
  await mockFallback(page);
  await mockMarketStatus(page);
  await page.goto('/#/TradePlan?ticker=AAPL&market=US');
  await expect(page.getByTestId('generate-thesis-btn')).toBeVisible({ timeout: 8000 });

  await page.getByTestId('generate-thesis-btn').click();
  await expect(page.getByTestId('ai-draft-badge')).toBeVisible({ timeout: 3000 });

  await page.getByPlaceholder('Why enter now? What specific trigger confirms the thesis?').click();
  await page.keyboard.press('End');
  await page.keyboard.type('Volume surge on breakout.');
  await expect(page.getByTestId('ai-draft-badge')).not.toBeVisible({ timeout: 3000 });
});

test('SC-TP-16c: AI draft badge clears when editing Confirmation Criteria (not setup_thesis)', async ({ page }) => {
  await mockFallback(page);
  await mockMarketStatus(page);
  await page.goto('/#/TradePlan?ticker=AAPL&market=US');
  await expect(page.getByTestId('generate-thesis-btn')).toBeVisible({ timeout: 8000 });

  await page.getByTestId('generate-thesis-btn').click();
  await expect(page.getByTestId('ai-draft-badge')).toBeVisible({ timeout: 3000 });

  await page.getByPlaceholder('What must be true before pressing the button? (e.g. volume > 1.5× avg, no earnings within 5 days)').click();
  await page.keyboard.press('End');
  await page.keyboard.type('No earnings within 5 days.');
  await expect(page.getByTestId('ai-draft-badge')).not.toBeVisible({ timeout: 3000 });
});

test('SC-TP-16d: AI draft badge clears when editing Early Exit Conditions (not setup_thesis)', async ({ page }) => {
  await mockFallback(page);
  await mockMarketStatus(page);
  await page.goto('/#/TradePlan?ticker=AAPL&market=US');
  await expect(page.getByTestId('generate-thesis-btn')).toBeVisible({ timeout: 8000 });

  await page.getByTestId('generate-thesis-btn').click();
  await expect(page.getByTestId('ai-draft-badge')).toBeVisible({ timeout: 3000 });

  await page.getByPlaceholder('Under what conditions would you exit before the stop is hit?').click();
  await page.keyboard.press('End');
  await page.keyboard.type('Close below the 20-day MA.');
  await expect(page.getByTestId('ai-draft-badge')).not.toBeVisible({ timeout: 3000 });
});

// ST-03 — Pre-Entry Validation Panel (SI-01)

test('SC-TP-17: Pre-entry checks panel renders when ticker and quantity are set', async ({ page }) => {
  await mockFallback(page);
  await mockMarketStatus(page);
  await page.route(`${API}/portfolio/pre-entry-validation*`, (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(PRE_ENTRY_VALIDATION_PASS) })
  );
  await page.route(new RegExp(`${API}/news/AAPL`), (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: [] }) })
  );

  await page.goto('/#/TradePlan?ticker=AAPL&market=US');
  await expect(page.locator('h1, [class*="PageHeader"]').filter({ hasText: /Trade Plan/i })).toBeVisible({ timeout: 10000 });

  // Panel should not be visible before quantity is set
  await expect(page.getByTestId('pre-entry-checks-panel')).not.toBeVisible({ timeout: 3000 });

  // Fill quantity
  await page.getByPlaceholder(/e\.g\. 50/i).fill('10');

  // Panel should now appear
  await expect(page.getByTestId('pre-entry-checks-panel')).toBeVisible({ timeout: 5000 });
});

test('SC-TP-18: Pre-entry checks panel hidden when quantity is empty', async ({ page }) => {
  await mockFallback(page);
  await mockMarketStatus(page);
  await page.route(new RegExp(`${API}/news/AAPL`), (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: [] }) })
  );

  await page.goto('/#/TradePlan?ticker=AAPL&market=US');
  await expect(page.locator('h1, [class*="PageHeader"]').filter({ hasText: /Trade Plan/i })).toBeVisible({ timeout: 10000 });
  await expect(page.getByTestId('pre-entry-checks-panel')).not.toBeVisible({ timeout: 3000 });
});

test('SC-TP-19: Override acknowledgement checkbox visible when advisory warning present', async ({ page }) => {
  await mockFallback(page);
  await mockMarketStatus(page);
  await page.route(`${API}/portfolio/pre-entry-validation*`, (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(PRE_ENTRY_VALIDATION_WARN) })
  );
  await page.route(new RegExp(`${API}/news/AAPL`), (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: [] }) })
  );

  await page.goto('/#/TradePlan?ticker=AAPL&market=US');
  await expect(page.locator('h1, [class*="PageHeader"]').filter({ hasText: /Trade Plan/i })).toBeVisible({ timeout: 10000 });
  await page.getByPlaceholder(/e\.g\. 50/i).fill('10');
  await expect(page.getByTestId('pre-entry-checks-panel')).toBeVisible({ timeout: 5000 });
  await expect(page.getByTestId('override-acknowledgement-checkbox')).toBeVisible({ timeout: 5000 });
});

test('SC-TP-20: Plan saves with pre_entry_override_acknowledged in payload when override checked', async ({ page }) => {
  await mockFallback(page);
  await mockMarketStatus(page);
  await page.route(`${API}/portfolio/pre-entry-validation*`, (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(PRE_ENTRY_VALIDATION_WARN) })
  );
  await page.route(new RegExp(`${API}/news/AAPL`), (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: [] }) })
  );

  let capturedBody = null;
  await page.route(`${API}/trade-plans`, (route) => {
    if (route.request().method() === 'POST') {
      capturedBody = JSON.parse(route.request().postData() || '{}');
      route.fulfill({ status: 201, contentType: 'application/json', body: JSON.stringify(TRADE_PLAN_SAVED) });
    } else {
      route.continue();
    }
  });

  await page.goto('/#/TradePlan?ticker=AAPL&market=US');
  await expect(page.locator('h1, [class*="PageHeader"]').filter({ hasText: /Trade Plan/i })).toBeVisible({ timeout: 10000 });
  await page.getByPlaceholder(/e\.g\. 50/i).fill('10');
  await expect(page.getByTestId('override-acknowledgement-checkbox')).toBeVisible({ timeout: 5000 });
  await page.getByTestId('override-acknowledgement-checkbox').check();

  // Save the plan
  await page.getByRole('button', { name: /Save Plan/i }).click();
  await expect(page.locator('text=/saved|success/i')).toBeVisible({ timeout: 5000 });

  expect(capturedBody).not.toBeNull();
  expect(capturedBody.pre_entry_override_acknowledged).toBe(true);
});

// ST-16 — entry_price / stop_price parameters in pre-entry validation API call

test('SC-TP-21: Pre-entry validation request includes entry_price and stop_price when both are provided', async ({ page }) => {
  await mockFallback(page);
  await mockMarketStatus(page);
  await page.route(new RegExp(`${API}/news/AAPL`), (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: [] }) })
  );

  let capturedUrl = null;
  await page.route(`${API}/portfolio/pre-entry-validation*`, (route) => {
    capturedUrl = route.request().url();
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(PRE_ENTRY_VALIDATION_PASS) });
  });

  await page.goto('/#/TradePlan?ticker=AAPL&market=US');
  await expect(page.locator('h1, [class*="PageHeader"]').filter({ hasText: /Trade Plan/i })).toBeVisible({ timeout: 10000 });

  // Fill quantity to trigger the validation panel
  await page.getByPlaceholder(/e\.g\. 50/i).fill('10');
  // Fill entry and stop prices
  await page.getByTestId('planned-entry-price-input').fill('150');
  await page.getByTestId('planned-stop-price-input').fill('142');

  // Wait for the panel to load
  await expect(page.getByTestId('pre-entry-checks-panel')).toBeVisible({ timeout: 5000 });

  // Verify the API request URL includes both price params
  expect(capturedUrl).not.toBeNull();
  expect(capturedUrl).toContain('entry_price=150');
  expect(capturedUrl).toContain('stop_price=142');
});

// ST-17 — No "Gemini" text in AI thesis generation UI

test('SC-TP-22: AI thesis generation UI contains no Gemini references', async ({ page }) => {
  await mockFallback(page);
  await mockMarketStatus(page);
  await page.route(new RegExp(`${API}/news/AAPL`), (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: [] }) })
  );

  await page.goto('/#/TradePlan?ticker=AAPL&market=US');
  await expect(page.locator('h1, [class*="PageHeader"]').filter({ hasText: /Trade Plan/i })).toBeVisible({ timeout: 10000 });

  // Check entire page text for Gemini references
  const pageContent = await page.locator('body').innerText();
  expect(pageContent.toLowerCase()).not.toContain('gemini');
});

// ---------------------------------------------------------------------------
// SC-TP-23 — Claude thesis feedback mechanism (ST-07, BLG-FE-46, v6.5)
// docs/design/2026-07-02__release-v6.5/thesis-feedback-mechanism/ux_spec.md
// ---------------------------------------------------------------------------

const GENERATE_PLAN_RESPONSE = {
  status: 'ok',
  data: {
    available: true,
    fields: {
      setup_thesis: 'Claude-generated thesis: AAPL breaking out above 200 EMA on rising volume.',
      entry_rationale: 'Momentum confirmed by relative strength vs SPY.',
      confirmation_criteria: 'Close above prior resistance on 2x avg volume.',
    },
    // ST-07 (BLG-FE-143, EPIC-03, v8.5): real shape returned by
    // generate_full_plan() (backend/services/gemini_service.py) alongside
    // `fields` -- previously omitted from this fixture since nothing
    // consumed it yet.
    model_version: 'claude-haiku-4-5',
    prompt_version: 'v3.0',
  },
};

async function mockImproveWithAi(page, payload = GENERATE_PLAN_RESPONSE) {
  await page.route(`${API}/trade-plans/generate-plan`, (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(payload) })
  );
}

// mockFallback registers a catch-all `${API}/` route; Playwright resolves
// overlapping routes in most-recently-registered-first order, so any
// specific mock (e.g. mockImproveWithAi) must be (re-)registered AFTER
// mockFallback runs inside this helper, not before it's called — otherwise
// the catch-all silently wins and the specific mock is never reached.
async function gotoTradePlanForAi(page, { improveWithAi } = {}) {
  await mockFallback(page);
  if (improveWithAi) await mockImproveWithAi(page, improveWithAi === true ? undefined : improveWithAi);
  await mockMarketStatus(page);
  await page.route(new RegExp(`${API}/news/AAPL`), (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: [] }) })
  );
  await page.goto('/#/TradePlan?ticker=AAPL&market=US');
  await expect(page.locator('h1, [class*="PageHeader"]').filter({ hasText: /Trade Plan/i })).toBeVisible({ timeout: 10000 });
}

test('SC-TP-23a: feedback control is not shown for template-only "Generate thesis" (not a Claude draft)', async ({ page }) => {
  await gotoTradePlanForAi(page);
  await expect(page.getByTestId('generate-thesis-btn')).toBeVisible({ timeout: 8000 });

  await page.getByTestId('generate-thesis-btn').click();
  await expect(page.getByTestId('ai-draft-badge')).toBeVisible({ timeout: 3000 });

  // Template-only draft sets isAiDraft but must never set isClaudeDraft — the
  // feedback control must not render (ux_spec.md "Trigger Condition" note).
  await expect(page.getByTestId('thesis-feedback-control')).toHaveCount(0);
});

test('SC-TP-23b: feedback control appears after "Improve with AI" (Claude draft) and not before', async ({ page }) => {
  await gotoTradePlanForAi(page, { improveWithAi: true });

  const improveBtn = page.getByTestId('improve-with-ai-btn');
  await expect(improveBtn).toBeVisible({ timeout: 8000 });
  await expect(page.getByTestId('thesis-feedback-control')).toHaveCount(0);

  await improveBtn.click();
  await expect(page.getByTestId('thesis-feedback-control')).toBeVisible({ timeout: 5000 });
  await expect(page.getByTestId('thesis-feedback-useful')).toBeVisible();
  await expect(page.getByTestId('thesis-feedback-not-useful')).toBeVisible();
});

// BLG-FE-287: a click that produces no draft says so and changes nothing.
for (const [name, status, body] of [
  ['available: false', 200, { status: 'ok', data: { available: false, error: 'Claude returned non-JSON response' } }],
  ['a 500', 500, { status: 'error', message: 'boom' }],
]) {
  test(`SC-TP-33 (${name}): "Improve with AI" says it is unavailable and leaves the form alone`, async ({ page }) => {
    await gotoTradePlanForAi(page);
    await page.route(`${API}/trade-plans/generate-plan`, (route) =>
      route.fulfill({ status, contentType: 'application/json', body: JSON.stringify(body) })
    );
    await page.getByTestId('setup-thesis-textarea').fill('My own thesis.');
    await expect(page.getByTestId('ai-draft-error')).toHaveCount(0);

    await page.getByTestId('improve-with-ai-btn').click();
    await expect(page.getByTestId('ai-draft-error')).toHaveText(
      'AI drafting is unavailable right now. The form was not changed.'
    );
    await expect(page.getByTestId('setup-thesis-textarea')).toHaveValue('My own thesis.');
    await expect(page.getByTestId('ai-draft-badge')).toHaveCount(0);

    // A later attempt that works clears the message and fills the form.
    await mockImproveWithAi(page);
    await page.getByTestId('improve-with-ai-btn').click();
    await expect(page.getByTestId('setup-thesis-textarea')).toHaveValue(GENERATE_PLAN_RESPONSE.data.fields.setup_thesis);
    await expect(page.getByTestId('ai-draft-error')).toHaveCount(0);
  });
}

// ST-81 (BLG-AI-53, v9.22): a section that failed the server's check keeps what the form held.
test('SC-TP-39: a withheld section is named and its field is unchanged; the next click clears the message', async ({ page }) => {
  const draft = (withheld) => ({
    ...GENERATE_PLAN_RESPONSE,
    data: {
      ...GENERATE_PLAN_RESPONSE.data,
      fields: { ...GENERATE_PLAN_RESPONSE.data.fields, ...Object.fromEntries(withheld.map((name) => [name, null])) },
      withheld_fields: withheld,
    },
  });
  await gotoTradePlanForAi(page, { improveWithAi: draft(['setup_thesis']) });
  const thesis = page.getByTestId('setup-thesis-textarea');
  const message = page.getByTestId('ai-draft-withheld');
  await thesis.fill('My own thesis.');
  await expect(message).toHaveCount(0);

  await page.getByTestId('improve-with-ai-btn').click();
  await expect(message).toHaveText(
    "The AI's text for Setup Thesis didn't pass its check, so that part of the form was not changed.");
  await expect(message).toHaveAttribute('role', 'status');
  await expect(thesis).toHaveValue('My own thesis.');
  // The thesis is still the trader's, so nothing calls it an AI draft.
  await expect(page.getByTestId('ai-draft-badge')).toHaveCount(0);
  await expect(page.getByTestId('thesis-feedback-control')).toHaveCount(0);
  // The sections that passed are filled.
  await expect.poll(() => page.locator('textarea').evaluateAll((els) => els.map((el) => el.value)))
    .toContain(GENERATE_PLAN_RESPONSE.data.fields.entry_rationale);
  await expect(page.getByTestId('ai-draft-error')).toHaveCount(0);

  // Named in form order, whatever order the server sends.
  await mockImproveWithAi(page, draft(['early_exit_conditions', 'setup_thesis', 'entry_rationale']));
  await page.getByTestId('improve-with-ai-btn').click();
  await expect(message).toHaveText("The AI's text for Setup Thesis, Entry Rationale and Early Exit Conditions "
    + "didn't pass its check, so that part of the form was not changed.");

  await mockImproveWithAi(page);
  await page.getByTestId('improve-with-ai-btn').click();
  await expect(thesis).toHaveValue(GENERATE_PLAN_RESPONSE.data.fields.setup_thesis);
  await expect(message).toHaveCount(0);
  await expect(page.getByTestId('ai-draft-badge')).toBeVisible();
  await expect(page.getByTestId('thesis-feedback-control')).toBeVisible();
});

for (const [name, ownText, version] of [["keeps the trader's own text", 'My own rationale.', null], ['is empty', '', 'v3.0']]) {
  test(`SC-TP-41: a withheld section that ${name} saves thesis_prompt_version ${version}`, async ({ page }) => {
    await gotoTradePlanForAi(page, {
      improveWithAi: {
        ...GENERATE_PLAN_RESPONSE,
        data: {
          ...GENERATE_PLAN_RESPONSE.data,
          fields: { ...GENERATE_PLAN_RESPONSE.data.fields, entry_rationale: null },
          withheld_fields: ['entry_rationale'],
        },
      },
    });
    let savedPayload = null;
    await page.route(`${API}/trade-plans`, (route) => {
      if (route.request().method() === 'POST') {
        savedPayload = route.request().postDataJSON();
        route.fulfill({ status: 201, contentType: 'application/json', body: JSON.stringify(TRADE_PLAN_SAVED) });
      } else {
        route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: [] }) });
      }
    });
    if (ownText) await page.getByPlaceholder('Why enter now? What specific trigger confirms the thesis?').fill(ownText);
    await page.getByTestId('improve-with-ai-btn').click();
    await expect(page.getByTestId('ai-draft-withheld')).toBeVisible();
    await expect(page.getByTestId('ai-draft-badge')).toBeVisible();

    await page.getByRole('button', { name: /save plan/i }).click();
    await expect.poll(() => savedPayload).not.toBeNull();
    expect(savedPayload.thesis_prompt_version).toBe(version);
    expect(savedPayload.thesis_model_version).toBe(version && 'claude-haiku-4-5');
    expect(savedPayload.is_ai_draft).toBe(true);
    expect(savedPayload.entry_rationale || '').toBe(ownText);
  });
}

test('SC-TP-42: a withheld thesis keeps the label of the text the form holds, also in the saved plan', async ({ page }) => {
  const withheldThesis = {
    ...GENERATE_PLAN_RESPONSE,
    data: {
      ...GENERATE_PLAN_RESPONSE.data,
      fields: { ...GENERATE_PLAN_RESPONSE.data.fields, setup_thesis: null },
      withheld_fields: ['setup_thesis'],
    },
  };
  await gotoTradePlanForAi(page, { improveWithAi: true });
  const badge = page.getByTestId('ai-draft-badge');
  const feedback = page.getByTestId('thesis-feedback-control');
  const thesis = page.getByTestId('setup-thesis-textarea');

  // An earlier AI draft, unedited: still labelled.
  await page.getByTestId('improve-with-ai-btn').click();
  await expect(badge).toBeVisible();
  await mockImproveWithAi(page, withheldThesis);
  await page.getByTestId('improve-with-ai-btn').click();
  await expect(page.getByTestId('ai-draft-withheld')).toBeVisible();
  await expect(thesis).toHaveValue(GENERATE_PLAN_RESPONSE.data.fields.setup_thesis);
  await expect(badge).toBeVisible();
  await expect(feedback).toBeVisible();

  // The trader's own text: never labelled, on the form or in the saved plan.
  await thesis.fill('My own thesis.');
  await page.getByTestId('improve-with-ai-btn').click();
  await expect(page.getByTestId('improve-with-ai-btn')).toHaveText('Improve with AI');
  await expect(page.getByTestId('ai-draft-withheld')).toBeVisible();
  await expect(badge).toHaveCount(0);
  await expect(feedback).toHaveCount(0);
  let savedPayload = null;
  await page.route(`${API}/trade-plans`, (route) => {
    if (route.request().method() === 'POST') savedPayload = route.request().postDataJSON();
    route.fulfill({ status: 201, contentType: 'application/json', body: JSON.stringify(TRADE_PLAN_SAVED) });
  });
  await page.getByRole('button', { name: /save plan/i }).click();
  await expect.poll(() => savedPayload).not.toBeNull();
  expect(savedPayload.setup_thesis).toBe('My own thesis.');
  expect(savedPayload.is_ai_draft).toBe(false);
  expect(savedPayload.thesis_model_version).toBeNull();
});

test('SC-TP-43: reopening a saved AI plan still offers the feedback control', async ({ page }) => {
  const plan = {
    id: 'plan-tp43', ticker: 'AAPL', market: 'US', status: 'draft', position_id: null, checklist_items: [],
    setup_thesis: 'Drafted by the AI.', is_ai_draft: true, thesis_model_version: 'claude-haiku-4-5', thesis_prompt_version: 'v3.3',
  };
  await mockFallback(page);
  await mockMarketStatus(page);
  await page.route(`${API}/trade-plans/${plan.id}`, (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: plan }) })
  );
  await page.goto(`/#/TradePlan?edit=${plan.id}`);
  await expect(page.getByTestId('setup-thesis-textarea')).toHaveValue(plan.setup_thesis);
  await expect(page.getByTestId('thesis-feedback-control')).toBeVisible();
});

for (const theme of ['dark', 'light']) {
  test(`SC-TP-40 (${theme}): the withheld-section message has enough contrast`, async ({ page }) => {
    await page.addInitScript((t) => window.localStorage.setItem('theme', t), theme);
    await gotoTradePlanForAi(page, {
      improveWithAi: { ...GENERATE_PLAN_RESPONSE, data: { ...GENERATE_PLAN_RESPONSE.data, withheld_fields: ['setup_thesis'] } },
    });
    await page.getByTestId('improve-with-ai-btn').click();
    await expect(page.getByTestId('ai-draft-withheld')).toBeVisible();
    await page.waitForFunction(() => document.getAnimations()
      .every((a) => a.playState !== 'running' || a.effect?.getTiming().iterations === Infinity));
    const { violations } = await new AxeBuilder({ page }).include('[data-testid="ai-draft-withheld"]').withRules(['color-contrast']).analyze();
    expect(violations).toEqual([]);
  });
}

test('SC-TP-34: a draft with no regime keeps the regime the app recorded', async ({ page }) => {
  await gotoTradePlanForAi(page, {
    improveWithAi: {
      ...GENERATE_PLAN_RESPONSE,
      data: {
        ...GENERATE_PLAN_RESPONSE.data,
        fields: { ...GENERATE_PLAN_RESPONSE.data.fields, regime_context_at_entry: null, r_target: null },
      },
    },
  });
  // The app has a regime of its own to keep.
  await mockMarketStatus(page, { status: 'ok', data: { regime_status: 'risk_off' } });
  await page.reload();
  let saved = null;
  await page.route(`${API}/trade-plans`, (route) => {
    if (route.request().method() !== 'POST') return route.fallback();
    saved = route.request().postDataJSON();
    return route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: { id: 'p1' } }) });
  });
  await page.getByTestId('improve-with-ai-btn').click();
  await expect(page.getByTestId('ai-draft-badge')).toBeVisible();
  await page.getByRole('button', { name: /Save Plan/i }).click();
  await expect.poll(() => saved?.regime_context_at_entry).toBe('risk_off');
});

test('SC-TP-23c: selecting "Useful" highlights it, disables both options, and shows the confirmation', async ({ page }) => {
  await gotoTradePlanForAi(page, { improveWithAi: true });

  await page.getByTestId('improve-with-ai-btn').click();
  await expect(page.getByTestId('thesis-feedback-useful')).toBeVisible({ timeout: 5000 });

  await page.getByTestId('thesis-feedback-useful').click();

  await expect(page.getByTestId('thesis-feedback-confirmation')).toBeVisible({ timeout: 1000 });
  await expect(page.getByTestId('thesis-feedback-confirmation')).toHaveText('Thanks — feedback recorded.');

  // After the confirmation fades (~2s), both options remain visible but disabled,
  // with the selected option highlighted (ux_spec.md "Post-selection").
  await expect(page.getByTestId('thesis-feedback-useful')).toBeVisible({ timeout: 3000 });
  await expect(page.getByTestId('thesis-feedback-useful')).toBeDisabled();
  await expect(page.getByTestId('thesis-feedback-useful')).toHaveAttribute('aria-pressed', 'true');
  await expect(page.getByTestId('thesis-feedback-not-useful')).toBeDisabled();
});

test('SC-TP-23d: selecting "Not useful" highlights it and disables both options (single-shot per draft)', async ({ page }) => {
  await gotoTradePlanForAi(page, { improveWithAi: true });

  await page.getByTestId('improve-with-ai-btn').click();
  await expect(page.getByTestId('thesis-feedback-not-useful')).toBeVisible({ timeout: 5000 });

  await page.getByTestId('thesis-feedback-not-useful').click();
  await expect(page.getByTestId('thesis-feedback-confirmation')).toBeVisible({ timeout: 1000 });

  await expect(page.getByTestId('thesis-feedback-not-useful')).toBeVisible({ timeout: 3000 });
  await expect(page.getByTestId('thesis-feedback-not-useful')).toBeDisabled();
  await expect(page.getByTestId('thesis-feedback-not-useful')).toHaveAttribute('aria-pressed', 'true');
  await expect(page.getByTestId('thesis-feedback-useful')).toBeDisabled();
});

test('SC-TP-23e: editing the thesis textarea after feedback hides the control entirely', async ({ page }) => {
  await gotoTradePlanForAi(page, { improveWithAi: true });

  await page.getByTestId('improve-with-ai-btn').click();
  await expect(page.getByTestId('thesis-feedback-useful')).toBeVisible({ timeout: 5000 });
  await page.getByTestId('thesis-feedback-useful').click();
  await expect(page.getByTestId('thesis-feedback-confirmation')).toBeVisible({ timeout: 1000 });

  await page.getByTestId('setup-thesis-textarea').click();
  await page.keyboard.press('End');
  await page.keyboard.type(' edited by trader');

  await expect(page.getByTestId('thesis-feedback-control')).toHaveCount(0);
  await expect(page.getByTestId('ai-draft-badge')).not.toBeVisible();
});

test('SC-TP-23f: thesis_feedback is included in the save payload once feedback is given', async ({ page }) => {
  await gotoTradePlanForAi(page, { improveWithAi: true });

  let savedPayload = null;
  await page.route(`${API}/trade-plans`, (route) => {
    if (route.request().method() === 'POST') {
      savedPayload = route.request().postDataJSON();
      route.fulfill({ status: 201, contentType: 'application/json', body: JSON.stringify(TRADE_PLAN_SAVED) });
    } else {
      route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: [] }) });
    }
  });

  await page.getByTestId('improve-with-ai-btn').click();
  await expect(page.getByTestId('thesis-feedback-useful')).toBeVisible({ timeout: 5000 });
  await page.getByTestId('thesis-feedback-useful').click();
  await expect(page.getByTestId('thesis-feedback-confirmation')).toBeVisible({ timeout: 1000 });

  await page.getByRole('button', { name: /save plan/i }).click();
  await expect(page.locator('[class*="emerald"]').filter({ hasText: /saved successfully/i })).toBeVisible({ timeout: 8000 });

  expect(savedPayload.thesis_feedback).toBe('useful');
});

// ST-07 (BLG-FE-143, EPIC-03, v8.5) — thesis_model_version/thesis_prompt_version
// AC-01: AI-generated content (Improve with AI, the real Claude path) has both
// fields populated in the save payload. AC-02: manually-typed or user-edited
// content leaves both fields null -- covers the client-side-template path
// (never AI) and the edit-after-AI path (no longer purely AI-generated).

test('SC-TP-24a: "Improve with AI" (Claude) populates thesis_model_version/thesis_prompt_version in the save payload', async ({ page }) => {
  await gotoTradePlanForAi(page, { improveWithAi: true });

  let savedPayload = null;
  await page.route(`${API}/trade-plans`, (route) => {
    if (route.request().method() === 'POST') {
      savedPayload = route.request().postDataJSON();
      route.fulfill({ status: 201, contentType: 'application/json', body: JSON.stringify(TRADE_PLAN_SAVED) });
    } else {
      route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: [] }) });
    }
  });

  await page.getByTestId('improve-with-ai-btn').click();
  await expect(page.getByTestId('thesis-feedback-control')).toBeVisible({ timeout: 5000 });

  await page.getByRole('button', { name: /save plan/i }).click();
  await expect(page.locator('[class*="emerald"]').filter({ hasText: /saved successfully/i })).toBeVisible({ timeout: 8000 });

  expect(savedPayload.thesis_model_version).toBe('claude-haiku-4-5');
  expect(savedPayload.thesis_prompt_version).toBe('v3.0');
});

test('SC-TP-24b: template-only "Generate thesis" (not Claude) leaves thesis_model_version/thesis_prompt_version null', async ({ page }) => {
  await gotoTradePlanForAi(page);

  let savedPayload = null;
  await page.route(`${API}/trade-plans`, (route) => {
    if (route.request().method() === 'POST') {
      savedPayload = route.request().postDataJSON();
      route.fulfill({ status: 201, contentType: 'application/json', body: JSON.stringify(TRADE_PLAN_SAVED) });
    } else {
      route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: [] }) });
    }
  });

  await page.getByTestId('generate-thesis-btn').click();
  await expect(page.getByTestId('ai-draft-badge')).toBeVisible({ timeout: 3000 });

  await page.getByRole('button', { name: /save plan/i }).click();
  await expect(page.locator('[class*="emerald"]').filter({ hasText: /saved successfully/i })).toBeVisible({ timeout: 8000 });

  expect(savedPayload.thesis_model_version).toBeNull();
  expect(savedPayload.thesis_prompt_version).toBeNull();
});

test('SC-TP-24c: editing a narrative field after "Improve with AI" clears thesis_model_version/thesis_prompt_version before save', async ({ page }) => {
  await gotoTradePlanForAi(page, { improveWithAi: true });

  let savedPayload = null;
  await page.route(`${API}/trade-plans`, (route) => {
    if (route.request().method() === 'POST') {
      savedPayload = route.request().postDataJSON();
      route.fulfill({ status: 201, contentType: 'application/json', body: JSON.stringify(TRADE_PLAN_SAVED) });
    } else {
      route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: [] }) });
    }
  });

  await page.getByTestId('improve-with-ai-btn').click();
  await expect(page.getByTestId('thesis-feedback-control')).toBeVisible({ timeout: 5000 });

  // Manual edit to a narrative field -- content is no longer purely AI-generated.
  await page.getByTestId('setup-thesis-textarea').click();
  await page.keyboard.press('End');
  await page.keyboard.type(' edited by trader');
  await expect(page.getByTestId('ai-draft-badge')).not.toBeVisible();

  await page.getByRole('button', { name: /save plan/i }).click();
  await expect(page.locator('[class*="emerald"]').filter({ hasText: /saved successfully/i })).toBeVisible({ timeout: 8000 });

  expect(savedPayload.thesis_model_version).toBeNull();
  expect(savedPayload.thesis_prompt_version).toBeNull();
});

// ---------------------------------------------------------------------------
// SC-TP-24–27 — Trade Plan Tags (ST-05, BLG-FEAT-52, EPIC-02, v6.8)
// Design source: docs/design/2026-07-08__release-v6.8/trade-tagging/ux_spec.md
// ---------------------------------------------------------------------------

async function mockTradePlanTags(page, tags = []) {
  await page.route(`${API}/trade-plans/tags`, (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: tags }) })
  );
}

test('SC-TP-24: Tags section renders with "No tags" placeholder when plan has no tags', async ({ page }) => {
  await mockFallback(page);
  await mockMarketStatus(page);
  await mockTradePlanTags(page, ['momentum', 'breakout']);
  await gotoTradePlan(page, { ticker: 'AAPL', market: 'US' });

  await expect(page.getByTestId('trade-plan-tags')).toBeVisible({ timeout: 5000 });
  await expect(page.getByTestId('trade-plan-tags')).toContainText(/no tags/i);
  await expect(page.getByTestId('trade-plan-tag-input')).toBeVisible();
});

test('SC-TP-25: Typing a tag and pressing Enter adds it as a pill', async ({ page }) => {
  await mockFallback(page);
  await mockMarketStatus(page);
  await mockTradePlanTags(page);
  await gotoTradePlan(page, { ticker: 'AAPL', market: 'US' });

  await page.getByTestId('trade-plan-tag-input').fill('Breakout Setup');
  await page.getByTestId('trade-plan-tag-input').press('Enter');

  // Normalised: lowercase, spaces -> hyphens
  await expect(page.getByTestId('trade-plan-tags')).toContainText('breakout-setup');
  await expect(page.getByTestId('trade-plan-tag-remove-breakout-setup')).toBeVisible();
});

test('SC-TP-26: Clicking the X on a tag pill removes it', async ({ page }) => {
  await mockFallback(page);
  await mockMarketStatus(page);
  await mockTradePlanTags(page);
  await gotoTradePlan(page, { ticker: 'AAPL', market: 'US' });

  await page.getByTestId('trade-plan-tag-input').fill('momentum');
  await page.getByTestId('trade-plan-tag-input').press('Enter');
  await expect(page.getByTestId('trade-plan-tag-remove-momentum')).toBeVisible();

  await page.getByTestId('trade-plan-tag-remove-momentum').click();

  await expect(page.getByTestId('trade-plan-tag-remove-momentum')).toHaveCount(0);
  await expect(page.getByTestId('trade-plan-tags')).toContainText(/no tags/i);
});

test('SC-TP-27: trade_tags is included in the save payload', async ({ page }) => {
  await mockFallback(page);
  await mockMarketStatus(page);
  await mockTradePlanTags(page);
  await gotoTradePlan(page, { ticker: 'AAPL', market: 'US' });

  let savedPayload = null;
  await page.route(`${API}/trade-plans`, (route) => {
    if (route.request().method() === 'POST') {
      savedPayload = route.request().postDataJSON();
      route.fulfill({ status: 201, contentType: 'application/json', body: JSON.stringify(TRADE_PLAN_SAVED) });
    } else {
      route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: [] }) });
    }
  });

  await page.getByTestId('trade-plan-tag-input').fill('earnings-play');
  await page.getByTestId('trade-plan-tag-input').press('Enter');

  await page.getByRole('button', { name: /save plan/i }).click();
  await expect(page.locator('[class*="emerald"]').filter({ hasText: /saved successfully/i })).toBeVisible({ timeout: 8000 });

  expect(savedPayload.trade_tags).toEqual(['earnings-play']);
});

test('SC-TP-28: Tag suggestion is selectable via keyboard (Tab + Enter), not just mouse (EPIC-01, ST-01)', async ({ page }) => {
  await mockFallback(page);
  await mockMarketStatus(page);
  await mockTradePlanTags(page, ['momentum', 'breakout']);
  await gotoTradePlan(page, { ticker: 'AAPL', market: 'US' });

  const tagInput = page.getByTestId('trade-plan-tag-input');
  await tagInput.fill('mom');

  const suggestion = page.getByRole('button', { name: 'momentum', exact: true });
  await expect(suggestion).toBeVisible();

  await suggestion.focus();
  await page.keyboard.press('Enter');

  await expect(page.getByTestId('trade-plan-tags')).toContainText('momentum');
  await expect(page.getByTestId('trade-plan-tag-remove-momentum')).toBeVisible();
});

// ---------------------------------------------------------------------------
// SC-TP-30 — Double-submit guard (ST-22, BLG-API-06, EPIC-03, v9.11)
// POST /trade-plans has no uniqueness rule, so the page prevents a duplicate:
// a double-click sends one POST, and Save after a successful create updates
// that plan (PUT) instead of creating a second one.
// ---------------------------------------------------------------------------

test('SC-TP-30: a double-click on Save sends one POST; a later Save updates the created plan', async ({ page }) => {
  await mockFallback(page);
  await mockMarketStatus(page);
  await mockByPosition(page, NO_PLAN_FOR_POSITION);
  let posts = 0;
  const puts = [];
  await page.route(`${API}/trade-plans`, async (route) => {
    if (route.request().method() === 'POST') {
      posts += 1;
      await new Promise((r) => setTimeout(r, 400)); // keep the first request in flight
      return route.fulfill({ status: 201, contentType: 'application/json', body: JSON.stringify(TRADE_PLAN_SAVED) });
    }
    return route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: [] }) });
  });
  await page.route(new RegExp(`${API}/trade-plans/[^/]+$`), (route) => {
    if (route.request().method() === 'PUT') {
      puts.push(route.request().url());
      return route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(TRADE_PLAN_SAVED) });
    }
    return route.fallback();
  });
  await gotoTradePlan(page, { ticker: 'AAPL', market: 'US' });

  // Two clicks in the same task, before React can re-render the button as disabled.
  await page.getByRole('button', { name: /save plan/i }).evaluate((el) => { el.click(); el.click(); });
  await expect(page.locator('[class*="emerald"]').filter({ hasText: /saved successfully/i })).toBeVisible({ timeout: 8000 });
  expect(posts).toBe(1);

  const update = page.getByRole('button', { name: /update plan/i });
  await expect(update).toBeVisible();
  await update.click();
  await expect.poll(() => puts.length).toBe(1);
  expect(puts[0]).toContain(`/trade-plans/${TRADE_PLAN_SAVED.data.id}`);
  expect(posts).toBe(1);
});

// ---------------------------------------------------------------------------
// SC-TP-31 — Advisory checks never block submission (ST-13, EPIC-02, v9.13, BLG-QA-208)
// strategy_rules.md §4.2.6: pre-entry checks are advisory only -- they never prevent,
// gate or auto-reject plan submission. The API half is
// tests/test_pre_entry_validation.py::TestAggregateStatus::test_response_always_200_on_fail;
// this is the form half (traceability matrix C4.2.6).
// ---------------------------------------------------------------------------

function preEntryPayload(advisoryStatus) {
  const failing = advisoryStatus === 'fail';
  return {
    status: 'ok',
    data: {
      ticker: 'AAPL',
      market: 'US',
      quantity: 10,
      advisory_status: advisoryStatus,
      override_required: failing,
      checks: [
        { rule: 'regime_gate', status: failing ? 'fail' : 'pass', detail: failing ? 'US market is Risk-Off' : 'US market is Risk-On', severity: 'fail' },
        { rule: 'cash_constraint', status: 'warn', detail: 'Cash within 5% of limit', severity: 'warn' },
        { rule: 'sector_concentration', status: 'pass', detail: 'Sector within limits', severity: 'warn' },
        { rule: 'earnings_proximity', status: 'pass', detail: 'Earnings 60 days away', severity: 'warn' },
        { rule: 'sizing_validity', status: 'pass', detail: 'Position sizing valid', severity: 'warn' },
      ],
    },
  };
}

for (const [advisoryStatus, badge] of [['fail', 'Fail'], ['warn', 'Warn']]) {
  test(`SC-TP-31 (${advisoryStatus}): a plan saves while the pre-entry panel shows ${badge}`, async ({ page }) => {
    let posts = 0;
    await mockFallback(page);
    await mockMarketStatus(page);
    await mockByPosition(page, NO_PLAN_FOR_POSITION);
    await page.route(`${API}/trade-plans`, (route) => {
      if (route.request().method() === 'POST') {
        posts += 1;
        return route.fulfill({ status: 201, contentType: 'application/json', body: JSON.stringify(TRADE_PLAN_SAVED) });
      }
      return route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: [] }) });
    });
    await page.route(`${API}/portfolio/pre-entry-validation*`, (route) =>
      route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(preEntryPayload(advisoryStatus)) })
    );
    await page.route(new RegExp(`${API}/news/AAPL`), (route) =>
      route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: [] }) })
    );
    await gotoTradePlan(page, { ticker: 'AAPL', market: 'US' });
    await page.getByPlaceholder(/e\.g\. 50/i).fill('10');

    const panel = page.getByTestId('pre-entry-checks-panel');
    await expect(panel.getByText(badge, { exact: true })).toBeVisible({ timeout: 5000 });

    const save = page.getByRole('button', { name: /save plan/i });
    await expect(save).toBeEnabled();
    await save.click();
    await expect(page.locator('[class*="emerald"]').filter({ hasText: /saved successfully/i })).toBeVisible({ timeout: 8000 });
    expect(posts).toBe(1);
    // The panel's verdict is unchanged by the save -- it advised, it did not gate.
    await expect(panel.getByText(badge, { exact: true })).toBeVisible();
  });
}

// ---------------------------------------------------------------------------
// SC-TP-32 — Dated pre-entry snapshot on save (ST-05, EPIC-02, v9.16, BLG-FE-271)
// trade_plan.md v1.22 §5e; docs/design/2026-11-06__release-v9.16/plan-linked-pre-entry-checks/
// decision_record.md §6. Trade Entry reads the snapshot to decide whether to re-run the checks.
// ---------------------------------------------------------------------------

async function gotoTradePlanCapturingPost(page, onPost) {
  await mockFallback(page);
  await mockMarketStatus(page);
  await mockByPosition(page, NO_PLAN_FOR_POSITION);
  await page.route(`${API}/trade-plans`, (route) => {
    if (route.request().method() === 'POST') {
      onPost(route.request().postDataJSON());
      return route.fulfill({ status: 201, contentType: 'application/json', body: JSON.stringify(TRADE_PLAN_SAVED) });
    }
    return route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: [] }) });
  });
  await page.route(`${API}/portfolio/pre-entry-validation*`, (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(preEntryPayload('warn')) })
  );
  await page.route(new RegExp(`${API}/news/AAPL`), (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: [] }) })
  );
  await gotoTradePlan(page, { ticker: 'AAPL', market: 'US' });
}

test('SC-TP-32a: with a panel result, Save sends a dated snapshot', async ({ page }) => {
  const now = new Date('2026-11-09T12:00:00Z');
  await page.clock.setFixedTime(now);
  let body = null;
  await gotoTradePlanCapturingPost(page, (b) => { body = b; });
  await page.getByPlaceholder(/e\.g\. 50/i).fill('10');
  await expect(page.getByTestId('pre-entry-checks-panel').getByText('Warn', { exact: true })).toBeVisible({ timeout: 5000 });
  await page.getByTestId('override-acknowledgement-checkbox').check();

  await page.getByRole('button', { name: /save plan/i }).click();
  await expect.poll(() => body).not.toBeNull();
  const snap = body.pre_entry_validation_snapshot;
  expect(snap).not.toBeNull();
  expect(snap.captured_at).toBe(now.toISOString());
  expect(snap.advisory_status).toBe('warn');
  expect(snap.checks.map((c) => c.rule)).toContain('regime_gate');
  expect(snap.inputs.quantity).toBe(10);
  expect(body.pre_entry_override_acknowledged).toBe(true);
});

test('SC-TP-32b: with no panel result, Save sends a null snapshot', async ({ page }) => {
  let body = null;
  await gotoTradePlanCapturingPost(page, (b) => { body = b; });
  await expect(page.getByTestId('pre-entry-checks-panel')).toHaveCount(0);
  await page.getByRole('button', { name: /save plan/i }).click();
  await expect.poll(() => body).not.toBeNull();
  expect(body).toHaveProperty('pre_entry_validation_snapshot', null);
  expect(body.pre_entry_override_acknowledged).toBe(false);
});

test('SC-TP-32c: editing a plan sends the current snapshot and the loaded acknowledgement on PUT', async ({ page }) => {
  const plan = {
    id: 'plan-tp32c', ticker: 'AAPL', market: 'US', status: 'draft', position_id: null, checklist_items: [],
    planned_quantity: 10, planned_entry_price: 150, planned_stop_price: 140,
    pre_entry_override_acknowledged: true,
    // ST-12 (v9.17, trade_plan.md §5e): the stored tick stands only when the first result has the
    // stored snapshot's key, so the stored snapshot carries the same WARN statuses as the live result.
    pre_entry_validation_snapshot: {
      captured_at: '2026-11-01T09:00:00.000Z',
      advisory_status: 'warn',
      checks: preEntryPayload('warn').data.checks.map(({ rule, status }) => ({ rule, status, detail: null })),
      inputs: {},
    },
  };
  const now = new Date('2026-11-09T12:00:00Z');
  await page.clock.setFixedTime(now);
  let put = null;
  await mockFallback(page);
  await mockMarketStatus(page);
  await page.route(`${API}/trade-plans/${plan.id}`, (route) => {
    if (route.request().method() === 'PUT') {
      put = route.request().postDataJSON();
      return route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: plan }) });
    }
    return route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: plan }) });
  });
  await page.route(`${API}/portfolio/pre-entry-validation*`, (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(preEntryPayload('warn')) })
  );
  await page.goto(`/#/TradePlan?edit=${plan.id}`);
  const panel = page.getByTestId('pre-entry-checks-panel');
  await expect(panel.getByText('Warn', { exact: true })).toBeVisible({ timeout: 10000 });
  await expect(page.getByTestId('override-acknowledgement-checkbox')).toBeChecked();
  await page.getByTestId('override-acknowledgement-checkbox').uncheck();
  await page.getByRole('button', { name: /update plan/i }).click();
  await expect.poll(() => put).not.toBeNull();
  expect(put.pre_entry_validation_snapshot.advisory_status).toBe('warn');
  expect(put.pre_entry_validation_snapshot.captured_at).toBe(now.toISOString());
  expect(put.pre_entry_override_acknowledged).toBe(false);
});
