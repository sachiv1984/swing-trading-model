/**
 * EPIC-02 v6.2 — AI Advisory Layer: Daily Briefing Card and Chat Widget
 *
 * Coverage (ST-07 and ST-09):
 *
 *   SC-AB-01  "Today's Briefing" card is visible on the Dashboard page (ST-07/AC-01)
 *   SC-AB-02  Card body shows summary and action list after API response (ST-07/AC-02)
 *   SC-AB-03  Card shows generation timestamp and Regenerate button (ST-07/AC-03)
 *   SC-AB-04  Regenerate button triggers a new POST /ai/daily-briefing and updates card (ST-07/AC-05)
 *   SC-AB-05  "AI Advisory" badge visible on the card, non-dismissible (ST-22/EPIC-05/v9.4, BLG-AI-05)
 *
 *   SC-AC-01  AI chat widget "Ask the AI" button (renamed from "Ask Advisor", v9.19 ST-03) is visible on the Positions page (ST-09/AC-01)
 *   SC-AC-02  AI chat widget "Ask the AI" button is visible on the Signals page (ST-09/AC-01)
 *   SC-AC-03  User can type a question and submit; response displayed in widget (ST-09/AC-02)
 *   SC-AC-04  Loading indicator shown while POST /ai/chat is in-flight (ST-09/AC-04)
 *   SC-AC-05  Error state shown when POST /ai/chat fails (ST-09/AC-05)
 *   SC-AB-06  The briefing's AI data note shows when ready, not while loading (v9.19 ST-03)
 *   SC-AC-07  The chat is named "Ask the AI"; its footer data note links to /Help#data (v9.19 ST-03, help.md HW-05)
 *   SC-AC-08  **word** in a chat answer shows as bold and *word* as italic (BLG-FE-375), the user's own text as typed; line breaks kept (BLG-FE-374)
 *   SC-AB-07  **word** in the briefing and its chat answer shows as bold (BLG-FE-374)
 *   SC-AC-06  Advisory footer disclaimer visible and mentions "advisory" (ST-10/AC-02, AC-03, v6.4)
 *
 * AC-04 (ST-07) and AC-03 (ST-09) are staging-only human sign-off items and are
 * not covered by automated Playwright tests (per spec). ST-10/AC-04 (Head of UX &
 * Design sign-off) is a human/agent-mediated sign-off, not Playwright-testable.
 *
 * HashRouter: all navigation via page.goto('/#/…')
 */

'use strict';

const { test, expect } = require('./fixtures/api-status-guard');

// ST-09 (EPIC-02, v9.18, BLG-UX-11): with no briefing for today the AI Daily
// Briefing card folds into the Dashboard's "Nothing to show" line
// (dashboard.md v4.4 §3A). Its "AI briefing" entry reveals the card, with
// Regenerate, for the rest of the visit.
async function revealBriefing(page) {
  await page.getByTestId('nothing-to-show-ai-briefing').click({ timeout: 15000 });
  await expect(page.getByTestId('ai-daily-briefing-card')).toBeVisible({ timeout: 8000 });
}

// v9.12 ST-24 (BLG-FE-210): axe color-contrast scoped to one badge.
const AxeBuilder = require('@axe-core/playwright').default;
async function expectNoContrastViolation(page, selector) {
  // Wait out finite CSS/JS animations (dialog open, colour transitions), so axe
  // reads settled colours rather than a mid-fade frame.
  await page.waitForFunction(() => document.getAnimations()
    .every((a) => a.playState !== 'running' || a.effect?.getTiming().iterations === Infinity));
  await page.waitForTimeout(200);
  const results = await new AxeBuilder({ page }).include(selector).withRules(['color-contrast']).analyze();
  expect(results.violations).toEqual([]);
}

// ---------------------------------------------------------------------------
// Shared route stubs
// ---------------------------------------------------------------------------

async function stubDashboardRoutes(page, briefingResponse) {
  // Briefing endpoint
  await page.route('**/ai/daily-briefing', (route) => {
    route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify(briefingResponse),
    });
  });

  // Standard dashboard routes
  await page.route('**/portfolio/gate-metrics', (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ closed_trades_count: 5, gate_threshold: 20, gate_met: false }) })
  );
  await page.route('**/positions/grace-period-alerts**', (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: [] }) })
  );
  await page.route('**/positions**', (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify([]) })
  );
  await page.route('**/portfolio**', (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: { cash: 10000, initial_cash: 50000 } }) })
  );
  await page.route('**/market/status**', (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ spy: { is_risk_on: true, price: 530 }, ftse: { is_risk_on: true, price: 8300 }, fx_rate: 1.25 }) })
  );
  await page.route('**/signals**', (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify([]) })
  );
  await page.route('**/analytics/**', (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: {} }) })
  );
  await page.route('**/alerts/history**', (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ data: { evaluations: [] } }) })
  );
  await page.route('**/watchlist**', (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ items: [] }) })
  );
  await page.route('**/screener/**', (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ results: [] }) })
  );
  await page.route('**/compliance/**', (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: {} }) })
  );
  await page.route('**/red-flag-journal**', (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: [] }) })
  );
  await page.route('**/earnings/**', (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ next_earnings_date: null }) })
  );
}

async function stubPositionsRoutes(page) {
  await page.route('**/positions*', (route) => {
    const url = route.request().url();
    if (url.includes('/compliance')) {
      return route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: [] }) });
    }
    if (url.includes('/grace-period-alerts')) {
      return route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: [] }) });
    }
    return route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify([]) });
  });
  await page.route('**/portfolio**', (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: { cash: 10000, initial_cash: 50000 } }) })
  );
  await page.route('**/analytics/**', (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: { last_sync_at: null } }) })
  );
  await page.route('**/alerts/history**', (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ data: { evaluations: [] } }) })
  );
  await page.route('**/watchlist**', (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ items: [] }) })
  );
  await page.route('**/earnings/**', (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ next_earnings_date: null }) })
  );
}

async function stubSignalsRoutes(page) {
  await page.route('**/signals**', (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify([]) })
  );
  await page.route('**/positions**', (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify([]) })
  );
  await page.route('**/cash/summary**', (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ current_cash: 10000 }) })
  );
  await page.route('**/market/status**', (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ spy: { is_risk_on: true, price: 530 }, ftse: { is_risk_on: true, price: 8300 }, fx_rate: 1.25 }) })
  );
  await page.route('**/alerts/history**', (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ data: { evaluations: [] } }) })
  );
  await page.route('**/watchlist**', (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ items: [] }) })
  );
}

// ---------------------------------------------------------------------------
// ST-07 — AI Daily Briefing card (Dashboard)
// ---------------------------------------------------------------------------

test.describe('ST-07 — AI Daily Briefing Card', () => {
  test('SC-AB-01: "Today\'s Briefing" card is visible on the Dashboard page', async ({ page }) => {
    await stubDashboardRoutes(page, {
      summary: null,
      actions: [],
      generated_at: '2026-06-25T08:30:00Z',
      advisory: true,
      model: null,
    });
    await page.goto('/#/');
    await revealBriefing(page);
    await expect(page.getByTestId('ai-daily-briefing-card')).toBeVisible({ timeout: 8000 });
    await expect(page.getByText("Today's Briefing")).toBeVisible({ timeout: 5000 });
  });

  test('SC-AB-02: Card shows summary paragraph and action list after API response', async ({ page }) => {
    const briefingPayload = {
      summary: 'Your portfolio has 2 open positions. NVDA is near its trailing stop — monitor closely today.',
      actions: [
        { type: 'MONITOR', ticker: 'NVDA', description: 'Within 3% of trailing stop.' },
        { type: 'HOLD', ticker: 'AAPL', description: 'Stable position, no action needed.' },
      ],
      generated_at: '2026-06-25T08:30:00Z',
      advisory: true,
      model: 'claude-sonnet-4-6',
    };

    await stubDashboardRoutes(page, briefingPayload);
    await page.goto('/#/');
    await revealBriefing(page);

    // Click Regenerate to trigger the API call
    const regenBtn = page.getByTestId('regenerate-briefing-btn');
    await regenBtn.waitFor({ state: 'visible', timeout: 8000 });
    await regenBtn.click();

    // Summary text
    await expect(page.getByTestId('briefing-content')).toBeVisible({ timeout: 8000 });
    await expect(page.getByText('Your portfolio has 2 open positions.')).toBeVisible({ timeout: 5000 });

    // Action list
    await expect(page.getByTestId('briefing-actions')).toBeVisible({ timeout: 5000 });
    await expect(page.getByTestId('briefing-actions').getByText('NVDA', { exact: true })).toBeVisible({ timeout: 3000 });
    await expect(page.getByTestId('briefing-actions').getByText('MONITOR', { exact: true })).toBeVisible({ timeout: 3000 });
  });

  test('SC-AB-07: **word** in the briefing and its chat answer shows as bold', async ({ page }) => {
    await page.route('**/ai/chat', (route) =>
      route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({ response: 'Cash is **£100**.', response_notes: [], advisory: true, model: 'claude-sonnet-4-6' }),
      })
    );
    await stubDashboardRoutes(page, {
      summary: 'US is **risk-off** today.',
      actions: [{ type: 'MONITOR', ticker: 'NVDA', description: 'Near its **stop**.' }],
      generated_at: '2026-06-25T08:30:00Z',
      advisory: true,
      model: 'claude-sonnet-4-6',
    });
    await page.goto('/#/');
    await revealBriefing(page);
    await page.getByTestId('regenerate-briefing-btn').click();

    const content = page.getByTestId('briefing-content');
    await expect(content).toBeVisible({ timeout: 8000 });
    await expect(content.locator('strong')).toHaveText(['risk-off', 'stop']);
    await expect(page.getByTestId('briefing-actions')).toContainText('NVDA — Near its stop.');
    await page.getByTestId('briefing-chat-input').fill('How much cash?');
    await page.getByTestId('briefing-chat-send').click();
    const answer = page.getByTestId('briefing-chat-response');
    await expect(answer.locator('strong')).toHaveText('£100');
    await expect(content).not.toContainText('**');
  });

  test('SC-AB-03: Card shows Regenerate button on initial render', async ({ page }) => {
    await stubDashboardRoutes(page, {
      summary: null,
      actions: [],
      generated_at: '2026-06-25T08:30:00Z',
      advisory: true,
    });
    await page.goto('/#/');
    await revealBriefing(page);

    // Regenerate button is visible before any generation
    const regenBtn = page.getByTestId('regenerate-briefing-btn');
    await expect(regenBtn).toBeVisible({ timeout: 8000 });

    // Empty state message present before first generation
    await expect(page.getByTestId('briefing-empty')).toBeVisible({ timeout: 5000 });
  });

  test('SC-AB-04: Regenerate button triggers POST /ai/daily-briefing and updates card content', async ({ page }) => {
    let callCount = 0;
    const responses = [
      {
        summary: 'First briefing: all positions stable.',
        actions: [{ type: 'HOLD', ticker: 'TSLA', description: 'No action needed.' }],
        generated_at: '2026-06-25T08:00:00Z',
        advisory: true,
        model: 'claude-sonnet-4-6',
      },
      {
        summary: 'Second briefing: NVDA near stop.',
        actions: [{ type: 'MONITOR', ticker: 'NVDA', description: 'Near trailing stop.' }],
        generated_at: '2026-06-25T08:01:00Z',
        advisory: true,
        model: 'claude-sonnet-4-6',
      },
    ];

    await stubDashboardRoutes(page, responses[0]);
    // Counter route registered after stubDashboardRoutes so it takes LIFO precedence
    await page.route('**/ai/daily-briefing', (route) => {
      const payload = responses[callCount] ?? responses[responses.length - 1];
      callCount++;
      route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify(payload),
      });
    });

    await page.goto('/#/');
    await revealBriefing(page);

    const regenBtn = page.getByTestId('regenerate-briefing-btn');
    await regenBtn.waitFor({ state: 'visible', timeout: 8000 });

    // First click
    await regenBtn.click();
    await expect(page.getByText('First briefing: all positions stable.')).toBeVisible({ timeout: 8000 });

    // Second click — content updates
    await regenBtn.click();
    await expect(page.getByText('Second briefing: NVDA near stop.')).toBeVisible({ timeout: 8000 });
  });

  test('SC-AB-05: "AI Advisory" badge is visible on the Daily Briefing card (ST-22/EPIC-05/v9.4, BLG-AI-05, AdvisoryBadge design_system.md §Shared UI Components)', async ({ page }) => {
    // AdvisoryBadge's documented first-applied instance is this card's
    // pre-existing badge (AiDisclaimer variant="badge") — design_system.md
    // v1.14 explicitly notes "no code change" to this instance. This test
    // is the Playwright coverage the CLAUDE.md frontend-visible-change
    // standard requires for that observable AC bullet (design-gate note,
    // stage4_backlog_slice.md#ST-22) — "documented in a canonical frontend
    // spec" alone does not satisfy it.
    await stubDashboardRoutes(page, {
      summary: null,
      actions: [],
      generated_at: '2026-06-25T08:30:00Z',
      advisory: true,
      model: null,
    });
    await page.goto('/#/');
    await revealBriefing(page);
    await expect(page.getByTestId('ai-daily-briefing-card')).toBeVisible({ timeout: 8000 });

    const badge = page.getByTestId('ai-daily-briefing-card').getByText('AI Advisory', { exact: true });
    await expect(badge).toBeVisible({ timeout: 5000 });
    await expect(page.getByTestId('ai-daily-briefing-card').getByText('All actions require your confirmation')).toBeVisible({ timeout: 3000 });

    // Non-dismissible per design_system.md's AdvisoryBadge spec — no
    // close/dismiss control anywhere near the badge.
    const card = page.getByTestId('ai-daily-briefing-card');
    await expect(card.getByRole('button', { name: /dismiss|close/i })).toHaveCount(0);
  });
});

// ---------------------------------------------------------------------------
// ST-09 — AI Chat Widget (Positions + Signals pages)
// ---------------------------------------------------------------------------

test.describe('v9.19 ST-03 — AI data note on the briefing (BLG-UX-18)', () => {
  test('SC-AB-06: the briefing shows the AI data note when ready, not while loading', async ({ page }) => {
    let release;
    const held = new Promise((r) => { release = r; });
    await stubDashboardRoutes(page, {
      summary: 'Two positions open.', actions: [], generated_at: '2026-12-10T08:30:00Z', advisory: true,
    });
    // Hold the Regenerate POST so the loading state can be observed.
    await page.route('**/ai/daily-briefing', async (route) => {
      if (route.request().method() === 'POST') await held;
      await route.fallback();
    });
    await page.goto('/#/');
    await revealBriefing(page);
    const card = page.getByTestId('ai-daily-briefing-card');
    // The card's chat box takes a typed question, so it names the question
    // (dashboard.md v4.10 ruling, 2026-12-10).
    await expect(card.getByTestId('ai-data-note')).toHaveText(
      'Uses Anthropic: your question and portfolio details are sent to answer it. Where your data goes'
    );
    await card.getByTestId('regenerate-briefing-btn').click();
    await expect(card.getByTestId('briefing-loading')).toBeVisible({ timeout: 8000 });
    await expect(card.getByTestId('ai-data-note')).toHaveCount(0);
    release();
    await expect(card.getByTestId('briefing-content')).toBeVisible({ timeout: 8000 });
    await expect(card.getByTestId('ai-data-note')).toBeVisible();
  });
});

test.describe('ST-09 — AI Chat Widget', () => {
  // ST-37 (BLG-QA-219, EPIC-05, v9.14): Layout.js shows a first-visit "Press ⌘K"
  // sonner toast 1.2s after mount, over the chat widget's buttons. A click that
  // lands while it is showing times out with "intercepts pointer events", so
  // SC-AC-03 was flaky locally. Mark the hint as seen before the app loads, as a
  // returning user would have it; the app is unchanged.
  test.beforeEach(async ({ page }) => {
    await page.addInitScript(() => window.localStorage.setItem('command-palette-tooltip-seen', 'true'));
  });

  test('SC-AC-01: Chat widget "Ask the AI" button is visible on the Positions page', async ({ page }) => {
    await stubPositionsRoutes(page);
    await page.goto('/#/Positions');
    await expect(page.getByTestId('ai-chat-widget')).toBeVisible({ timeout: 8000 });
    await expect(page.getByTestId('ai-chat-open-btn')).toBeVisible({ timeout: 5000 });
  });

  test('SC-AC-02: Chat widget "Ask the AI" button is visible on the Signals page', async ({ page }) => {
    await stubSignalsRoutes(page);
    await page.goto('/#/Signals');
    await expect(page.getByTestId('ai-chat-widget')).toBeVisible({ timeout: 8000 });
    await expect(page.getByTestId('ai-chat-open-btn')).toBeVisible({ timeout: 5000 });
  });

  test('SC-AC-03: User can type a question and submit; response displayed in widget', async ({ page }) => {
    await page.route('**/ai/chat', (route) =>
      route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          response: 'You currently have 0 open positions.',
          advisory: true,
          model: 'claude-sonnet-4-6',
        }),
      })
    );
    await stubPositionsRoutes(page);
    await page.goto('/#/Positions');

    // Open widget
    await page.getByTestId('ai-chat-open-btn').click();
    await expect(page.getByTestId('ai-chat-panel')).toBeVisible({ timeout: 5000 });

    // Type and submit
    const input = page.getByTestId('ai-chat-input');
    await input.fill('How many positions do I have?');
    await page.getByTestId('ai-chat-submit').click();

    // Response displayed
    await expect(page.getByText('You currently have 0 open positions.')).toBeVisible({ timeout: 8000 });
    // The ⌘K hint stayed suppressed for the whole interaction (ST-37).
    await expect(page.getByText(/Press ⌘K/)).toHaveCount(0);
  });

  test('SC-AC-08: **word** shows as bold, *word* as italic, and the question as typed', async ({ page }) => {
    await page.route('**/ai/chat', (route) =>
      route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          response: 'Your **NVDA** stop was set **2026-12-24 02:47 UTC**. It is *above* the price.\nSecond line, 2 ** 3.',
          response_notes: [],
          advisory: true,
          model: 'claude-sonnet-4-6',
        }),
      })
    );
    await stubPositionsRoutes(page);
    await page.goto('/#/Positions');
    await page.getByTestId('ai-chat-open-btn').click();
    await page.getByTestId('ai-chat-input').fill('What is **my** stop?');
    await page.getByTestId('ai-chat-submit').click();

    const answer = page.getByTestId('ai-chat-answer');
    await expect(answer).toBeVisible({ timeout: 8000 });
    await expect(answer.locator('strong')).toHaveText(['NVDA', '2026-12-24 02:47 UTC']);
    expect(await answer.evaluate(el => el.innerText)).toBe(
      'Your NVDA stop was set 2026-12-24 02:47 UTC. It is above the price.\nSecond line, 2 ** 3.'
    );
    await expect(answer.locator('em')).toHaveText('above');
    await expect(answer.locator('em')).toHaveCSS('font-style', 'italic');
    const weights = await answer.evaluate(el => [
      getComputedStyle(el).fontWeight, getComputedStyle(el.querySelector('strong')).fontWeight,
    ]);
    expect(Number(weights[1])).toBeGreaterThan(Number(weights[0]));
    await expect(page.getByTestId('ai-chat-messages').getByText('What is **my** stop?')).toBeVisible();
  });

  test('SC-AC-04: Loading indicator shown while POST /ai/chat is in-flight', async ({ page }) => {
    await page.route('**/ai/chat', async (route) => {
      // Delay response so loading state is visible
      await new Promise(r => setTimeout(r, 500));
      route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({ response: 'Delayed response.', advisory: true }),
      });
    });
    await stubPositionsRoutes(page);
    await page.goto('/#/Positions');

    await page.getByTestId('ai-chat-open-btn').click();
    await page.getByTestId('ai-chat-input').fill('Show me my positions.');
    await page.getByTestId('ai-chat-submit').click();

    // Loading dots visible before response arrives
    await expect(page.getByTestId('ai-chat-loading')).toBeVisible({ timeout: 3000 });
  });

  test('SC-AC-05: Error state shown when POST /ai/chat fails', async ({ page }) => {
    await page.route('**/ai/chat', (route) =>
      route.fulfill({ status: 500, contentType: 'application/json', body: JSON.stringify({ detail: 'Internal error' }) })
    );
    await stubPositionsRoutes(page);
    await page.goto('/#/Positions');

    await page.getByTestId('ai-chat-open-btn').click();
    await page.getByTestId('ai-chat-input').fill('What is my portfolio value?');
    await page.getByTestId('ai-chat-submit').click();

    await expect(page.getByTestId('ai-chat-error')).toBeVisible({ timeout: 8000 });
    await expect(page.getByText(/unable to get a response/i)).toBeVisible({ timeout: 5000 });
  });

  test('SC-AC-06: Advisory footer disclaimer is visible and mentions "advisory" (ST-10/AC-02, AC-03)', async ({ page }) => {
    await stubPositionsRoutes(page);
    await page.goto('/#/Positions');

    await page.getByTestId('ai-chat-open-btn').click();
    await expect(page.getByTestId('ai-chat-panel')).toBeVisible({ timeout: 5000 });

    const footer = page.getByTestId('ai-chat-advisory-footer');
    await expect(footer).toBeVisible({ timeout: 5000 });
    await expect(footer).toContainText(/advisory/i);
    // v9.12 ST-24 (BLG-FE-210): the Advisory badge is white on amber-700.
    await expect(page.getByTestId('ai-chat-panel').getByText('Advisory', { exact: true })).toHaveClass(/bg-amber-700/);
    await expectNoContrastViolation(page, '[data-testid="ai-chat-panel"] .bg-amber-700');
  });

  test('SC-AC-07: the chat is named "Ask the AI" and its footer carries the AI data note linking to /Help#data (v9.19 ST-03)', async ({ page }) => {
    await stubPositionsRoutes(page);
    await page.goto('/#/Positions');
    const pill = page.getByTestId('ai-chat-open-btn');
    await expect(pill).toHaveText('Ask the AI', { timeout: 8000 });
    await pill.click();
    const panel = page.getByTestId('ai-chat-panel');
    await expect(panel.getByText('Ask the AI', { exact: true })).toBeVisible();
    await expect(panel.getByRole('button', { name: 'Close Ask the AI' })).toBeVisible();
    // The amber "Advisory" badge stays; the old "Advisor" name is gone.
    await expect(panel).not.toContainText(/Advisor\b/);
    await expect(panel.getByTestId('ai-data-note')).toHaveText(
      'Uses Anthropic: your question and portfolio details are sent to answer it. Where your data goes'
    );
    // The advisory text stays first (design record §6).
    const order = await panel.locator('[data-testid="ai-chat-advisory-footer"], [data-testid="ai-data-note"]')
      .evaluateAll((els) => els.map((e) => e.getAttribute('data-testid')));
    expect(order).toEqual(['ai-chat-advisory-footer', 'ai-data-note']);

    await panel.getByTestId('ai-data-note-link').click();
    await expect(page).toHaveURL(/#\/Help#data$/);
    const section = page.getByTestId('help-section-data');
    await expect(section).toBeInViewport({ timeout: 10000 });
  });
});
