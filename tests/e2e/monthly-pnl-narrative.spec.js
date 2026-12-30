/**
 * AI summary on the Monthly P&L report — ST-25 (BLG-FEAT-59, EPIC-04, v9.11)
 *
 * Design source: docs/design/2026-10-08__release-v9.11/monthly-pnl-ai-narrative/decision_record.md §8
 * Spec: docs/specs/frontend/pages/reports.md §AI Summary (Monthly P&L Narrative) (v0.21)
 * §13: docs/product/decisions/decisions--2026-10-08__release-v9.11--ST-25-monthly-pnl-narrative-section13-review.md
 *
 * AC 1: "The narrative section renders on Monthly P&L as optional and dismissible (Playwright)".
 *
 * Coverage:
 *   SC-MPN-01  Not-generated state: card, badge and exact caption render; no POST until Generate (optional)
 *   SC-MPN-02  A stored summary from GET renders populated with no POST (on request only)
 *   SC-MPN-03  Generate shows the text and "Generated …"
 *   SC-MPN-04  Hide removes the card, survives a reload, Show restores it; throwing storage -> visible (dismissible)
 *   SC-MPN-05  A tax-year change fires a new GET; a late POST response for the old year is discarded
 *   SC-MPN-06  source "fallback" shows the fallback note
 *   SC-MPN-07  A 500 shows the error and keeps the previous text; a 429 shows the API message
 *   SC-MPN-08  No card when the month list is empty
 *   SC-MPN-09  axe: no serious/critical violations in the card, populated and in the error state, both themes
 *   SC-MPN-10  After Generate, switching tax year and back shows the generated summary at once, with no
 *              empty-state render in between and no extra POST (ST-27, BLG-FE-216, EPIC-04, v9.14)
 *   SC-MPN-11  The AI data note shows under the caption, not while the first summary is generated (v9.19 ST-03)
 *   SC-MPN-13  (v9.22 ST-28) A failed Regenerate that kept the previous summary shows the note for that answer
 *              only: not after another Regenerate, and not after a reload
 *
 * Infrastructure: page.route() interception, no live backend. HashRouter: go to /#/Reports, then
 * click the "Monthly P&L" tab. The page selects the current UK tax year by default.
 */

'use strict';

const { test, expect } = require('./fixtures/api-status-guard');
const AxeBuilder = require('@axe-core/playwright').default;

const API = 'http://localhost:8000';
const NARRATIVE = new RegExp(`${API}/reports/monthly-pnl/narrative`);
const MONTHLY = new RegExp(`${API}/reports/monthly-pnl(?!\\?format=csv|/narrative)`);

function currentUkTaxYear() {
  const now = new Date();
  const y = now.getFullYear();
  const beforeApril6 = now.getMonth() < 3 || (now.getMonth() === 3 && now.getDate() < 6);
  return beforeApril6 ? y - 1 : y;
}
const YEAR = currentUkTaxYear();
const LABEL = `${YEAR}/${String(YEAR + 1).slice(2)}`;
const CAPTION = 'Describes your recorded figures only. Not a forecast, recommendation or tax advice.';
const TEXT = `In the ${LABEL} tax year so far you closed 6 trades with realised P&L of £220.50.`;

const month = (m, overrides = {}) => ({
  year: YEAR, month: m, realised_pnl_gbp: 110.25, trade_count: 3, null_fee_trade_count: 0,
  snapshotted: true, restated: false, snapshot_realised_pnl_gbp: 110.25, restated_diff_gbp: 0, ...overrides,
});

const narrative = (overrides = {}) => ({
  year: YEAR, narrative: TEXT, source: 'ai', generated_at: new Date().toISOString(), advisory: true, ...overrides,
});
const emptyNarrative = (year = YEAR) => ({ year, narrative: null, source: null, generated_at: null, advisory: true });

async function mockBase(page, months = [month(5), month(6)]) {
  await page.route(new RegExp(`${API}/`), (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: [] }) })
  );
  await page.route(MONTHLY, (route) =>
    route.fulfill({
      status: 200, contentType: 'application/json',
      body: JSON.stringify({ status: 'ok', data: months, estimated_unrealised_pnl: null, unrealised_note: null, compliance_summary: null }),
    })
  );
}

// getData(year) -> GET payload; post(route, body) -> handles the POST. Returns the list of POST bodies seen.
async function mockNarrative(page, { getData = (y) => emptyNarrative(y), post } = {}) {
  const posts = [];
  await page.route(NARRATIVE, async (route) => {
    const req = route.request();
    if (req.method() === 'GET') {
      const y = Number(new URL(req.url()).searchParams.get('year'));
      return route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: getData(y) }) });
    }
    const body = JSON.parse(req.postData() || '{}');
    posts.push(body);
    if (post) return post(route, body);
    return route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: narrative({ year: body.year }) }) });
  });
  return posts;
}

async function gotoMonthlyTab(page) {
  await page.goto('/#/Performance?section=reports');
  await page.getByRole('tab', { name: 'Monthly' }).click();
}

test('SC-MPN-01: the card renders unprompted, with badge and caption, and nothing is generated until Generate', async ({ page }) => {
  await mockBase(page);
  const posts = await mockNarrative(page);
  await gotoMonthlyTab(page);

  const card = page.getByTestId('monthly-narrative-card');
  await expect(card).toBeVisible({ timeout: 8000 });
  await expect(card.getByRole('heading', { name: 'AI summary' })).toBeVisible();
  await expect(page.getByTestId('monthly-narrative-badge')).toHaveText('AI Advisory');
  await expect(page.getByTestId('monthly-narrative-caption')).toHaveText(CAPTION);
  await expect(card).toContainText('Get a short written summary of these months.');
  await expect(page.getByTestId('monthly-narrative-generate')).toHaveText('Generate summary');
  // Fixed wait: proves nothing happens in this window, so there is no event to wait for.
  await page.waitForTimeout(500);
  expect(posts).toHaveLength(0);
});

test('SC-MPN-02: a stored summary from GET renders populated with no POST', async ({ page }) => {
  await mockBase(page);
  const posts = await mockNarrative(page, { getData: () => narrative() });
  await gotoMonthlyTab(page);

  await expect(page.getByTestId('monthly-narrative-text')).toHaveText(TEXT, { timeout: 8000 });
  await expect(page.getByTestId('monthly-narrative-generate')).toHaveText('Regenerate');
  await expect(page.getByTestId('monthly-narrative-generated-at')).toContainText('Generated');
  // Fixed wait: proves nothing happens in this window, so there is no event to wait for.
  await page.waitForTimeout(500);
  expect(posts).toHaveLength(0);
});

test('SC-MPN-12: bold, italic and heading marks show as formatting (BLG-FE-376)', async ({ page }) => {
  await mockBase(page);
  await mockNarrative(page, {
    getData: () => narrative({ narrative: '# Your year\n\nYou closed **14 trades** at a *profit*.' }),
  });
  await gotoMonthlyTab(page);

  const text = page.getByTestId('monthly-narrative-text');
  await expect(text.locator('strong')).toHaveText(['Your year', '14 trades'], { timeout: 8000 });
  await expect(text.locator('em')).toHaveText('profit');
  expect(await text.innerText()).toBe('Your year\n\nYou closed 14 trades at a profit.');
});

test('SC-MPN-03: Generate shows the summary and when it was generated', async ({ page }) => {
  await mockBase(page);
  const posts = await mockNarrative(page);
  await gotoMonthlyTab(page);

  await page.getByTestId('monthly-narrative-generate').click();
  await expect(page.getByTestId('monthly-narrative-text')).toHaveText(TEXT, { timeout: 8000 });
  await expect(page.getByTestId('monthly-narrative-generated-at')).toContainText('Generated');
  expect(posts).toEqual([{ year: YEAR, regenerate: false }]);

  // Regenerate asks for a fresh summary.
  await page.getByTestId('monthly-narrative-generate').click();
  await expect.poll(() => posts.length).toBe(2);
  expect(posts[1]).toEqual({ year: YEAR, regenerate: true });
});

test('SC-MPN-11: the AI data note shows under the caption, not while the first summary is generated (v9.19 ST-03)', async ({ page }) => {
  await mockBase(page);
  let release;
  const held = new Promise((r) => { release = r; });
  await mockNarrative(page);
  // Hold the Generate POST: the skeleton shows while the first summary is made.
  await page.route(NARRATIVE, async (route) => {
    if (route.request().method() === 'POST') await held;
    await route.fallback();
  });
  await gotoMonthlyTab(page);
  const card = page.getByTestId('monthly-narrative-card');
  await expect(card.getByTestId('ai-data-note')).toBeVisible({ timeout: 8000 });
  await page.getByTestId('monthly-narrative-generate').click();
  await expect(page.getByTestId('monthly-narrative-skeleton')).toBeVisible({ timeout: 8000 });
  await expect(card.getByTestId('ai-data-note')).toHaveCount(0);
  release();
  await expect(page.getByTestId('monthly-narrative-text')).toHaveText(TEXT, { timeout: 8000 });
  await expect(card.getByTestId('ai-data-note')).toHaveText('Uses Anthropic: portfolio details are sent to generate this. Where your data goes');
  await expect(card.getByTestId('ai-data-note-link')).toHaveAttribute('href', '#/Help#data');
});

test('SC-MPN-04: Hide removes the card, survives a reload, and Show restores it', async ({ page }) => {
  await mockBase(page);
  await mockNarrative(page);
  await gotoMonthlyTab(page);

  await page.getByTestId('monthly-narrative-hide').click();
  await expect(page.getByTestId('monthly-narrative-card')).toHaveCount(0);
  await expect(page.getByTestId('monthly-narrative-show')).toBeVisible();

  await page.reload();
  await page.getByRole('tab', { name: 'Monthly' }).click();
  await expect(page.getByTestId('monthly-narrative-show')).toBeVisible({ timeout: 8000 });
  await expect(page.getByTestId('monthly-narrative-card')).toHaveCount(0);

  await page.getByTestId('monthly-narrative-show').click();
  await expect(page.getByTestId('monthly-narrative-card')).toBeVisible();
});

test('SC-MPN-04b: with storage that throws, the card is visible', async ({ page }) => {
  await page.addInitScript(() => {
    const original = Storage.prototype.getItem;
    Storage.prototype.getItem = function (key) {
      if (key === 'reports.monthlyNarrative.hidden') throw new Error('blocked');
      return original.call(this, key);
    };
  });
  await mockBase(page);
  await mockNarrative(page);
  await gotoMonthlyTab(page);
  await expect(page.getByTestId('monthly-narrative-card')).toBeVisible({ timeout: 8000 });
});

test('SC-MPN-05: a tax-year change fetches that year; a late response for the old year is discarded', async ({ page }) => {
  await mockBase(page);
  const gets = [];
  let releaseOldPost;
  const oldPostHeld = new Promise((resolve) => { releaseOldPost = resolve; });
  await mockNarrative(page, {
    getData: (y) => { gets.push(y); return emptyNarrative(y); },
    post: async (route, body) => {
      await oldPostHeld;
      route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: narrative({ year: body.year }) }) });
    },
  });
  await gotoMonthlyTab(page);
  await expect(page.getByTestId('monthly-narrative-card')).toBeVisible({ timeout: 8000 });

  await page.getByTestId('monthly-narrative-generate').click();
  await expect(page.getByTestId('monthly-narrative-generate')).toHaveText('Generating…');

  await page.getByTestId('monthly-tax-year-filter').click();
  await page.getByRole('option', { name: `${YEAR - 1}/${String(YEAR).slice(2)}` }).click();
  await expect.poll(() => gets.includes(YEAR - 1)).toBe(true);

  releaseOldPost();
  // Fixed wait: proves nothing happens in this window, so there is no event to wait for.
  await page.waitForTimeout(500);
  await expect(page.getByTestId('monthly-narrative-text')).toHaveCount(0);
  await expect(page.getByTestId('monthly-narrative-generate')).toHaveText('Generate summary');
});

test('SC-MPN-10: a generated summary survives a tax-year round trip with no empty state and no extra POST (ST-27)', async ({ page }) => {
  await mockBase(page);
  const OTHER_TEXT = 'A stored summary for the prior tax year.';
  let generated = false;
  const posts = await mockNarrative(page, {
    // The current year has nothing stored until Generate; the prior year has a stored summary,
    // so the empty-state copy never legitimately appears once Generate has run.
    getData: (y) => (y === YEAR ? (generated ? narrative() : emptyNarrative(y)) : narrative({ year: y, narrative: OTHER_TEXT })),
    post: (route, body) => {
      generated = true;
      route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: narrative({ year: body.year }) }) });
    },
  });
  // After Generate, a slow background refetch makes any render that waits on the GET observable.
  let slowGets = false;
  await page.route(NARRATIVE, async (route) => {
    if (slowGets && route.request().method() === 'GET') await new Promise((r) => setTimeout(r, 1500));
    return route.fallback();
  });
  const initialGet = page.waitForResponse((r) => NARRATIVE.test(r.url()) && r.request().method() === 'GET');
  await gotoMonthlyTab(page);
  await initialGet; // the cached GET result for this year is the not-generated one
  await expect(page.getByTestId('monthly-narrative-generate')).toHaveText('Generate summary', { timeout: 8000 });

  await page.getByTestId('monthly-narrative-generate').click();
  await expect(page.getByTestId('monthly-narrative-text')).toHaveText(TEXT);
  expect(posts).toHaveLength(1);
  slowGets = true;

  // Record any render of the not-generated body or the generating skeleton.
  await page.evaluate(() => {
    window.__emptyStateSeen = false;
    const check = () => {
      const card = document.querySelector('[data-testid="monthly-narrative-card"]');
      if (card && (card.textContent.includes('Get a short written summary of these months.')
        || card.querySelector('[data-testid="monthly-narrative-skeleton"]'))) {
        window.__emptyStateSeen = true;
      }
    };
    new MutationObserver(check).observe(document.body, { childList: true, subtree: true, characterData: true });
  });

  const priorLabel = `${YEAR - 1}/${String(YEAR).slice(2)}`;
  await page.getByTestId('monthly-tax-year-filter').click();
  await page.getByRole('option', { name: priorLabel }).click();
  await expect(page.getByTestId('monthly-narrative-text')).toHaveText(OTHER_TEXT, { timeout: 8000 });
  // The prior year's own first load may show its empty state while its GET is in flight; the AC is
  // about the way back, so only renders from here on count.
  await page.evaluate(() => { window.__emptyStateSeen = false; });

  await page.getByTestId('monthly-tax-year-filter').click();
  await page.getByRole('option', { name: LABEL }).click();
  // Shown at once: well inside the 1.5 s the background GET takes.
  await expect(page.getByTestId('monthly-narrative-text')).toHaveText(TEXT, { timeout: 1000 });
  await expect(page.getByTestId('monthly-narrative-generate')).toHaveText('Regenerate');
  await page.waitForTimeout(2000); // let the background refetch land
  await expect(page.getByTestId('monthly-narrative-text')).toHaveText(TEXT);

  expect(await page.evaluate(() => window.__emptyStateSeen)).toBe(false);
  expect(posts).toHaveLength(1);
});

test('SC-MPN-06: a fallback summary shows the fallback note', async ({ page }) => {
  await mockBase(page);
  await mockNarrative(page, { getData: () => narrative({ source: 'fallback', narrative: `${LABEL} so far: realised P&L of £220.50.` }) });
  await gotoMonthlyTab(page);
  await expect(page.getByTestId('monthly-narrative-fallback-note')).toHaveText(
    "The AI summary couldn't be checked against your figures, so a standard summary is shown.", { timeout: 8000 });
});

test('SC-MPN-07: a failure keeps the previous text; a 429 shows the API message', async ({ page }) => {
  await mockBase(page);
  let status = 500;
  await mockNarrative(page, {
    getData: () => narrative(),
    post: (route) => route.fulfill({
      status, contentType: 'application/json',
      body: JSON.stringify({ status: 'error', message: status === 429 ? 'Daily limit for AI summaries reached. Try again tomorrow.' : 'Internal server error' }),
    }),
  });
  await gotoMonthlyTab(page);
  await expect(page.getByTestId('monthly-narrative-text')).toHaveText(TEXT, { timeout: 8000 });

  await page.getByTestId('monthly-narrative-generate').click();
  const error = page.getByTestId('monthly-narrative-error');
  await expect(error).toHaveText('Could not write the summary. Try again shortly.');
  await expect(error).toHaveAttribute('role', 'status');
  await expect(page.getByTestId('monthly-narrative-text')).toHaveText(TEXT);

  status = 429;
  await page.getByTestId('monthly-narrative-generate').click();
  await expect(error).toHaveText('Daily limit for AI summaries reached. Try again tomorrow.');
});

test('SC-MPN-08: no card when the tax year has no months', async ({ page }) => {
  await mockBase(page, []);
  await mockNarrative(page);
  await gotoMonthlyTab(page);
  await expect(page.getByText('No closed trades in scope.')).toBeVisible({ timeout: 8000 });
  await expect(page.getByTestId('monthly-narrative-card')).toHaveCount(0);
});

for (const theme of ['dark', 'light']) {
  test(`SC-MPN-09: axe finds no serious or critical violation in the card, populated and in error (${theme})`, async ({ page }) => {
    await page.addInitScript((t) => window.localStorage.setItem('theme', t), theme);
    await mockBase(page);
    await mockNarrative(page, {
      getData: () => narrative(),
      post: (route) => route.fulfill({ status: 500, contentType: 'application/json', body: JSON.stringify({ status: 'error', message: 'x' }) }),
    });
    await gotoMonthlyTab(page);
    await expect(page.getByTestId('monthly-narrative-text')).toBeVisible({ timeout: 8000 });
    if (theme === 'dark') await expect(page.locator('html')).toHaveClass(/\bdark\b/);
    else await expect(page.locator('html')).not.toHaveClass(/\bdark\b/);

    const scan = async () => {
      await page.waitForTimeout(800); // let entrance animations settle
      const results = await new AxeBuilder({ page }).include('[data-testid="monthly-narrative-card"]').analyze();
      return results.violations.filter((v) => v.impact === 'serious' || v.impact === 'critical').map((v) => v.id);
    };
    expect(await scan()).toEqual([]);
    await page.getByTestId('monthly-narrative-generate').click();
    await expect(page.getByTestId('monthly-narrative-error')).toBeVisible();
    expect(await scan()).toEqual([]);
  });
}

test('SC-MPN-13: a kept summary shows the note for that answer only', async ({ page }) => {
  const NOTE = "A new summary couldn't be checked against your figures, so your previous one is still shown.";
  await mockBase(page);
  let kept = true;
  await mockNarrative(page, {
    getData: () => narrative(),
    post: (route) => route.fulfill({
      status: 200, contentType: 'application/json',
      body: JSON.stringify({ status: 'ok', data: narrative(kept ? { kept_previous: true } : { narrative: 'A new summary.' }) }),
    }),
  });
  await gotoMonthlyTab(page);
  const note = page.getByTestId('monthly-narrative-kept-note');
  const text = page.getByTestId('monthly-narrative-text');
  await expect(text).toHaveText(TEXT, { timeout: 8000 });
  await expect(note).toHaveCount(0);

  await page.getByTestId('monthly-narrative-generate').click();
  await expect(note).toHaveText(NOTE);
  await expect(text).toHaveText(TEXT);
  await expect(page.getByTestId('monthly-narrative-fallback-note')).toHaveCount(0);

  await page.reload();
  await page.getByRole('tab', { name: 'Monthly' }).click();
  await expect(text).toHaveText(TEXT, { timeout: 8000 });
  await expect(note).toHaveCount(0);

  await page.getByTestId('monthly-narrative-generate').click();
  await expect(note).toBeVisible();
  kept = false;
  await page.getByTestId('monthly-narrative-generate').click();
  await expect(text).toHaveText('A new summary.');
  await expect(note).toHaveCount(0);
});
