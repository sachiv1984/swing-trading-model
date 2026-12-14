/**
 * Page header starts visible — Playwright tests
 * ST-15 (EPIC-02, v9.19, BLG-FE-317). Design record:
 * docs/design/2026-12-10__release-v9.19/polish-and-motion/decision_record.md §4;
 * design_system.md v1.36 §Accessibility (page headers do not animate).
 *
 * Covers:
 *   SC-PHM-01  On a deep link, the page h1 is at full opacity, with no transform on it or any
 *              ancestor, in the first frame it exists in the DOM (record §4 AC check)
 *   SC-PHM-02  The same after a client-side navigation from the sidebar
 *   SC-PHM-03  Nothing in the header changes after it appears (no entrance running later)
 */

'use strict';

const { test, expect } = require('./fixtures/api-status-guard');

// Records, for each page h1 the moment it is inserted, its effective opacity
// (product of its own and every ancestor's computed opacity) and whether it or
// an ancestor has a transform. A MutationObserver callback runs before the
// next paint, so this is the state of the first frame the heading is in.
function recordHeadings() {
  window.__h1Frames = [];
  const measure = (h1) => {
    let opacity = 1;
    let transformed = false;
    for (let el = h1; el && el !== document.documentElement; el = el.parentElement) {
      const cs = getComputedStyle(el);
      opacity *= Number(cs.opacity);
      if (cs.transform && cs.transform !== 'none') transformed = true;
    }
    return { text: h1.textContent.trim(), opacity, transformed };
  };
  const observer = new MutationObserver((records) => {
    for (const r of records) {
      for (const node of r.addedNodes) {
        if (node.nodeType !== 1) continue;
        const h1s = node.matches('main h1') ? [node] : [...node.querySelectorAll('h1')].filter((h) => h.closest('main'));
        h1s.forEach((h1) => window.__h1Frames.push(measure(h1)));
      }
    }
  });
  const start = () => observer.observe(document.body, { childList: true, subtree: true });
  if (document.body) start();
  else document.addEventListener('DOMContentLoaded', start);
}

const API = 'http://localhost:8000';

test.beforeEach(async ({ page }) => {
  await page.addInitScript(() => window.localStorage.setItem('command-palette-tooltip-seen', 'true'));
  await page.addInitScript(recordHeadings);
  await page.route(new RegExp(`${API}/`), (r) => r.fulfill({
    status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: [] }),
  }));
});

const frames = (page) => page.evaluate(() => window.__h1Frames);

for (const [route, title] of [['/#/Settings', 'Settings'], ['/#/Help', 'How this works'], ['/#/Watchlist', 'Watchlist']]) {
  test(`SC-PHM-01: deep link ${route} — the h1 is fully opaque and still in its first frame`, async ({ page }) => {
    await page.goto(route);
    await expect(page.locator('main h1')).toHaveText(title, { timeout: 15000 });
    const seen = (await frames(page)).filter((f) => f.text === title);
    expect(seen.length).toBeGreaterThan(0);
    for (const f of seen) expect(f).toEqual({ text: title, opacity: 1, transformed: false });
  });
}

test('SC-PHM-02: after a sidebar navigation the new h1 is fully opaque in its first frame', async ({ page }) => {
  await page.goto('/#/Settings');
  await expect(page.locator('main h1')).toHaveText('Settings', { timeout: 15000 });
  await page.getByTestId('sidebar-footer-help').click();
  await expect(page.locator('main h1')).toHaveText('How this works', { timeout: 15000 });
  const seen = (await frames(page)).filter((f) => f.text === 'How this works');
  expect(seen.length).toBeGreaterThan(0);
  for (const f of seen) expect(f).toEqual({ text: 'How this works', opacity: 1, transformed: false });
});

test('SC-PHM-03: the header does not change after it appears', async ({ page }) => {
  await page.goto('/#/Settings');
  const h1 = page.locator('main h1');
  await expect(h1).toHaveText('Settings', { timeout: 15000 });
  const header = h1.locator('xpath=ancestor::div[contains(@class, "mb-8")][1]');
  const at = async () => header.evaluate((el) => {
    const cs = getComputedStyle(el);
    return { opacity: cs.opacity, transform: cs.transform, style: el.getAttribute('style') };
  });
  const first = await at();
  await page.waitForTimeout(600); // past framer-motion's default 0.3 s tween and the 500 ms ceiling
  expect(await at()).toEqual(first);
  expect(first).toEqual({ opacity: '1', transform: 'none', style: null });
});
