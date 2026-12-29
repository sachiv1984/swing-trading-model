/**
 * Suite-wide API status guard (ST-24, EPIC-04, v9.13, BLG-QA-227).
 *
 * Every spec in tests/e2e/ takes `test` and `expect` from this module, not
 * from '@playwright/test' directly (tests/test_e2e_api_status_guard_applied.py
 * enforces that). This module re-exports all of '@playwright/test' and
 * extends `test` with an automatic fixture that fails the test when any
 * response from the app's own API origin is a 404 or 405.
 *
 * Why: the Daily Position Monitor called `PATCH /positions/{id}`, a route
 * that does not exist (BLG-FE-226). Mocks answered it, or nothing asserted
 * on it, so the suite stayed green. A 404/405 from the API now fails the
 * test that caused it, whether the response came from a page.route() mock
 * or a catch-all handler.
 *
 * Scope: responses on any page in the test's `context` whose origin is
 * API_ORIGIN. Pages opened from a separately created browser context
 * (browser.newContext()) are not covered.
 *
 * Intentional probes: a test that expects a 404/405 (for example "no trade
 * plan for this trade" is a 404 by contract) declares it with
 *
 *   test.use(allowApiErrors({ status: 404, method: 'GET', path: /^\/trades\/[^/]+\/plan$/ }));
 *
 * at file or describe level. allowApiErrors wraps the entries in an object
 * because Playwright reads an array passed to test.use() as a
 * [value, options] tuple, which would drop the second entry. `status` and
 * `path` are required; `path` is a
 * RegExp tested against the URL pathname, or an exact pathname string.
 * `method` is optional. Keep each entry as narrow as the probe it covers.
 *
 * ⌘K tip: Layout.js shows a first-visit "Press ⌘K" toast 1.2 s after load. It
 * can cover lower buttons, and axe reads it as half-faded text while it fades
 * in, so this fixture marks it as already seen for every test. A test about the
 * tip opts back in with test.use({ commandPaletteTip: true }) (ST-65, v9.21).
 *
 * Coverage log: with API_CALL_LOG=<file> set, every POST/PUT/PATCH/DELETE
 * request the app sends to API_ORIGIN is appended to <file> as a JSON line
 * ({ method, path, spec, title }), whether or not a mock answers it. This is
 * how the state-changing action inventory in
 * docs/testing/state_changing_action_coverage.md is regenerated. It is off by
 * default and never fails a test.
 *
 * Mock log: with API_MOCK_LOG=<file> set, every response a page.route() or
 * context.route() handler fulfils for API_ORIGIN is appended to <file> as a
 * JSON line ({ method, path, status, content_type, body, spec, title }), once per distinct
 * response, spec and worker. scripts/check_e2e_mock_schemas.py checks that log
 * against the response schemas in docs/reference/openapi.yaml. The body is
 * taken from the route.fulfill() call itself, not from the browser, so a page
 * that closes early cannot hide a mock. Off by default; never fails a test.
 */
const crypto = require('crypto');
const fs = require('fs');
const path = require('path');
const base = require('@playwright/test');

// Matches REACT_APP_API_URL in playwright.config.js's webServer env.
const API_ORIGIN = 'http://localhost:8000';
const GUARDED_STATUSES = new Set([404, 405]);
const STATE_CHANGING = new Set(['POST', 'PUT', 'PATCH', 'DELETE']);

function allowApiErrors(...entries) {
  return { allowedApiErrors: { entries } };
}

function isAllowed(allowList, status, method, pathname) {
  return allowList.entries.some((entry) =>
    entry.status === status &&
    (!entry.method || entry.method.toUpperCase() === method) &&
    (entry.path instanceof RegExp ? entry.path.test(pathname) : entry.path === pathname)
  );
}

const loggedMocks = new Set();

function logMock(request, options, testInfo) {
  const url = new URL(request.url());
  if (url.origin !== API_ORIGIN) return;
  const body = options.json !== undefined ? JSON.stringify(options.json) : String(options.body ?? '');
  const spec = path.basename(testInfo.file);
  const status = options.status ?? 200;
  const header = Object.entries(options.headers ?? {}).find(([name]) => name.toLowerCase() === 'content-type');
  const contentType = options.contentType ?? header?.[1] ?? '';
  const key = crypto.createHash('sha1')
    .update([request.method(), url.pathname, status, contentType, spec, body].join('\n')).digest('hex');
  if (loggedMocks.has(key)) return;
  loggedMocks.add(key);
  fs.appendFileSync(process.env.API_MOCK_LOG, JSON.stringify({
    method: request.method(), path: url.pathname, status, content_type: contentType, body, spec, title: testInfo.title,
  }) + '\n');
}

// Makes target.route() (a Page or BrowserContext) log what each handler
// fulfils. unroute() still accepts the handler the spec passed in.
function logFulfilledRoutes(target, testInfo) {
  const wrapped = new WeakMap();
  const route = target.route.bind(target);
  const unroute = target.unroute.bind(target);
  target.route = (url, handler, options) => {
    const logging = wrapped.get(handler) || ((r, request) => {
      const fulfill = r.fulfill.bind(r);
      r.fulfill = (fulfillOptions = {}) => {
        logMock(r.request(), fulfillOptions, testInfo);
        return fulfill(fulfillOptions);
      };
      return handler(r, request);
    });
    wrapped.set(handler, logging);
    return route(url, logging, options);
  };
  target.unroute = (url, handler) => unroute(url, handler && (wrapped.get(handler) || handler));
}

const test = base.test.extend({
  allowedApiErrors: [{ entries: [] }, { option: true }],
  commandPaletteTip: [false, { option: true }],

  apiStatusGuard: [
    async ({ context, allowedApiErrors, commandPaletteTip }, use, testInfo) => {
      if (!commandPaletteTip) {
        await context.addInitScript(() => {
          try { window.localStorage.setItem('command-palette-tooltip-seen', 'true'); } catch (e) { /* no storage on about:blank */ }
        });
      }
      const violations = [];
      const onRequest = (request) => {
        const url = new URL(request.url());
        if (url.origin !== API_ORIGIN || !STATE_CHANGING.has(request.method())) return;
        fs.appendFileSync(process.env.API_CALL_LOG, JSON.stringify({
          method: request.method(), path: url.pathname,
          spec: path.basename(testInfo.file), title: testInfo.title,
        }) + '\n');
      };
      const onResponse = (response) => {
        const status = response.status();
        const url = new URL(response.url());
        if (url.origin !== API_ORIGIN) return;
        const method = response.request().method();
        if (!GUARDED_STATUSES.has(status)) return;
        if (isAllowed(allowedApiErrors, status, method, url.pathname)) return;
        violations.push(`${status} ${method} ${url.pathname}`);
      };
      if (process.env.API_CALL_LOG) context.on('request', onRequest);
      if (process.env.API_MOCK_LOG) {
        logFulfilledRoutes(context, testInfo);
        context.on('page', (page) => logFulfilledRoutes(page, testInfo));
      }
      context.on('response', onResponse);
      await use(violations);
      context.off('response', onResponse);
      if (process.env.API_CALL_LOG) context.off('request', onRequest);
      if (violations.length) {
        throw new Error(
          `API status guard (ST-24): the app received ${violations.length} 404/405 response(s) ` +
          `from ${API_ORIGIN}:\n  ${violations.join('\n  ')}\n` +
          'Fix the call or the mock. If the status is an intentional probe, declare it with ' +
          "test.use(allowApiErrors(...)) — see tests/e2e/fixtures/api-status-guard.js."
        );
      }
    },
    { auto: true },
  ],
});

module.exports = { ...base, test, expect: base.expect, API_ORIGIN, allowApiErrors };
