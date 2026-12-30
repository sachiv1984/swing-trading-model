/**
 * App-written notes beside AI answers — ST-08 (BLG-UX-07, EPIC-01, v9.21)
 * Specs: dashboard.md §5 App-Written Notes; positions.md §Ask the AI Widget; ai_endpoints.md §App-written notes
 *
 *   SC-AAN-01: the briefing shows model text and each note on its own "Added by the app:" line, in order
 *   SC-AAN-02: a withheld summary or action shows only its note
 *   SC-AAN-03: the briefing card's Ask the AI answer and the chat widget show notes, including withheld
 *   SC-AAN-05: the chat widget and the briefing card show a breach note above the stop-time note (ST-79, v9.22)
 *   SC-AAN-04: no note line with empty or missing notes lists
 *   Each note surface has an axe colour-contrast scan, in the dark and light themes.
 *
 * Infrastructure: page.route() network interception. No live backend.
 */

'use strict';

const { test, expect } = require('./fixtures/api-status-guard');
const AxeBuilder = require('@axe-core/playwright').default;

const API = 'http://localhost:8000';
const STOP = { kind: 'stop_time', text: 'NVDA stop last recalculated 2026-12-21 22:30 UTC.' };
const BREACH = { kind: 'stop_breach', text: "NVDA's price is at or below its stop. Stops are not enforced during the grace period." };
const OUTSIDE = { kind: 'ticker_outside_context', text: "ZZZ is not one of your open positions or today's top signals." };
const withheld = (text) => ({ kind: 'withheld', text });
const SUMMARY_WITHHELD = withheld("The AI summary isn't shown because it didn't pass the strategy-advice check. Select Regenerate for a new summary.");
const ACTION_WITHHELD = withheld("Description not shown: it didn't pass the strategy-advice check.");
const EXIT_RISK_OFF = withheld('Exit condition met: market risk-off.');
const EXIT_STOP = withheld('Exit condition met: stop reached.');
const CHAT_WITHHELD = withheld("The assistant doesn't advise on changing the strategy's settings. It can explain your positions, signals, stops and the strategy's rules.");

const briefing = (overrides = {}) => ({
  summary: 'NVDA is near its stop. ZZZ rallied.', summary_notes: [STOP, OUTSIDE],
  actions: [
    { type: 'MONITOR', ticker: 'NVDA', description: 'Close to its stop.', description_notes: [STOP] },
    { type: 'HOLD', ticker: 'AAPL', description: 'No change.', description_notes: [] },
  ],
  generated_at: '2026-12-22T08:30:00Z', advisory: true, model: 'claude-sonnet-4-6', ...overrides,
});

async function stub(page, { briefing: body = briefing(), chat = {} } = {}) {
  const ok = (data) => ({ status: 200, contentType: 'application/json', body: JSON.stringify(data) });
  await page.route(new RegExp(`${API}/`), (r) => r.fulfill(ok({ status: 'ok', data: [] })));
  await page.route(`${API}/positions`, (r) => r.fulfill(ok([])));
  await page.route(`${API}/ai/daily-briefing`, (r) => r.fulfill(ok(body)));
  await page.route(`${API}/ai/chat`, (r) => r.fulfill(ok({ response: 'NVDA is close to its stop.', advisory: true, ...chat })));
}

async function openBriefing(page) {
  await page.goto('/#/DashboardHome');
  await page.getByTestId('nothing-to-show-ai-briefing').click({ timeout: 15000 });
  await page.getByTestId('regenerate-briefing-btn').click();
  await expect(page.getByTestId('briefing-content')).toBeVisible();
}

async function askWidget(page) {
  await page.goto('/#/Positions');
  await page.getByRole('button', { name: 'Ask the AI' }).click();
  await page.getByTestId('ai-chat-panel').getByRole('textbox').fill('How close is my stop?');
  await page.keyboard.press('Enter');
}

const notes = (scope) => scope.getByTestId('ai-app-note');
const line = (note) => `Added by the app: ${note.text}`;

async function expectNoContrastViolation(page) {
  await page.waitForFunction(() => document.getAnimations()
    .every((a) => a.playState !== 'running' || a.effect?.getTiming().iterations === Infinity));
  const { violations } = await new AxeBuilder({ page }).include('[data-testid="ai-app-note"]').withRules(['color-contrast']).analyze();
  expect(violations).toEqual([]);
}

for (const theme of ['dark', 'light']) {
  test.describe(`App-written notes (${theme})`, () => {
    test.beforeEach(async ({ page }) => {
      await page.addInitScript((t) => window.localStorage.setItem('theme', t), theme);
    });

    test(`SC-AAN-01 (${theme}): the briefing shows model text, then each note on its own line`, async ({ page }) => {
      await stub(page);
      await openBriefing(page);
      const card = page.getByTestId('briefing-content');
      await expect(card.getByText('NVDA is near its stop. ZZZ rallied.', { exact: true })).toBeVisible();
      await expect(notes(card)).toHaveText([line(STOP), line(OUTSIDE), line(STOP)]);
      await expect(notes(card).nth(1)).toHaveAttribute('data-kind', 'ticker_outside_context');
      const actions = page.getByTestId('briefing-actions').getByRole('listitem');
      await expect(actions.nth(0)).toContainText('NVDA — Close to its stop.');
      await expect(notes(actions.nth(1))).toHaveCount(0);
      await expectNoContrastViolation(page);
    });

    test(`SC-AAN-02 (${theme}): a withheld summary or action shows only its note`, async ({ page }) => {
      await stub(page, {
        briefing: briefing({
          summary: '', summary_notes: [SUMMARY_WITHHELD],
          actions: [
            { type: 'EXIT', ticker: 'NVDA', description: '', description_notes: [EXIT_STOP] },
            { type: 'EXIT', ticker: 'VOD.L', description: '', description_notes: [EXIT_RISK_OFF] },
            { type: 'HOLD', ticker: 'AAPL', description: '', description_notes: [ACTION_WITHHELD] },
          ],
        }),
      });
      await openBriefing(page);
      const card = page.getByTestId('briefing-content');
      await expect(notes(card)).toHaveText([SUMMARY_WITHHELD, EXIT_STOP, EXIT_RISK_OFF, ACTION_WITHHELD].map(line));
      await expect(card).not.toContainText('No market context available.');
      await expect(page.getByTestId('briefing-actions').getByRole('listitem')).toHaveText([
        `EXITNVDA${line(EXIT_STOP)}`, `EXITVOD.L${line(EXIT_RISK_OFF)}`, `HOLDAAPL${line(ACTION_WITHHELD)}`,
      ]);
      await expectNoContrastViolation(page);
    });

    test(`SC-AAN-03a (${theme}): the briefing card's Ask the AI answer shows its note`, async ({ page }) => {
      await stub(page, { chat: { response_notes: [STOP] } });
      await openBriefing(page);
      await page.getByTestId('briefing-chat-input').fill('How close is my stop?');
      await page.getByTestId('briefing-chat-send').click();
      const answer = page.getByTestId('briefing-chat-response');
      await expect(answer).toContainText('NVDA is close to its stop.');
      await expect(notes(answer)).toHaveText(line(STOP));
      await expectNoContrastViolation(page);
    });

    test(`SC-AAN-05 (${theme}): a breach note shows above the stop-time note`, async ({ page }) => {
      await stub(page, { chat: { response_notes: [BREACH, STOP] } });
      await askWidget(page);
      const panel = page.getByTestId('ai-chat-panel');
      await expect(notes(panel)).toHaveText([line(BREACH), line(STOP)]);
      await expect(notes(panel).first()).toHaveAttribute('data-kind', 'stop_breach');
      await expectNoContrastViolation(page);

      await openBriefing(page);
      await page.getByTestId('briefing-chat-input').fill('How is NVDA doing?');
      await page.getByTestId('briefing-chat-send').click();
      await expect(notes(page.getByTestId('briefing-chat-response'))).toHaveText([line(BREACH), line(STOP)]);
    });

    for (const [name, chat, answerCount, note] of [
      ['a note under the answer', { response_notes: [STOP] }, 1, STOP],
      ['only the note when withheld', { response: '', response_notes: [CHAT_WITHHELD] }, 0, CHAT_WITHHELD],
    ]) {
      test(`SC-AAN-03b (${theme}): the chat widget shows ${name}`, async ({ page }) => {
        await stub(page, { chat });
        await askWidget(page);
        const panel = page.getByTestId('ai-chat-panel');
        await expect(notes(panel)).toHaveText(line(note));
        await expect(panel.getByTestId('ai-chat-answer')).toHaveCount(answerCount);
        await expectNoContrastViolation(page);
      });
    }
  });
}

test('SC-AAN-04: no note line with empty or missing notes lists', async ({ page }) => {
  await stub(page, { briefing: briefing({ summary_notes: [], actions: [{ type: 'HOLD', ticker: 'AAPL', description: 'No change.' }] }) });
  await openBriefing(page);
  await expect(page.getByTestId('briefing-actions')).toContainText('AAPL — No change.');
  await expect(page.getByTestId('ai-app-note')).toHaveCount(0);
  await askWidget(page);
  await expect(page.getByTestId('ai-chat-answer')).toHaveText('NVDA is close to its stop.');
  await expect(page.getByTestId('ai-app-note')).toHaveCount(0);
});
