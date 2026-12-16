/**
 * Split to confirm — notification row, preference and the Positions ?split= deep link
 * (ST-32, EPIC-05, v9.19, BLG-BE-231)
 *
 * Design: docs/design/2026-12-10__release-v9.19/position-cues/decision_record.md §3.2, §3.4
 * Specs: notifications.md v0.18 §Split to Confirm Row and Preferences; positions.md v2.32 §Split Deep Link
 * Date wording: 'd MMM yyyy' on every surface (Head of UX & Design ruling 2026-12-14).
 *
 *   SC-SPN-01  A split_to_confirm feed row shows its title, message and a "Review on Positions"
 *              link to /Positions?split={position_id}
 *   SC-SPN-02  Following the feed link opens that position's split dialog on Positions
 *   SC-SPN-03  No link when the row's context carries no position_id (no dead link)
 *   SC-SPN-04  Preferences list "Split to Confirm" with its description; on by default here; toggling
 *              PATCHes only that type
 *   SC-SPN-05  ?split= on a pending split opens the dialog and drops the parameter; Escape returns
 *              focus to the row's "Split detected — confirm adjustment" button
 *   SC-SPN-06  ?split= on a split already confirmed acts as ?position= (row highlighted)
 *   SC-SPN-07  ?split= with an unknown id is ignored and the parameter is dropped
 *
 * The one-notice-per-split rule and the Telegram default are server-side
 * (tests/test_split_to_confirm_notice.py, tests/test_split_to_confirm_notice_postgres.py).
 *
 * Mock layer: page.route(). HashRouter: navigate with '/#/…'.
 */

'use strict';

const { test, expect } = require('./fixtures/api-status-guard');
const { makePosition, stubPositionsPage } = require('./fixtures/positions-table');

const API = 'http://localhost:8000';
const json = (body, status = 200) => ({ status, contentType: 'application/json', body: JSON.stringify(body) });

// GET /positions split_pending, shaped as split_service.split_preview() writes it.
const PENDING = {
  id: 'split-1', ratio: 2, ratio_label: '2:1', effective_date: '2026-12-14', source: 'yahoo',
  detected_at: '2026-12-14T22:30:00+00:00',
  shares_before: 10, shares_after: 20, shares_after_exact: 20, shares_after_is_whole: true,
  entry_before: 200, entry_after: 100, stop_before: 180, stop_after: 90,
  cost_before: 2000, cost_after: 2000,
};
const AAPL_PENDING = makePosition({
  id: 'pos-aapl', ticker: 'AAPL', market: 'US', entry_price: 200, current_price: 80, current_price_native: 104,
  current_trailing_stop: 138.46, current_trailing_stop_native: 180, stop_price: 138.46, stop_price_native: 180,
  initial_stop: 180, split_pending: PENDING, split_adjustments: [],
});
const AAPL_CONFIRMED = makePosition({
  id: 'pos-aapl', ticker: 'AAPL', market: 'US', split_pending: null,
  split_adjustments: [{ ...PENDING, confirmed_at: '2026-12-15T09:00:00+00:00' }],
});
const OTHER = makePosition({ id: 'pos-msft', ticker: 'MSFT', market: 'US', split_pending: null, split_adjustments: [] });

const NOTICE = {
  id: 'notif-split-1',
  alert_type: 'split_to_confirm',
  title: 'Split to confirm — AAPL',
  message: 'AAPL: a 2:1 split effective 14 Dec 2026 was detected. The stop is paused until the split is confirmed on Positions.',
  read: false,
  created_at: new Date(Date.now() - 60 * 60 * 1000).toISOString(),
  context: { position_id: 'pos-aapl', ticker: 'AAPL', ratio_label: '2:1', effective_date: '2026-12-14' },
};

async function mockFeed(page, notifications = [NOTICE]) {
  await page.route(new RegExp(`${API}/`), (route) => route.fulfill(json({ status: 'ok', data: [] })));
  await page.route(/\/notifications\?page=/, (route) =>
    route.fulfill(json({ status: 'ok', data: { notifications, has_more: false } })));
}

const dialog = (page) => page.getByTestId('split-confirm-dialog');
const hash = (page) => new URL(page.url()).hash;

test('SC-SPN-01: a split_to_confirm row shows its title, message and "Review on Positions" link', async ({ page }) => {
  await mockFeed(page);
  await page.goto('/#/notifications');
  await expect(page.getByText('Split to confirm — AAPL')).toBeVisible({ timeout: 10000 });
  await expect(page.getByText(
    'AAPL: a 2:1 split effective 14 Dec 2026 was detected. The stop is paused until the split is confirmed on Positions.'
  )).toBeVisible();
  const link = page.getByRole('link', { name: 'Review on Positions' });
  await expect(link).toHaveAttribute('href', '#/Positions?split=pos-aapl');
});

test('SC-SPN-02: the feed link opens that position\'s split dialog', async ({ page }) => {
  await mockFeed(page);
  await stubPositionsPage(page, [OTHER, AAPL_PENDING]);
  await page.goto('/#/notifications');
  await page.getByRole('link', { name: 'Review on Positions' }).click();
  await expect(dialog(page).getByRole('heading', { name: 'Confirm AAPL 2:1 split' })).toBeVisible({ timeout: 10000 });
  await expect.poll(() => hash(page)).toBe('#/Positions');
});

test('SC-SPN-03: no link when the context carries no position_id', async ({ page }) => {
  await mockFeed(page, [{ ...NOTICE, context: { ticker: 'AAPL' } }]);
  await page.goto('/#/notifications');
  await expect(page.getByText('Split to confirm — AAPL')).toBeVisible({ timeout: 10000 });
  await expect(page.getByRole('link', { name: 'Review on Positions' })).toHaveCount(0);
});

test('SC-SPN-04: Preferences list "Split to Confirm", on; toggling PATCHes only that type', async ({ page }) => {
  await page.route(new RegExp(`${API}/`), (route) => route.fulfill(json({ status: 'ok', data: [] })));
  const bodies = [];
  await page.route(/\/notifications\/preferences/, (route) => {
    if (route.request().method() === 'GET') {
      return route.fulfill(json({ status: 'ok', data: { preferences: [
        { alert_type: 'reflection_reminder', email_enabled: false },
        { alert_type: 'split_to_confirm', email_enabled: true },
      ] } }));
    }
    bodies.push(JSON.parse(route.request().postData() || '{}'));
    return route.fulfill(json({ status: 'ok', data: { preferences: [] } }));
  });
  await page.route(/\/alerts\/rules$/, (route) => route.fulfill(json({ status: 'ok', data: [] })));
  await page.goto('/#/notifications/preferences');
  const row = page.locator('div.px-6.py-5', { hasText: 'Split to Confirm' }).first();
  await expect(row).toBeVisible({ timeout: 10000 });
  await expect(row).toContainText('Notify when a stock split is detected on a held position and its stop is paused');
  const toggle = row.locator('button[role="switch"]').first();
  await expect(toggle).toHaveAttribute('aria-checked', 'true');
  await toggle.click();
  await expect.poll(() => bodies.length, { timeout: 5000 }).toBe(1);
  expect(bodies[0]).toEqual({ split_to_confirm: { email_enabled: false } });
});

test('SC-SPN-05: ?split= on a pending split opens the dialog; Escape returns focus to the row button', async ({ page }) => {
  await stubPositionsPage(page, [OTHER, AAPL_PENDING]);
  await page.goto('/#/Positions?split=pos-aapl');
  await expect(dialog(page).getByRole('heading', { name: 'Confirm AAPL 2:1 split' })).toBeVisible({ timeout: 10000 });
  await expect.poll(() => hash(page)).toBe('#/Positions');
  await page.keyboard.press('Escape');
  await expect(dialog(page)).toHaveCount(0);
  await expect(page.getByTestId('split-detected-AAPL')).toBeFocused();
});

test('SC-SPN-06: ?split= on a confirmed split highlights the row instead', async ({ page }) => {
  await stubPositionsPage(page, [OTHER, AAPL_CONFIRMED]);
  await page.goto('/#/Positions?split=pos-aapl');
  await expect(page.locator('[data-position-id="pos-aapl"][data-highlighted="true"]')).toHaveCount(1, { timeout: 10000 });
  await expect(dialog(page)).toHaveCount(0);
  await expect.poll(() => hash(page)).toBe('#/Positions');
});

test('SC-SPN-07: ?split= with an unknown id is ignored and dropped', async ({ page }) => {
  await stubPositionsPage(page, [OTHER, AAPL_PENDING]);
  await page.goto('/#/Positions?split=pos-gone');
  await expect(page.locator('[data-position-id="pos-aapl"]').first()).toBeVisible({ timeout: 10000 });
  await expect.poll(() => hash(page)).toBe('#/Positions');
  await expect(dialog(page)).toHaveCount(0);
  await expect(page.locator('[data-highlighted="true"]')).toHaveCount(0);
});
