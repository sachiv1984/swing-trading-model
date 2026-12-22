**Owner:** Director of Quality
**Class:** Class 2
**Status:** Canonical
**Version:** 1.6
**Last Updated:** 2026-12-22 (ST-32, EPIC-05, v9.20 — SC-GPL-01 released from quarantine, BLG-QA-231: the Positions deep link keeps the highlighted card in view, and the test asserts the 2000 ms highlight before the viewport wait); prior — 2026-12-17 (ST-06, EPIC-01, v9.20 — the WCAG 2.2 Daily Position Monitor overlay journey released from quarantine, BLG-QA-287: a detector artifact, fixed in wcag22-checks.js); prior — 2026-12-14 (ST-33, EPIC-05, v9.19 — SC-RF-08 released from quarantine, BLG-FE-339 fixed); prior history retained — see prior entries in version control
**Sprint Item:** ST-10 (BLG-QA-117, EPIC-10, v7.8)

---

# Flaky-Test Quarantine Process

## Purpose

No quarantine mechanism previously existed for intermittently-failing Playwright tests, so a flaky test could block unrelated PRs indefinitely with no tracked path to a fix. This document defines the quarantine tag/process (BLG-QA-117) and distinguishes it from the environment-conditional skips already used elsewhere in this suite.

## When to Quarantine

Quarantine a test when **all** of the following are true:
1. The test fails intermittently (not deterministically) — the same test, same code, same environment sometimes passes and sometimes fails.
2. The failure is confirmed unrelated to the change in the PR that triggered it (re-running the test in isolation, or on `main`, reproduces the same intermittent behaviour).
3. The flakiness blocks merge of unrelated work.

**Do not** use this mechanism for:
- Environment-conditional skips (e.g. `test.skip()` when a precondition element isn't present in a given environment — see `tests/e2e/keyboard-shortcuts.spec.js` for the existing pattern). Those are deterministic, not flaky, and are not in scope for this process.
- A test that fails deterministically due to a real regression — fix the regression or the test, don't quarantine.

## Quarantine Tag and Required Format

Use Playwright's built-in `test.fixme(condition, description)`, called as the **first line inside the test body** (so it always takes effect regardless of prior conditional logic), with a description in this exact format:

```javascript
test('SC-XYZ-01: some flaky scenario', async ({ page }) => {
  test.fixme(true, 'FLAKY-QUARANTINE: <one-line reason> — tracked in BLG-QA-<id>');
  // ... existing test body, left in place (not deleted) ...
});
```

**Required elements in the description string:**
- The literal prefix `FLAKY-QUARANTINE:` — makes quarantined tests grep-able (`grep -r "FLAKY-QUARANTINE:" tests/e2e/`) and distinguishes this from other uses of `test.fixme`/`test.skip` in the suite.
- A one-line reason (what's flaky, e.g. "timing-dependent assertion on animation completion").
- A tracked backlog reference (`BLG-QA-<id>`) — a quarantine with no filed follow-up item is not tracked, and per the enforcement rule below, is treated as a process violation.

**Why `test.fixme` over `test.skip`:** `test.fixme` semantically signals "this is expected to fail/is broken and needs a fix" (matching the flaky-test intent), while `test.skip` is already used in this suite for deterministic environment-conditional cases. Keeping the two conventions visually and semantically distinct avoids future confusion between "this legitimately can't run right now" and "this is flaky and needs investigation."

## Backlog Follow-Up (Required)

Every quarantine must have a corresponding backlog item filed via `/backlog-add` (owner: Director of Quality, or the domain owner of the flaky surface) before or in the same commit as the quarantine, tracking the investigation/fix. The backlog ID goes directly in the `test.fixme` description string (see format above) — this is the single source of truth linking the quarantine to its follow-up, rather than a separate registry that can drift out of sync.

## Review Cadence

Quarantined tests are not a permanent state. At each `groom backlog` pass (`claude/system/backlog_management_prompt.md`), the Director of Quality (or PMO Lead performing the grooming pass) should grep for `FLAKY-QUARANTINE:` across `tests/e2e/` and confirm each entry's referenced backlog item is still open and not stale-target. A quarantine whose backlog item has shipped should have its `test.fixme` line removed in the same PR that fixes the underlying flakiness.

## Enforcement

`tests/test_flaky_quarantine_format.py` (Python, run via the backend test suite for consistency with this repo's other lint-style tests — e.g. `test_lint_api_contract_headings.py`) scans `tests/e2e/*.js` for any `test.fixme(` call and asserts every one includes the `FLAKY-QUARANTINE:` prefix and a `BLG-QA-` (or other `BLG-*`) reference. This prevents an untracked quarantine (a `test.fixme` added without a follow-up item) from silently accumulating.

## Currently-Known Flaky Tests (at story implementation time)

None. A repo-wide scan for existing `test.skip(` usage (`tests/e2e/visual-snapshots.spec.js`, `tests/e2e/keyboard-shortcuts.spec.js`) found only deterministic, environment-conditional skips (missing precondition elements) — not flakiness — so none qualify for migration to this new mechanism. This process is defined and ready for the next flaky test that is identified; per the story's own AC ("applied to any currently-known flaky test, if one exists at implementation time"), there is none to apply it to today.

---

### Quarantined

| Test | Quarantined | Evidence | Tracking |
|------|-------------|----------|----------|
| None | | | |

### Released from quarantine

| Test | Quarantined | Released | Fix and evidence | Tracking |
|------|-------------|----------|------------------|----------|
| `tests/e2e/grace-panel-position-link.spec.js` SC-GPL-01 (`toBeInViewport` on the highlighted card) | 2026-10-29 (EPIC-04, v9.13) | 2026-12-22 (ST-32, EPIC-05, v9.20) | Reproduced locally on a pre-fix build: 1 of 20 runs (`--repeat-each=20 --workers=4 --retries=0`) failed with viewport ratio 0. Two causes. (1) App: `Positions.js` scrolled the card into view once, when the highlight was set; a later layout change above it (a row expanding, data arriving, the card remounting) could leave it off screen. While the 2000 ms highlight lasts, a `ResizeObserver` on the page now re-queries the card on each layout change and scrolls it back if it has left the viewport (`positions.md` v2.36 §Position Deep Link). (2) Test: once the scroll was reliably waited out, the final "only one card highlighted" check could run after the 2000 ms highlight had ended (2 and 3 failures in 20 on the first fixed build). The highlight assertions now run before the viewport wait. The `test.fixme` is removed. With both fixes, SC-GPL-01 passed 40 of 40 runs (2 × `--repeat-each=20 --workers=4 --retries=0`). With only the test fix, the pre-fix build also passed 40 of 40, since the failure rate was near 1 in 20. New SC-GPL-06 forces the cause instead: with the highlight held, it scrolls to the top and grows the page. It fails on the pre-fix build with the same viewport ratio 0 and passes with the fix. Any user scroll input (wheel, touch, key) ends the re-scrolling, so the page never pulls the user back; new SC-GPL-07 fails without that guard (the page was pulled to scrollY 1142) and passes with it. This incident stays recorded against `BLG-QA-75`'s gate condition (see the v9.13 entry). | BLG-QA-231 |
| `tests/e2e/wcag22-journeys.spec.js` Daily review: Daily Position Monitor overlay journey (both themes) | 2026-12-14 (EPIC-02, v9.19) | 2026-12-17 (ST-06, EPIC-01, v9.20) | Neither the open animation nor a real cover: a detector artifact. When a Radix modal opens it sets `body { pointer-events: none }` in an effect, and the dialog gets `pointer-events: auto` one render later; in between (~67 ms locally, measured; longer on CI) the dialog inherits `none`, `elementFromPoint` skips it and lands on the overlay painted beneath it, so `focusStop` read the overlay as a cover. Forcing that state reproduces the CI strings exactly (the row and Close "covered by div"). `focusStop` in `fixtures/wcag22-checks.js` now hit-tests the focused element with pointer-events forced on (and restores it), for every overlay; a new negative control covers the inherited-none dialog (no finding) and a real fixed banner over it (still found). The `test.fixme` is removed; the journey passed 20 of 20 local runs per theme before the fix (it never reproduced locally, even at 8× CPU throttling) and 20 of 20 per theme after (`--repeat-each=20 --retries=0`). | BLG-QA-287 |
| `tests/e2e/rules-filter.spec.js` SC-RF-08 (stored rules option restored on a later visit) | 2026-12-11 (EPIC-02, v9.19) | 2026-12-14 (ST-33, EPIC-05, v9.19) | The restore race is fixed in `TradeHistory.js`: the stored option is held in state from the first render until the URL carries it (re-applied while it does not), so the arrival save no longer writes All over it, and every URL update starts from the live URL rather than the params of the render it was made in. The `test.fixme` is removed; the test now waits for the stored envelope before leaving. SC-RF-08 and the new SC-RF-09 and SC-RF-10 passed 20 of 20 local runs each (`--repeat-each=20 --retries=0`); SC-RF-09 fails on the pre-fix build and SC-RF-10 on the first fix (render-time params). | BLG-FE-339 |

## Related: Skip/Only Lint (ST-15, BLG-QA-174, EPIC-04, v9.7)

A distinct, narrower CI check — `scripts/check_playwright_skip_only.py`, wired as `.github/workflows/playwright-skip-only-check.yml` — flags a merged spec left with a **declaration-time** `test.only(...)`, `test.describe.only(...)`, `test.describe.skip(...)`, or `test.skip('title', ...)`. These silently narrow a CI run to one test/suite or disable it entirely, which is a different failure mode from flakiness (the test never runs at all, rather than running unreliably). It does **not** flag the runtime-conditional `test.skip()` / `test.skip(condition, reason)` pattern already used in this suite (`tests/e2e/keyboard-shortcuts.spec.js`, `tests/e2e/visual-snapshots.spec.js`) — that remains the correct, deterministic environment-conditional pattern this document's own "When to Quarantine" section distinguishes from flakiness.

**Exception mechanism:** a same-line trailing comment `// ALLOW-SKIP-ONLY: <reason> — tracked in BLG-QA-<id>` suppresses the flag for a genuinely deliberate, reviewed case — mirroring this document's own `FLAKY-QUARANTINE:`/backlog-reference convention above. An exception comment with no `BLG-*` reference is itself flagged as a violation (an untracked exception is not an exception).

## Acceptance

- Accepted by: Director of Quality
- Date: 2026-07-26
