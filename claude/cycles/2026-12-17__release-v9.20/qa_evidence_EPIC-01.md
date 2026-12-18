Owner: Director of Quality
Class: Planning Document (Class 4)
Status: Active
Last Updated: 2026-12-18 (merge recorded: PR #2403, `010de826`); prior — 2026-12-18 (DoQ sign-off and PO acceptance recorded on the user's direction); prior — 2026-12-18 (pre-acceptance review recorded: SC-TP-04 link-focus fix, BLG-FE-359 filed); prior history retained — see prior entries in version control

# QA Evidence — EPIC-01 Accessibility and Phone Layout Fixes

**EPIC:** EPIC-01 — Accessibility and Phone Layout Fixes
**Cycle:** 2026-12-17__release-v9.20
**Sprint goal:** Fix the WCAG 2.2 Level A and reflow failures the v9.19 journey checks found, end the Daily Position Monitor journey quarantine, separate the Trade Reflections no-match state, and assert the button colours v9.13 left untested.
**Test scenarios used:** `tests/e2e/keyboard-sortable-headers.spec.js`, `tests/e2e/trade-history-row-toggle-keyboard.spec.js`, `tests/e2e/chart-text-alternatives.spec.js`, `tests/e2e/phone-reflow.spec.js`, `tests/e2e/form-error-summary.spec.js`, `tests/e2e/wcag22-journeys.spec.js`, `tests/e2e/journal.spec.js`, `tests/e2e/coloured-button-fills.spec.js` (the EPIC's `test_scenarios`)
**Branch:** `exec/2026-12-17__release-v9.20/EPIC-01`

## Evidence Table

| ST Item | Spec Reference | What was built | Acceptance criteria | Result | Deviations |
|---------|----------------|----------------|---------------------|--------|------------|
| ST-01 | `docs/specs/frontend/pages/trade_history.md` v1.25 §Keyboard Sorting and Row Expansion; `screener_results.md`, `performance.md` §Keyboard Sorting; keyboard-and-reflow decision record §2 | Shared `SortableHeader`: a `<button>` in each sortable `<th>` with the focus ring and sort icon, `aria-sort` on the active column; Trade History keeps one sorted column (Product Owner ruling 2026-12-17). Commit `ddef9316`. | AC 1 Tab focus, Enter and Space sort each listed header (27 headers in 4 tables) — SC-KSH-01..05. AC 2 `aria-sort` ascending/descending on the active column — SC-KSH-01..05. AC 3 no 2.1.1 finding with the KNOWN entries removed — `wcag22-journeys.spec.js`. | Pass | None |
| ST-02 | `trade_history.md` v1.26 §Keyboard Sorting and Row Expansion | Chevron is a `<button aria-expanded aria-controls>` named "Show trade journal for {TICKER}, exited {date}" (Product Owner ruling 2026-12-17); the row click still works for the mouse; KNOWN row entries removed. Commit `b8a16dec`. | AC 1 Tab reaches each toggle; Enter and Space expand and collapse; `aria-expanded` follows — SC-THK-01..03; journeys report no 2.1.1 finding for the rows. | Pass | None |
| ST-03 | `design_system.md` v1.38 §Accessibility "Chart text alternatives" (approved 2026-12-17); addendum §ST-03 | Every Recharts chart has `title` and a generated one-sentence `desc` (`src/lib/chartSummary.js`, 23 unit tests) and a shared "Show data" table (`ChartDataToggle`); 1.1.1 KNOWN entries removed. Commits `706d991a`, `994e5fa1` (CI-regenerated Performance analytics baselines). | AC 1 `chartsWithoutTextAlternative` reports none on every chart page — SC-CTA-01..07 and the journeys with the 1.1.1 entries removed. AC 2 the rule is in `design_system.md` §Accessibility with its approval date (v1.38). | Pass | BLG-SPEC-246 (P3, found in-story: `strategy_benchmark.md` §5.2 specifies a chart that was never built; spec line corrected) |
| ST-04 | keyboard-and-reflow decision record; `tests/e2e/phone-reflow.spec.js` | Signals card and the two Performance rows wrap below `sm`; the Signal card header wraps at 320 px (the CI-font case found by run 50111286398). Commits `7b2bd868`, `706d991a`. | AC 1 SC-PHR-01 passes for Signals and Performance at 320 × 640 with no `test.fail()` marker (`KNOWN_FAILURES` entries removed). AC 2 desktop layout unchanged — the Signals and Performance specs and visual baselines pass (only the ST-03 Show data buttons changed a baseline). | Pass | None |
| ST-05 | `design_system.md` v1.39 §Error Messages; `exit_modal.md` v1.3; `position_form.md` v1.17; `trade_plan.md` v1.36; form-errors decision record §2–3 | Shared `ErrorSummary` / `FieldError` / `fieldErrorProps`; the Exit dialog, Trade Plan (and its abandon dialog) and Trade Entry use inline messages with `aria-invalid` and `aria-describedby`, an error summary that takes focus, an enabled submit, and in-form save failures. Trade Plan no longer reads a refused save as saved. Trade Entry's 400 shows the server reason (Head of UX & Design ruling 2026-12-17). Commit `a99676bf`. | AC 1 each form meets §Error Messages 1–4: blocked submit shows the summary, focus moves to it, each link focuses its field, the field has `aria-invalid="true"` — SC-FES-01..06 (Exit dialog 01–03, Trade Entry 04–05, Trade Plan 06), SC-TP-04 (link focus asserted since the 2026-12-18 review), SC-TEPC-04; journeys 3.3.1 pass with the SUBMIT_DISABLED KNOWN entries removed. AC 2 §Error Messages 5 no longer lists the three forms; BLG-FE-342 names only the nine still listed — code review of `design_system.md` v1.39 and `backlog.md` (wording-only, FI-P3-02). | Pass | None (BLG-FE-359, P3: the exit-date and note rules `exit_modal.md` lists but nothing enforces, pre-existing, found at review) |
| ST-06 | `docs/testing/flaky_test_quarantine_process.md`; BLG-QA-287 | Cause found and recorded: neither animation nor a real cover. For a frame after a Radix modal opens, the dialog inherits `pointer-events: none` from the body, so `elementFromPoint` hit the overlay beneath it; `focusStop` read that as a cover. `focusStop` now hit-tests the focused element with pointer-events forced on, for every overlay, with a two-way negative control. Quarantine removed; row moved to Released. Commit `884f7c58`. | AC 1 20 consecutive local runs per theme (`--repeat-each=20 --retries=0`): 40/40 passed. AC 2 cause recorded in BLG-QA-287 Notes (a third cause, a detector artifact; neither of the two the item named). AC 3 no `FLAKY-QUARANTINE` marker remains for this journey. | Pass | None |
| ST-07 | `journal.md` v1.1; `reflections.md` §3; addendum §ST-07 (verify-only) | No build: `ReflectionsSection.js` already shows "No closed trades match {TICKER}." with Clear filter (v9.17 ST-05). Verified and evidence recorded. Commit `acf8bb57` (state only). | AC 1 with ≥1 closed trade and a non-matching search the page shows a no-match message — SC-JNL-07; SC-JNL-07b asserts the no-trades text. | Pass | None |
| ST-08 | v9.13 ST-25 colour record; `tests/e2e/coloured-button-fills.spec.js` | Assertions added for the seven rose-600 confirm-button hovers (`rgb(190, 18, 60)`), the deposit and withdraw fills, hovers and white text, and Refresh Health's white text in dark theme; scoped axe colour-contrast at rest and hovered. Commit `acf8bb57`. | AC 1 each listed state has a passing Playwright assertion in CI — SC-CBF-05a–g, SC-CBF-06, SC-CBF-07. AC 2 no `color-contrast` violation on those buttons in either theme — the same scenarios' scoped axe scans. | Pass | None |

**QA test coverage:**
- Scenarios run: SC-KSH-01..05, SC-THK-01..03, SC-CTA-01..07, SC-PHR-01, SC-FES-01..06, SC-JNL-07/07b, SC-CBF-05a–g/06/07, every `wcag22-journeys.spec.js` journey (44, including the formerly quarantined Daily Position Monitor journey and the new detector negative control), and `src/lib/chartSummary.test.js` (23).
- Regression areas checked: chart pages (Performance analytics, Risk dashboard, AI usage costs, Strategy vs backtest: 265 local passes, 3 unrelated first-visit-toast axe flakes that passed in CI); Trade Entry, Trade Plan, Exit dialog, Daily Monitor exit queue, pre-entry checks, cash management (223 + 18 local passes after the review fix); phone reflow at 320 px (24); visual regression baselines (Performance analytics regenerated on the CI runner).
- Known deviations: None found — all stories' deviation checks completed with nothing to file. BLG-SPEC-246 (P3) is an incidental spec finding, not a deviation.

**CI evidence (real GitHub Actions runs):**
- `a99676bf` (ST-01 to ST-05, ST-07, ST-08 code): all 11 workflows success, including Playwright E2E 50133796370, Smoke 50133796369, Frontend Unit Tests 50133796390, Lighthouse 50133796452.
- `884f7c58` (ST-06, branch head): all 8 workflows success, including Playwright E2E 50139408963 with the Daily Position Monitor journey unquarantined in both themes.
- Earlier failures and their fixes: Playwright on `7b2bd868` and `acf8bb57` failed SC-PHR-01 Signals at 320 px (the Entered badge ended at 324 px with CI fonts); fixed in `706d991a`. Playwright on `706d991a` failed the two Performance analytics pixel baselines (the intended Show data buttons); regenerated by `update-visual-snapshots.yml` run 50128361933 and committed in `994e5fa1`, which also fixed that workflow's push step. Both fixes are covered by the `a99676bf` run above.
- Focus and interaction-timing ACs (environment-parity sub-clause): ST-01 and ST-02 keyboard focus were observed passing in CI run 50106389359 (`b8a16dec`); ST-05 summary focus and link focus in run 50133796370 (`a99676bf`); ST-06 overlay focus walk in run 50139408963 (`884f7c58`).

**Decisions and rulings recorded in this EPIC:**
- ST-01: Product Owner, 2026-12-17 — Trade History keeps one sorted column (`trade_history.md` v1.25).
- ST-02: Product Owner, 2026-12-17 — toggle name "Show trade journal for {TICKER}, exited {date}" (`trade_history.md` v1.26).
- ST-05: Head of UX & Design, 2026-12-17 — a Trade Entry save refused with a 400 shows the server's reason under "The position was not added."; other failures show "The position was not added. Try again in a moment." (`position_form.md` v1.17 §Error Banner).

**Flaky-test disposition:** the Daily Position Monitor journey (BLG-QA-287) is released from quarantine with its cause fixed (see ST-06). No test in this EPIC was newly quarantined.

**Pre-acceptance review (2026-12-18, agent-mediated Director of Quality and Product Owner, user-requested):**
- `/code-review high` over `main...HEAD`: no important findings.
- AC walk: ST-05 AC 1 requires each summary link to focus its field for every form; SC-TP-04 (Trade Plan) did not click the link. Fixed in-branch: the assertion was added and passes locally.
- Quantifier check, ST-03 "every rendered chart": 10 files import Recharts today (the addendum's 18 predates later moves); all 10 pass `title` and `desc`. `HeatGauge` draws a hand-made SVG gauge that the detector does not scan; its value, label and amount are SVG text, so a screen reader reads them (not a 1.1.1 failure).
- Filed BLG-FE-359 (P3): an exit can be dated before its entry date and the 500-character note limit is not enforced; both are in `exit_modal.md` but pre-date this EPIC.

---

## DoQ Sign-Off

- [x] All acceptance criteria verified against canonical spec
- [x] No unresolved P0 or P1 deviations
- [x] Regression areas checked
- [x] For any frontend component making direct URL construction (not via api.* wrapper): confirm the URL-base variable is exposed on the imported object — N/A: no new direct URL construction (ST-05's Trade Plan and Trade Entry use the existing `apiFetch` and `base44` clients)
- [x] **Strategy values checked:** ST-05 — the Exit dialog and Trade Entry validation messages only; no stop, ATR, exit or sizing value or formula changed. The "stop works out at 0 or below" message reads the existing ATR preview's `stopInvalid` result (initial stop per `strategy_rules.md` §5, unchanged). No other story touches that logic.
- Signed off by: Sprint Execution Engine (agent-mediated, Director of Quality role — §5.3)
- Date: 2026-12-18
- Comments: Recorded on the user's explicit direction in session ("give DOQ and PO acceptance", 2026-12-18), after the user-requested pre-acceptance review (verdict: Approved with Comments). Final CI at branch head `5b2791fc`: all 8 workflows success, Playwright E2E 50253873180. Playwright coverage per AC is listed in the Evidence Table. No observable AC relies on code review alone except ST-05 AC 2 (wording-only spec and backlog text, FI-P3-02).

---

## Merge Gate Confirmations

- QA sign-off (Director of Quality): given by the user in session, 2026-12-18, recorded agent-mediated (§5.3) in the DoQ Sign-Off block above.
- Product Owner acceptance: given by the user in session, 2026-12-18 ("give DOQ and PO acceptance"), after the pre-acceptance review (Approved with Comments; BLG-FE-359 P3 filed, accepted as a follow-up).
- Merge: PR #2403 merged by the user (holder of the Director of Quality and Product Owner roles), 2026-12-18T08:23:56Z, merge commit `010de826`.
- P1/P2 found defects filed during this EPIC: none
