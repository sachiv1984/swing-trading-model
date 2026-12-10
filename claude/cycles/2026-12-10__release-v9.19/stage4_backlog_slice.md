Owner: Head of Specs Team
Class: Planning Document (Class 4)
Status: Active
Last Updated: 2026-12-10
Cycle: 2026-12-10__release-v9.19
Release: v9.19

# Backlog Slice — v9.19

<!-- release-plan-marker: RP:v9.19:2026-12-10__release-v9.19 -->

42 stories across 6 EPICs, 27.95 estimated days. The acceptance criteria below are the source of truth for Sprint Planning and Execution. Scope is sized to the top of the confirmed ~24–28 day capacity band, per the explicit user instruction "use full capacity" (2026-12-10).

**Ready pool:** 271 items, 125.30 days (after the STEP 4 calibration raises, applied to the whole pool before selection). `BLG-SEC-48` (Phase 4's conditional access remedy, provisional v9.20) is held outside the pool by §1.4c step 0.

**Selection method** (`release_planning_prompt.md` §1.4c, v2.75):
0. **Programme-phase hold (step 0):** `BLG-SEC-48` (P2, 1.5d), in the Phase 4 programme plan's access-remedy row at provisional v9.20, is held. Nothing else is held.
1. No ready P1 item (`BLG-FEAT-73` is not ready). The ready P2 items in ascending ID order: `BLG-AI-35`, `BLG-BE-24`, `BLG-BE-226`, `BLG-BE-228`, `BLG-BE-231`, `BLG-FE-328`, `BLG-FE-339`, `BLG-GOV-430`, `BLG-GOV-431`, `BLG-OPS-41`, `BLG-OPS-223`, `BLG-QA-281` and `BLG-SEC-49`. `BLG-BE-24` and `BLG-OPS-41` became ready when this run cleared their lapsed gates. `BLG-TECH-21` stays deferred (standing override); `BLG-GOV-421` is excluded (its remainder is a check on the next `claude/system/` PR, not sprint work).
2. Step 1a, deferred lessons-learnt patch items targeted at v9.19: `BLG-GOV-432` (`LL-v9.18-P3-01`), `BLG-GOV-433` (`LL-v9.18-Release-03`) and `BLG-QA-279` (`LL-v9.18-P3-03`). (`BLG-GOV-430`, `LL-v9.18-P3-02`, is already seated by step 1.)
3. Step 1b, current programme phase tier: all 20 P3 items in Phase 4 stages 3 (Clarity) and 4 (Speed and polish), provisional v9.19.
4. Override: `BLG-OPS-224` (P3), named in v9.18's Carry-Forward #1 for v9.19 (see `run_manifest.md`).
5. A category-balanced, oldest-first round-robin over P3/P4, run until 0.05 days were left: `BLG-TECH-24`, `BLG-QA-229`, `BLG-OPS-201`, `BLG-SPEC-205`, `BLG-GOV-389`.

**Where an item's own AC is stale, untestable, met elsewhere or names a cleared gate, the AC below restates it.** Each change from the source backlog item is marked *(restated)* with the reason. Scope bullets and ACs are copied from the source item; the source item stays authoritative for Problem text. **Planning estimate** is the figure used for capacity (calibrated where noted); **Effort** is the source item's field, unchanged.

**Calibration (STEP 4, whole pool before selection):** five seated P2 items are raised one tier, 0.5d → 1.0d: ST-21 (`BLG-BE-228`, production query and data fix), ST-23 (`BLG-AI-35`, production regeneration), ST-24 (`BLG-FE-328`, staging verification), ST-29 (`BLG-OPS-223`, production run) and ST-34 (`BLG-QA-281`, a sweep across the axe scans). ST-04 and ST-09 are sweeps held at their estimate because the count is named (see each story).

**Gates cleared this run (§1.3a, disposition (a)):** `BLG-BE-24`, `BLG-OPS-41` and `BLG-OPS-53` (tables 6+ months old; the date lapsed 2026-11-22). Each clearance note in `backlog.md` cites the commit and release that created the table. ST-27's and ST-28's AC naming the gate are restated. `BLG-OPS-53` was not reached by the round-robin.

**`strategy_rules.md` writes:** none planned.

**§13 clause-citation rule (v2.61):** ST-23 and ST-25 cite §13.2 (the AI-text sentence names the post-trade debrief) and the §13.5 row for the ST-06 debrief review. ST-32 states that no §13 clause names stock splits, so §13.1/§13.2 apply. No other seated AC requires a §13 review.

**Post-merge, production and staging ACs (Sprint Planning STEP 6.2):** production: ST-21 (data fix, with the user's go-ahead), ST-23 (regenerate six debriefs), ST-29 (a completing production run), ST-30 (table read), ST-31 (a month of production data), ST-16 AC 1 (live source map 404 after deploy). Staging: ST-24, ST-35. Manual: ST-12 (keyboard, screen-reader and reflow pass). Next-cycle: ST-38 AC 2 (next sprint start), ST-40 AC 2 (next `plan release`). Sprint Planning marks each `post-merge` or Human-Delegation item with a named tracking item before the seal.

**Conditional stories (§1.4b):** none. No seated item has a date gate inside the sprint window.

---

## EPIC-01 — Site Structure & Usability Phase 4, Stage 3: Clarity (build-and-ship)

**Maps to:** S2-01 – S2-12
**Owner:** Head of UX & Design; Frontend Specifications & UX Documentation Owner; Head of Engineering
**Description:** Say in the app what it is and where data goes, replace document references and jargon with plain language, adopt one error-message standard, and close the remaining heading, focus, motion, button and numeral gaps, then test against WCAG 2.2 AA.
**Estimated days:** 9.80

---

### ST-01 — Say in the app what it is for, explain its core terms, and use one product name
**Source:** BLG-UX-16
**Priority:** P3
**Effort:** M (~1-2 days)
**Planning estimate:** 1.5d
**Owner:** Head of UX & Design; Product Owner
**Sequencing:** First in EPIC-01: the Product Owner picks the product name and the help view ST-02 and ST-03 link to.
**UI-facing:** Yes
**Scope:**
- Product Owner picks one product name; apply it in the UI, `index.html` and the PDF export
- Add a short in-app "How this works" view (what the app does, the daily routine, the core terms, linked from the glossary), reachable from the sidebar footer (see `BLG-FE-309`); spec it in `navigation.md`
**Acceptance Criteria:**
- One product name appears across the UI, the tab title, `index.html` and the PDF export
- The "How this works" view exists, defines R, ATR, grace period, regime and heat, and is linked from the sidebar (Playwright)

---

### ST-02 — Fix or remove the sidebar "Docs" link that points nowhere
**Source:** BLG-FE-309
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Frontend Specifications & UX Documentation Owner; Head of Engineering
**Sequencing:** After ST-01 (points the link at its help view).
**UI-facing:** Yes
**Scope:**
- Point it at the help content `BLG-UX-16` adds, or remove it until that exists; update `navigation.md` §Sidebar Footer
**Acceptance Criteria:**
- The sidebar has no link whose target is `#` (Playwright)

---

### ST-03 — Tell the user where their data goes, and fix two misleading labels
**Source:** BLG-UX-18
**Priority:** P3
**Effort:** S (~0.5 day)
**Planning estimate:** 0.5d
**Owner:** Head of UX & Design; AI Compliance & Governance Officer
**Sequencing:** After ST-01 if the data note goes in the help view; chat name agreed with the AI Compliance & Governance Officer.
**UI-facing:** Yes
**Scope:**
- Add one line to the AI disclaimer naming what is sent and to whom; add a short "Where your data goes" note (Settings or the `BLG-UX-16` help view) listing the AI provider, Telegram, database and hosting
- Decide a chat name without "Advisor" (or record why it stays), with the AI Compliance & Governance Officer
- Reword the deactivate confirmation (for example "Deactivate X? You can re-add it later.")
**Acceptance Criteria:**
- The AI disclaimer and the data-flow note render with the agreed text (Playwright)
- The chat title and the deactivate confirmation use the agreed wording (Playwright)

---

### ST-04 — Decide one rule for strategy-rule references (§) in user-visible copy
**Source:** BLG-UX-14
**Priority:** P3
**Effort:** M (~1-2 days: decision, then a copy sweep)
**Planning estimate:** 1.5d
**Owner:** Head of UX & Design; Frontend Specifications & UX Documentation Owner
**Sequencing:** Decision first; sweep before ST-05 (overlapping copy and tests).
**UI-facing:** Yes
**Note:** Calibration held at 1.5d: the scope names the count (84 places in 15 files), per STEP 4's calibration rule.
**Scope:**
- Record a dated Head of UX & Design decision in `glossary.md` §UI Labels or `design_system.md`: drop § references from user-visible copy, keep them only in tooltips, or keep them
- If the decision changes copy, sweep the 15 files, checking whether each exit-reason string is stored before changing it, and update the specs and tests that assert the old text
- Fold `BLG-UX-06`'s and `BLG-UX-09`'s copy parts into the sweep
**Acceptance Criteria:**
- The decision is recorded with its date
- After the sweep, a grep of user-visible strings in `src/` finds no § reference outside the places the decision allows, and stored exit-reason values are unchanged or migrated (tests)

---

### ST-05 — Plain-language copy fixes found by the content review
**Source:** BLG-FE-310
**Priority:** P3
**Effort:** S (~0.5 day)
**Planning estimate:** 0.5d
**Owner:** Frontend Specifications & UX Documentation Owner
**Sequencing:** After ST-04 (same copy files and tests).
**UI-facing:** Yes
**Scope:**
- Rewrite each string per the Change column of `site_structure_rereview_2026-11-17.md` §8.2, update the page specs, and update tests that assert the old text
**Acceptance Criteria:**
- None of the old strings listed in Problem render (Playwright or unit tests), and the regime shows as a label (for example "Risk-on"), not `risk_on`

---

### ST-06 — Adopt one written standard for error messages
**Source:** BLG-SPEC-240
**Priority:** P3
**Effort:** S (~0.5 day)
**Planning estimate:** 0.5d
**Owner:** Frontend Specifications & UX Documentation Owner; Head of UX & Design
**Sequencing:** Independent; early, so the design gate can cite it.
**UI-facing:** No
**Scope:**
- Add an "Error messages" section to `design_system.md` adapting that pattern (summary, inline message, wording rules, `aria-invalid`/`aria-describedby`, when a toast is acceptable)
- List the forms that do not yet meet it, for later stories
**Acceptance Criteria:**
- `design_system.md` has the section with a dated approval by the Head of UX & Design, and the non-conforming forms are listed

---

### ST-07 — Mark up the Dashboard's section titles as headings
**Source:** BLG-FE-313
**Priority:** P3
**Effort:** XS (<1h, plus visual baseline check)
**Planning estimate:** 0.15d
**Owner:** Frontend Specifications & UX Documentation Owner; Head of Engineering
**Sequencing:** Independent.
**UI-facing:** Yes
**Scope:**
- Render Morning Briefing as `h2`, and card titles (including Today's Briefing) as `h3`, keeping the current styles; update `dashboard.md` if it names the elements
**Acceptance Criteria:**
- The Dashboard's heading outline is h1 → h2 → h3 with every visible section title present (Playwright `getByRole('heading')`), and the visual baselines are unchanged

---

### ST-08 — Give custom controls a visible focus ring and respect reduced motion
**Source:** BLG-FE-314
**Priority:** P3
**Effort:** S (~0.5 day)
**Planning estimate:** 0.5d
**Owner:** Frontend Specifications & UX Documentation Owner; Head of Engineering
**Sequencing:** Before ST-11 and EPIC-02's ST-15 (shared reduced-motion handling).
**UI-facing:** Yes
**Scope:**
- Add the shared `focus-visible` ring (`design_system.md`) to those controls, and record the focus-appearance rule there
- Respect `prefers-reduced-motion` app-wide (for example framer-motion `MotionConfig reducedMotion="user"` and `motion-reduce:` on hover scale)
**Acceptance Criteria:**
- Each of the 16 controls shows the shared focus ring when focused by keyboard (Playwright screenshot or class assertion)
- With reduced motion emulated, page entrance and heatmap hover animations do not run (Playwright `emulateMedia`)

---

### ST-09 — Replace the decorative gradient buttons with one solid primary button
**Source:** BLG-FE-321
**Priority:** P3
**Effort:** M (~1-2 days)
**Planning estimate:** 1.5d
**Owner:** Base44 Frontend Prompt Owner; Head of UX & Design
**Sequencing:** After `design_system.md`'s button variant (BLG-UX-21, shipped v9.18); before ST-11.
**UI-facing:** Yes
**Note:** Calibration held at 1.5d: a 2026-12-10 grep finds 23 `bg-gradient-to` class strings on buttons in 16 files (112 lines in 54 files in all; card surfaces are `BLG-FE-304`'s), so the sweep is counted, per STEP 4's calibration rule.
**Scope:**
- One primary button variant in the shared `Button` component per `design_system.md`; replace every decorative gradient button with it
**Acceptance Criteria:**
- `grep -rn "bg-gradient-to" src/` returns no button class strings (card surfaces are `BLG-FE-304`'s)
- Visual baselines updated; Playwright contrast scan passes on the touched pages

---

### ST-10 — Use tabular (fixed-width) numerals for every price, P&L, R and % figure
**Source:** BLG-FE-322
**Priority:** P3
**Effort:** S (~0.5-1 day)
**Planning estimate:** 0.75d
**Owner:** Frontend Specifications & UX Documentation Owner; Head of UX & Design
**Sequencing:** Independent; regenerates visual baselines.
**UI-facing:** Yes
**Scope:**
- Apply tabular numerals to every numeric figure in tables, cards and summary tiles (one shared class or a base style on the numeric cell components); record the rule in `design_system.md`
**Acceptance Criteria:**
- Positions, Dashboard, Performance and Trade History numeric cells render with `font-variant-numeric: tabular-nums` (Playwright computed-style check on one cell per page)

---

### ST-11 — Widen the CI accessibility scan to WCAG 2.2 rules, dialogs and transient states
**Source:** BLG-QA-269
**Priority:** P3
**Effort:** S (~0.5-1 day)
**Planning estimate:** 0.75d
**Owner:** QA & Testing Owner; Head of Engineering
**Sequencing:** After ST-08 and ST-09; before EPIC-05's ST-34 (same scan file).
**UI-facing:** Yes
**Scope:**
- Set `withTags(['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa'])` and handle any new findings (fix or baseline with a backlog item)
- Add scans with each of those four states open, in both themes
**Acceptance Criteria:**
- The scan asserts the WCAG 2.2 AA tag set, and includes the four open states in both themes, passing in CI

---

### ST-12 — Run one manual keyboard, screen-reader and reflow pass against WCAG 2.2 AA
**Source:** BLG-QA-270
**Priority:** P3
**Effort:** M (~1-2 days)
**Planning estimate:** 1.5d
**Owner:** QA & Testing Owner; Head of UX & Design
**Sequencing:** Last in EPIC-01, after ST-01–ST-11. Its dependencies `BLG-FE-311`/`BLG-FE-312` shipped in v9.18.
**UI-facing:** Yes
**Note:** Manual pass (keyboard, screen reader, reflow): a human staging run, recorded with its date.
**Scope:**
- Walk the four core journeys (daily review, exit, signal → entry, weekly review) keyboard-only and with a screen reader (VoiceOver or NVDA), in both themes, at 320 px and 400% zoom, with text spacing overridden
- Record results per criterion in `docs/qa/`, and file each failure as a backlog item
**Acceptance Criteria:**
- A dated record in `docs/qa/` gives a pass/fail per criterion listed in Problem, for each journey, and every failure has a backlog item

---

## EPIC-02 — Site Structure & Usability Phase 4, Stage 4: Speed and Polish (build-and-ship)

**Maps to:** S2-13 – S2-20
**Owner:** Head of Engineering; Frontend Specifications & UX Documentation Owner; Metrics Definitions & Analytics Owner
**Description:** Meet the performance budget (route-split bundle, one fetch per resource, headers visible on first paint), stop publishing source maps and legacy placeholder data, split US trade P&L into price and FX effects, show stop-distance direction on Positions, and test the phone path.
**Estimated days:** 6.45

---

### ST-13 — Split the JavaScript bundle by route and drop duplicate libraries to meet the performance budget
**Source:** BLG-FE-315
**Priority:** P3
**Effort:** M (~1-2 days)
**Planning estimate:** 1.5d
**Owner:** Head of Engineering; Frontend Specifications & UX Documentation Owner
**Sequencing:** Early in EPIC-02: lazy loading changes route timing for every Playwright spec.
**UI-facing:** Yes
**Scope:**
- Lazy-load each routed page with `React.lazy` + `Suspense`, using the existing skeleton as fallback
- Replace `moment` in `SystemStatus.js` with `date-fns` and remove the dependency
- Keep one toast system and migrate its callers
- Record the before/after sizes in `performance_budget.md` §3.3
**Acceptance Criteria:**
- After `npm run build`, `main.*.js` is ≤ 200 KB gzipped and total JS ≤ 500 KB gzipped, or `performance_budget.md` records a dated, owner-approved revised budget with the measured value
- `moment` is no longer in `package.json`, and only one toast provider is mounted
- The full Playwright suite passes

---

### ST-14 — Stop the Dashboard fetching the same data several times on load
**Source:** BLG-FE-316
**Priority:** P3
**Effort:** S (~0.5-1 day)
**Planning estimate:** 0.75d
**Owner:** Head of Engineering
**Sequencing:** After ST-13.
**UI-facing:** Yes
**Scope:**
- Share one query key (and hook) for `GET /positions` and one for `GET /signals` across the Dashboard components
- Set a default `staleTime` (for example 30–60 s), keeping explicit refresh behaviour
- Batch the per-position earnings lookups into one request, if the API supports it (or file the API change)
- Add `<link rel="preconnect">` to the API origin in `public/index.html`
**Acceptance Criteria:**
- On a Dashboard load with 3 open positions, `GET /positions` and `GET /signals` are each requested once (Playwright request count)
- Navigating away and back within the `staleTime` makes no repeat requests for unchanged data (Playwright)

---

### ST-15 — Stop page headers starting invisible, so they do not delay the largest paint
**Source:** BLG-FE-317
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Head of Engineering; Head of UX & Design
**Sequencing:** After EPIC-01's ST-08 (`BLG-FE-314`, reduced motion; do together).
**UI-facing:** Yes
**Scope:**
- Start headers fully opaque (translate-only or no entrance), and keep the reduced-motion handling from `BLG-FE-314`
**Acceptance Criteria:**
- `PageHeader` renders at full opacity on first paint (Playwright: opacity of the `h1` is 1 immediately after navigation)
- The visual baselines are unchanged at rest

---

### ST-16 — Stop publishing the front-end source map on GitHub Pages
**Source:** BLG-OPS-221
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Infrastructure & Operations Owner
**Sequencing:** Independent. AC 1 is post-merge (the next deploy).
**UI-facing:** No
**Scope:**
- Set `GENERATE_SOURCEMAP=false` for the Pages build in `deploy.yml` (or upload maps privately if error tracking needs them)
**Acceptance Criteria:**
- After the next deploy, requesting the live `main.*.js.map` returns 404, and the deploy workflow records the setting

---

### ST-17 — Remove the legacy placeholder data written to localStorage on every load
**Source:** BLG-FE-319
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Head of Engineering
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Delete `initializeData.js` and its call, and clear the four keys once on load (one release), then remove the clean-up
**Acceptance Criteria:**
- After load, none of `portfolio_data`, `position_data`, `settings_data`, `marketregime_data` exists in `localStorage` (Playwright)

---

### ST-18 — Separate price movement from currency movement in US trade P&L
**Source:** BLG-FEAT-102
**Priority:** P3
**Effort:** M (~1-2 days)
**Planning estimate:** 1.5d
**Owner:** Metrics Definitions & Analytics Canonical Owner; Head of Engineering
**Sequencing:** Definition in `metrics_definitions.md` before the build.
**UI-facing:** Yes
**Scope:**
- Define price effect and FX effect for closed US trades (from entry and exit prices, fill FX rates and fees) in `metrics_definitions.md`
- Show the split on the closed trade (Trade History row detail) and as a period total on Performance
**Acceptance Criteria:**
- For a worked example in `metrics_definitions.md`, price effect + FX effect + fees reconcile to the stored GBP P&L (unit test)
- The split renders on a closed US trade and as a Performance period total (Playwright)

---

### ST-19 — Show on Positions whether each position is getting closer to its stop
**Source:** BLG-UX-20
**Priority:** P3
**Effort:** S (~1 day design + build, if data allows)
**Planning estimate:** 1d
**Owner:** Head of UX & Design; Frontend Specifications & UX Documentation Owner
**Sequencing:** Decision in `positions.md` first; build only if the data allows.
**UI-facing:** Yes
**Scope:**
- Decide the indicator in `positions.md` (for example, change in distance to stop since the last nightly run, as an arrow or delta), using stored stop and price history where it exists; record if the data needs a new field
- Do not add a composite risk score: each cue must name the rule or measure behind it
**Acceptance Criteria:**
- `positions.md` records the decision and its data source
- If built: with a fixture where one position moved closer to its stop and one moved away, each shows the right direction (Playwright)

---

### ST-20 — Test the phone path: 320 px reflow on every route, and the Telegram-link → Dashboard journey on a mobile profile
**Source:** BLG-QA-272
**Priority:** P3
**Effort:** M (~1-1.5 days)
**Planning estimate:** 1.25d
**Owner:** QA Lead
**Sequencing:** Late in the sprint, after EPIC-01 and ST-13–ST-15 have changed the pages.
**UI-facing:** Yes
**Scope:**
- A Playwright project at 320 × 640 that loads every route and fails on horizontal page scroll
- A mobile-profile spec for the Dashboard opened from a digest-style deep link: Due today visible, a position reachable, the exit dialog usable
**Acceptance Criteria:**
- Both run in CI; known failures at introduction are listed with backlog IDs, not skipped silently

---

## EPIC-03 — AI Output and Trade Data Correctness

**Maps to:** S2-21 – S2-25
**Owner:** Backend Engineering Patterns Owner; AI Compliance & Governance Officer; Metrics Definitions & Analytics Owner
**Description:** Fix the defects the v9.18 production debrief sample found (duplicate trade row, inconsistent R basis, focus sentences dropped by the number check), make the Dashboard briefing's Ask the AI work, and add a governed real-output review after AI-text changes.
**Estimated days:** 4.00

---

### ST-21 — INTC 2026-09-08 trade appears twice in trade history
**Source:** BLG-BE-228
**Priority:** P2
**Effort:** S (~0.5d)
**Planning estimate:** 1d
**Owner:** Backend Engineering Patterns Owner; Data Model & Domain Schema Owner
**Sequencing:** First in EPIC-03: ST-23's regenerated debriefs and `BLG-QA-275`'s fixtures read `trade_history`.
**UI-facing:** No
**Note:** Production data change: the duplicate row is removed only with the user's dated go-ahead (Human-Delegation).
**Scope:**
- Compare the two rows in full (position id, quantities, prices, created times) and confirm the duplicate
- Find which write path created the second row, and whether any other trades are affected (a query for rows sharing position, exit date and exit price)
- Remove the duplicate with the user's go-ahead, and stop the write path from creating another (for example a unique constraint or an idempotent exit)
**Acceptance Criteria:**
- The cause is recorded before any data change
- Production has one INTC 2026-09-08 row, and the query finds no other duplicates
- A test shows the write path cannot create a second row for the same exit

---

### ST-22 — Debrief "R achieved" uses the position's starting stop but is compared with the plan's R target
**Source:** BLG-BE-226
**Priority:** P2
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Backend Engineering Patterns Owner; Metrics Definitions & Analytics Owner
**Sequencing:** Basis ruling first; before ST-23 (same figures go to the focus-area prompt).
**UI-facing:** No
**Scope:**
- Decide (Metrics Definitions & Analytics Owner) which stop R achieved uses when a plan exists, or whether the summary shows both, and why the position's initial stop differs from the plan stop on these trades
- Make the R achieved figure and the R target in the summary use the same basis, and pass the same figures to the focus-area prompt
- Update the debrief spec and `metrics_definitions.md` if the definition changes
**Acceptance Criteria:**
- The basis ruling is recorded before the code change
- MU (2026-09-30) is reported against its target on one consistent basis, in a test built from its real figures
- A trade with no plan keeps its current R achieved
- Existing debrief tests keep their results, or change only as the ruling states

---

### ST-23 — Debrief number check leaves out the focus sentence on every trade that went to plan
**Source:** BLG-AI-35
**Priority:** P2
**Effort:** S (~0.5d)
**Planning estimate:** 1d
**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Sequencing:** After ST-21 and ST-22.
**UI-facing:** No
**Note:** Production step: regenerating the six debriefs needs production access (Human-Delegation).
**Scope:**
- Log the numbers that fail the cross-check (numbers only, never the sentence), so the cause can be seen
- Find why the check fails on these trades and fix it within ST-06 review Condition 2 (numbers sourced from the inputs)
- Regenerate the six debriefs and record how many focus sentences now pass
**Acceptance Criteria:**
- The failing numbers for the six trades are recorded before the fix
- The fix keeps Condition 2: a number not in the inputs still fails, in a test
- Most of the six regenerated debriefs show a focus sentence, or the reason they cannot is recorded
- *(restated — §13 clause-citation rule)* The fix and its test cite `strategy_rules.md` §13.2 (the AI-text sentence naming the post-trade debrief) and the §13.5 attestation table row for the ST-06 debrief §13 review (`decisions--2026-08-17__release-v8.9--ST-06-section13-review.md`, CONDITIONAL; Condition 2, numbers sourced from the inputs), and answer each

---

### ST-24 — Dashboard briefing "Ask the AI" sends the summary as a string, so every question is rejected
**Source:** BLG-FE-328
**Priority:** P2
**Effort:** S (~0.5d)
**Planning estimate:** 1d
**Owner:** Frontend Specifications & UX Owner; Backend Engineering Patterns Owner
**Sequencing:** Independent.
**UI-facing:** Yes
**Scope:**
- Confirm the failure on staging
- Decide whether the card should send no context, or a dict the contract allows, and fix the call
- Add a test that sends the card's real request body to the real `ChatRequest` model (an API contract test, not a stubbed route)
**Acceptance Criteria:**
- A question asked from the Dashboard briefing card gets a model answer on staging
- A test fails on the old request body and passes on the new one

---

### ST-25 — Review a sample of real output soon after any change to AI-generated text ships
**Source:** BLG-GOV-431
**Priority:** P2
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** AI Compliance & Governance Officer; Head of Specs Team
**Sequencing:** After ST-22 (its worked example uses the MU case).
**UI-facing:** No
**Note:** Governance prompt edit: CLAUDE.md §6 checklist and the prompt size budget apply.
**Scope:**
- Add a step (post-ship closure or delivery verification, as the Head of Specs Team decides) that, for any story changing an AI prompt, an AI output check or the inputs an AI feature receives, generates or collects 5–10 real outputs within a set number of days of release and reviews them against the feature's §13 review conditions
- Say who generates on-demand outputs (for example the debrief) when none occur naturally, and where the review is recorded
- Record a missed review as a carried action, not silence
**Acceptance Criteria:**
- The step exists in the chosen governance prompt, with the four EPIC-07 items cited as its origin
- A worked example shows the step applied to BLG-BE-152's release and finding the BLG-BE-226 MU case
- The CLAUDE.md §6 governance file edit checklist is completed for the prompt change
- *(restated — §13 clause-citation rule)* The new step names the §13 review each AI feature answers to; the worked example cites `strategy_rules.md` §13.2 (the AI-text sentence naming the post-trade debrief) and the §13.5 row for the ST-06 debrief review

---

## EPIC-04 — Data Retention, Discoverability and Production Operations

**Maps to:** S2-26 – S2-31
**Owner:** Infrastructure & Operations Owner; Cybersecurity & Trust Lead; Head of Backend Engineering
**Description:** Write the red-flag-event retention and archiving policy now its gate has cleared, add noindex/robots.txt ahead of the v9.20 access remedy, make the weekly market-data volume check complete, and run the production checks v9.18 left open.
**Estimated days:** 3.45

---

### ST-26 — Add noindex and a disallow-all robots.txt to the front end
**Source:** BLG-SEC-49
**Priority:** P2
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Cybersecurity & Trust Lead; Frontend Specifications & UX Documentation Owner
**Sequencing:** Early; the interim step before `BLG-SEC-48` (v9.20).
**UI-facing:** No
**Scope:**
- Add `<meta name="robots" content="noindex, nofollow">` to `public/index.html` and `public/404.html`
- Add `public/robots.txt` with `User-agent: *` and `Disallow: /`
**Acceptance Criteria:**
- The built site serves `robots.txt` disallowing all paths, and both HTML pages carry the `noindex` meta tag (build-output check or Playwright)
- `credential_policy.md` §1.1 notes the interim step as done

---

### ST-27 — Red flag events retention policy
**Source:** BLG-BE-24
**Priority:** P2
**Effort:** S (~1 day)
**Planning estimate:** 1d
**Owner:** Head of Backend Engineering; Infrastructure & Operations Owner
**Sequencing:** With ST-28 (one policy document, or two that cross-reference).
**UI-facing:** No
**Note:** Gate cleared at this run (§1.3a disposition (a)): see `backlog.md`'s dated note.
**Scope:**
- Define minimum required event fields for retention
- Define archiving cadence (e.g. events older than 12 months archived to cold storage)
- Define query performance thresholds that trigger archiving review
- Document policy in ops notes
**Acceptance Criteria:**
- Retention policy document produced
- Archiving cadence defined
- Gate condition (table 6+ months old) verified before commencing
- *(restated — gate cleared 2026-12-10)* "Gate condition (table 6+ months old) verified before commencing" is met: `red_flag_events` was created by commit `59a28c4b` (2026-05-22) and was in production by v4.0 (shipped 2026-05-25). The policy document records this

---

### ST-28 — Red flag events table archiving strategy
**Source:** BLG-OPS-41
**Priority:** P2
**Effort:** S (~1 day)
**Planning estimate:** 1d
**Owner:** Infrastructure & Operations Owner
**Sequencing:** With ST-27.
**UI-facing:** No
**Note:** Gate cleared at this run (§1.3a disposition (a)).
**Scope:**
- Define: retention window (e.g., keep 12 months active; archive older rows to cold storage)
- Define: archiving trigger (size-based vs age-based) and procedure
- Document strategy in ops notes; complement BLG-BE-24 retention policy
**Acceptance Criteria:**
- Archiving strategy document produced
- Retention window and trigger defined
- Gate condition (table 6+ months old) verified before commencing
- *(restated — gate cleared 2026-12-10)* "Gate condition (table 6+ months old) verified before commencing" is met (as ST-27); the strategy document records this

---

### ST-29 — Stop the weekly market-data volume check timing out on the production report
**Source:** BLG-OPS-223
**Priority:** P2
**Effort:** S (~0.5d)
**Planning estimate:** 1d
**Owner:** Infrastructure & Operations Owner
**Sequencing:** Independent. The completing run is against production (`workflow_dispatch` or the Monday schedule).
**UI-facing:** No
**Scope:**
- Find whether the 60 s is a Render cold start, the attribution query itself, or both: time a warm call and the query
- Fix the cause (for example a warm-up `GET /health` with retry before the report call, a longer read timeout, or an index or cheaper query for the weekly window)
**Acceptance Criteria:**
- A scheduled or `workflow_dispatch` run completes the comparison and concludes `success` (or reports a real exceedance)
- The run's log records the report call's duration

---

### ST-30 — Confirm the v9.18 tables exist on production after deploy
**Source:** BLG-OPS-224
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Infrastructure & Operations Owner
**Sequencing:** Early: confirms v9.18's production migrations.
**UI-facing:** No
**Note:** Production read (Human-Delegation).
**Scope:**
- Read production (read-only) to confirm both tables exist, with their DS-42/DS-43 columns
- If either is missing, run the DS-42/DS-43 migration block from `data_model.md` on production and record it
**Acceptance Criteria:**
- A dated production read records that `loop_events` and `position_split_adjustments` exist (or the migration is run and recorded)
- The result is recorded in `claude/cycles/2026-11-18__release-v9.18/delegation_log.md` or the relevant QA evidence log, and this item is bannered ✅ COMPLETE
- *(restated — sealed record)* The result is recorded in this cycle's `qa_evidence_EPIC-04.md` (the source AC also allows "the relevant QA evidence log"); the closed v9.18 cycle's `delegation_log.md` is not edited, and the item is bannered ✅ COMPLETE

---

### ST-31 — Populate the cost-by-feature-area report with a full month of production data
**Source:** BLG-OPS-201
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** FinOps & Resource Architect; Infrastructure & Operations Owner
**Sequencing:** Independent. November 2026 is the first complete month available.
**UI-facing:** No
**Note:** Production read (Human-Delegation). Its dependency ("not before 2026-12-01") is now met.
**Scope:**
- Run the report's method against at least one complete month of production data
- Record the populated figures in the ST-39 report
**Acceptance Criteria:**
- The ST-39 report is populated for at least one complete calendar month of production data, with the month and the data date stated

---

## EPIC-05 — Position, Test Reliability and Metric Fixes

**Maps to:** S2-32 – S2-37
**Owner:** Head of Engineering; QA & Testing Owner; Metrics Definitions & Analytics Owner
**Description:** Tell the user about a detected split, make Trade History's stored filter and the axe contrast checks deterministic, and close three small QA, metric and dependency gaps.
**Estimated days:** 3.15

---

### ST-32 — Tell the user when a stock split is detected on a held position
**Source:** BLG-BE-231
**Priority:** P2
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Product Owner; Head of Engineering; Frontend Specifications & UX Documentation Owner
**Sequencing:** Independent; design and copy through the Head of UX & Design at the design gate.
**UI-facing:** Yes
**Scope:**
- Write a "split to confirm" notification when the nightly run records a new pending split (once per split), delivered like the other alert types
- Add a "Split to confirm" item to the Dashboard Today list that deep-links to the Positions dialog
- Design and copy through the Head of UX & Design; §13: display and notification only, no recommendation
**Acceptance Criteria:**
- A newly detected split writes exactly one notification naming the ticker, ratio and date (test)
- The Dashboard Today list shows the item while the split is pending and not after confirmation (Playwright)
- *(restated — §13 clause-citation rule)* No §13 clause names stock splits; §13.1 and §13.2 apply. The notification and Today item state the detected split and that the stop is paused, and recommend no action

---

### ST-33 — Make Trade History restore the stored rules option every time
**Source:** BLG-FE-339
**Priority:** P2
**Effort:** S (~0.5 day)
**Planning estimate:** 0.5d
**Owner:** Head of Engineering; QA & Testing Owner
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Restore the rules option without racing the save (for example read the stored value into the initial state, or skip the save until the restore has applied), and build every `setSearchParams` from the current params (functional update)
- Make SC-RF-08 deterministic (wait for the stored envelope to hold `rules: "broken"` before leaving the page)
**Acceptance Criteria:**
- SC-RF-08 passes 20 consecutive local runs (`--repeat-each=20`)
- A unit or Playwright case shows the stored option survives arrival with no `?rules=` and is not overwritten with All

---

### ST-34 — Triage page-content incomplete colour-contrast on the non-strict axe scans and widen the strict set
**Source:** BLG-QA-281
**Priority:** P2
**Effort:** S (~0.5d)
**Planning estimate:** 1d
**Owner:** QA & Testing Owner; Head of UX & Design
**Sequencing:** After EPIC-01's ST-11 (same `runAxeScan` and scan file) and ST-09 (button contrast).
**UI-facing:** Yes
**Scope:**
- Triage the page-content incomplete nodes logged by `runAxeScan` on the non-strict scans, Positions first. For each, measure the real contrast, fix it if below AA, or give it a solid background so axe can decide
- Add each scan to `STRICT_INCOMPLETE_CONTRAST` once its log shows "0 page content"
- File a frontend item for any fix too large for this item
**Acceptance Criteria:**
- Every Positions scan is in `STRICT_INCOMPLETE_CONTRAST` and passes in CI
- The strict set covers at least half of all scans, or each excluded scan has a recorded reason
- Every page-content node found below 4.5:1 is fixed or has a filed item

---

### ST-35 — Repeat the Stop Freshness manual check with stamped positions
**Source:** BLG-QA-229
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Infrastructure & Operations Owner; QA & Testing Owner
**Sequencing:** Independent. Staging read.
**UI-facing:** No
**Scope:**
- Once at least one (ideally two or more) open staging position has a non-NULL `stop_calculated_at` (for example after loading Positions for a position past day 10), read the panel and run the read-only query in `metrics_definitions.md` §Stop Freshness → Manual check at about the same time
- Record both in the QA evidence of the cycle that runs it
**Acceptance Criteria:**
- The panel's median, oldest age and oldest ticker match the query's non-NULL `age_hours` median, maximum and ticker (allowing for the seconds between reads), with date and environment recorded
- Any mismatch is filed as a defect

---

### ST-36 — "Alerts Dismissed (7d)" computation differs from its definition
**Source:** BLG-SPEC-205
**Priority:** P3
**Effort:** XS (~0.5 day)
**Planning estimate:** 0.5d
**Owner:** Metrics Definitions & Analytics Owner
**Sequencing:** Independent.
**UI-facing:** No
**Note:** Backlog Age Advisory (§1.1): aged 5 ready pools without a story.
**Scope:**
- Either add `read_at` and count by it, or change the definition and label; record the choice in `metrics_definitions.md`
**Acceptance Criteria:**
- [ ] Definition and computation match (unit test with an old alert read inside the window)

---

### ST-37 — numpy 2.5 needs Python 3.12; check pinned bumps resolve on the pinned Python before they land
**Source:** BLG-TECH-24
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Head of Engineering; Infrastructure & Operations Owner
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Keep numpy at 2.4.x until the backend moves to Python 3.12+. Record that dependency in the next quarterly review.
- Add a check, in CI or the quarterly review method, that `backend/requirements*.txt` resolve for the pinned Python (`pip download --python-version $(cat backend/.python-version) ...`, or install on a 3.11 runner)
**Acceptance Criteria:**
- A requirements change that does not resolve on the pinned Python fails a check before merge
- The quarterly review method names the pinned-Python resolve step

---

## EPIC-06 — Governance Process Fixes

**Maps to:** S2-38 – S2-42
**Owner:** Head of Specs Team; PMO Lead
**Description:** Apply the v9.18 deferred lessons-learnt actions (sprint-start state file, timestamp checks, a seating tier for rebalance-committed items, a commit-time backlog ID check) and rule on the strategy-copy lint.
**Estimated days:** 1.10

---

### ST-38 — Commit execution_state.json to main with the Executing status at sprint start
**Source:** BLG-GOV-430
**Priority:** P2
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Head of Specs Team; PMO Lead
**Sequencing:** First in EPIC-06; commit `execution_prompt.md` edits in sequence with ST-39.
**UI-facing:** No
**Note:** AC 2 is post-merge: it is shown at the next sprint start (v9.20).
**Scope:**
- In STEP 0, commit the newly created `execution_state.json` to `main` in the same `[GOVERNANCE]` commit as the `Executing` status, and cut the owning EPIC branch from that commit (CLAUDE.md §6 checklist applies)
- Update the "execution_state.json Ownership" note to say the owner branch starts from main's copy
**Acceptance Criteria:**
- `execution_prompt.md` STEP 0 names the single commit that sets `Executing` and adds `execution_state.json` on `main`
- At the next sprint start, a PR opened from `main` before the first EPIC merges passes `test_execution_state_path_file_exists`

---

### ST-39 — Fail future-dated and round-number timestamps in the execution state consistency check
**Source:** BLG-GOV-432
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Head of Specs Team
**Sequencing:** After ST-38 (same prompt, §9.2).
**UI-facing:** No
**Scope:**
- `scripts/check_execution_state_consistency.py`: fail any `process_notes` entry, and any `*_utc` field, whose leading timestamp is later than the script's own clock read; fail any time of day ending `:00:00Z` that is not backed by a git or `gh` time (or flag it for confirmation)
- Tests for both checks
- One line in `execution_prompt.md` §9.2 naming the new checks (CLAUDE.md §6 checklist; size budget headroom rule)
**Acceptance Criteria:**
- A fixture with a future-dated process note makes the script exit non-zero, naming the field
- A fixture with an unbacked `:00:00Z` time is reported
- `execution_prompt.md` §9.2 names both checks, with no prompt size baseline raised

---

### ST-40 — Give Release Planning a seating tier for items a rebalance commits outside a programme phase
**Source:** BLG-GOV-433
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Head of Specs Team; PMO Lead
**Sequencing:** Independent.
**UI-facing:** No
**Note:** AC 2 is post-merge: it is shown at the next `plan release` after a rebalance commits a P3 item.
**Scope:**
- Decide (Head of Specs Team with the PMO Lead) between: (a) §1.4c gains a step that seats items a rebalance commits to this release's §3 section; or (b) `roadmap_prompt.md` STEP 8.1 lists every such committed item in a programme phase row
- Apply the chosen patch (CLAUDE.md §6 checklist; size budget headroom rule)
**Acceptance Criteria:**
- The chosen option is recorded with its date and deciding roles
- A P3 item committed in a rebalance's §3 section is seated at the next `plan release` without an override

---

### ST-41 — Check at commit time that every backlog ID the diff mentions exists
**Source:** BLG-QA-279
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Head of Specs Team
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- A script, run from `.githooks/pre-commit`, that lists every `BLG-<NS>-<n>` in the staged diff's added lines and fails when one exists in neither `claude/backlog/backlog.md` nor `backlog_archive.md` (staged versions), naming each
- Also fail when a `### BLG-` heading the commit adds already exists, with a different title, on `origin/main` or any open `origin/exec/**` branch (the `/backlog-add` skill's Step 1 scan should read those too)
- Tests: an existing ID passes, a missing ID fails, an ID added to `backlog.md` in the same commit passes, an ID another open branch already uses fails
**Acceptance Criteria:**
- A commit that adds a reference to a backlog ID that does not exist is blocked, naming the ID
- A commit that files the item and references it in the same commit passes
- A commit that files an ID already used on another open EPIC branch is blocked, naming the branch

---

### ST-42 — Decide whether the strategy-copy lint should fail CI, and whether the 200-day MA belongs in the constants module
**Source:** BLG-GOV-389
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Head of Specs Team; Frontend Specifications & UX Documentation Owner
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Head of Specs Team rules: (a) warning only, or `--strict` in CI; (b) whether the regime MA length joins `src/constants/strategy.js` and the lint
- Apply the ruling to the workflow, the lint and the constants module
**Acceptance Criteria:**
- A dated ruling on (a) and (b), applied
