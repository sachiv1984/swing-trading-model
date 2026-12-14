/**
 * v9.19 ST-13 (BLG-FE-315), EPIC-02 — routes load as separate chunks, with one
 * loading state, a chunk-failure line, and one toast system.
 *
 * Spec: docs/specs/frontend/pages/navigation.md v2.8 §Route Loading
 * Design: docs/design/2026-12-10__release-v9.19/polish-and-motion/decision_record.md §7, §8, §9.3
 *
 *   SC-RL-01  Navigation keeps the previous page on screen while the next page's chunk loads
 *             (React Router transition); the skeleton never shows (§9.3 "Navigation" column)
 *   SC-RL-02  Deep link with a slow chunk: nothing for the first 200 ms, then the skeleton
 *             (role=status, "Loading page"), then the page; sidebar rendered throughout and the
 *             pulse runs (§9.3 "Deep link" column, 800 ms row)
 *   SC-RL-03  Under reduced motion the skeleton's pulse does not run
 *   SC-RL-04  A chunk that cannot load shows "This page couldn't load." with Reload, on a deep link
 *             and on a navigation; the sidebar still opens another page (§9.3 "Never" row); coming
 *             back after the network recovers loads the page with no reload (04d)
 *   SC-RL-05  One toast system: one sonner region, no Radix toast viewport, and a migrated error
 *             toast (Notifications "mark all as read") shows through sonner with the
 *             §Error Messages wording (Head of UX & Design ruling 2026-12-11)
 *   SC-RL-06  package.json no longer lists moment or the unused react-hot-toast
 *
 * The 200 ms timer, the skeleton's shape and the error boundary's rethrow of non-chunk errors are
 * unit-tested in src/components/shared/RouteBoundary.test.js.
 *
 * Chunks are named page-<Key> (src/pages.config.js, src/App.js), so a test can hold exactly one
 * page's chunk with page.route(). A held chunk delays the window load event, so deep links here
 * wait for domcontentloaded, not load.
 *
 * Infrastructure: page.route() network interception — no live backend required.
 * ROUTING NOTE: App uses HashRouter — navigate via page.goto('/#/PageKey').
 */

'use strict';

const fs = require('fs');
const path = require('path');
const { test, expect } = require('./fixtures/api-status-guard');
const { catchAll, mockSystemStatus } = require('./fixtures/routed-pages-populated');
const { TD_NOTIF_A } = require('./mocks/notifications-mock-data');

const chunk = (key) => `**/static/js/page-${key}.*.chunk.js`;
const h1 = (page) => page.locator('main h1');

// Holds one page chunk until release() is called; arrived resolves when the browser asks for it.
async function holdChunk(page, key) {
  let release;
  let arrived;
  const released = new Promise((r) => { release = r; });
  const requested = new Promise((r) => { arrived = r; });
  await page.route(chunk(key), async (route) => {
    arrived();
    await released;
    await route.continue();
  });
  return { requested, release };
}

// Records (performance.now()) when <main> and the route fallback first appear.
async function recordFirstAppearance(page) {
  await page.addInitScript(() => {
    window.__rl = { mainAt: null, fallbackAt: null };
    const check = () => {
      const now = performance.now();
      if (window.__rl.mainAt === null && document.querySelector('main')) window.__rl.mainAt = now;
      if (window.__rl.fallbackAt === null && document.querySelector('[data-testid="route-fallback"]')) {
        window.__rl.fallbackAt = now;
      }
    };
    new MutationObserver(check).observe(document, { childList: true, subtree: true });
  });
}

test.beforeEach(async ({ page }) => {
  await mockSystemStatus(page);
});

test('SC-RL-01: navigating keeps the previous page until the next one renders; no skeleton', async ({ page }) => {
  await recordFirstAppearance(page);
  await page.goto('/#/SystemStatus');
  await expect(h1(page)).toHaveText('System Status', { timeout: 15000 });

  const help = await holdChunk(page, 'Help');
  await page.evaluate(() => { window.__rl.fallbackAt = null; });
  await page.getByTestId('sidebar-footer-help').click();
  await help.requested;
  // Past the 200 ms point: the previous page is still there and no skeleton has shown.
  await page.waitForTimeout(600); // eslint-disable-line playwright/no-wait-for-timeout
  await expect(h1(page)).toHaveText('System Status');
  await expect(page.getByTestId('route-fallback')).toHaveCount(0);

  help.release();
  await expect(h1(page)).toHaveText('How this works', { timeout: 15000 });
  expect(await page.evaluate(() => window.__rl.fallbackAt)).toBeNull();
});

test('SC-RL-02: a deep link with a slow chunk shows nothing for 200 ms, then the skeleton, then the page', async ({ page }) => {
  await recordFirstAppearance(page);
  const status = await holdChunk(page, 'SystemStatus');
  await page.goto('/#/SystemStatus', { waitUntil: 'domcontentloaded' });
  await status.requested;

  const fallback = page.getByTestId('route-fallback');
  await expect(fallback).toBeVisible({ timeout: 5000 });
  await expect(fallback).toHaveAttribute('role', 'status');
  await expect(fallback).toHaveAttribute('aria-busy', 'true');
  await expect(fallback).toHaveAttribute('aria-label', 'Loading page');
  // Sidebar and header are outside the boundary: rendered and usable while the page loads.
  await expect(page.getByTestId('sidebar-footer-help')).toBeVisible();
  // The skeleton waited before appearing. The exact 200 ms (nothing at 199, the
  // skeleton at 200) is pinned with fake timers in RouteBoundary.test.js; here
  // the browser only has to show a real delay. mainAt is taken in a
  // MutationObserver callback, which can run tens of ms after React started
  // the timer on a slow runner (CI run 49250329141 read 180 and 186 ms), so the
  // bound is 150 ms: removing the delay gives about 0 ms and still fails.
  const { mainAt, fallbackAt } = await page.evaluate(() => window.__rl);
  expect(mainAt).not.toBeNull();
  expect(fallbackAt - mainAt).toBeGreaterThanOrEqual(150);
  // The pulse runs when no reduced-motion preference is set.
  const animations = await fallback.locator('.animate-pulse').evaluateAll((els) =>
    els.map((el) => getComputedStyle(el).animationName)
  );
  expect(animations).toHaveLength(5);
  animations.forEach((name) => expect(name).not.toBe('none'));

  status.release();
  await expect(h1(page)).toHaveText('System Status', { timeout: 15000 });
  await expect(fallback).toHaveCount(0);
});

test('SC-RL-03: under reduced motion the skeleton does not pulse', async ({ page }) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  const status = await holdChunk(page, 'SystemStatus');
  await page.goto('/#/SystemStatus', { waitUntil: 'domcontentloaded' });
  await status.requested;
  const fallback = page.getByTestId('route-fallback');
  await expect(fallback).toBeVisible({ timeout: 5000 });
  const animations = await fallback.locator('.animate-pulse').evaluateAll((els) =>
    els.map((el) => getComputedStyle(el).animationName)
  );
  expect(animations).toEqual(['none', 'none', 'none', 'none', 'none']);
  status.release();
  await expect(h1(page)).toHaveText('System Status', { timeout: 15000 });
});

test.describe('SC-RL-04 — a chunk that cannot load', () => {
  test.beforeEach(async ({ page }) => {
    await page.route(chunk('SystemStatus'), (route) => route.fulfill({ status: 404, body: 'Not found' }));
  });

  test('SC-RL-04a: deep link shows the line and Reload; the sidebar still opens another page', async ({ page }) => {
    await page.goto('/#/SystemStatus', { waitUntil: 'domcontentloaded' });
    const box = page.getByTestId('route-load-error');
    await expect(box).toBeVisible({ timeout: 15000 });
    await expect(box).toHaveAttribute('role', 'alert');
    await expect(box.getByText("This page couldn't load.", { exact: true })).toBeVisible();
    await expect(box.getByRole('button', { name: 'Reload' })).toBeVisible();

    await page.getByTestId('sidebar-footer-help').click();
    await expect(h1(page)).toHaveText('How this works', { timeout: 15000 });
    await expect(box).toHaveCount(0);
  });

  test('SC-RL-04b: navigating to it from another page shows the same line', async ({ page }) => {
    await page.goto('/#/Help');
    await expect(h1(page)).toHaveText('How this works', { timeout: 15000 });
    await page.evaluate(() => { window.location.hash = '#/SystemStatus'; });
    await expect(page.getByTestId('route-load-error')).toBeVisible({ timeout: 15000 });
    await expect(page.getByTestId('sidebar-footer-help')).toBeVisible();
  });

  test('SC-RL-04d: coming back after the network recovers loads the page without a reload', async ({ page }) => {
    await page.goto('/#/SystemStatus', { waitUntil: 'domcontentloaded' });
    await expect(page.getByTestId('route-load-error')).toBeVisible({ timeout: 15000 });
    await page.getByTestId('sidebar-footer-help').click();
    await expect(h1(page)).toHaveText('How this works', { timeout: 15000 });

    await page.unroute(chunk('SystemStatus'));
    const navigations = [];
    page.on('framenavigated', (frame) => { if (frame === page.mainFrame()) navigations.push(frame.url()); });
    await page.evaluate(() => { window.location.hash = '#/SystemStatus'; });
    await expect(h1(page)).toHaveText('System Status', { timeout: 15000 });
    await expect(page.getByTestId('route-load-error')).toHaveCount(0);
    expect(navigations.filter((u) => !u.includes('#'))).toEqual([]); // no full page load
  });

  test('SC-RL-04c: Reload reloads the page', async ({ page }) => {
    await page.goto('/#/SystemStatus', { waitUntil: 'domcontentloaded' });
    await expect(page.getByTestId('route-load-error')).toBeVisible({ timeout: 15000 });
    await page.unroute(chunk('SystemStatus'));
    await Promise.all([
      page.waitForEvent('load'),
      page.getByTestId('route-load-error').getByRole('button', { name: 'Reload' }).click(),
    ]);
    await expect(h1(page)).toHaveText('System Status', { timeout: 15000 });
  });
});

test('SC-RL-05: one toast system — a migrated error toast shows through sonner', async ({ page }) => {
  await catchAll(page);
  await page.route(/\/notifications\?page=/, (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(TD_NOTIF_A) })
  );
  await page.route(/\/notifications\/mark-all-read/, (route) =>
    route.fulfill({ status: 500, contentType: 'application/json', body: JSON.stringify({ status: 'error', message: 'boom' }) })
  );
  await page.goto('/#/notifications');
  await page.getByRole('button', { name: /mark all as read/i }).click();

  const toast = page.locator('[data-sonner-toast][data-type="error"]');
  await expect(toast).toHaveText('Notifications were not marked as read. Try again in a moment.', { timeout: 8000 });
  // One sonner region; the Radix viewport (ui/toast.js, a fixed top-0 max-h-screen column) is gone.
  await expect(page.locator('section[aria-label^="Notifications alt"]')).toHaveCount(1);
  await expect(page.locator('div.fixed.top-0.flex.max-h-screen.flex-col-reverse')).toHaveCount(0);
});

test('SC-RL-06: moment and the unused react-hot-toast are no longer dependencies', async () => {
  const pkg = JSON.parse(fs.readFileSync(path.join(__dirname, '..', '..', 'package.json'), 'utf8'));
  const deps = { ...pkg.dependencies, ...pkg.devDependencies };
  expect(deps).not.toHaveProperty('moment');
  expect(deps).not.toHaveProperty('react-hot-toast');
  expect(deps).toHaveProperty('sonner');
});
