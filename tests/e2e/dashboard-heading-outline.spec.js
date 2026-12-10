/**
 * Dashboard heading outline — Playwright tests
 * ST-07 (EPIC-01, v9.19, BLG-FE-313). Spec: docs/specs/frontend/pages/dashboard.md v4.11
 * §3 Heading Outline (ruling 2026-12-10: the four top-level cards are h2).
 *
 * Covers:
 *   SC-DHO-01  With every section shown, the headings in page order are h1 → h2 → h3 with every
 *              visible section title present, and no level is skipped
 *   SC-DHO-02  The titles keep their pre-ST-07 look (computed size, weight, margin, case)
 *   SC-DHO-03  axe heading-order and page-has-heading-one pass on the whole page
 *   SC-DHO-04  Quiet day: all five briefing cards fold, the AI briefing is revealed, and
 *              "Today's Briefing" is an h2 (not listed under "Due today") (review fix)
 *
 * Fixture: every card's source fails, so each card shows its title with "Unable to load" in
 * place (dashboard.md §3A QD-04: a failing element is not folded), and the Today list shows
 * its groups with their labels; the AI briefing and What's New load empty, fold into
 * the "Nothing to show" line and are revealed from it.
 */

'use strict';

const { test, expect } = require('./fixtures/api-status-guard');
const AxeBuilder = require('@axe-core/playwright').default;

const API = 'http://localhost:8000';
const json = (body, status = 200) => ({ status, contentType: 'application/json', body: JSON.stringify(body) });

async function mockAllSections(page) {
  await page.route(new RegExp(`${API}/`), (route) => {
    const url = route.request().url();
    if (url.includes('/market/status')) {
      return route.fulfill(json({ status: 'ok', data: { spy: { is_risk_on: true }, ftse: { is_risk_on: true } } }));
    }
    if (url.includes('/ai/') || url.includes('/whats-new') || url.includes('/changelog')) {
      return route.fulfill(json({ status: 'ok', data: [] }));
    }
    return route.fulfill(json({ status: 'error', message: 'boom' }, 500));
  });
}

async function gotoAllSections(page) {
  await page.setViewportSize({ width: 1440, height: 1000 });
  await mockAllSections(page);
  await page.goto('/#/');
  await expect(page.getByRole('heading', { level: 1, name: 'Dashboard', exact: true })).toBeVisible({ timeout: 15000 });
  // Wait for each entry: both fold only after their request returns.
  for (const key of ['ai-briefing', 'whats-new']) {
    const entry = page.getByTestId(`nothing-to-show-${key}`);
    await expect(entry).toBeVisible({ timeout: 15000 });
    await entry.click();
  }
  await expect(page.getByTestId('ai-daily-briefing-card')).toBeVisible({ timeout: 15000 });
  await expect(page.getByTestId('whats-new-card')).toBeVisible();
}

const idx0 = (got, name) => got.findIndex(([, t]) => t === name);

async function outline(page) {
  return page.evaluate(() => Array.from(document.querySelectorAll('main h1, main h2, main h3, main h4, main h5, main h6'))
    .filter((h) => h.offsetParent !== null || getComputedStyle(h).position === 'fixed')
    .map((h) => [Number(h.tagName[1]), h.textContent.trim()]));
}

test('SC-DHO-01: every visible section title is a heading, h1 → h2 → h3 in page order', async ({ page }) => {
  await gotoAllSections(page);
  // Wait for the cards to settle into their error state.
  await expect(page.getByText('Unable to load').first()).toBeVisible({ timeout: 15000 });
  const got = await outline(page);
  const level = (name) => got.filter(([, t]) => t === name).map(([l]) => l);

  expect(got[0]).toEqual([1, 'Dashboard']);
  for (const name of ['Due today', 'Morning Briefing', 'Open Positions', 'Portfolio Heat', 'In Grace Today', 'Recent Activity']) {
    expect(level(name), name).toEqual([2]);
  }
  expect(got.some(([l, t]) => l === 2 && t.startsWith("What's New"))).toBe(true);
  for (const name of ['Screener Hits', 'Positions to Watch', 'Red Flags', 'Earnings', 'Signal Compliance', "Today's Briefing"]) {
    expect(level(name), name).toEqual([3]);
  }
  // Today list group labels are h3 and sit between "Due today" and "Morning Briefing".
  const groups = got.filter(([, t], i) => i > idx0(got, 'Due today') && i < idx0(got, 'Morning Briefing'));
  expect(groups.length).toBeGreaterThan(0);
  expect(groups.every(([l]) => l === 3)).toBe(true);
  expect(groups.map(([, t]) => t)).toContain('Exits due');

  // Nesting: the briefing cards and Today's Briefing follow Morning Briefing and come
  // before the first top-level card; no level is skipped anywhere.
  const idx = (name) => got.findIndex(([, t]) => t === name);
  for (const name of ['Screener Hits', 'Signal Compliance', "Today's Briefing"]) {
    expect(idx(name)).toBeGreaterThan(idx('Morning Briefing'));
    expect(idx(name)).toBeLessThan(idx('Open Positions'));
  }
  for (let i = 1; i < got.length; i += 1) {
    expect(got[i][0] - got[i - 1][0], `${got[i - 1][1]} → ${got[i][1]}`).toBeLessThanOrEqual(1);
  }
  // getByRole sees the same headings (the AC's locator).
  await expect(page.getByRole('heading', { level: 2, name: 'Open Positions', exact: true })).toBeVisible();
  await expect(page.getByRole('heading', { level: 3, name: "Today's Briefing", exact: true })).toBeVisible();
});

test('SC-DHO-02: the titles keep their look', async ({ page }) => {
  await gotoAllSections(page);
  const style = (loc) => loc.evaluate((el) => {
    const s = getComputedStyle(el);
    return { size: s.fontSize, weight: s.fontWeight, mt: s.marginTop, mb: s.marginBottom, tt: s.textTransform };
  });
  // Values of the pre-ST-07 classes: text-xs uppercase mb-3 (cards, Morning Briefing),
  // text-sm font-semibold (Today's Briefing), text-xs font-medium uppercase (group label).
  const card = { size: '12px', weight: '400', mt: '0px', mb: '12px', tt: 'uppercase' };
  expect(await style(page.getByRole('heading', { name: 'Open Positions', exact: true }))).toEqual(card);
  expect(await style(page.getByRole('heading', { name: 'Screener Hits', exact: true }))).toEqual(card);
  expect(await style(page.getByRole('heading', { name: 'Morning Briefing', exact: true }))).toEqual(card);
  expect(await style(page.getByRole('heading', { name: "Today's Briefing", exact: true })))
    .toEqual({ size: '14px', weight: '600', mt: '0px', mb: '0px', tt: 'none' });
  expect(await style(page.getByTestId('today-header').first()))
    .toEqual({ size: '12px', weight: '500', mt: '0px', mb: '0px', tt: 'uppercase' });
});

test('SC-DHO-03: axe heading rules pass on the whole Dashboard', async ({ page }) => {
  await gotoAllSections(page);
  await expect(page.getByText('Unable to load').first()).toBeVisible({ timeout: 15000 });
  const results = await new AxeBuilder({ page }).withRules(['heading-order', 'page-has-heading-one', 'empty-heading']).analyze();
  expect(results.violations.map((v) => v.id)).toEqual([]);
  expect(results.incomplete.map((v) => v.id)).toEqual([]);
});

test('SC-DHO-04: with Morning Briefing folded, Today\'s Briefing is an h2', async ({ page }) => {
  await page.route(new RegExp(`${API}/`), (route) => {
    const url = route.request().url();
    if (url.includes('/market/status')) {
      return route.fulfill(json({ status: 'ok', data: { spy: { is_risk_on: true }, ftse: { is_risk_on: true } } }));
    }
    if (/\/positions(\?|$)/.test(url)) return route.fulfill(json([]));
    return route.fulfill(json({ status: 'ok', data: [] }));
  });
  await page.goto('/#/');
  const entry = page.getByTestId('nothing-to-show-ai-briefing');
  await expect(entry).toBeVisible({ timeout: 15000 });
  await entry.click();
  await expect(page.getByTestId('ai-daily-briefing-card')).toBeVisible();
  await expect(page.getByTestId('morning-briefing')).toBeHidden();
  await expect(page.getByRole('heading', { level: 2, name: "Today's Briefing", exact: true })).toBeVisible();
  const results = await new AxeBuilder({ page }).withRules(['heading-order']).analyze();
  expect(results.violations).toEqual([]);
});
