Owner: Director of Quality
Class: Planning Document (Class 4)
Status: Active
Last Updated: 2026-12-11

# QA Evidence — EPIC-01: Clarity

**EPIC:** EPIC-01 — Site Structure & Usability Phase 4, Stage 3: Clarity (build-and-ship)
**Cycle:** 2026-12-10__release-v9.19
**Sprint goal:** Ship Site Structure & Usability Phase 4 stages 3–4 (one product name with an in-app "How this works" view and data note, plain-language copy and an error-message standard, WCAG 2.2 AA fixes and checks, a route-split bundle within the performance budget, and a price/FX split of US trade P&L), and fix the v9.18 debrief, chat and trade-data defects so AI output and trade history are correct.
**Test scenarios used:** `tests/e2e/help-page.spec.js`, `tests/e2e/browser-tab-title.spec.js`, `tests/e2e/page-labels-single-source.spec.js`, `tests/test_product_name.py`, `tests/e2e/epic02-v62-ai-briefing-chat.spec.js`, `tests/e2e/ticker-universe.spec.js`, `src/uiCopyRuleReferences.test.js`, `tests/test_ui_rule_references_backend.py`, `tests/e2e/plain-language-copy.spec.js`, `src/lib/regime.test.js`, `tests/e2e/dashboard-heading-outline.spec.js`, `tests/e2e/focus-ring-and-reduced-motion.spec.js`, `src/lib/focusRing.test.js`, `src/lib/usePrefersReducedMotion.test.js`, `tests/e2e/primary-button-solid.spec.js`, `tests/e2e/tabular-numerals.spec.js`, `tests/e2e/accessibility-axe-scan.spec.js`, `tests/e2e/wcag22-journeys.spec.js`, `docs/qa/wcag22_manual_pass_v9.19.md`

| ST Item | Spec Reference | What was built | Acceptance criteria | Result | Deviations |
|---------|----------------|----------------|---------------------|--------|------------|
| ST-01 | `help.md` §3 Layout; `navigation.md` §How This Works Route, §Browser Tab Title; `glossary.md` §UI Labels | One product name across UI, tab title, `index.html` and PDF export; "How this works" view defining R, ATR, grace period, regime and heat, linked from the sidebar. Commit `80c24329` (+ `e70ba7c6` tracked `build/404.html` sync). | AC 1 one name everywhere: `test_product_name.py`, SC-BTT, page-labels spec. AC 2 view + sidebar link: help-page.spec. | Pass | None |
| ST-02 | `navigation.md` §Sidebar Footer and Height | Dead "Docs" link replaced by the "How this works" link. Commit `80c24329`. | Sidebar has no `#` link: help-page.spec. | Pass | None |
| ST-03 | `help.md` §3.4; `dashboard.md` §Advisory Label; `positions.md` §Ask the AI Widget; `ticker_universe.md` §7 | Data-flow note and AI disclaimer; chat title and deactivate confirmation wording (question wording, ruling 2026-12-10). Commit `ce5bc56c`; at the EPIC-01 PR review the data table gained Alpaca (`help.md` v0.2, SC-HW-08, `ebdd4ba3`; ruling 2026-12-11). | AC 1 disclaimer + data note text; AC 2 chat title + deactivate wording: help-page, epic02-v62 (SC-AB-06), ticker-universe specs. | Pass | None |
| ST-04 | `glossary.md` §Strategy-rule references; page specs and contracts bumped in the commit | Rule recorded (plain words in visible text; § only in tooltips); sweep of frontend and backend user-visible messages. Commit `6c079c9a`. | AC 1 decision dated in `glossary.md` v1.8. AC 2 no § outside allowed places: `uiCopyRuleReferences.test.js` (AST guard, bad samples) + `test_ui_rule_references_backend.py`; exit-reason values unchanged (unit check). | Pass | None |
| ST-05 | plain-language-copy record §3 rows 1–11; `trade_plan.md` §Regime at Entry Display | 11 copy changes; Regime at Entry label via `regimeLabel()`. Commit `c69c4f7e`. | No old string renders: SC-PLC-01..06 + gate/report/benchmark/export specs (absence checks); regime label: SC-TP-03..03d, `regime.test.js`. | Pass with notes | Row 10 placed on the Research landing page by ruling (2026-12-10); `unknown` → "Unknown" by ruling. Incidental: BLG-FE-343 (pre-existing edit-mode regime fill). |
| ST-06 | `design_system.md` §Error Messages | Error-message standard, approved option (a) by Head of UX & Design 2026-12-10 (`ESC-EXEC-20261210-01`, resolved); 12 non-conforming forms listed. Commit `c047de7a`. | Section with dated approval and the forms list: document inspection. | Pass | Incidental: BLG-FE-342 (bring the 12 forms into line). |
| ST-07 | `dashboard.md` §Heading Outline | Dashboard h1 → h2 → h3 (DashboardCard `headingLevel`; top-level cards h2 by ruling). Commit `4daf0afc`. | Outline with every visible title: SC-DHO-01..04; visual baselines unchanged (local visual run 4/4). | Pass | None |
| ST-08 | `design_system.md` §Hover & Focus States; polish-and-motion record §2–§3 | `FOCUS_RING` on the 16 controls (+ 7 one-off cyan rings, help links); `MotionConfig` with live reduced-motion hook; heatmap and chevrons stop under reduced motion. Commit `1fc07fb9`. | AC 1 ring on keyboard focus per control: SC-FRM-01..08 (class + 4 px box-shadow). AC 2 no page entrance or heatmap hover under reduced motion: SC-FRM-09/10 with 09b/10b controls (a build without the fix fails SC-FRM-09). | Pass with notes | Incidental: BLG-FE-344 (`components/ui` enter/exit animations, outside record §3). Graded Pass with notes for consistency with ST-09/ST-10 (DoQ review, 2026-12-11). EPIC-01 PR review: the Help body links and the data-note link now carry `FOCUS_RING` too. |
| ST-09 | `design_system.md` §Buttons; polish-and-motion record §5 | 28 primary buttons + EmptyStateAction on the default variant; 4 toggles and the active nav link on a neutral selected state. Commit `609caf66`. | AC 1 no gradient button strings: JSX scan 0, now permanent as `src/uiNoGradientButtons.test.js` (finds all 33 on `main`; added at the EPIC-01 PR review) + SC-PBT-01 (computed background on every button/link, 9 pages × 2 themes). AC 2 baselines: regenerated on CI, `8808f58a` (run 48750832273). Only the two Positions images changed: the TradePlan, Settings and Performance Analytics baselines stayed within the 2% `maxDiffPixelRatio`, so `--update-snapshots` left them as they were (the visual job is advisory). AC 3 contrast: accessibility-axe-scan (Export exclusion removed), SC-PBT-02. | Pass with notes | Scope 33 strings vs 23 counted, ruled in scope with the selected-state treatment (2026-12-11). |
| ST-10 | `design_system.md` §Typography; polish-and-motion record §6 | `tabular-nums` on `body`. Commit `36cb3268`. | One cell each on Positions, Dashboard, Performance, Trade History: SC-TAB-01..04; app-wide SC-TAB-05. Baselines `8808f58a`. | Pass with notes | Record §6 "not on prose/headings" amended by ruling 2026-12-11 (app-wide), recorded in `design_system.md` v1.33. Incidental: BLG-OPS-225 (baseline workflow message). |
| ST-11 | `design_system.md` §Accessibility | `runAxeScan` on the WCAG 2.2 AA tag set (+ best-practice); each scan asserts its tag set and that `target-size` ran. Commit `2adabc42`. | Tag set asserted; Exit dialog, Daily Monitor, heatmap detail and Screener popover scanned in both themes: accessibility-axe-scan 100/100 locally. No new findings. | Pass with notes | best-practice kept in the tag list (keeps heading-order/region rules); the AC's tag set is fully included. |
| ST-12 | `docs/qa/wcag22_manual_pass_v9.19.md` v1.1 | Automated WCAG 2.2 journey checks (ruling 2026-12-11: automate, keep a short screen-reader listen-through): `tests/e2e/wcag22-journeys.spec.js` with detectors in `fixtures/wcag22-checks.js`, 4 journeys × both themes × 1280/320 px, overlays by keyboard, forms, negative controls; dated per-criterion record. | Dated record with pass/fail per criterion per journey: the record (2026-12-11). Every failure has a backlog item: BLG-FE-342 and BLG-FE-345 to BLG-FE-353, each named per element in the spec's KNOWN baseline (stale entries fail). | Pass_with_deviation | Reclassified delegated_qa → autonomous by ruling (2026-12-11). Narrowed scope: the story's screen-reader walk became a 20–30 minute listen-through, not yet run; tracked as BLG-QA-285 (DoQ review, 2026-12-11). Journey 4's 3.3.1/3.3.3 cells are inferred from the forms list, not exercised, and marked so in the record. BLG-FE-349 fixed in-branch at the PR review (PO ruling). |

**AC coverage:** every AC in `stage4_backlog_slice.md#ST-01..ST-12` appears in a row above.

**Frontend testing gate (CLAUDE.md §2, LL-v3.1-EX-01):** every observable AC in ST-01..ST-11 has Playwright coverage. CI (Playwright E2E Acceptance Tests): ST-01..ST-03 and ST-07 run 48601295586 on `4daf0afc` (ST-01/02/03 code included; the earlier failures at `80c24329` SC-HW-05, fixed `ce5bc56c`, and `ce5bc56c` SC-RF-08, pre-existing BLG-FE-339, are superseded); ST-04 run 48614786767 on `6c079c9a`; ST-05 run 48630628341 on `c69c4f7e`; ST-08 run 48742345481 on `1fc07fb9`; ST-09 run 48747313514 on `609caf66`; ST-10: all workflows green on `36cb3268` (baseline workflow re-run 48750832273 after the `e70ba7c6` fix); ST-11: Playwright run 48751599531 on `2adabc42`, green after re-running one shard that failed on SC-RF-08 (known intermittent, BLG-FE-339, outside this diff). ST-12: `wcag22-journeys.spec.js`, Playwright E2E run 48770069386 (all 8 shards) on `d8bb6ed9` green, with Critical-Path Smoke 48770069766 (the first run on `3680224a` failed on 320 px findings seen only with the CI fonts; baselined in `d8bb6ed9`); its screen-reader listen-through is a human step, tracked as BLG-QA-285. PR-review fixes (`ebdd4ba3`, ST-01/03/08/09/10/12): all 11 workflows green, Playwright E2E 48789019724 and Critical-Path Smoke 48789019712.

**QA test coverage:**
- Scenarios run: the files listed under Test scenarios used; local runs per story recorded in each story's `execution_state.json` notes.
- Regression areas checked: Dashboard, Positions, Trade Plan, Trade Entry, Trade History, Performance (analytics, reports, strategy vs backtest), Signals, Screener, Watchlist, Notification Preferences, Journal, System Status, Research, the app shell (sidebar, help links), all routed pages under axe in both themes.
- Known deviations: ST-12 Pass_with_deviation — the screen-reader listen-through is outstanding (BLG-QA-285). **Update 2026-12-17:** the listen-through was run by the user with Windows Narrator on staging (`docs/qa/wcag22_manual_pass_v9.19.md` v1.3): Daily review, Exit and Signal to entry pass; Weekly review fails only on chart announcements, the expected BLG-FE-350 failure. BLG-QA-285 complete. No other story has a deviation. Rulings and incidental backlog items are noted per row.

**Rulings recorded during the EPIC (the user, holding the named role, in session):** ST-03 question wording (2026-12-10); ST-06 option (a), Head of UX & Design (2026-12-10); ST-07 top-level cards h2 (2026-12-10); ST-05 `unknown` label and Research landing placement (2026-12-10); ST-09 neutral selected state (2026-12-11); ST-10 app-wide tabular numerals (2026-12-11); ST-12 automate the WCAG 2.2 pass with a short screen-reader listen-through, QA & Testing Owner / Head of UX & Design (2026-12-11). BLG-FE-343 filed by user choice (2026-12-10).

---

## Standard Sign-Off Block

- [x] All acceptance criteria verified against canonical spec
- [x] No unresolved P0 or P1 deviations
- [x] Regression areas checked
- [x] For any frontend component making direct URL construction (not via api.* wrapper): confirm the URL-base variable is exposed on the imported object — no new direct URL construction in this EPIC
- [x] **Strategy values checked:** ST-04 replaces visible § references with plain words and keeps `ATR_PERIOD_DAYS` and the stop multipliers as read from their constants (`strategy_rules.md` §6–§7 wording only, no value change); ST-05 shows the stored regime label (§5 regime, display only). No story changes a stop, grace, ATR, exit or sizing value or formula.
- Signed off by: Director of Quality (the user, in session)
- Date: 2026-12-11
- Comments: ⚠️ Approved with Comments after re-review at `6289c57b` (first review ❌ Changes Requested; both P2s and 11 of 12 P3s resolved in `ebdd4ba3`/`6289c57b`/`2e16cdc1`). Accepted open comment: no E2E test flips reduced motion mid-session (the hook's unit test covers it). ST-12 is Pass_with_deviation: the screen-reader listen-through is BLG-QA-285, to be done before v9.19 close or carried by delivery verification as a delegated item. Product Owner review: ⚠️ Approved with Comments.

---

## Merge Gate Confirmations

- **QA sign-off:** Director of Quality (the user, in session), 2026-12-11 — Standard Sign-Off Block above.
- **Product Owner acceptance:** Product Owner (the user, in session), 2026-12-11, PR #2360 — accepted as reviewed (⚠️ Approved with Comments; both conditions met: BLG-QA-285 filed, QA sign-off recorded).
- **Merge:** PR #2360 merged by the user (holder of the Director of Quality and Product Owner roles), 2026-12-11T14:38:50Z, merge commit `132ec7a1`.

**P1/P2 found defects filed during this EPIC (LL-v9.16-P3-05):** no P1.

| Item | Priority | PO acceptance | DoQ acceptance | Rationale |
|---|---|---|---|---|
| BLG-FE-345 sortable headers keyboard | P2, v9.20 | Accepted 2026-12-11 | Accepted 2026-12-11 | Pre-existing 2.1.1 failure exposed by ST-12; not a regression from this branch |
| BLG-FE-350 chart text alternatives | P2, v9.20 | Accepted 2026-12-11 | Accepted 2026-12-11 | Pre-existing 1.1.1 failure exposed by ST-12 |
| BLG-FE-351 Trade History row expand by keyboard | P2, v9.20 | Accepted 2026-12-11 | Accepted 2026-12-11 | Pre-existing 2.1.1 failure exposed by ST-12 |
| BLG-FE-342 core forms (Exit, Trade Plan, Trade Entry) | P2, v9.20 | Accepted 2026-12-11 (raised by PO) | Accepted 2026-12-11 | Existing behaviour now non-conforming with the ST-06 standard; whole-app fix is L effort |
| BLG-FE-349 gain in the loss colour | P2 | Fixed in-branch (`ebdd4ba3`) | Fixed | — |
