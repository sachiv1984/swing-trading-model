/**
 * v9.19 ST-01 (BLG-UX-16) and ST-02 (BLG-FE-309), EPIC-01 — the "How this works"
 * view, one product name, and the sidebar footer link that replaced "Docs".
 *
 * Spec: docs/specs/frontend/pages/help.md v0.2 §6 (HW-01..HW-03);
 *       navigation.md v2.8 §Sidebar Footer and Height, §How This Works Route, §Browser Tab Title
 * Design: docs/design/2026-12-10__release-v9.19/app-identity-and-help/decision_record.md §2–§4
 *
 *   SC-HW-01  /Help renders the four sections in order, one h1 and four h2s (HW-01; the fourth,
 *             "Where your data goes", is ST-03)
 *   SC-HW-02  R, ATR, grace period, market regime and portfolio heat are each defined; the
 *             numbers match src/constants/strategy.js (grace 10 days, ATR 14 days, 5× and 2×) (HW-02)
 *   SC-HW-03  The sidebar footer link "How this works" opens /Help (HW-03, ST-01 AC 2)
 *   SC-HW-04  No sidebar link has href="#" (HW-03, ST-02 AC), desktop and mobile drawer; the
 *             drawer also has the "How this works" link, which opens /Help and closes the drawer
 *   SC-HW-05  One product name: desktop and mobile brand read "Momentum Trading Assistant", the
 *             old name appears nowhere on the page, and the tab title carries it (ST-01 AC 1);
 *             the brand wraps without truncating and stays inside its bar at 1440 and 320 px
 *   SC-HW-06  The palette lists "How this works" and opens /Help
 *   SC-HW-07  The daily-routine links go to Dashboard, Positions, Positions, Signals in that order
 *   SC-HW-08  The data table lists the nine services in order (Alpha Vantage added in v9.21 ST-12; Cloudflare replaced
 *             GitHub Pages and GitHub was added for backups, BLG-FE-373; Alpaca after the
 *             EPIC-01 DoQ review, 2026-12-11); Telegram links to Notification
 *             Preferences (HW-04, v9.19 ST-03). HW-05 (the data note's link) is SC-AC-07 in
 *             epic02-v62-ai-briefing-chat.spec.js
 *
 * The PDF export header and public/index.html are covered by
 * tests/test_product_name.py (static files, no browser needed).
 *
 * Infrastructure: page.route() network interception — no live backend required.
 * ROUTING NOTE: App uses HashRouter — navigate via page.goto('/#/PageKey').
 */

'use strict';

const { test, expect } = require('./fixtures/api-status-guard');

const API = 'http://localhost:8000';
const NAME = 'Momentum Trading Assistant';

test.beforeEach(async ({ page }) => {
  await page.route(new RegExp(`${API}/`), (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: 'ok', data: [] }) })
  );
  await page.route(`${API}/positions`, (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify([]) })
  );
});

const main = (page) => page.locator('main');

test('SC-HW-01: /Help shows four sections in order under one h1', async ({ page }) => {
  await page.goto('/#/Help');
  await expect(page.getByTestId('help-page')).toBeVisible({ timeout: 15000 });
  await expect(main(page).getByRole('heading', { level: 1 })).toHaveText(['How this works']);
  await expect(main(page).getByRole('heading', { level: 2 })).toHaveText([
    'What this app does',
    'The daily routine',
    'Core terms',
    'Where your data goes',
  ]);
  const ids = await page.locator('[data-testid^="help-section-"]').evaluateAll((els) =>
    els.map((e) => e.getAttribute('data-testid'))
  );
  expect(ids).toEqual(['help-section-what', 'help-section-routine', 'help-section-terms', 'help-section-data']);
  await expect(page.getByTestId('help-section-what')).toContainText('it never places a trade or decides for you');
});

test('SC-HW-02: the nine core terms are defined with the strategy constants', async ({ page }) => {
  await page.goto('/#/Help');
  const term = (id) => page.getByTestId(`help-term-${id}`);
  await expect(term('r').locator('dt')).toHaveText('R', { timeout: 15000 });
  await expect(term('r').locator('dd')).toContainText('the distance from your entry to your initial stop, times the shares');
  await expect(term('atr').locator('dt')).toHaveText('ATR (Average True Range)');
  await expect(term('atr').locator('dd')).toContainText('averaged over 14 days');
  await expect(term('atr').locator('dd')).toContainText('5× for new and losing positions, 2× for profitable ones');
  await expect(term('grace').locator('dt')).toHaveText('Grace period');
  await expect(term('grace').locator('dd')).toContainText('The first 10 calendar days after entry');
  await expect(term('regime').locator('dt')).toHaveText('Market regime');
  await expect(term('regime').locator('dd')).toContainText('above its 200-day moving average (risk-on) or below it (risk-off)');
  await expect(page.locator('[data-testid^="help-term-"] dt')).toHaveText([
    'R', 'Open R', 'ATR (Average True Range)', 'Grace period', 'Profit-aware stop', 'Market regime',
    'Month-end rebalance', 'Outside ranking', 'Portfolio heat',
  ]);
  await expect(term('open-r').locator('dd')).toContainText('profit or loss so far, measured in R');
  await expect(term('profit-stop').locator('dd')).toContainText('After the grace period, once a position is in profit, its stop follows more closely (2× ATR instead of 5×) and is never set below your entry');
  await expect(term('rebalance').locator('dd')).toContainText('It appears on Signals as "Month-End Exit" that night or the next morning');
  await expect(term('outside-ranking').locator('dd')).toContainText('not in the latest momentum ranking');
  await expect(term('heat').locator('dt')).toHaveText('Portfolio heat');
  await expect(term('heat').locator('dd')).toContainText('if every open position hit its stop, as a percentage of the portfolio');
  // No strategy-rule § reference in the visible text (ST-04 rule).
  await expect(page.getByTestId('help-page')).not.toContainText('§');
});

test('SC-HW-03: the sidebar footer link opens the How this works view', async ({ page }) => {
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.goto('/#/Positions');
  const link = page.getByRole('complementary').getByTestId('sidebar-footer-help');
  await expect(link).toHaveText('How this works', { timeout: 15000 });
  await link.click();
  await expect(page).toHaveURL(/#\/Help$/);
  await expect(main(page).getByRole('heading', { level: 1, name: 'How this works' })).toBeVisible();
});

test('SC-HW-04: no sidebar link points at "#", on desktop or in the mobile drawer', async ({ page }) => {
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.goto('/#/Positions');
  await expect(page.getByRole('complementary').getByTestId('sidebar-footer-help')).toBeVisible({ timeout: 15000 });
  await expect(page.locator('aside a[href="#"]')).toHaveCount(0);
  await expect(page.getByRole('complementary').getByRole('link', { name: /^Docs$/ })).toHaveCount(0);

  await page.setViewportSize({ width: 390, height: 844 });
  await page.reload();
  await page.getByRole('button', { name: 'Open menu' }).click();
  const drawerLink = page.getByTestId('mobile-sidebar-footer-help');
  await expect(drawerLink).toHaveText('How this works', { timeout: 10000 });
  await expect(page.locator('a[href="#"]')).toHaveCount(0);
  await drawerLink.click();
  await expect(page).toHaveURL(/#\/Help$/);
  await expect(page.getByTestId('mobile-sidebar-nav')).toHaveCount(0);
});

test('SC-HW-05: one product name in the brand and the tab title', async ({ page }) => {
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.goto('/#/Help');
  await expect(page.getByRole('complementary').getByText(NAME, { exact: true })).toBeVisible({ timeout: 15000 });
  await expect(page).toHaveTitle(`How this works · ${NAME}`);
  await expect(page.locator('body')).not.toContainText('Position Manager');

  // The brand wraps rather than truncating, and stays inside its 64 px bar.
  const fits = async (brand, bar) => {
    await expect(brand).toBeVisible();
    const m = await brand.evaluate((el, barSel) => {
      const b = el.getBoundingClientRect();
      const p = el.closest(barSel).getBoundingClientRect();
      return {
        textOverflow: getComputedStyle(el).textOverflow,
        clipped: el.scrollWidth > el.clientWidth + 1,
        inside: b.top >= p.top - 0.5 && b.bottom <= p.bottom + 0.5,
        docWidth: document.documentElement.scrollWidth,
        viewport: window.innerWidth,
      };
    }, bar);
    expect(m.textOverflow).not.toBe('ellipsis');
    expect(m.clipped).toBe(false);
    expect(m.inside).toBe(true);
    expect(m.docWidth).toBeLessThanOrEqual(m.viewport);
  };
  // The desktop bar grows with the name (min-h-16); the check is that the
  // name stays inside it, whatever the font (CI fonts wrap it to 3 lines).
  await fits(page.getByRole('complementary').getByText(NAME, { exact: true }), '[data-testid="sidebar-brand"]');

  await page.setViewportSize({ width: 320, height: 700 });
  await fits(page.locator('header').getByText(NAME, { exact: true }), 'header');
});

test('SC-HW-06: the palette lists "How this works" and opens /Help', async ({ page }) => {
  await page.goto('/#/Positions');
  await page.waitForLoadState('domcontentloaded');
  await page.keyboard.press('Control+k');
  const input = page.getByTestId('command-palette-input');
  await input.fill('How this works');
  await page.getByRole('option', { name: 'How this works', exact: true }).click();
  await expect(page).toHaveURL(/#\/Help$/);
});

test('SC-HW-07: the daily routine links follow the Today list order', async ({ page }) => {
  await page.goto('/#/Help');
  const steps = page.getByTestId('help-routine-step');
  await expect(steps).toHaveCount(5, { timeout: 15000 });
  const hrefs = await steps.locator('a').evaluateAll((as) => as.map((a) => a.getAttribute('href')));
  expect(hrefs).toEqual(['#/', '#/Positions', '#/Positions', '#/Positions', '#/Signals']);
  await expect(steps.locator('a')).toHaveText(['Dashboard', 'Positions', 'Positions', 'Positions', 'Signals']);
  await expect(steps.nth(2)).toContainText('outside the momentum ranking, before the rebalance on the last trading day'); // after Exits due
});

test('SC-HW-08: the data table lists the nine services and links Telegram to its preferences', async ({ page }) => {
  await page.goto('/#/Help#data');
  const section = page.getByTestId('help-section-data');
  await expect(section).toBeInViewport({ timeout: 15000 });
  await expect(section).toContainText('Nothing is sold or shared for advertising.');
  const rows = page.getByTestId('help-data-table').locator('tbody th[scope="row"]');
  await expect(rows).toHaveText([
    'Anthropic (AI provider)',
    'Telegram',
    'Supabase (database)',
    'Render (app server)',
    'Cloudflare (sign-in and app delivery)',
    'GitHub (backups and scheduled jobs)',
    'Yahoo Finance',
    'Alpha Vantage',
    'Alpaca (US market data and paper trading)',
  ]);
  // Alpaca receives the user's US positions, not only prices: the row must say so.
  await expect(page.getByTestId('help-data-table')).toContainText('The ticker and share count of each US position you open, and the ticker when you close it');
  // Cloudflare carries the sign-in and all browser traffic; GitHub Pages no longer serves the app (BLG-FE-373).
  const cloudflare = page.getByTestId('help-data-table').getByRole('row', { name: /Cloudflare/ });
  await expect(cloudflare).toContainText('Your sign-in, and everything that passes between your browser and the app, including your data');
  await expect(cloudflare).toContainText('Always: it checks who you are, and every page and request from your browser goes through it');
  // GitHub keeps the daily database backup (production-db-backup.yml).
  const github = page.getByTestId('help-data-table').getByRole('row', { name: /^GitHub/ });
  await expect(github).toContainText("A daily backup copy of all your data, and the results of the app's scheduled jobs");
  await expect(github).toContainText('Every day, when the backup and scheduled jobs run');
  await expect(page.getByTestId('help-page')).not.toContainText('GitHub Pages');
  const prefs = page.getByTestId('help-data-table').getByRole('link', { name: 'Notification Preferences' });
  await expect(prefs).toHaveAttribute('href', '#/notifications/preferences');
  // Body links carry the shared focus ring (design_system.md §Hover & Focus States; DoQ review 2026-12-11).
  await expect(prefs).toHaveClass(/focus-visible:ring-2/);
  await expect(page.getByTestId('help-data-table')).toContainText(
    'the daily briefing, Ask the AI, a trade debrief, the monthly summary or the journal summary'
  );
});
