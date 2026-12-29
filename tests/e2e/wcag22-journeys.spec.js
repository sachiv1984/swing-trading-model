/**
 * WCAG 2.2 AA journey checks (v9.19 ST-12, BLG-QA-270).
 *
 * Walks the four core journeys (daily review, exit, signal to entry, weekly
 * review) in both themes and checks the criteria axe cannot settle alone:
 * 2.1.1, 2.1.2, 2.4.11, 1.4.10, 1.4.12, 1.4.1, 1.1.1 and 2.5.8 (axe
 * target-size, per journey page). 3.3.1 and 3.3.3 are covered by the form
 * tests below. The detectors live in fixtures/wcag22-checks.js; the module
 * docstring there lists what each one can and cannot see.
 *
 * Ruling (2026-12-11, the user as QA & Testing Owner / Head of UX & Design):
 * automate these checks and keep a short manual screen-reader listen-through.
 * The dated per-criterion record is docs/qa/wcag22_manual_pass_v9.19.md.
 *
 * KNOWN baseline: a finding already filed as a backlog item is listed in
 * KNOWN under its page and criterion, with the item ID. A finding not in
 * KNOWN fails the test. A KNOWN entry that no longer occurs is reported by
 * the test so it can be removed in the same commit that closes its item.
 *
 * Negative controls: each detector runs once on a deliberately bad sample
 * page and must find the planted fault, and once on the good twin of that
 * sample and must find nothing.
 *
 * ROUTING NOTE: App uses HashRouter. ALL navigation must use page.goto('/#/…')
 */

'use strict';

const { test, expect } = require('./fixtures/api-status-guard');

// ST-62 (v9.21): one of the two slowest specs. Its tests share no state, so both
// workers of a shard run them; in one worker the file alone outlasts a shard.
test.describe.configure({ mode: 'parallel' });
const checks = require('./fixtures/wcag22-checks');
const { JOURNEY_PAGES, JOURNEY_OVERLAYS, mockCore } = require('./fixtures/wcag22-journeys');

// "<page name>" -> { "<criterion>": [[substring of the finding, backlog ID, how many findings it may cover, font-dependent], ...] }
// Baseline taken 2026-12-11 (ST-12); every entry is a filed backlog item. Each
// entry covers at most its count of findings, so a new finding of the same kind
// still fails, and an entry that matches nothing fails as stale: remove it in
// the commit that fixes its item. A font-dependent entry (FONT below) is text
// whose fit at 320 px depends on the machine's fonts: it was seen with the CI
// runner's fonts but not with every local set, so it does not fail as stale.
const FONT = true;
const PERFORMANCE_REFLOW = [
  ['scrolls sideways at 320px: ul "SummaryReportsAnalytics', 'BLG-FE-352'],
  ['scrolls sideways at 320px: div "Day of WeekMonthlyHolding', 'BLG-FE-352'],
  ['scrolls sideways at 320px: div[data-testid=performance-report-tabs]', 'BLG-FE-352', 1, FONT],
];
const FOCUS_RETURN = ['focus not returned', 'BLG-FE-346'];
const KNOWN = {
  'Positions (table)': { '1.4.10': [['cut off at 320px: div "Strategy Compliance', 'BLG-FE-353', 1, FONT]] },
  Notifications: {
    '1.4.10': [
      ['cut off at 320px: p "Daily Portfolio Summary"', 'BLG-FE-353'],
      ['cut off at 320px: p "LGEN is within 5% of your stop loss', 'BLG-FE-353'],
      ['cut off at 320px: p "Portfolio value:', 'BLG-FE-353'],
      ['cut off at 320px: p "Stop Loss Approaching: LGEN"', 'BLG-FE-353'],
    ],
  },
  'Trade History': {
    '1.4.10': [
      ['cut off at 320px: p "1W / 1L"', 'BLG-FE-353'],
      ['cut off at 320px: span "All Markets"', 'BLG-FE-353', 1, FONT],
      ['cut off at 320px: span "All Results"', 'BLG-FE-353', 1, FONT],
    ],
  },
  Signals: {
    '1.4.10': [
      ['wider than 320px: a[data-testid=signal-plan-this-', 'BLG-FE-347', 2, FONT],
    ],
    '1.4.12': [['clips after spacing: span "All Markets"', 'BLG-FE-348']],
  },
  'Trade Plan': { '1.4.10': [['scrolls sideways at 320px: ul "BasicsSignal and setup', 'BLG-FE-352']] },
  'Performance summary': {
    '1.4.10': PERFORMANCE_REFLOW,
  },
  'Performance analytics': {
    '1.4.10': [...PERFORMANCE_REFLOW, ['cut off at 320px: div "R-Multiple Analysis', 'BLG-FE-353', 1, FONT]],
  },
  Journal: { '1.4.10': [['scrolls sideways at 320px: div[data-testid=journal-tabs]', 'BLG-FE-352']] },
  'Exit Position dialog': { '2.4.3': [FOCUS_RETURN] },
  'Daily Position Monitor': { '2.4.3': [FOCUS_RETURN] },
  'Screener add-to-watchlist panel': { '2.4.3': [FOCUS_RETURN] },
  'Ask the AI chat': { '2.4.3': [FOCUS_RETURN] },
  'Command palette': { '2.4.3': [FOCUS_RETURN] },
};

const DESKTOP = { width: 1280, height: 800 };
const MOBILE = { width: 320, height: 640 }; // 1280 px at 400% zoom

async function setTheme(page, theme) {
  await page.addInitScript((t) => window.localStorage.setItem('theme', t), theme);
}

async function settle(page) {
  await page.waitForLoadState('networkidle');
  try {
    await page.waitForFunction(() => !Array.from(document.querySelectorAll('[style*="opacity"]'))
      .some((el) => parseFloat(getComputedStyle(el).opacity) < 0.98), undefined, { timeout: 3000 });
  } catch (e) { /* race guard only, as in accessibility-axe-scan.spec.js */ }
}

/** Splits findings into new (not covered by KNOWN) and stale KNOWN entries. */
function compare(pageName, findings) {
  const known = KNOWN[pageName] || {};
  const fresh = {};
  const stale = [];
  for (const criterion of new Set([...Object.keys(findings), ...Object.keys(known)])) {
    const list = findings[criterion] || [];
    const entries = (known[criterion] || []).map(([needle, id, max = 1, font = false]) => ({ needle, id, max, font, used: 0 }));
    const unknown = list.filter((f) => {
      const entry = entries.find((e) => f.includes(e.needle) && e.used < e.max);
      if (!entry) return true;
      entry.used += 1;
      return false;
    });
    if (unknown.length) fresh[criterion] = unknown;
    for (const e of entries) if (e.used === 0 && !e.font) stale.push(`${criterion} "${e.needle}" (${e.id})`);
  }
  return { fresh, stale };
}

/** Fails on any new finding, and on any KNOWN entry that no longer occurs. */
function expectBaseline(pageName, label, findings) {
  const { fresh, stale } = compare(pageName, findings);
  expect(fresh, `New WCAG 2.2 findings on ${label}: fix them, or file a backlog item and add it to KNOWN`).toEqual({});
  expect(stale, `KNOWN entries for ${label} no longer occur: remove them`).toEqual([]);
}

function report(testInfo, pageName, theme, findings) {
  const line = JSON.stringify({ page: pageName, theme, findings });
  testInfo.annotations.push({ type: 'wcag22-findings', description: line });
  console.log(`WCAG22_FINDINGS ${line}`);
}

for (const theme of ['light', 'dark']) {
  test.describe(`WCAG 2.2 journeys — ${theme} theme (ST-12)`, () => {
    for (const [journey, name, route, mock, ready] of JOURNEY_PAGES) {
      test(`${journey}: ${name} (${theme})`, async ({ page }, testInfo) => {
        test.setTimeout(180000);
        await setTheme(page, theme);
        await checks.install(page);
        await mock(page);
        await page.setViewportSize(DESKTOP);
        await page.goto(route);
        await ready(page);
        await settle(page);

        const findings = {};
        const desk = await checks.tabWalk(page);
        findings['2.1.1'] = [
          ...(await checks.unreachedByTab(page, desk)).map((d) => `not reached by Tab: ${d}`),
          ...(await page.evaluate(() => window.__wcag.pointerOnlyElements('main'))).map((d) => `clickable but not focusable: ${d}`),
        ];
        if (desk.incomplete) findings['2.1.1'].push(`Tab walk did not finish in ${desk.stops.length} stops`);
        findings['2.1.2'] = [];
        if (desk.trap) findings['2.1.2'].push(`focus stuck on ${desk.trap}`);
        if (desk.cycle) findings['2.1.2'].push(`focus loops back to ${desk.cycle} without reaching the rest of the page`);
        findings['2.4.11'] = desk.obscured.map((o) => `1280px: ${o}`);
        findings['1.4.12'] = (await checks.textSpacingClipping(page)).map((d) => `clips after spacing: ${d}`);
        findings['1.4.1'] = await page.evaluate(() => window.__wcag.colourOnlyFindings());
        findings['1.1.1'] = (await page.evaluate(() => window.__wcag.chartsWithoutTextAlternative())).map((d) => `chart with no text alternative: ${d}`);
        findings['2.5.8'] = (await checks.targetSizeViolations(page)).map((d) => `1280px: ${d}`);
        const clippedAtDesktop = new Set(await page.evaluate(() => window.__wcag.clippedNow()));

        await page.setViewportSize(MOBILE);
        // Fixed wait: lets colours and layout settle; no DOM event marks the end.
        await page.waitForTimeout(300);
        await settle(page);
        const reflow = await page.evaluate(() => window.__wcag.reflowOffenders());
        findings['1.4.10'] = reflow.pageScrolls ? reflow.offenders.map((d) => `wider than 320px: ${d}`) : [];
        if (reflow.pageScrolls && reflow.offenders.length === 0) findings['1.4.10'].push('page scrolls sideways at 320px');
        findings['1.4.10'].push(...reflow.innerScrollers.map((d) => `scrolls sideways at 320px: ${d}`));
        // Text that only gets cut off at 320 px is content lost to reflow.
        const cut = await page.evaluate((before) => window.__wcag.clippedNow()
          .filter((id) => !before.includes(id))
          .map((id) => window.__wcag.describe(document.querySelector(`[data-wcag-id="${id}"]`))), [...clippedAtDesktop]);
        findings['1.4.10'].push(...cut.map((d) => `cut off at 320px: ${d}`));
        const mobile = await checks.tabWalk(page);
        findings['2.4.11'].push(...mobile.obscured.map((o) => `320px: ${o}`));
        if (mobile.trap) findings['2.1.2'].push(`320px: focus stuck on ${mobile.trap}`);
        if (mobile.cycle) findings['2.1.2'].push(`320px: focus loops back to ${mobile.cycle}`);
        findings['2.5.8'].push(...(await checks.targetSizeViolations(page)).map((d) => `320px: ${d}`));

        report(testInfo, name, theme, findings);
        expectBaseline(name, `${name} (${theme})`, findings);
      });
    }

    // 2.1.1 (opened by keyboard), 2.1.2 (a keyboard way out), 2.4.11 (focus
    // inside the overlay is not covered) and 2.4.3 (focus returns to the opener).
    for (const o of JOURNEY_OVERLAYS) {
      test(`${o.journey}: ${o.name} opens, releases and returns focus by keyboard (${theme})`, async ({ page }, testInfo) => {
        test.setTimeout(90000);
        await setTheme(page, theme);
        await checks.install(page);
        await o.mock(page);
        await page.setViewportSize(DESKTOP);
        await page.goto(o.route);
        await o.ready(page);
        await settle(page);

        const findings = { '2.1.1': [], '2.1.2': [], '2.4.11': [], '2.4.3': [] };
        const advisory = [];
        const opener = o.trigger(page);
        const overlay = o.open(page);
        await expect(overlay, 'the open-state locator must not match before the overlay opens').toBeHidden();
        await opener.focus();
        await page.keyboard.press('Enter');
        const opened = await overlay.waitFor({ state: 'visible', timeout: 5000 }).then(() => true).catch(() => false);
        if (!opened) {
          findings['2.1.1'].push(`${o.name} does not open with Enter on its trigger`);
        } else {
          let stuck = null;
          let last = null;
          let same = 0;
          for (let i = 0; i < 12; i += 1) {
            await page.keyboard.press('Tab');
            const stop = await page.evaluate(() => window.__wcag.focusStop());
            if (stop.obscuredBy) findings['2.4.11'].push(`${stop.desc} covered by ${stop.obscuredBy}`);
            same = stop.id && stop.id === last ? same + 1 : 0;
            last = stop.id;
            if (same >= (stop.segments || 1) + 1) { stuck = stop.desc; break; }
          }
          await page.keyboard.press('Escape');
          let closed = await overlay.waitFor({ state: 'hidden', timeout: 3000 }).then(() => true).catch(() => false);
          if (!closed) {
            // 2.1.2 needs a keyboard way out, not Escape as such: the overlay's
            // own Close or Cancel control, reached by Tab and pressed with Enter.
            const exit = o.exit(page);
            const usable = await exit.isVisible() && await exit.evaluate((el) => el.tabIndex >= 0 && !el.disabled);
            if (usable) {
              await exit.focus();
              await page.keyboard.press('Enter');
              closed = await overlay.waitFor({ state: 'hidden', timeout: 3000 }).then(() => true).catch(() => false);
            }
            if (closed) advisory.push(`${o.name} does not close with Escape; its own Close/Cancel control closes it by keyboard`);
            else findings['2.1.2'].push(`${o.name} cannot be closed by keyboard (Escape, or its Close/Cancel control)`);
          }
          // Focus that cannot leave a modal by Tab is expected; it is only a trap
          // when the overlay cannot be closed by keyboard either.
          if (stuck && !closed) findings['2.1.2'].push(`focus stuck on ${stuck}`);
          if (closed) {
            const back = await opener.evaluate((el) => el === document.activeElement || el.contains(document.activeElement));
            if (!back) {
              const now = await page.evaluate(() => window.__wcag.describe(document.activeElement));
              findings['2.4.3'].push(`focus not returned to the trigger on close (now on ${now})`);
            }
          }
        }

        report(testInfo, o.name, theme, findings);
        if (advisory.length) console.log(`WCAG22_ADVISORY ${o.name} (${theme}): ${advisory.join('; ')}`);
        expectBaseline(o.name, `${o.name} (${theme})`, findings);
      });
    }
  });
}

// 2.4.11 and 2.4.3: the first-visit "Press ⌘K" toast must not cover focus, and
// the command palette opens with Ctrl+K, closes with Escape and returns focus.
test.describe('WCAG 2.2 journeys — command palette and first-visit tip (ST-12)', () => {
  test.use({ commandPaletteTip: true });

  test('the ⌘K tip does not cover focus at 320 px; the palette releases focus', async ({ page }, testInfo) => {
    test.setTimeout(90000);
    await setTheme(page, 'light');
    await checks.install(page);
    await mockCore(page);
    await page.setViewportSize(MOBILE);
    await page.goto('/#/DashboardHome');
    const tip = page.getByText(/Press ⌘K \(or Ctrl K\)/);
    await expect(tip).toBeVisible({ timeout: 10000 });
    // Sonner pauses a toast's timer while the pointer is over it, so the tip
    // stays up for the whole walk (keyboard focus is unaffected by the pointer).
    await tip.hover();
    const findings = { '2.4.11': [], '2.1.2': [], '2.4.3': [] };
    const walk = await checks.tabWalk(page, { max: 60 });
    findings['2.4.11'].push(...walk.obscured);
    await expect(tip, 'the tip must still be on screen, or the walk checked nothing').toBeVisible();

    await page.mouse.move(0, 0);
    await page.setViewportSize(DESKTOP);
    const start = page.getByRole('link', { name: 'Positions', exact: true }).first();
    await start.focus();
    const before = await page.evaluate(() => window.__wcag.idOf(document.activeElement));
    await page.keyboard.press('Control+k');
    const palette = page.getByRole('dialog');
    if (!(await palette.waitFor({ state: 'visible', timeout: 5000 }).then(() => true).catch(() => false))) {
      findings['2.1.2'].push('command palette does not open with Ctrl+K');
    } else {
      await page.keyboard.press('Escape');
      if (!(await palette.waitFor({ state: 'hidden', timeout: 3000 }).then(() => true).catch(() => false))) {
        findings['2.1.2'].push('command palette does not close with Escape');
      } else {
        const after = await page.evaluate(() => window.__wcag.idOf(document.activeElement));
        if (after !== before) findings['2.4.3'].push('focus not returned after closing the command palette');
      }
    }
    report(testInfo, 'Command palette', 'light', findings);
    expectBaseline('Command palette', 'Command palette', findings);
  });
});

// 3.3.1 / 3.3.3: submitting a journey form with a required field empty must
// name the field and the problem in text, linked to the field. The three
// journey forms meet design_system.md §Error Messages since v9.20 ST-05, so
// none has a KNOWN entry; tests/e2e/form-error-summary.spec.js checks each
// form's summary, focus and links.
// [name, route, open (returns the form's scope), submit button name]
const FORMS = [
  ['Exit Position form', '/#/positions', async (page) => {
    await page.locator('[aria-label="Table view"]').click();
    await page.getByRole('button', { name: 'Exit WDC' }).click();
    const dialog = page.getByRole('dialog', { name: 'Exit Position' });
    await expect(dialog).toBeVisible({ timeout: 5000 });
    await dialog.getByLabel('Exit Price').fill('');
    return dialog;
  }, 'Confirm Exit'],
  // No ticker in the URL: the Ticker field starts empty.
  ['Trade Plan form', '/#/TradePlan', async (page) => {
    await expect(page.locator('h1').filter({ hasText: /Trade Plan/i })).toBeVisible({ timeout: 10000 });
    return page.locator('main');
  }, /^(Save|Update) Plan$/],
  ['Trade Entry form', '/#/TradeEntry', async (page) => {
    await expect(page.locator('h1')).toBeVisible({ timeout: 10000 });
    return page.locator('main');
  }, 'Create Position'],
];

test.describe('WCAG 2.2 journeys — form errors (ST-12)', () => {
  for (const [name, route, open, submitName] of FORMS) {
    test(`${name}: an empty required field is named in a linked error (3.3.1)`, async ({ page }, testInfo) => {
      test.setTimeout(60000);
      await setTheme(page, 'light');
      await checks.install(page);
      await mockCore(page);
      await page.goto(route);
      const scope = await open(page);
      const submit = scope.getByRole('button', { name: submitName });
      const findings = { '3.3.1': [] };
      if (!(await submit.count())) {
        findings['3.3.1'].push('no submit button found');
      } else if (await submit.isDisabled()) {
        findings['3.3.1'].push('submit disabled while invalid: no error is shown');
      } else {
        await submit.click();
        // Fixed wait: lets colours and layout settle; no DOM event marks the end.
        await page.waitForTimeout(300);
        const linked = await scope.evaluate((root) => Array.from(root.querySelectorAll('[aria-invalid="true"]')).some((f) => {
          const ids = `${f.getAttribute('aria-describedby') || ''} ${f.getAttribute('aria-errormessage') || ''}`.trim().split(/\s+/);
          return ids.some((id) => id && (document.getElementById(id)?.textContent || '').trim());
        }));
        if (!linked) findings['3.3.1'].push('no field marked aria-invalid with a linked error message');
      }
      report(testInfo, name, 'light', findings);
      expectBaseline(name, name, findings);
    });
  }
});

// Negative controls: every detector finds its planted fault and nothing on the
// good twin. Each exemption a detector makes has a bad sample just outside it.
const SAMPLE_CSS = `
    body { margin: 0; font: 16px sans-serif; }
    header { position: fixed; top: 0; left: 0; right: 0; height: 60px; background: #333; z-index: 5; }
    .red { color: rgb(220, 38, 38); }
    .dot { display: inline-block; width: 10px; height: 10px; background: rgb(220, 38, 38); border-radius: 50%; }
    .click { cursor: pointer; }
    .tiny { width: 16px; height: 16px; padding: 0; margin: 0; border: 0; }
    .target { width: 24px; height: 24px; padding: 0; margin: 0 4px; border: 0; }
`;

const BAD = `
  <style>${SAMPLE_CSS}
    #under { position: absolute; top: 10px; left: 10px; }
    .wide { width: 600px; height: 20px; }
    .tight { height: 20px; width: 220px; overflow: hidden; line-height: 20px; }
    .cut { overflow: hidden; white-space: nowrap; max-width: 100%; }
  </style>
  <header></header>
  <main style="padding-top: 80px">
    <button id="under">Hidden by the header</button>
    <div class="wide">wide</div>
    <div class="tight">Short label text here</div>
    <div class="cut">This sentence fits at 1280 pixels but is cut off at 320 pixels wide</div>
    <div style="overflow-x: auto; width: 200px"><div style="width: 500px">A sideways-scrolling list that is not a table</div></div>
    <span class="red">12.50</span>
    <span class="red">+£3.00</span>
    <div><div><span class="dot"></span></div></div>
    <table><thead><tr><th>Ticker</th><th>P&amp;L</th><th>Exit reason</th><th>State</th></tr></thead>
      <tbody><tr><td>ABC</td><td class="red">£1,000.00</td><td>Trailing stop</td><td><span class="dot"></span></td></tr>
      <tr class="click" onclick="void 0"><td>Expands on click</td><td><a href="#r">Research</a></td><td></td><td></td></tr></tbody></table>
    <div class="click" onclick="void 0">Pointer only</div>
    <span><button class="tiny" aria-label="Tiny one"></button><button class="tiny" aria-label="Tiny two"></button></span>
    <div class="recharts-wrapper"><svg class="recharts-surface" width="100" height="50"><rect width="100" height="50"/></svg></div>
    <h3 id="tab-day">By day</h3>
    <div role="tabpanel" aria-labelledby="tab-day"><div><div class="recharts-wrapper"><svg class="recharts-surface" role="application" width="100" height="50"><title></title><desc></desc><rect width="100" height="50"/></svg></div></div></div>
    <input id="trap" aria-label="trap" onkeydown="if (event.key === 'Tab') { event.preventDefault(); }">
    <button>After the trap</button>
  </main>`;

// Two inputs that hand Tab to each other: focus loops without returning to the
// first stop, so the rest of the page is unreachable.
const LOOP = `
  <main>
    <button>First</button>
    <input id="l1" aria-label="loop one" onkeydown="if (event.key === 'Tab') { event.preventDefault(); document.getElementById('l2').focus(); }">
    <input id="l2" aria-label="loop two" onkeydown="if (event.key === 'Tab') { event.preventDefault(); document.getElementById('l1').focus(); }">
    <button>Never reached</button>
  </main>`;

const GOOD = `
  <style>${SAMPLE_CSS}
    .tight { min-height: 20px; width: 220px; overflow: hidden; }
  </style>
  <header><button>In the header</button></header>
  <main style="padding-top: 80px">
    <button>Below the header</button>
    <div style="overflow-x: auto; max-width: 300px"><table><tr><td style="min-width: 600px">table</td></tr></table></div>
    <div class="tight">Short label text here</div>
    <span class="red">−12.50</span>
    <div><span class="dot"></span> Stop reached</div>
    <table><thead><tr><th>Ticker</th><th>Loss</th></tr></thead><tbody>
      <tr><td>ABC</td><td class="red">£1,000.00</td></tr>
      <tr class="click" onclick="void 0"><td>Expands</td><td><button aria-expanded="false">Show notes</button></td></tr></tbody></table>
    <button style="cursor: pointer">Clickable</button>
    <span><button class="target" aria-label="Target one"></button><button class="target" aria-label="Target two"></button></span>
    <div class="recharts-wrapper" role="img" aria-label="P&L by month"><svg class="recharts-surface" width="100" height="50"></svg></div>
    <input aria-label="ok">
    <input type="date" aria-label="Exit date">
    <div role="tablist" tabindex="0" onfocus="this.querySelector('[role=tab]').focus()"><button role="tab" tabindex="-1">Tab one</button></div>
    <button>Last</button>
  </main>`;

test.describe('WCAG 2.2 journeys — detector negative controls (ST-12)', () => {
  async function load(page, html, viewport = MOBILE) {
    await page.setViewportSize(viewport);
    await page.setContent(`<!doctype html><html><body>${html}</body></html>`);
    await page.evaluate(checks.installHelpers);
  }

  test('each detector finds its planted fault', async ({ page }) => {
    await load(page, BAD, DESKTOP);
    const clipped = await page.evaluate(() => window.__wcag.clippedNow());
    await page.setViewportSize(MOBILE);
    const cut = await page.evaluate((before) => window.__wcag.clippedNow().filter((id) => !before.includes(id))
      .map((id) => window.__wcag.describe(document.querySelector(`[data-wcag-id="${id}"]`))), clipped);
    expect(cut.join()).toContain('This sentence fits at 1280');

    await page.locator('#under').focus();
    expect((await page.evaluate(() => window.__wcag.focusStop())).obscuredBy).toContain('header');
    const reflow = await page.evaluate(() => window.__wcag.reflowOffenders());
    expect(reflow.offenders.join()).toContain('wide');
    expect(reflow.innerScrollers.join()).toContain('A sideways-scrolling list');
    expect((await checks.textSpacingClipping(page)).join()).toContain('Short label');
    const colour = (await page.evaluate(() => window.__wcag.colourOnlyFindings())).join('\n');
    expect(colour).toContain('red figure with no sign or label: span "12.50"');
    expect(colour).toContain('red figure with no sign or label: td "£1,000.00"'); // "Trailing stop" is another cell
    expect(colour).toContain('gain shown in the loss colour');
    expect(colour.match(/colour dot with no text/g)).toHaveLength(2); // the nested dot and the dot in a table cell
    const pointer = (await page.evaluate(() => window.__wcag.pointerOnlyElements('main'))).join();
    expect(pointer).toContain('Pointer only');
    expect(pointer).toContain('Expands on click'); // a Research link in the row does something else
    expect((await checks.targetSizeViolations(page)).length).toBeGreaterThan(0);
    expect((await page.evaluate(() => window.__wcag.chartsWithoutTextAlternative())).length).toBe(2);
    const walk = await checks.tabWalk(page, { max: 20 });
    expect(walk.obscured.join()).toContain('Hidden by the header'); // the first stop of the walk
    expect(walk.trap).toContain('input[type=text]#trap');
    expect((await checks.unreachedByTab(page, walk)).join()).toContain('After the trap');
    const short = await checks.tabWalk(page, { max: 2 });
    expect(short.incomplete).toBe(true);
  });

  test('the Tab walk finds a focus loop that never returns to the first stop', async ({ page }) => {
    await load(page, LOOP);
    const walk = await checks.tabWalk(page, { max: 20 });
    expect(walk.cycle).toContain('loop one');
    expect((await checks.unreachedByTab(page, walk)).join()).toContain('Never reached');
  });

  test('a modal opening with inherited pointer-events: none is not read as covered (BLG-QA-287)', async ({ page }) => {
    // Radix's first frame after opening: body pointer-events none, overlay auto,
    // dialog content not yet auto. The overlay is painted beneath the content.
    const modal = (banner) => `
      <div style="position:fixed;inset:0;z-index:50;background:rgba(0,0,0,.8);pointer-events:auto"></div>
      <div role="dialog" style="position:fixed;left:50%;top:50%;transform:translate(-50%,-50%);z-index:50;width:400px;padding:24px;background:#fff">
        <button id="row">Select RISK.L for exit</button> <button id="close">Close</button>
      </div>${banner ? '<div id="banner" style="position:fixed;left:0;right:0;top:0;height:100%;z-index:60;background:#fff;pointer-events:auto">Banner</div>' : ''}`;
    await load(page, modal(false), DESKTOP);
    await page.evaluate(() => { document.body.style.pointerEvents = 'none'; });
    for (const id of ['row', 'close']) {
      await page.locator(`#${id}`).focus();
      expect((await page.evaluate(() => window.__wcag.focusStop())).obscuredBy).toBeNull();
      // The forced style is put back.
      expect(await page.locator(`#${id}`).evaluate((el) => el.style.pointerEvents)).toBe('');
    }
    // A real cover over the same dialog is still found.
    await load(page, modal(true), DESKTOP);
    await page.evaluate(() => { document.body.style.pointerEvents = 'none'; });
    await page.locator('#row').focus();
    expect((await page.evaluate(() => window.__wcag.focusStop())).obscuredBy).toContain('banner');
  });

  test('the detectors find nothing on the good twin', async ({ page }) => {
    await load(page, GOOD, DESKTOP);
    const clipped = await page.evaluate(() => window.__wcag.clippedNow());
    await page.setViewportSize(MOBILE);
    expect(await page.evaluate((before) => window.__wcag.clippedNow().filter((id) => !before.includes(id)), clipped)).toEqual([]);
    for (const b of await page.locator('button').all()) {
      await b.focus();
      expect((await page.evaluate(() => window.__wcag.focusStop())).obscuredBy).toBeNull();
    }
    expect(await page.evaluate(() => window.__wcag.reflowOffenders())).toEqual({ pageScrolls: false, offenders: [], innerScrollers: [] });
    expect(await checks.textSpacingClipping(page)).toEqual([]);
    expect(await page.evaluate(() => window.__wcag.colourOnlyFindings())).toEqual([]);
    expect(await page.evaluate(() => window.__wcag.pointerOnlyElements('main'))).toEqual([]);
    expect(await checks.targetSizeViolations(page)).toEqual([]);
    expect(await page.evaluate(() => window.__wcag.chartsWithoutTextAlternative())).toEqual([]);
    const walk = await checks.tabWalk(page, { max: 30 });
    expect(walk.trap).toBeNull();
    expect(walk.cycle).toBeNull();
    expect(walk.incomplete).toBe(false);
    expect(await checks.unreachedByTab(page, walk)).toEqual([]); // includes the roving tab list
  });
});
