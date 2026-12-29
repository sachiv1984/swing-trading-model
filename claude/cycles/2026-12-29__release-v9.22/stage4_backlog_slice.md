Owner: Head of Specs Team
Class: Planning Document (Class 4)
Status: Active
Last Updated: 2026-12-29
Cycle: 2026-12-29__release-v9.22
Release: v9.22

# Backlog Slice — v9.22

<!-- release-plan-marker: RP:v9.22:2026-12-29__release-v9.22 -->

120 stories across 8 EPICs, 55.90 estimated days, from 120 backlog items (one story each). The acceptance criteria below are the source of truth for Sprint Planning and Execution. Scope is sized to the top of the **same doubled capacity band as v9.21, ~48–56 days**, on the user's instruction "use double capacity as v9.21" (2026-12-29). The usual band is ~24–28 days (`workforce_capacity.md`). The doubling applies to this cycle only.

**Ready pool:** 144 items, 68.25 days, after calibration. It counts ready P1, P2 and P3-next items, plus the three items seated by steps 1a and 1d. P3-parked and P4 items (91 items, 40.85 days) are reported separately and are not in the pool (`release_planning_prompt.md` v2.81 §1.4c).

**Selection method** (§1.4c):
0. **Programme-phase hold:** none. The roadmap has no open programme plan.
1. **P1, then P2 (15 items, 14.05d):**
   - P1: ST-57 (`BLG-OPS-245`).
   - P2: ST-39 (`BLG-BE-255`), ST-38 (`BLG-BE-257`), ST-40 (`BLG-BE-258`), ST-41 (`BLG-BE-261`), ST-02 (`BLG-FE-366`), ST-01 (`BLG-FE-378`), ST-65 (`BLG-GOV-447`), ST-98 (`BLG-GOV-449`), ST-99 (`BLG-GOV-450`), ST-66 (`BLG-OPS-243`), ST-58 (`BLG-OPS-250`), ST-67 (`BLG-SEC-53`), ST-69 (`BLG-SEC-55`), ST-117 (`BLG-SPEC-251`).
2. **Step 1a (1.00d):** ST-100 (`BLG-GOV-451`) and ST-97 (`BLG-QA-300`), both deferred v9.21 lessons-learnt patches targeted at v9.22.
3. **Steps 1b and 1c:** nothing to seat. There is no programme phase and no v9.22 section in the roadmap.
4. **Step 1d (0.15d):** ST-120 (`BLG-GOV-452`), filed this run for v9.21 closure §6 row 10.
5. **Round-robin (102 items, 40.70d):** category-balanced and oldest first over P3-next. It ran 17 passes and stopped with 0.10 days left. The passes are listed in `run_manifest.md`.

**Restated ACs.** Scope and ACs are copied from the source item, which stays authoritative for Problem text. Where an item is out of date, partly met or needs a named file, the change is marked *(restated)*, *(met)*, *(done)* or *(remainder)*:
- ST-57 (`BLG-OPS-245`): the repository is public again, so the allowance work is re-scoped to the visibility the owner chooses.
- ST-35 (`BLG-TECH-31`) and ST-27 (`BLG-FE-285`): only the remainder is seated. The rest shipped at v9.19 and v9.17.
- ST-117 (`BLG-SPEC-251`), ST-50 (`BLG-BE-203`) and ST-56 (`BLG-SPEC-243`): the AC names the exact file and section that Sprint Execution must be authorised to edit.
- ST-118 (`BLG-GOV-428`): the decision is recorded in-sprint, and grooming applies the new priorities.

**Planning estimate** is the figure used for capacity. **Effort** is the source item's own field, unchanged.

**Gate cleared this run (§1.3a):** ST-66 (`BLG-OPS-243`). `BLG-SEC-48` shipped at v9.21 with its live checks recorded.

**`strategy_rules.md` writes:** ST-50 (`BLG-BE-203`) (Change Log dates), ST-56 (`BLG-SPEC-243`) (§8.3) and ST-82 (`BLG-AI-54`) (§13.5 roster row). ST-16 (`BLG-SPEC-239`) (§11) and ST-46 (`BLG-BE-199`) (§4.1.4) may add one each. Every write needs the Strategy Rules & System Intent Owner's dated confirmation in `sprint_backlog.md` (named-file rule, case (c)).

**§13 clause-citation rule:** the AI-output stories answer §13.2's AI-text sentence and the §13.5 roster row for their feature: briefing and chat (ST-78 (`BLG-AI-46`), ST-79 (`BLG-AI-51`)), the monthly summary (ST-80 (`BLG-AI-52`)) and plan generation (ST-81 (`BLG-AI-53`), ST-82 (`BLG-AI-54`)). ST-77 (`BLG-AI-43`) rebuilds the check behind them and changes no ruling. ST-82 (`BLG-AI-54`) also answers §13.1 and §13.3.

**Staging, production, dispatched-run and next-cycle ACs (Sprint Planning STEP 6.2 marks each one `post-merge` or files a tracking item).** Production reads go through the read-only Supabase MCP server, and each query is shown to the user first.
- **Staging:** ST-39 (`BLG-BE-255`), ST-38 (`BLG-BE-257`), ST-40 (`BLG-BE-258`), ST-81 (`BLG-AI-53`), ST-90 (`BLG-QA-257`), ST-91 (`BLG-QA-258`), ST-55 (`BLG-SPEC-247`).
- **Production:** ST-38 (`BLG-BE-257`), ST-50 (`BLG-BE-203`), ST-53 (`BLG-BE-210`), ST-55 (`BLG-SPEC-247`), ST-78 (`BLG-AI-46`), ST-79 (`BLG-AI-51`), ST-66 (`BLG-OPS-243`), ST-75 (`BLG-OPS-247`).
- **Owner or dashboard step:** ST-57 (`BLG-OPS-245`) (billing page), ST-74 (`BLG-OPS-242`) (Render dashboard), ST-58 (`BLG-OPS-250`) and ST-61 (`BLG-OPS-230`) (required checks on `main`).
- **Dispatched or repeated CI runs:** ST-64 (`BLG-OPS-225`), ST-58 (`BLG-OPS-250`), ST-59 (`BLG-OPS-248`).
- **Next cycle:** ST-65 (`BLG-GOV-447`), ST-113 (`BLG-GOV-403`), ST-101 (`BLG-GOV-425`), ST-102 (`BLG-GOV-426`), ST-103 (`BLG-GOV-427`), ST-117 (`BLG-SPEC-251`).

---

## EPIC-01 — Positions Page and Trading Screen Fixes (build-and-ship)

**Maps to:** S2-01 – S2-17
**Owner:** Head of Engineering; Frontend Specifications & UX Documentation Owner; Head of UX & Design
**Description:** Fix the Prospective Heat Calculator, state the HMRC limits on the tax-year report, split the Positions page into modules, then settle and build the open Positions rules: the "To stop" basis, the grace view, the warning strip and shared breach labels.
**Estimated days:** 6.35

---

### ST-01 — Fix the Prospective Heat Calculator: it shows no result and treats US prices as pounds
**Source:** BLG-FE-378
**S2:** S2-01
**Priority:** P2
**Effort:** S (~0.5 day)
**Planning estimate:** 0.5d
**Owner:** Head of Engineering
**Sequencing:** Independent.
**UI-facing:** Yes
**Note:** §1.4c step 1.
**Scope:**
- `ProspectiveHeatPanel.js`: read `prospective_heat_percent` and `incremental_heat_percent`, send `market`, and show the `error` text when `valid` is false
- `tests/e2e/risk-dashboard.spec.js`: mock the documented response; add a US case
- Check the panel's other callers of the same API (`POST /portfolio/size` heat impact) for the same field names
**Acceptance Criteria:**
- With the documented response, the panel shows the projected heat, its level and the change
- A US ticker's request carries `market=US`; a Playwright test asserts it
- A `valid: false` answer shows its reason
- The `GET /portfolio/prospective-heat` entries are gone from `mock-schema-known-mismatches.json`

---

### ST-02 — Say on the tax-year report that HMRC's share-matching rules are not applied
**Source:** BLG-FE-366
**S2:** S2-02
**Priority:** P2
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Financial Reporting & Records Owner; Head of UX & Design
**Sequencing:** Independent.
**UI-facing:** Yes
**Note:** §1.4c step 1.
**Scope:**
- State on the Tax Year page, the PDF and the CSV that each trade's own profit is shown and that the same-day, 30-day and pooling rules are not applied, and that this does not matter for shares held in an ISA
- Update `reports_endpoints.md` and the page spec with the wording
**Acceptance Criteria:**
- The page, the PDF and the CSV each carry the statement, with tests
- The specs hold the same wording

---

### ST-03 — Make the ESLint 9 flat config load an ESLint-9-compatible react-hooks plugin
**Source:** BLG-TECH-33
**S2:** S2-03
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Head of Engineering
**Sequencing:** Before ST-17 (`BLG-TECH-35`), whose lint rule needs the flat config to load.
**UI-facing:** No
**Scope:**
- Add an ESLint-9-compatible `eslint-plugin-react-hooks` (v5 or later) as an explicit devDependency, and check `react-scripts`' build still resolves its own v4 through `eslint-config-react-app`
- Or remove the react-hooks rules from the flat config, with Product Owner sign-off (protected file)
**Acceptance Criteria:**
- `npx eslint src/pages/TradePlan.js` runs without a crash
- `CI=false npm run build` (the Frontend Production Build workflow) still passes

---

### ST-04 — Split src/pages/Positions.js into smaller modules
**Source:** BLG-TECH-34
**S2:** S2-04
**Priority:** P3
**Effort:** M (~1–2d)
**Planning estimate:** 1.5d
**Owner:** Head of Engineering
**Sequencing:** Before every other story that edits `Positions.js`.
**UI-facing:** No
**Scope:**
- Move the warning strip and its content components, the decision table and cards, and the trail stop modal into `src/components/positions/`
- No behaviour change; existing Playwright specs pass unchanged
**Acceptance Criteria:**
- `Positions.js` is under 600 lines
- The full Playwright suite passes with no spec changes

---

### ST-05 — Share the breach test and exit pills across the Positions decision-first table
**Source:** BLG-FE-289
**S2:** S2-05
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Head of Engineering
**Sequencing:** After ST-04 (`BLG-TECH-34`).
**UI-facing:** Yes
**Scope:**
- Use one breach predicate (from `src/lib/exitCondition.js`) for the badge and the tier
- Extract one RISK OFF pill and one STOP REACHED pill component, keeping `AlertsCell`'s `title` and `aria-label`, and use them in all three places
- Drop expanded IDs that are no longer in the open-position list
**Acceptance Criteria:**
- The badge and the tier call the same predicate
- Each pill label has one component, used in `Positions.js` and `TodayList.js`
- The expanded set holds only open-position IDs
- The SC-POSDF, SC-TSC and SC-TL Playwright scenarios pass

---

### ST-06 — Decide one basis for the Positions "To stop" % so it matches the Risk Dashboard
**Source:** BLG-SPEC-232
**S2:** S2-06
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Frontend Specifications & UX Documentation Owner
**Sequencing:** After ST-04 (`BLG-TECH-34`); decide before building.
**UI-facing:** Yes
**Scope:**
- Decide whether §Stop Distance and the near-stop tier should use the native basis (or the API's `stop_distance_pct`), as `risk_dashboard.md` §6 does
- Update `positions.md` and, if the basis changes, `src/lib/positionUrgency.js` (`stopDistancePct`)
**Acceptance Criteria:**
- `positions.md` §Stop Distance names one basis, and it matches `risk_dashboard.md` §6
- For a US position whose FX has moved since entry, Positions and the Risk Dashboard show the same % (Playwright)

---

### ST-07 — Decide where an in-grace position already below its stop sorts on Positions
**Source:** BLG-SPEC-233
**S2:** S2-07
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Frontend Specifications & UX Documentation Owner; Head of UX & Design
**Sequencing:** After ST-04 (`BLG-TECH-34`).
**UI-facing:** Yes
**Scope:**
- Decide whether such rows sort first within tier 4 (for example by grace days remaining, or by raw distance), keeping the rule display-only (§13)
- Record the decision in `positions.md` §Urgency Order
**Acceptance Criteria:**
- `positions.md` records the decision with a date and the deciding owner
- If the order changes, a follow-up frontend item is filed to implement it and update SC-POSDF-01 and SC-POSDC-01

---

### ST-08 — Settle three grace display rules left open by the single grace view
**Source:** BLG-SPEC-234
**S2:** S2-08
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Frontend Specifications & UX Documentation Owner; Head of UX & Design
**Sequencing:** Decide with ST-09 (`BLG-SPEC-235`) and ST-10 (`BLG-SPEC-236`) at the design gate.
**UI-facing:** Yes
**Scope:**
- Confirm or amend the `risk_dashboard.md` §5.2 wording to the `n − 1` convention and the 0-day text ST-04 shipped
- Pick one day convention for the Grace pill and the grace view, and file a frontend item if the code must change
- Make the grace row ID unique per position (for example `grace-row-{id}`), and file a frontend item for it
**Acceptance Criteria:**
- `risk_dashboard.md` §5.2 states the shipped next-end wording, or a frontend item is filed to change the code
- `positions.md` uses one grace day convention throughout
- `positions.md` §Grace Period View names a per-position row ID

---

### ST-09 — Decide whether the grace view lists positions whose grace has just ended
**Source:** BLG-SPEC-235
**S2:** S2-09
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Frontend Specifications & UX Documentation Owner; Head of UX & Design
**Sequencing:** Decide with ST-08 (`BLG-SPEC-234`); before ST-13 (`BLG-FE-291`).
**UI-facing:** Yes
**Scope:**
- Decide whether the grace view (and its strip count) includes just-ended positions, or whether the count and the list should differ
- Record the rule in `positions.md` §Grace Period View, and in `risk_dashboard.md` §5.2 and `dashboard.md` Card 3 if their counts change
- Settle the days-left sentence for `grace_days_remaining = 1` (for example "Your grace period ends today.") and whether the expanded-row Grace pill shows after grace ends
- File a frontend item if the code must change
**Acceptance Criteria:**
- `positions.md` §Grace Period View states which positions it lists and what the strip counts
- The Positions strip, Risk Dashboard panel and Card 3 counts agree for the same data, or the spec explains why they differ

---

### ST-10 — Decide whether a fresh "Data as of" line belongs in the Positions warning strip
**Source:** BLG-SPEC-236
**S2:** S2-10
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Frontend Specifications & UX Documentation Owner; Head of UX & Design
**Sequencing:** Decide with ST-11 (`BLG-SPEC-244`) (same warning strip).
**UI-facing:** Yes
**Scope:**
- Decide whether the staleness entry is active only when the data is stale (4 hours or more), and where the fresh "Data as of" line goes (for example, the page header)
- Update `positions.md` §Warning Strip, and file a frontend item if the code must change (SC-STALE-04 and SC-POSWS-06 assert the current behaviour)
**Acceptance Criteria:**
- `positions.md` §Warning Strip states when the staleness entry is active
- With fresh data and no other warning, the spec says whether a strip renders

---

### ST-11 — State what a Positions warning strip entry shows when its source query fails
**Source:** BLG-SPEC-244
**S2:** S2-11
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Frontend Specifications & UX Documentation Owner; Head of UX & Design
**Sequencing:** Independent.
**UI-facing:** Yes
**Scope:**
- Decide, for each of the three entries, what the strip shows when the source query fails (hidden, or an entry saying the check could not run)
- Record the rule in `positions.md` §Warning Strip, and file a frontend item if the code must change
**Acceptance Criteria:**
- `positions.md` §Warning Strip states each entry's result when its source query fails
- If the result differs from the shipped behaviour, a frontend item is filed

---

### ST-12 — Reword the Today list Stops moved rules to match how stop moves are recorded
**Source:** BLG-SPEC-238
**S2:** S2-12
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Frontend Specifications & UX Documentation Owner; Head of UX & Design
**Sequencing:** Independent.
**UI-facing:** Yes
**Scope:**
- Reword §1B (Stops moved row, "why it is here", Data dependency) and TL-09 to say moves come from either recompute path and how the latest date is chosen
- Write the today-or-previous-weekday window into §1B, or replace it with an API run date (file a backend item if so)
- Decide the Recent Activity empty-state copy (§4A) and update the v7.2 spec assertion if it changes
**Acceptance Criteria:**
- §1B and TL-09 match the shipped behaviour or a filed item changes the behaviour
- DEV-EPIC04-ST10-01 is closed in `dashboard.md` Known Deviations
- Recent Activity's empty-state copy is settled in §4A

---

### ST-13 — Count Dashboard Card 3 with the same in-grace rule as the grace view it opens
**Source:** BLG-FE-291
**S2:** S2-13
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Head of Engineering
**Sequencing:** After ST-09 (`BLG-SPEC-235`) settles which positions count.
**UI-facing:** Yes
**Scope:**
- Count Card 3 with `isInGrace` on open positions, and take "Next expires" from the same set
- Confirm the rule in `dashboard.md` Card 3
**Acceptance Criteria:**
- With one open position in grace and one closed position with a `grace_end_date`, Card 3 shows 1 (Playwright)
- Card 3's count equals the number of rows in the grace view for the same data

---

### ST-14 — Make the Trail Stop footnote cover positions at a loss
**Source:** BLG-FE-270
**S2:** S2-14
**Priority:** P3
**Effort:** XS (<1h plus test)
**Planning estimate:** 0.15d
**Owner:** Head of UX & Design
**Sequencing:** Independent.
**UI-facing:** Yes
**Scope:**
- Reword the footnote to cover both the profitable and the at-loss case, with no literal multiplier
- Update `positions.md` §Trail Stop Action
**Acceptance Criteria:**
- The footnote is correct for both a profitable and an at-loss position (code review of wording, FI-P3-02)
- No literal multiplier appears in the footnote
- `positions.md` §Trail Stop Action matches the shipped wording

---

### ST-15 — Today list: treat a non-array GET /positions response as an error, not an empty list
**Source:** BLG-FE-280
**S2:** S2-15
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Head of Engineering; Frontend Specifications & UX Documentation Owner
**Sequencing:** Independent.
**UI-facing:** Yes
**Scope:**
- Treat a non-array positions body as a failed source for Exits due and Grace ends today (`dashboard.md` §1B States)
**Acceptance Criteria:**
- With `GET /positions` returning `{}`, the Exits due and Grace error lines show and the quiet-day line does not (Playwright)

---

### ST-16 — Decide whether the Exit Zone badge should follow the trade plan's R target instead of a fixed 2R
**Source:** BLG-SPEC-239
**S2:** S2-16
**Priority:** P3
**Effort:** S (~0.5 day decision and spec; build effort depends on the option chosen)
**Planning estimate:** 0.5d
**Owner:** Strategy Rules & System Intent Owner; Product Owner
**Sequencing:** Independent.
**UI-facing:** Yes
**Note:** Choice (a) may need a `strategy_rules.md` §11 line. That write needs named-file rule case (c) at Sprint Planning; a named backend constant does not.
**Scope:**
- With the Strategy Rules & System Intent Owner, choose one: (a) keep the fixed 2R and name it (a `strategy_rules.md` §11 entry or a named backend constant, with the reason it ignores the plan); (b) use the linked trade plan's `r_target` when one exists, falling back to 2R; (c) another rule
- Update `position_lifecycle_states_registry.md` and `positions.md` §Position Lifecycle State Badge to state the chosen rule; file a build item if the choice changes behaviour
**Acceptance Criteria:**
- The decision and its date are recorded by the Strategy Rules & System Intent Owner
- `position_lifecycle_states_registry.md` and `positions.md` state where the Exit Zone threshold comes from, and the backend threshold is a named constant or reads from the stated source
- `scripts/check_strategy_copy.py` passes

---

### ST-17 — Add two source guards: a page-size warning and a shared grace predicate lint
**Source:** BLG-TECH-35
**S2:** S2-17
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Head of Engineering
**Sequencing:** Last in EPIC-01: after ST-03 (`BLG-TECH-33`), ST-04 (`BLG-TECH-34`) and ST-13 (`BLG-FE-291`).
**UI-facing:** No
**Scope:**
- A CI check that warns (non-blocking) when a file under `src/pages/` or `src/components/` passes 1,000 lines, naming the file
- An ESLint `no-restricted-syntax` rule in `eslint.config.mjs` that flags direct comparisons on `grace_period` outside `src/lib/positionUrgency.js`, pointing to `isInGrace` (depends on BLG-TECH-33 for the flat config to load)
**Acceptance Criteria:**
- A PR that grows a page past 1,000 lines shows the warning
- `npx eslint` on a file comparing `p.grace_period === true` outside `positionUrgency.js` reports the rule

---

## EPIC-02 — Trade Plan, Trade History, Reports and Theme (build-and-ship)

**Maps to:** S2-18 – S2-37
**Owner:** Head of Engineering; Head of UX & Design; Frontend Specifications & UX Documentation Owner
**Description:** Finish the signal-to-plan-to-trade path, label the Trade Entry inputs, move the remaining shared components onto the colour tokens, and settle the open report and chart decisions.
**Estimated days:** 8.80

---

### ST-18 — Reset the pre-entry acknowledgement when the checks change
**Source:** BLG-FE-269
**S2:** S2-18
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Frontend Specifications & UX Documentation Owner
**Sequencing:** Independent.
**UI-facing:** Yes
**Scope:**
- Clear the acknowledgement whenever the set of WARN/FAIL check results changes
- Expand the panel automatically while an acknowledgement is required
- Update `position_form.md` §Pre-Entry Checks and `trade_plan.md` to match
**Acceptance Criteria:**
- Changing an input so the WARN/FAIL set changes clears the tick and re-disables Submit (Playwright, Trade Entry and Trade Plan)
- While an acknowledgement is required, the checkbox is visible without the user expanding the panel (Playwright)
- Both specs describe the reset and auto-expand behaviour

---

### ST-19 — position_form.md: decide whether Trade Entry inputs that differ from the plan snapshot make it stale
**Source:** BLG-SPEC-228
**S2:** S2-19
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Frontend Specifications & UX Documentation Owner; Strategy Rules & System Intent Owner
**Sequencing:** Decide with ST-18 (`BLG-FE-269`) (same pre-entry checks).
**UI-facing:** Yes
**Scope:**
- Rule whether an input mismatch (and what tolerance) counts as stale in §Pre-Entry Checks
- If yes, file the frontend change
**Acceptance Criteria:**
- `position_form.md` §Pre-Entry Checks states the rule, with the owner's dated ruling

---

### ST-20 — Label the Trade Entry Risk % and date inputs and the market Select
**Source:** BLG-FE-286
**S2:** S2-20
**Priority:** P3
**Effort:** S (~0.5 day)
**Planning estimate:** 0.5d
**Owner:** Frontend Specifications & UX Documentation Owner
**Sequencing:** Independent.
**UI-facing:** Yes
**Scope:**
- Associate a label (htmlFor/id) or add aria-label to the Risk % and entry date inputs
- Give the market Select trigger an accessible name
**Acceptance Criteria:**
- `label` and `button-name` are removed from `KNOWN_VIOLATIONS['TradeEntry:light']` and the scan passes

---

### ST-21 — Carry entry price and signal from Research View's "Create Trade Plan"
**Source:** BLG-FE-283
**S2:** S2-21
**Priority:** P3
**Effort:** XS (<1h plus a Playwright test)
**Planning estimate:** 0.15d
**Owner:** Head of Engineering; Head of UX & Design
**Sequencing:** Independent.
**UI-facing:** Yes
**Scope:**
- Build the Research View link with `planThisUrl` (or the same parameters) when the research response has a signal
- Playwright: Research → Create Trade Plan pre-fills the entry price and shows Signal Context
**Acceptance Criteria:**
- From a Research View with a signal, "Create Trade Plan" opens a plan with the entry price pre-filled and the Signal Context panel shown
- Without a signal, the link still opens a plan for the ticker and market
- Playwright coverage passes

---

### ST-22 — Offer "Start Trade from Plan" right after a new plan is saved
**Source:** BLG-FE-284
**S2:** S2-22
**Priority:** P3
**Effort:** XS (<1h plus a Playwright test)
**Planning estimate:** 0.15d
**Owner:** Head of UX & Design; Frontend Specifications & UX Documentation Owner
**Sequencing:** After ST-21 (`BLG-FE-283`) (same Trade Plan form).
**UI-facing:** Yes
**Scope:**
- After a successful create, show "Start Trade from Plan" for the saved plan (e.g. switch to the edit URL, or render the action from the created plan)
- Update `trade_plan.md` §10 if the entry point changes; Playwright coverage
**Acceptance Criteria:**
- Immediately after saving a new, start-eligible plan, "Start Trade from Plan" is shown and opens Trade Entry pre-filled and linked
- Playwright coverage passes

---

### ST-23 — Review "Plan this" placement on watchlisted cards and the "§4.1" wording in the suggested-size line
**Source:** BLG-UX-09
**S2:** S2-23
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Head of UX & Design; Frontend Specifications & UX Documentation Owner
**Sequencing:** Independent.
**UI-facing:** Yes
**Scope:**
- Decide placement and copy; update `signals.md` and `trade_plan.md` §5f if changed
**Acceptance Criteria:**
- A dated Head of UX & Design decision is recorded, and any copy or layout change is implemented with Playwright coverage

---

### ST-24 — trade_plan.md §5b: drop the `HAS_AI` gate from the "Improve with AI" description
**Source:** BLG-SPEC-229
**S2:** S2-24
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Frontend Specifications & UX Documentation Owner
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Rewrite the §5b "Improve with AI" bullet: shown when a ticker is set; describe the `available: false` no-op
- Mark `DEV-v9.16-ST12-01` resolved in §Known Deviations; version bump and changelog row
**Acceptance Criteria:**
- `trade_plan.md` §5b no longer mentions `HAS_AI` and matches `src/pages/TradePlan.js`
- `DEV-v9.16-ST12-01` reads Resolved with the fixing version

---

### ST-25 — trade_history.md: document the `?ticker=` URL filter
**Source:** BLG-SPEC-227
**S2:** S2-25
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Frontend Specifications & UX Documentation Owner
**Sequencing:** Before ST-26 (`BLG-FE-276`).
**UI-facing:** No
**Scope:**
- Add the `?ticker=` filter to `trade_history.md` (§Filters or a URL parameters note): it matches with or without the `.L` suffix; it shows "Showing trades for {TICKER}" with a "Show all trades" button that removes the parameter; it applies on top of the page's filters and is not stored with them; CSV export ignores it, as it ignores all filters
- Cross-reference `navigation.md` §Onward Links; version bump and changelog row
**Acceptance Criteria:**
- `trade_history.md` describes the `?ticker=` filter as listed in Scope
- The description matches `src/pages/TradeHistory.js` and `onward-links.spec.js` SC-ONW-08/09

---

### ST-26 — Trade History: show the `?ticker=` banner only where the filter applies
**Source:** BLG-FE-276
**S2:** S2-26
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Head of Engineering; Head of UX & Design
**Sequencing:** After ST-25 (`BLG-SPEC-227`).
**UI-facing:** Yes
**Scope:**
- Decide the Calendar view behaviour under `?ticker=`: hide the banner there, or say "Calendar shows all tickers", or filter the calendar if the endpoint supports it
- Playwright case for the chosen behaviour
**Acceptance Criteria:**
- With `?ticker=` set, the Calendar view does not claim to be filtered unless it is
- The chosen behaviour is written into `trade_history.md` alongside BLG-SPEC-227

---

### ST-27 — Give the Trade History filters, AI summary and view toggle light-theme colours
**Source:** BLG-FE-285
**S2:** S2-27
**Priority:** P3
**Effort:** S (~0.5 day)
**Planning estimate:** 0.15d (remainder; item estimate 0.5d)
**Owner:** Frontend Specifications & UX Documentation Owner
**Sequencing:** Independent.
**UI-facing:** Yes
**Scope:**
- Give each region the design_system.md §Light-Theme Colour Tokens pairs or app-* tokens
- Add accessible names to the two filter Selects and the saved-filters select
- Coordinate with Phase 3 content sweep BLG-FE-265
**Acceptance Criteria:**
- *(remainder: the filters, header and toggle were themed, and the page scanned, at v9.17 ST-08, commit `d21945db3`)* An unscoped light-theme axe scan of Trade History with a journal row expanded reports no serious or critical finding
- The `include: 'table'` scope is removed from the TradeHistoryExpanded:light scan in tests/e2e/accessibility-axe-scan.spec.js

---

### ST-28 — Decide whether a failed Regenerate should keep the existing AI monthly summary
**Source:** BLG-FE-272
**S2:** S2-28
**Priority:** P3
**Effort:** XS (decision) to S (if behaviour changes)
**Planning estimate:** 0.15d
**Owner:** Product Owner; Financial Reporting & Records Owner; Head of UX & Design
**Sequencing:** Coordinate with ST-48 (`BLG-BE-201`) (same summary).
**UI-facing:** Yes
**Scope:**
- Product Owner decides whether a `regenerate=true` request that ends in the fallback should keep the previously stored checked AI summary (returning it with a notice) or replace it as today
- If keep: change `generate_narrative()` and `reports.md` §AI Summary with a design pass; update tests
**Acceptance Criteria:**
- The decision is recorded with its rationale in `reports.md` §AI Summary
- Code and tests match the decision

---

### ST-29 — Decide whether the portfolio value and allocation charts removed with the legacy Dashboard should return
**Source:** BLG-FE-274
**S2:** S2-29
**Priority:** P3
**Effort:** S (~0.5 day, decision; any build is separate)
**Planning estimate:** 0.5d
**Owner:** Product Owner; Head of UX & Design
**Sequencing:** Independent.
**UI-facing:** Yes
**Scope:**
- Decide whether an equity-curve and/or allocation view is needed, and where (Analytics, Risk Dashboard, or the Dashboard status cards per `dashboard.md` v4.0)
- If yes, file the design and build items; fold into the BLG-UX-08 first-principles re-review if timing fits
**Acceptance Criteria:**
- A dated Product Owner decision is recorded on this item, with follow-up items filed if the views return

---

### ST-30 — Analytics section link: keep the section in view while sections above it finish loading
**Source:** BLG-FE-275
**S2:** S2-30
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Head of Engineering; Head of UX & Design
**Sequencing:** Independent.
**UI-facing:** Yes
**Scope:**
- Wait until the sections above the anchor have settled before scrolling, or keep the section anchored (for example with a ResizeObserver on the content above) until the first user interaction or a short time limit
- Add a Playwright case that delays one section above Arc 5 until after the Arc 5 response, and asserts the section is still at the top of the viewport afterwards
**Acceptance Criteria:**
- With a section above Arc 5 resolving after it, `/#/PerformanceAnalytics?section=strategy-compliance` leaves the Arc 5 section at the top of the viewport with its heading focused
- The once-only, reduced-motion and user-scrolled-first rules in `analytics.md` §19.1 still hold (SC-SEC-01..07 pass)

---

### ST-31 — Make the Signals "Rebalance Exit" badge meet WCAG AA contrast
**Source:** BLG-FE-267
**S2:** S2-31
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Frontend Specifications & UX Documentation Owner; Head of UX & Design
**Sequencing:** Independent.
**UI-facing:** Yes
**Scope:**
- Measure the shipped Rebalance Exit badge in `src/`
- Move it to a passing token (measured first) and update `signals.md` §Signal Type Badge Styling
- Add a scoped axe color-contrast check on the Signals page badge in both themes
**Acceptance Criteria:**
- The Rebalance Exit badge passes a scoped axe color-contrast scan in both themes (Playwright)
- `signals.md` names the shipped colour

---

### ST-32 — Build or retire the Strategy vs backtest P&L bar chart in strategy_benchmark.md §5.2
**Source:** BLG-SPEC-246
**S2:** S2-32
**Priority:** P3
**Effort:** S (~0.5d to retire the section; M to build the chart)
**Planning estimate:** 0.5d
**Owner:** Frontend Specifications & UX Documentation Owner; Product Owner
**Sequencing:** Independent.
**UI-facing:** Yes
**Scope:**
- Product Owner decides: build the chart, or retire §5.2.
- If retired: remove §5.2 and the §4.5 reference, and add a change-log row.
- If built: implement §5.2 with its text alternative per `design_system.md` §Accessibility (chart text alternatives: `title`, `desc` summary, `ChartDataToggle`), plus Playwright coverage.
**Acceptance Criteria:**
- `strategy_benchmark.md` and the rendered page agree: either both have the Panel 1 P&L chart or neither mentions it (grep for "PnL bar chart" / "P&L bar chart" in the spec).
- If built: the chart passes the wcag22 1.1.1 check and has a summary and Show data table asserted in Playwright, recorded in the executing cycle's QA evidence log.

---

### ST-33 — Decide whether the DashboardCard label should stay primary text or return to secondary
**Source:** BLG-UX-10
**S2:** S2-33
**Priority:** P3
**Effort:** S (~0.5 day)
**Planning estimate:** 0.5d
**Owner:** Head of UX & Design; Head of Specs Team
**Sequencing:** Before ST-34 (`BLG-FE-288`).
**UI-facing:** Yes
**Scope:**
- Head of UX & Design reviews the label/figure hierarchy on the Dashboard cards in both themes, with evidence rather than opinion
- If the label should be secondary: Head of Specs Team amends rule 5 to `text-app-muted` for the label and corrects the "sub-label" wording; the code change follows in the same story
- If it stays primary: record the decision and correct the "sub-label" wording
**Acceptance Criteria:**
- Rule 5's `DashboardCard` entry names the label's token explicitly and drops the non-existent "sub-label", with the decision and its evidence recorded
- `DashboardCard.js` matches the amended rule

---

### ST-34 — Move the remaining shared components onto the semantic colour tokens
**Source:** BLG-FE-288
**S2:** S2-34
**Priority:** P3
**Effort:** L (~3-4 days)
**Planning estimate:** 3.5d
**Owner:** Frontend Specifications & UX Documentation Owner; Head of Engineering
**Sequencing:** Late in EPIC-02, after ST-33 (`BLG-UX-10`) settles the card label token. Regenerates visual baselines.
**UI-facing:** Yes
**Scope:**
- Replace dark-only colour classes in `src/components/` with the `app-*` semantic tokens (`design_system.md` §Semantic Colour Tokens, §Light-Theme Colour Tokens); remove redundant `dark:` pairs
- Regenerate visual baselines for both themes
**Acceptance Criteria:**
- No bare `text-white` remains in `src/components/` outside coloured fills
- axe `color-contrast` still passes in the light theme on every routed page

---

### ST-35 — Replace moment with date-fns on System Status and remove moment
**Source:** BLG-TECH-31
**S2:** S2-35
**Priority:** P3
**Effort:** XS (~0.25d)
**Planning estimate:** 0.15d (remainder; item estimate 0.25d)
**Owner:** Head of Engineering; Head of UX & Design
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Replace the two calls with `format(date, 'HH:mm, d MMM yyyy')` and `formatDistanceToNow(date, { addSuffix: true })`
- Remove `moment` from `package.json` and the lockfile
**Acceptance Criteria:**
- `moment` no longer appears in `src/` or `package.json`, other than in comments *(met: v9.19 ST-13, `BLG-FE-315`; re-check only)*
- *(remainder)* A Playwright test checks the "As of" time format and the health-check relative time on System Status, and passes in CI

---

### ST-36 — navigation.md §Default Expansion: state when the sidebar collapse state resets
**Source:** BLG-SPEC-226
**S2:** S2-36
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Frontend Specifications & UX Documentation Owner
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Decide which rule stands: correct the wording to "resets when the browser tab session ends" (the current behaviour), or change `Layout.js` to reset on reload
- Update SC-SNV-07 to test the rule that stands, without clearing storage by hand
- Version bump and changelog row on `navigation.md`
**Acceptance Criteria:**
- `navigation.md` §Default Expansion and Collapse and `Layout.js` describe and do the same thing
- SC-SNV-07 tests that rule and passes in CI

---

### ST-37 — Align dashboard.md §1A Earnings Alert click target with the shipped card
**Source:** BLG-SPEC-241
**S2:** S2-37
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Frontend Specifications & UX Documentation Owner
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Decide which target is intended (the shipped `/Positions` is the likely one, as earnings alerts concern held positions)
- Update `dashboard.md` §1A, or the card, so they agree
**Acceptance Criteria:**
- `dashboard.md` §1A names the same click target as `EarningsAlertCard.js` (or the card is changed to match the spec, with a Playwright check)

---

## EPIC-03 — Backend Speed and Data Correctness

**Maps to:** S2-38 – S2-56
**Owner:** Backend Engineering Patterns Owner; Data Model & Domain Schema Owner
**Description:** Find and fix the slow data loading, keep stored P&L in step with prices, make the System Status endpoint test safe, stop a failed index download counting as a ranking, and clear older backend correctness debt.
**Estimated days:** 12.05

---

### ST-38 — Find and fix the slow data loading on staging and the live app
**Source:** BLG-BE-257
**S2:** S2-38
**Priority:** P2
**Effort:** M (~1–2d)
**Planning estimate:** 2.5d (raised from 1.5d)
**Owner:** Head of Engineering; Infrastructure & Operations Owner
**Sequencing:** First in EPIC-03: its measurements are the baseline for the rest.
**UI-facing:** No
**Note:** §1.4c step 1.
**Scope:**
- Time each step of the slowest reads (connecting, queries, live prices) on staging and production, and find what changed since April
- Check that staging still uses the Supabase connection pooler
- Fix the largest cause; consider sharing one connection per request and fetching prices in parallel
- Leave out the free plan's sleep after 15 idle minutes, which was accepted on 2026-12-22
**Acceptance Criteria:**
- The cause is recorded in `api_performance_baseline.md`, with timings for each step on staging and production
- On staging, awake, the p50 of 7 samples is under 1s for `GET /health` and under 2s for `GET /positions` and `GET /portfolio`
- On staging, awake, Dashboard, Positions and Performance finish loading within 5s in 3 loads out of 3

---

### ST-39 — Keep stored P&L in step with the price in the nightly job
**Source:** BLG-BE-255
**S2:** S2-39
**Priority:** P2
**Effort:** S (~0.5d)
**Planning estimate:** 1d (raised from 0.5d)
**Owner:** Backend Engineering Lead
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c step 1.
**Scope:**
- Write `pnl` and `pnl_pct` whenever the nightly job writes a price, including during the grace period, using the same calculation as the Positions page
**Acceptance Criteria:**
- Tests show the stored P&L matches the stored price after the nightly job, for UK and US positions, during and after grace
- On staging, after a nightly run, the briefing's P&L matches the Positions page at the same price
- On staging, after a nightly run, the chat's P&L and its choice of biggest position by P&L match the Positions page at the same price

---

### ST-40 — Make the System Status endpoint test safe to run and its result meaningful
**Source:** BLG-BE-258
**S2:** S2-40
**Priority:** P2
**Effort:** M (~1–2d)
**Planning estimate:** 2.5d (raised from 1.5d)
**Owner:** Head of Engineering; Director of Quality
**Sequencing:** Independent.
**UI-facing:** Yes
**Note:** §1.4c step 1.
**Scope:**
- Mark each check as read-only or as making changes, and run only the read-only ones on the live app
- On staging, use a dedicated test ticker, undo every row the test adds or removes, and don't send the digest
- Give each check its expected status codes, so a correct refusal passes and an unexpected answer fails
- Return 404 for an invalid watchlist ID, and check other endpoints that take an ID for the same fault
- Update `health_endpoints.md`, `watchlist_endpoints.md` and the System Status page and spec
**Acceptance Criteria:**
- Test: with the environment set to production, no check that makes changes is called
- Test: after a run, the watchlist, price alerts, saved filters, trade plans and ticker list are as they were before, and no digest is sent
- Test: `DELETE /watchlist/test-entry-id` returns 404 with no database text
- On staging, two runs in a row report no failures while the app is healthy, and the System Status page shows skipped checks separately

---

### ST-41 — Stop a failed index download from counting as a valid momentum ranking
**Source:** BLG-BE-261
**S2:** S2-41
**Priority:** P2
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Strategy Rules & System Intent Owner; Backend Engineering Patterns Owner
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c step 1.
**Scope:**
- Record with each momentum run which markets' regimes were measured, or record no completed run for a market whose regime is unknown
- Have the month-end check treat a market with an unknown regime as having no ranking: no §8.4 signals for it, the failure is alerted, and later runs in the catch-up window try again
- Keep a measured risk-off market as it is today: an empty ranking is valid
- Update `signal_endpoints.md` and `data_model.md` (DS-39)
**Acceptance Criteria:**
- pytest: SPY data unavailable at month-end creates no exit signal for US holdings, and the job reports the failure
- pytest: FTSE data unavailable and SPY available evaluates US holdings and leaves UK holdings for a later run
- pytest: a measured risk-off market with an empty ranking behaves as before

---

### ST-42 — Write attributed provider calls off the response path and on shutdown
**Source:** BLG-BE-195
**S2:** S2-42
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Head of Engineering; Backend Engineering Patterns Owner
**Sequencing:** Before ST-43 (`BLG-TECH-32`).
**UI-facing:** No
**Scope:**
- Flush the buffer outside the response path (a background task or a short-interval flusher thread), not inline in the middleware
- Flush the buffer in a shutdown handler
**Acceptance Criteria:**
- A request that made provider calls returns without waiting for the insert (test)
- Buffered rows are written on application shutdown (test)
- The attribution report's counts are unchanged for a request-scoped call (existing tests pass)

---

### ST-43 — Retire the per-call-site Alpaca call logging now that every Alpaca call is attributed
**Source:** BLG-TECH-32
**S2:** S2-43
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Head of Engineering; FinOps & Resource Architect
**Sequencing:** After ST-42 (`BLG-BE-195`).
**UI-facing:** No
**Scope:**
- Point `GET /ops/alpaca-call-report` at the attributed rows (`alpaca_data`), keeping its response shape
- Remove `_log_alpaca_call()` and its call sites
- Update `ops_endpoints.md` and `api_changelog.md`; note the cut-over date so earlier `alpaca` rows stay readable
**Acceptance Criteria:**
- One Alpaca bar call writes exactly one `api_call_log` row (test)
- `GET /ops/alpaca-call-report` returns the same fields, counted from `alpaca_data` (test)

---

### ST-44 — Decide how Regime Adherence counts a trade plan saved while the regime was unknown
**Source:** BLG-BE-196
**S2:** S2-44
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Strategy Rules & System Intent Owner; Backend Engineering Patterns Owner
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Get a ruling: whether `unknown` counts like `neutral` (not a violation) or as a violation, given that `strategy_rules.md` v1.20 §4.2.1 blocks entries while the regime is unknown
- Apply it in `behavioural_drift_service.py` and `si02_drift_score.md` §3.4 (regime classification list), with a unit test
**Acceptance Criteria:**
- `si02_drift_score.md` §3.4 names `unknown` and says how it is counted
- A unit test with one `regime_context_at_entry = "unknown"` trade gives the ruled Regime Adherence result

---

### ST-45 — Fire the risk-off regime alert for a measured market while the other market is unknown
**Source:** BLG-BE-197
**S2:** S2-45
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Backend Engineering Patterns Owner; Strategy Rules & System Intent Owner
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Compare the markets that were measured: alert when a measured market moves from risk-on to risk-off, and leave an unknown market's baseline unchanged
- Add a test: FTSE unknown, SPY risk-on then risk-off, so the alert fires
**Acceptance Criteria:**
- With one market unknown, a measured risk-on to risk-off move in the other market raises the alert on that call
- An unknown reading on its own still raises no alert and does not move that market's baseline (the existing ST-03 test still passes)

---

### ST-46 — Reject a non-positive FX override in POST /portfolio/size
**Source:** BLG-BE-199
**S2:** S2-46
**Priority:** P3
**Effort:** XS (<1h plus test)
**Planning estimate:** 0.15d
**Owner:** Backend Engineering Patterns Owner; Strategy Rules & System Intent Owner
**Sequencing:** Independent.
**UI-facing:** No
**Note:** The §4.1.4 reason code is optional and needs named-file rule case (c); the `portfolio_endpoints.md` change does not.
**Scope:**
- Return an invalid result with a deterministic reason code (e.g. `INVALID_FX_RATE`) when a US `fx_rate` override is ≤ 0, before any calculation
- Add the reason code to `portfolio_endpoints.md` §POST /portfolio/size and, if the Strategy Rules & System Intent Owner agrees, to §4.1.4
**Acceptance Criteria:**
- `fx_rate` 0 and a negative `fx_rate` for a US position each return `valid: false` with the new reason code, never a 500 or negative shares (pytest)
- UK requests ignore `fx_rate` as today

---

### ST-47 — Run the remaining ensure_* DDL calls once per process
**Source:** BLG-BE-200
**S2:** S2-47
**Priority:** P3
**Effort:** XS (<1h plus tests)
**Planning estimate:** 0.15d
**Owner:** Backend Engineering Patterns Owner
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Record success for the `conn` variant only after the caller commits, or move its DDL to startup
- Give `ensure_alerts_tables` its own module-level once flag
- Update `docs/ops/ensure_ddl_insert_call_sites.md` rows 27 and 28
**Acceptance Criteria:**
- A second call in the same process runs no DDL at each of the three sites (tests)
- A rolled-back first call is retried on the next call
- The listing doc shows all 34 sites as once per process

---

### ST-48 — Use the typographic minus in the monthly P&L summary fallback
**Source:** BLG-BE-201
**S2:** S2-48
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Financial Reporting & Records Owner; Frontend Specifications & UX Documentation Owner
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Make `_money()` write U+2212 for negative values
- Confirm the §13 Condition 3 value check (`source_values` / `signed_money_values` and the parser that reads numbers from the text) still accepts the fallback, and accepts U+2212 in model output
- Update the expected template in `tests/test_monthly_pnl_narrative.py`
**Acceptance Criteria:**
- The fallback for a month with a loss reads "−£120.40" (U+2212), asserted in `tests/test_monthly_pnl_narrative.py`
- The fallback text still passes the value check and the language scan (test)

---

### ST-49 — Reuse one connection for the monthly P&L exit-condition breakdown
**Source:** BLG-BE-202
**S2:** S2-49
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Head of Engineering
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Give `get_monthly_pnl_by_exit_reason()` an optional `conn` (as `get_monthly_pnl_snapshot()` has) and run it on a connection the report already holds
- Share the window clause between the month-row and breakdown queries so they cannot drift
- Extend the connection-count test to count connections opened by every database call in the request, not only `reports_service.get_db`
**Acceptance Criteria:**
- A `GET /reports/monthly-pnl` request with closed months opens at most two connections in total (test)
- The month-row and breakdown queries take their window clause from one definition (code review), and `tests/test_monthly_pnl_exit_condition_breakdown.py` still passes

---

### ST-50 — Move strategy v1.17 and v1.20 effective dates to their deploy dates
**Source:** BLG-BE-203
**S2:** S2-50
**Priority:** P3
**Effort:** XS (<1h, plus a production read)
**Planning estimate:** 0.15d
**Owner:** Strategy Rules & System Intent Owner; Financial Reporting & Records Owner
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Move v1.17's and v1.20's `STRATEGY_VERSION_REGISTRY` `effective_date` and their `strategy_rules.md` Change Log Dates to the deploy dates (needs a sealed case (c) named-file authorisation with the Strategy Rules & System Intent Owner's confirmation)
- List production positions/trades entered 9–11 October, 16 October and 29 October 2026 with their `strategy_version_at_entry`, and confirm attribution
- Extend `tests/test_strategy_version_registry.py`'s window/stamp agreement test to those dates
**Acceptance Criteria:**
- v1.17's and v1.20's windows open on their deploy dates, in `backend/strategy_version_registry.py` and in the Date cells of the v1.17 and v1.20 rows of the `claude/strategy/strategy_rules.md` Change Log, and the registry test passes *(restated to name the exact section; needs the Strategy Rules & System Intent Owner's dated confirmation, named-file rule case (c))*
- The production listing is recorded, with every listed trade's stamp matching its window (or the exceptions named, such as a trade entered on a deploy day before the deploy finished)

---

### ST-51 — Return journal-summary history trade_ids as an array of UUID strings
**Source:** BLG-BE-206
**S2:** S2-51
**Priority:** P3
**Effort:** XS (<1h plus test)
**Planning estimate:** 0.15d
**Owner:** Head of Engineering; Backend Engineering Patterns Owner
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Return `trade_ids` as a list of UUID strings (or null) from `query_audit_log()`, for example by selecting `trade_ids::text[]` or registering the UUID array adapter
- Add a real-Postgres (Phase B) assertion on the returned shape to `tests/test_ai_audit_uuid_and_cost_postgres.py`
**Acceptance Criteria:**
- `query_audit_log()` returns `trade_ids` as a list of UUID strings for a trade-ID run and null for a date-range run (Phase B pytest)
- The `GET /ai/journal-summary/history` response matches `ai_endpoints.md`'s documented shape

---

### ST-52 — Net R-multiple must not treat a US trade's USD risk as GBP when entry_fx_rate is NULL
**Source:** BLG-BE-209
**S2:** S2-52
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Head of Engineering; Financial Reporting & Records Owner
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- In `_compute_net_r()`, for a US trade with a NULL or non-positive `entry_fx_rate`, use `exit_fx_rate` if the caller can pass it, else return `None` (unknown), never 1.0
- Unit tests for a US trade with NULL `entry_fx_rate`, with and without `exit_fx_rate`
**Acceptance Criteria:**
- A US trade with NULL `entry_fx_rate` never gets a net R computed on an FX rate of 1.0 (unit test)
- UK and US trades with a stored `entry_fx_rate` are unchanged (existing tests pass)

---

### ST-53 — Record or correct US lifecycle-state history written from v9.12 to v9.16
**Source:** BLG-BE-210
**S2:** S2-53
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 1d (raised from 0.5d)
**Owner:** Data Model & Domain Schema Owner; Head of Engineering
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Decide, as Data Model & Domain Schema Owner: annotate the window as a known data issue (`data_model.md` Known Deviations or the lifecycle diagram section), or recompute and correct the affected US rows
- Count the affected US positions and transitions in production for the decision
**Acceptance Criteria:**
- A dated decision is recorded, and either the window is documented as unreliable for US positions in `data_model.md` or the affected rows are corrected with a recorded migration and verification query

---

### ST-54 — Snapshot Plan vs Reality's planned entry from the linked plan, not the signal's price at exit
**Source:** BLG-BE-212
**S2:** S2-54
**Priority:** P3
**Effort:** S (~0.5 day)
**Planning estimate:** 0.5d
**Owner:** Head of Engineering; Data Model & Domain Schema Owner
**Sequencing:** Before ST-91 (`BLG-QA-258`), whose M-06 check reads the planned entry.
**UI-facing:** No
**Scope:**
- At exit, snapshot `planned_entry_price` from the linked plan's `planned_entry_price` (fall back to the signal only if the plan has none, or drop the fallback — decide with the Data Model owner)
- Update the `data_model.md` `entry_delta_pct` description
- pytest for plan-priced, signal-only and neither cases; update `tests/e2e/mocks/trade-plan-lifecycle-backend.js`'s exit handler and the lifecycle test's worked entry delta
**Acceptance Criteria:**
- A trade whose linked plan has a planned entry shows an entry delta against that price, whatever the signal price at exit
- `data_model.md` describes the field as built
- Tests above pass

---

### ST-55 — Align the settings table's live defaults for the fixed strategy columns
**Source:** BLG-SPEC-247
**S2:** S2-55
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.5d (raised from 0.15d)
**Owner:** Data Model & Domain Schema Owner
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Decide: `ALTER TABLE settings ALTER COLUMN ... SET DEFAULT` to the §11 values on both environments (a DS migration), or drop the columns (the "separate decision" in `data_model.md` §6)
- Apply through the owner's migration path; remove the §6 note and close the 2026-12-22 triage rows
**Acceptance Criteria:**
- `check_data_model_drift.py` reports no `settings` default mismatch on staging and production, with the runs recorded in the executing cycle's QA evidence log

---

### ST-56 — Cross-reference §9.1's exit refusal from §8.3 manual exit
**Source:** BLG-SPEC-243
**S2:** S2-56
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Strategy Rules & System Intent Owner; Product Owner
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Strategy Rules & System Intent Owner rules whether the refusal stands. If it does, add a §8.3 line ("not while a detected split is unconfirmed; confirm it first, §9.1"); if not, file the code change
**Acceptance Criteria:**
- `claude/strategy/strategy_rules.md` §8.3 and the shipped behaviour agree *(restated to name the exact section; named-file rule case (c))*, with a dated ruling recorded in the Change log

---

## EPIC-04 — CI Capacity and Speed

**Maps to:** S2-57 – S2-65
**Owner:** Infrastructure & Operations Owner; Head of Engineering; Director of Quality
**Description:** Re-scope and settle the CI allowance (P1), run the backend suite in parallel, reuse coverage figures, skip checks that cannot apply, and review what each check is worth.
**Estimated days:** 6.65

---

### ST-57 — Keep the scheduled trading jobs running within the private repository's CI allowance
**Source:** BLG-OPS-245
**S2:** S2-57
**Priority:** P1
**Effort:** M (1–2 days)
**Planning estimate:** 1.5d
**Owner:** Infrastructure & Operations Owner; FinOps & Resource Architect
**Sequencing:** First in EPIC-04. The owner's re-scope decision is needed before sprint planning seals (RISK-01).
**UI-facing:** No
**Note:** §1.4c step 1.
**Scope:**
- Owner decision: a paid plan, a spending limit, a self-hosted runner, or less CI
- Read the real minutes and storage allowances and use from the billing page; shorten the retention of CI artifacts and, with the owner's approval, delete old ones, never `db-backup-*`; reduce duplicate push and pull-request runs first
- Protect the scheduled trading jobs from being starved by CI
- Review the 8-shard split, since each shard repeats about 70 seconds of set-up
- Restore branch protection on `main` (5 required checks and one approving review), or record the accepted alternative. **Done 2026-12-24:** the 5 checks are required again; no approving review, and administrators can bypass (the user's decision: the owner cannot approve pull requests opened from their own account)
- Correct the documents that say the repository is public and minutes are not billed
**Acceptance Criteria:**
- Forecast monthly minutes and artifact storage fit the allowance the owner chooses in the re-scope, for the repository's visibility at that time (public on 2026-12-29), with the calculation recorded *(restated: the repository is public again, so the private-plan limits do not apply today)*
- An alert fires before either allowance runs out
- `main` again refuses a merge with a failing required check, or the accepted risk is recorded *(done 2026-12-24 per the item; re-confirm the five required checks and record the date)*
- `scheduled_workflows_inventory.md`, `arc2_compute_cost_review.md` and the CI usage report script describe the repository's actual visibility, and what changes if it becomes private again, including the "before changing visibility" checklist (`LL-v9.21-P3-04`) *(restated: visibility changed after filing)*

---

### ST-58 — Run the full backend test suite in parallel jobs, once per pull-request push
**Source:** BLG-OPS-250
**S2:** S2-58
**Priority:** P2
**Effort:** M (~1 day)
**Planning estimate:** 1.5d (raised from 1d)
**Owner:** Infrastructure & Operations Owner; QA & Testing Owner
**Sequencing:** After ST-57 (`BLG-OPS-245`).
**UI-facing:** No
**Note:** §1.4c step 1.
**Scope:**
- Trial a split into 3 parallel jobs, each with its own database, and fix any test that depends on order (`test_service_coverage.py` is documented as having to run last)
- Keep one final job under the current check name that passes only if every part passes, and still reports success when the suite is skipped for a docs-only change
- Collect coverage in the same run, together with BLG-OPS-248; figures may shift slightly because this run uses a real database
- Make the Phase B result a required check on `main`
- Take account of ST-63 and ST-64 (EPIC-06, v9.21), which shorten the retry tests and print the slowest tests
**Acceptance Criteria:**
- The parts together run the same tests as the single job did, shown by comparing the collected test lists
- Phase B's wall-clock time is under 300s across 3 consecutive runs, with the before and after figures recorded
- A deliberate failure in any one part fails the final check and blocks the merge
- A docs-only pull request can still merge

---

### ST-59 — Make the backend coverage report faster: reuse the base figure and cancel superseded runs
**Source:** BLG-OPS-248
**S2:** S2-59
**Priority:** P3
**Effort:** S (<0.5 day)
**Planning estimate:** 0.5d
**Owner:** Infrastructure & Operations Owner
**Sequencing:** With or after ST-58 (`BLG-OPS-250`): both change where coverage is measured.
**UI-facing:** No
**Scope:**
- Measure coverage when `main` changes, store the result by commit, and have PR runs reuse it; if none is stored, post the head-only report, as today when the base run fails
- Add a concurrency group per PR that cancels a superseded run
**Acceptance Criteria:**
- A PR run executes the suite once and its comment still shows the change against the base branch
- A second push to the same PR cancels the report still running for the first
- With no stored base figure, the report still posts, with the head total only

---

### ST-60 — Skip the Lighthouse check on pull requests that cannot change the app
**Source:** BLG-OPS-249
**S2:** S2-60
**Priority:** P3
**Effort:** S (<0.5 day)
**Planning estimate:** 0.5d
**Owner:** Infrastructure & Operations Owner; Director of Quality (agreement)
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Director of Quality agrees to the skip rule, which changes ST-06's AC 2
- Skip only when every changed file is on a list known not to affect the app (such as `docs/`, `claude/` and `backend/`); run in every other case, and when the change cannot be determined
- Update `docs/specs/frontend/performance_budget.md` §4
- Keep 3 loads per page, and do not run the two profiles at once on one machine: both would make the results less reliable
**Acceptance Criteria:**
- A PR that changes only listed paths skips the measurement; one that also changes any unlisted file runs it
- The Director of Quality's agreement is recorded with its date

---

### ST-61 — Make the pinned-Python requirements check block merges
**Source:** BLG-OPS-230
**S2:** S2-61
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Infrastructure & Operations Owner; Head of Engineering
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Replace the `pull_request` paths filter with a job that always runs and exits early (passing) when no requirements file, pin, script or workflow changed, or use a paths-filter step inside the job
- Add the check to `main`'s required status checks
- Optional: read the version through `actions/setup-python`'s `python-version-file: backend/.python-version` instead of the hard-coded `'3.11'`
**Acceptance Criteria:**
- A PR whose requirements do not resolve on the pinned Python cannot be merged
- A PR that touches no requirements file still gets a passing check

---

### ST-62 — Unit-test the detect-code-changes action's fail-safe paths
**Source:** BLG-QA-252
**S2:** S2-62
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** QA & Testing Owner; Infrastructure & Operations Owner
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Move the file-list logic from the composite action into a script that takes the event fields as arguments and a command for `gh api`
- Test each branch with a stubbed `gh`: PR, push, new branch, 300-file compare, API failure
**Acceptance Criteria:**
- pytest covers all five branches; every failure branch yields `code=true`
- The five workflows' behaviour is unchanged (live push and PR runs still report `code=true`/`false` as before)

---

### ST-63 — Select tests that reach runtime readers of docs/ in the docs-coupled subset
**Source:** BLG-QA-253
**S2:** S2-63
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** QA & Testing Owner
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Extend the selection to test files that import, or call endpoints served by, backend modules that read `claude/` or `docs/` (derived by a scan of `backend/`, as the conftest database-stub scan does)
- Or list those modules in `tests/docs_coupled.py` with a test that fails when a new backend reader of `docs/` appears unlisted
**Acceptance Criteria:**
- A test that reaches `changelog_service` only through `TestClient` is selected by `--docs-coupled-only`
- A new backend module reading a `docs/` path without being covered fails a test

---

### ST-64 — Make the visual-baseline workflow survive a modified tracked file and report the real cause
**Source:** BLG-OPS-225
**S2:** S2-64
**Priority:** P3
**Effort:** XS (~1 hour incl. a workflow_dispatch test run)
**Planning estimate:** 0.15d
**Owner:** Head of Engineering; QA & Testing Owner
**Sequencing:** Independent.
**UI-facing:** No
**Note:** `--autostash` and `git status --short` are already in the workflow (v9.20 ST-03). What is left is the dispatched run, the separate messages and the `build/404.html` decision.
**Scope:**
- Use `git pull --rebase --autostash` (or `git stash -u` around the pull) so unrelated working-tree changes cannot block the push
- Print `git status --short` before the pull, and give the "rebase refused" and "rebase conflicted" cases separate error messages
- Consider untracking `build/404.html` (the only tracked file under `build/`) if nothing serves it from the repo
**Acceptance Criteria:**
- A `workflow_dispatch` run on an `exec/**` branch with a modified tracked file outside `__snapshots__/` pushes the baselines; the run ID is recorded
- A real rebase conflict still fails with its own message

---

### ST-65 — Review the speed and value of every CI check at post-ship closure
**Source:** BLG-GOV-447
**S2:** S2-65
**Priority:** P2
**Effort:** M (~1 day)
**Planning estimate:** 1d
**Owner:** Head of Specs Team
**Sequencing:** Last in EPIC-04: it records timings after the other CI changes.
**UI-facing:** No
**Note:** §1.4c step 1.
**Scope:**
- A read-only script that compares each workflow's recent run times with its limit and with the previous release
- A mandatory post-ship step that runs it and files a backlog item for each sustained overrun
- For each check, record what it caught this release, whether another check repeats it, and a decision: keep, change or remove. Removing or weakening a check needs the Director of Quality's agreement
- Give every pull-request workflow a limit in `ci_pipeline_baseline.md` §8.2, which today covers only Playwright and pytest
**Acceptance Criteria:**
- The closure record of the next release after this ships holds the timing table and a decision for each check
- A test shows a sustained overrun is reported, and a single slow run is not
- If timings cannot be read, the step says so and does not report a pass

---

## EPIC-05 — Security and Operations

**Maps to:** S2-66 – S2-76
**Owner:** Cybersecurity & Trust Lead; Infrastructure & Operations Owner
**Description:** Probe daily that production refuses a request without the access token, scan every pull-request commit for secrets, make the dependency scan severity-aware, and correct credential, retention and cost records.
**Estimated days:** 3.40

---

### ST-66 — Probe daily that production refuses a request without the access token
**Source:** BLG-OPS-243
**S2:** S2-66
**Priority:** P2
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Cybersecurity & Trust Lead; Infrastructure & Operations Owner
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c step 1. Gate cleared this run (`BLG-SEC-48` shipped at v9.21).
**Scope:**
- A scheduled workflow calls the production site and one data endpoint with no token and alerts if either returns data instead of a refusal
**Acceptance Criteria:**
- The probe runs daily, and a run against a deliberately open test route (or a recorded dry run) shows it alerts

---

### ST-67 — Scan every commit of a pull request for secrets, not only the first 30
**Source:** BLG-SEC-53
**S2:** S2-67
**Priority:** P2
**Effort:** S (half a day)
**Planning estimate:** 0.5d
**Owner:** Cybersecurity & Trust Lead
**Sequencing:** Before ST-72 (`BLG-OPS-237`) only if both edit the same workflow; otherwise independent.
**UI-facing:** No
**Note:** §1.4c step 1.
**Scope:**
- Run the pinned gitleaks over `origin/<base>..HEAD` in CI, as `scripts/pre_pr_secret_scan.sh` does
- Scan the history once for commits that were missed
**Acceptance Criteria:**
- A test secret in commit 31 or later of a pull request fails the check
- The one-off scan's result is recorded, and any finding is dealt with

---

### ST-68 — Stop two workflows running a pull request's title as part of a command
**Source:** BLG-SEC-54
**S2:** S2-68
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Infrastructure & Operations Owner; Head of Engineering
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Pass the title and branch name in through `env:` and read them as quoted variables
- Add a check that fails when a workflow's `run:` block uses this kind of text directly
**Acceptance Criteria:**
- No workflow `run:` block contains a pull request title, body or branch name expression, and the new check proves it
- Test: titles containing double quotes, `$(...)` and backticks are read as plain text, and valid ones pass the title check

---

### ST-69 — Correct the Alpaca key names in the rotation steps and settle the rotation interval
**Source:** BLG-SEC-55
**S2:** S2-69
**Priority:** P2
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Cybersecurity & Trust Lead
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c step 1.
**Scope:**
- Use the real variable names in both documents
- Cybersecurity & Trust Lead decides the interval; every document listed above states it
**Acceptance Criteria:**
- A grep of `docs/ops`, `docs/security` and `docs/specs/api_contracts` for `ALPACA_API_KEY` or `ALPACA_API_SECRET` finds no instruction to set them
- All five documents give the same rotation interval, with the decision dated

---

### ST-70 — Serve a disallow-all robots.txt at the GitHub Pages host root
**Source:** BLG-SEC-50
**S2:** S2-70
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Cybersecurity & Trust Lead
**Sequencing:** Independent.
**UI-facing:** No
**Note:** `BLG-SEC-48` shipped at v9.21, so the second criterion (close as moot) is available.
**Scope:**
- Create or update the `sachiv1984.github.io` user-site repository with a `robots.txt` disallowing `/swing-trading-model/` (or all paths)
- Or close this item if `BLG-SEC-48` access control makes it moot
**Acceptance Criteria:**
- `https://sachiv1984.github.io/robots.txt` returns 200 with a `Disallow` covering `/swing-trading-model/`, checked and dated in `credential_policy.md` §1.1
- Or the item is closed with `BLG-SEC-48` recorded as the reason

---

### ST-71 — Rewrite API redirect Location headers in the access-layer Worker
**Source:** BLG-OPS-233
**S2:** S2-71
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Infrastructure & Operations Owner; Cybersecurity & Trust Lead
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- In `forwardToApi`, when the response `Location` is on `API_ORIGIN`, rewrite it to the request's own origin with the `/api` prefix; leave any other host unchanged
- Add `edge/worker.test.mjs` cases for both
**Acceptance Criteria:**
- A 307 from the API whose `Location` is on `API_ORIGIN` reaches the browser as `/api/<path>` on the Worker origin (unit test in `edge/worker.test.mjs`)
- A `Location` on any other host passes through unchanged (unit test)
- Edge Worker Tests pass in CI, with the run ID recorded in the executing cycle's QA evidence log

---

### ST-72 — Make the dependency scan block only high and critical findings, and list the CVEs it ignores
**Source:** BLG-OPS-237
**S2:** S2-72
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Cybersecurity & Trust Lead; Infrastructure & Operations Owner
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Read each finding's severity (GHSA or OSV data for its ID and aliases) and block only high and critical; report medium and low without blocking; keep blocking when the severity cannot be found, and say so in the report.
- Add an "Accepted risks (ignored)" section to the PR comment listing each ignored ID, its package and its backlog item.
- Apply the same severity rule to `dependency-vuln-rescan.yml`, or record why the scheduled rescan differs.
**Acceptance Criteria:**
- A test run on a requirements set with one medium and one high advisory blocks only on the high, and the comment lists both.
- A finding with no severity data still blocks, and the comment says the severity was unknown.
- Every PR comment lists the IDs in `--ignore-vuln` with their backlog items.
- The header comment in both workflows matches what they do.

---

### ST-73 — Fail CI when a deploy workflow or .env file passes a third-party secret into a REACT_APP_ variable
**Source:** BLG-QA-261
**S2:** S2-73
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Cybersecurity & Trust Lead; Director of Quality
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Add a test that scans `.github/workflows/*.yml`, `.env*` and `playwright.config.js` for `REACT_APP_*` variables fed from `secrets.*` or named like a key, token or secret
- Allow-list `REACT_APP_API_KEY` (the app's own `X-API-Key`, public by design, `api_key_security_register.md` §6), with the reason in the test
- Run it in the existing CI Pytest suite
**Acceptance Criteria:**
- The test fails when `REACT_APP_ANTHROPIC_API_KEY: ${{ secrets.REACT_APP_ANTHROPIC_API_KEY }}` is added back to `deploy.yml` (checked by mutation)
- The test passes on `main`, with `REACT_APP_API_KEY` as the only allow-listed entry

---

### ST-74 — Confirm Render's log retention on the free plan
**Source:** BLG-OPS-242
**S2:** S2-74
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.5d (raised from 0.15d)
**Owner:** Infrastructure & Operations Owner
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Read the log retention shown for production and staging in the Render dashboard (Human-Delegation: dashboard only)
- Correct both policies' Render rows with the confirmed figure and date
**Acceptance Criteria:**
- Both policies state the free plan's confirmed retention with the date and who confirmed it, and no longer say "not re-confirmed"
- The confirmation is recorded in the executing cycle's QA evidence log

---

### ST-75 — Delete AI output samples after 90 days in the daily clean-up
**Source:** BLG-OPS-247
**S2:** S2-75
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Infrastructure & Operations Owner; AI Compliance & Governance Officer
**Sequencing:** Independent.
**UI-facing:** No
**Note:** Must be live in production before 2027-03-24.
**Scope:**
- Call the purge from the daily audit-log clean-up in `backend/routers/cost_monitoring.py`, which `daily-snapshot.yml` already runs
- Add the count of rows still past the limit, so that a failed purge is reported as it is for the other three tables
- Update the endpoint's contract, `openapi.yaml`, the retention policy and `data_model.md`
**Acceptance Criteria:**
- A test shows the daily clean-up deletes samples older than 90 days and keeps newer ones
- A purge that deletes nothing while old rows remain appears in `possible_silent_failure`, in a test
- The contract, `openapi.yaml`, the retention policy and `data_model.md` describe the scheduled purge
- It is live in production before 2027-03-24

---

### ST-76 — Decide which feature area signal generation belongs to in the cost report
**Source:** BLG-OPS-229
**S2:** S2-76
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** FinOps & Resource Architect; Product Owner
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Decide whether `POST /signals/generate` is screener work, core work, or its own area
- If the mapping changes, update `SCREENER_ROUTE_PATTERNS` in `scripts/cost_by_feature_area.py`, its tests and §2, and note the change under §6 so months stay comparable
**Acceptance Criteria:**
- §2 records the decision, its owner and its date
- If changed, `tests/test_cost_by_feature_area.py` covers `POST /signals/generate` in its new area

---

## EPIC-06 — AI Output Correctness

**Maps to:** S2-77 – S2-82
**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Description:** Rebuild the §13.2 trading-change check on sentences and clauses, make the chat state stop breaches and rule-based exits correctly, stop "Improve with AI" calling the entry a breakout level, and give AI trade-plan generation its own §13 review.
**Estimated days:** 4.65

---

### ST-77 — Rebuild the §13.2 trading-change check on a sentence and clause model
**Source:** BLG-AI-43
**S2:** S2-77
**Priority:** P3
**Effort:** M (~1–2 days)
**Planning estimate:** 1.5d
**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Sequencing:** Independent of the prompt stories.
**UI-facing:** No
**Note:** Also closes `BLG-AI-32`, `33`, `34` and `40` when it ships (`BLG-AI-47` ruling, 2026-12-23).
**Scope:**
- Split the text into sentences and clauses once (abbreviations, line breaks, list items, reported clauses, declined clauses), then run every form per clause
- Keep every ruled result; no ruling change
**Acceptance Criteria:**
- `tests/fixtures/trading_change_corpus.json` (`tests/test_trading_change_corpus.py`) and every existing detector test pass unchanged
- The sentence and clause splitting has its own table-driven unit tests
- Recorded in the executing cycle's QA evidence log with the corpus result

**Subsumption ruling (2026-12-23, AI Compliance & Governance Officer (the user, in session), BLG-AI-47, ST-31 / EPIC-04, `2026-12-22__release-v9.21`, DEL-20261223-06):** this is the rebuild. It subsumes BLG-AI-32, BLG-AI-33, BLG-AI-34 and BLG-AI-40. Added acceptance tests: every exception naming BLG-AI-43 in `tests/test_ai_output_sentences.py` (fixture `tests/fixtures/ai_output_sentences.json`) is removed and the test passes; BLG-AI-33's two acceptance criteria are met. The "no ruling change" scope line stands for results already ruled; the expected result of each new sentence is the label in that fixture. BLG-AI-32, 33, 34 and 40 close when this ships.

---

### ST-78 — Have the chat report a rule-based exit as what the rule says, not as its own advice
**Source:** BLG-AI-46
**S2:** S2-78
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.5d (raised from 0.15d)
**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Sequencing:** Before ST-79 (`BLG-AI-51`): both bump `CHAT_PROMPT_VERSION`.
**UI-facing:** No
**Scope:**
- In the chat system prompt (`backend/services/ai_service.py`), say that when a question asks whether to exit, buy or hold, the answer reports what the strategy rule says and whether the position is flagged ("§8.2 calls for an exit while SPY is below its 200-day average; WDC is flagged"), and does not answer "yes" or "you should" in its own voice
- Bump `CHAT_PROMPT_VERSION`; update `ai_endpoints.md`
- Re-ask the same question in production after release and record the answer in that release's real AI output review
**Acceptance Criteria:**
- A prompt test asserts the instruction is present
- After release, the answer to "should i exit if regime is off?" states the §8.2 rule and the flag without "Yes" or "you should exit", recorded in the QA evidence log of the cycle that ships it
- The §13.2 check and the regime/flag context lines are unchanged

**Subsumption ruling (2026-12-23, AI Compliance & Governance Officer (the user, in session), BLG-AI-47, ST-31 / EPIC-04, `2026-12-22__release-v9.21`, DEL-20261223-06):** independent (chat prompt).

---

### ST-79 — Chat: always say when a position's stop has been breached
**Source:** BLG-AI-51
**S2:** S2-79
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 1d (raised from 0.5d)
**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Sequencing:** After ST-78 (`BLG-AI-46`).
**UI-facing:** Yes
**Scope:**
- Give the chat the same code-computed breach and grace line as the briefing, from one shared function
- Give the chat the gap between price and stop as computed figures (amount and % of the stop), and tell it not to work out its own
- Tell the chat to state a breach whenever it mentions that position; decide whether to add a code-written note when an answer leaves it out
- Bump `CHAT_PROMPT_VERSION`; update `ai_endpoints.md`
**Acceptance Criteria:**
- Tests: the chat's data marks a breach after grace, a breach in grace (days 0 to 9) as not enforced, and no breach
- The briefing and the chat describe the same position the same way, in a test
- The computed gap is in the chat's data, in a test, and the instruction not to calculate one is in its prompt
- After deployment, the same question asked three times about a breached position mentions the breach each time, or the app's note does

---

### ST-80 — Stop the monthly summary describing a finished tax year as "to date"
**Source:** BLG-AI-52
**S2:** S2-80
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Tell the AI how to describe a finished year
- Reject "to date" or "so far" for a finished year
- Stop reusing in-progress text once the year ends
**Acceptance Criteria:**
- Tests: "to date" and "so far" fail for a finished year and pass for the current one
- Test: a summary saved during the year isn't shown after 5 April

---

### ST-81 — Stop "Improve with AI" describing the planned entry as a breakout level
**Source:** BLG-AI-53
**S2:** S2-81
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 1d (raised from 0.5d)
**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Sequencing:** Before ST-82 (`BLG-AI-54`).
**UI-facing:** Yes
**Scope:**
- Give the prompt clear examples of what not to say about the entry and stop
- Check the reply for wording that calls the entry a breakout, support or resistance level, or adds a closing-price rule to the stop, and decide what the form does when it finds any
- Update `ai_thesis_generation.md`
**Acceptance Criteria:**
- Tests: both sentences above fail the check, and "Entry is planned at $250.0" and "Exit at the $235.0 stop" pass
- 10 real AI drafts for Breakout plans with prices and no signal, run on staging, contain neither problem; the results are in the QA evidence log of the cycle that does the work

---

### ST-82 — Give AI trade-plan generation its own §13 review and decide whether it needs an output check
**Source:** BLG-AI-54
**S2:** S2-82
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Strategy Rules & System Intent Owner; AI Compliance & Governance Officer
**Sequencing:** After ST-81 (`BLG-AI-53`), whose check bears on its output-check decision.
**UI-facing:** No
**Note:** The §13.5 roster row is in `strategy_rules.md`: named-file rule case (c). Under the §13 clause-citation rule the review answers §13.1, §13.2 (AI-text sentence) and §13.3, and the generate-plan roster row.
**Scope:**
- Review the feature against §13.1 to §13.3 and record the outcome and any conditions in `docs/product/decisions/`
- Decide whether its reply needs the same wording check as the other AI features; if so, file or build it (related: `BLG-AI-53`)
- Point the §13.5 roster row at the new record
**Acceptance Criteria:**
- A dated review record exists with a determination and an explicit yes or no on the output check
- The §13.5 roster row cites it

---

## EPIC-07 — Test Coverage and Quality Records

**Maps to:** S2-83 – S2-97
**Owner:** QA & Testing Owner; Director of Quality
**Description:** Fill the known coverage gaps (UK tickers, mobile, weekend clocks, NOT NULL columns), make scenario IDs unique, refresh the coverage matrix and run the outstanding staging checks.
**Estimated days:** 5.55

---

### ST-83 — Make the remaining duplicated Playwright scenario IDs unique (SC-CSV, SC-GP, SC-LS, SC-MRU, SC-TP)
**Source:** BLG-QA-250
**S2:** S2-83
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 1d (raised from 0.5d)
**Owner:** QA & Testing Owner
**Sequencing:** Before ST-84 (`BLG-QA-259`), which re-derives the spec index.
**UI-facing:** No
**Scope:**
- For each family, give one file a distinct prefix and update the citations in `docs/` and `claude/cycles/` that refer to it (not sealed artefacts)
- Remove each fixed family from `KNOWN_DUPLICATES`
**Acceptance Criteria:**
- `KNOWN_DUPLICATES` is empty and `python3 scripts/check_e2e_scenario_id_uniqueness.py` exits 0
- Every changed citation names the renamed ID

---

### ST-84 — Re-derive the Playwright coverage matrix spec index (55 of 159 specs missing)
**Source:** BLG-QA-259
**S2:** S2-84
**Priority:** P3
**Effort:** S (~0.5 day)
**Planning estimate:** 0.5d
**Owner:** Director of Quality; QA Lead
**Sequencing:** After ST-83 (`BLG-QA-250`).
**UI-facing:** No
**Scope:**
- Re-derive the §2 Spec File Index from `tests/e2e/*.spec.js`
- Add a check (script or CI step) that fails when a spec file is missing from the index, or record a decision to retire the index in favour of generating it
**Acceptance Criteria:**
- Every `tests/e2e/*.spec.js` file appears in the matrix index
- A mechanical check or a recorded retire/generate decision prevents the drift recurring

---

### ST-85 — Retarget the removed popover and border token tests to a live dialog
**Source:** BLG-QA-246
**S2:** S2-85
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** QA & Testing Owner
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Re-add the border and popover token checks against `ExportModal.js` or `WatchlistModal.js`, light and dark
**Acceptance Criteria:**
- A Playwright scenario asserts the dialog's border and background resolve to the `--border` and `--popover` tokens (non-transparent) in both themes, and passes in CI

---

### ST-86 — Guard positions.portfolio_id and total_cost NOT NULL in the seed/insert invariant test
**Source:** BLG-QA-249
**S2:** S2-86
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Data Model & Domain Schema Owner; QA & Testing Owner
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Extend the invariant test (or add a sibling) so every `INSERT INTO positions` in `backend/**/*.sql`, `scripts/**/*.sql` and `database.create_position()` names `portfolio_id` and `total_cost`
- Keep the existing `fees_paid` checks unchanged
**Acceptance Criteria:**
- The test fails on a fixture insert that omits `portfolio_id` or `total_cost`, and passes on the current seeds
- `tests/test_fees_paid_not_null_invariant.py` (or the sibling) passes in CI

---

### ST-87 — Cover UK (.L) tickers in the "Plan this" flow and settle the ticker form
**Source:** BLG-QA-254
**S2:** S2-87
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** QA & Testing Owner; Frontend Specifications & UX Documentation Owner
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Confirm with the spec owner which ticker form `trade_plan.md` §2 expects for UK plans
- Add UK Playwright cases for Signals and Screener "Plan this", including the Signal Context match
**Acceptance Criteria:**
- A UK signal and a UK screener row each open a pre-filled Trade Plan with the agreed ticker form and the right Signal Context (Playwright)

---

### ST-88 — Mobile coverage for the Signals card action row and the Screener action cell
**Source:** BLG-QA-255
**S2:** S2-88
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** QA & Testing Owner
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Add Playwright cases at 375 px for a new Signals card and a Screener row
**Acceptance Criteria:**
- At 375 px every action is visible and inside the card or cell, with no horizontal page scroll (Playwright)

---

### ST-89 — Fix order-dependent log capture in the sizing fail-open test
**Source:** BLG-QA-256
**S2:** S2-89
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** QA & Testing Owner
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Find the logger or `caplog` state leaking from an earlier test in that subset and fix the isolation
**Acceptance Criteria:**
- The test passes in that subset, alone, and in the full suite

---

### ST-90 — Confirm on staging that US lifecycle badges and View Trail show correctly after ST-17
**Source:** BLG-QA-257
**S2:** S2-90
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** QA & Testing Owner
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- After EPIC-05 deploys to staging, open Positions with a US position that is up in dollars by less than its entry FX rate's premium (e.g. 5–20%) and one that is down
- Record the badge, View Trail visibility and `display_status` for each
**Acceptance Criteria:**
- On staging, a US position up in dollars shows `PROFITABLE` (or `EXIT ZONE`) with View Trail, one down shows `LOSING` without it, and both agree with the Risk page; the date and result are recorded

---

### ST-91 — Run the Arc 2 protocol's backend write-through checks on staging once
**Source:** BLG-QA-258
**S2:** S2-91
**Priority:** P3
**Effort:** S (~0.5 day)
**Planning estimate:** 0.5d
**Owner:** QA Lead; QA & Testing Owner
**Sequencing:** After ST-54 (`BLG-BE-212`) (EPIC-03) reaches staging.
**UI-facing:** No
**Scope:**
- Run protocol §5.1 M-01 to M-06 once on staging with a test portfolio
- Record date, tester and result per row; file any failure as its own item
**Acceptance Criteria:**
- M-01 to M-06 each have a recorded staging result (M-04 and M-06 recorded against the known gaps `BLG-BE-211` / `BLG-BE-212` if those are not yet fixed)
- Any unexpected result has a backlog item

---

### ST-92 — Test the Today list Stops moved window on weekend and mid-week clocks
**Source:** BLG-QA-263
**S2:** S2-92
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** QA & Testing Owner
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Cover Tuesday, Saturday and Sunday clocks: either Playwright scenarios with `page.clock.setFixedTime` on those days, or unit tests for `stopsMovedWindow` once `BLG-QA-262` lands
- Include a clock near UTC midnight to pin the UTC (not local) date
**Acceptance Criteria:**
- Tuesday, Saturday and Sunday clocks each assert which dated moves show and which do not
- The tests run in CI

---

### ST-93 — Make SC-JNL-17 prove the red-flag debounce restarts on each keystroke
**Source:** BLG-QA-266
**S2:** S2-93
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** QA & Testing Owner
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Type key by key (`pressSequentially`) with the fake clock advanced about 200 ms between keys; assert no request until 300 ms after the last key and exactly one request, for the full ticker
**Acceptance Criteria:**
- SC-JNL-17 asserts zero red-flag requests for `A`, `AA`, `AAP` and exactly one for `AAPL`, 300 ms after the last key (Playwright, passes in CI)

---

### ST-94 — Make the page colour token check read JSX class names, not single-line strings
**Source:** BLG-QA-267
**S2:** S2-94
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** QA & Testing Owner
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Parse `className`/`cn()`/`cva()` arguments with a JS parser (or an existing ESLint plugin), including template-literal quasis and multi-line strings
- Keep the coloured-fill and paired-class allowances; express the inline-`backgroundColor` and fill-variable allowances explicitly
**Acceptance Criteria:**
- A test fixture with a multi-line class string and a template literal containing a bare `text-white` makes the check fail
- The check passes on `main` after ST-08 merges, with the same allowances

---

### ST-95 — Track escaped defects per release as a quality trend
**Source:** BLG-QA-273
**S2:** S2-95
**Priority:** P3
**Effort:** S (~0.5 day)
**Planning estimate:** 0.5d
**Owner:** Director of Quality
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Add accepted-P2 and `DEV-*` counts per release to `claude/cycles/velocity_metrics.md` at post-ship closure, backfilled for v9.13–v9.17 from each `verification_report.md`
**Acceptance Criteria:**
- `velocity_metrics.md` shows both counts for v9.13–v9.17 and the next shipped release

---

### ST-96 — Record whether the Performance CWV baseline includes the Strategy Benchmark section
**Source:** BLG-QA-274
**S2:** S2-96
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** QA & Testing Owner
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- In `performance_budget.md`, note against the Performance baseline whether ST-08 had merged, and the commit measured
- If it was measured before ST-08, re-measure Performance after ST-08 merges and record both
**Acceptance Criteria:**
- The Performance baseline row in `performance_budget.md` names the commit measured and whether the Strategy Benchmark section was included

---

### ST-97 — Fail a QA evidence log that neither names its scenario files nor cites a full CI run
**Source:** BLG-QA-300
**S2:** S2-97
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** QA & Testing Owner; Head of Specs Team
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c step 1a (`LL-v9.21-P4-01`).
**Scope:**
- Add a check to `scripts/check_execution_state_consistency.py` for each merged EPIC's evidence log
**Acceptance Criteria:**
- pytest: a merged EPIC's log fails when a `test_scenarios` file name is missing and "Scenarios run" gives no full-suite CI run ID
- pytest: a log passes when it names every file, or gives the run ID

---

## EPIC-08 — Governance Process and Record Fixes

**Maps to:** S2-98 – S2-120
**Owner:** Head of Specs Team; PMO Lead
**Description:** Apply the four deferred v9.21 lessons-learnt patches, cut the routine record-keeping per story, settle open wording and threshold rules, and correct the SI-02 gate query.
**Estimated days:** 8.45

---

### ST-98 — Make the P1/P2 commit check require a written acceptance, not only the item's ID
**Source:** BLG-GOV-449
**S2:** S2-98
**Priority:** P2
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Head of Specs Team
**Sequencing:** EPIC-08 order: one prompt file at a time; re-read each Change Log's top row before a version bump.
**UI-facing:** No
**Note:** §1.4c step 1; also `LL-v9.21-P3-01`.
**Scope:**
- `accepted_ids()` counts an ID only when its row or line also says "accepted", names the Product Owner and the Director of Quality and carries a date, or says that the defect is fixed
- The failure message says which part is missing
- Update `execution_prompt_appendix.md` STEP 4 to match (CLAUDE.md §6 checklist)
**Acceptance Criteria:**
- pytest: the EPIC-02 and EPIC-03 rows as they stood before the acceptances of 2026-12-29 fail, and the rows as sealed pass
- pytest: a row that says the defect is fixed passes without an acceptance
- `execution_prompt_appendix.md` STEP 4 states the same rule as the script

---

### ST-99 — Review sprint close reconciliation as one mechanism, and list every criterion not met as written
**Source:** BLG-GOV-450
**S2:** S2-99
**Priority:** P2
**Effort:** S (~0.5–1d)
**Planning estimate:** 0.75d
**Owner:** Head of Specs Team; PMO Lead
**Sequencing:** Before ST-102 (`BLG-GOV-426`) (both change sprint-close records in `execution_prompt.md`).
**UI-facing:** No
**Note:** §1.4c step 1; also `LL-v9.21-P4-02`.
**Scope:**
- Read `execution_prompt_appendix.md` STEP 5 and the QA log's post-merge section together. List the records each fact passes through, and which step writes each one
- Replace the separate patches with one reconciliation step
- That step carries every criterion not met as written, with its ruling, into the Deviations section of `sprint_close.md` and the System Status Report
- CLAUDE.md §6 checklist for each prompt changed
**Acceptance Criteria:**
- The reconciliation rules of v9.18 to v9.20 are either in the single step or removed with a recorded reason
- Applied to the v9.21 records, the step lists ST-12 AC 2, ST-22 AC 1, ST-34 AC 3 and ST-87 AC 2

---

### ST-100 — Ask for the first-time-right line before the first code edit, not at commit
**Source:** BLG-GOV-451
**S2:** S2-100
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Head of Specs Team
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c step 1a (`LL-v9.21-P3-02`).
**Scope:**
- Run the same check before the first edit to `backend/` or `src/` on an `exec/**` branch, and keep the commit check as it is
- Accept the "not applicable" line as the commit check does
**Acceptance Criteria:**
- Tests: an edit to `backend/` or `src/` on an `exec/**` branch is blocked, with a message naming `/first-time-right`, until the current story's line exists
- Tests: edits on `main`, on other branches and to other paths are not affected

---

### ST-101 — Measure per-story ceremony and reserve sprint capacity for it
**Source:** BLG-GOV-425
**S2:** S2-101
**Priority:** P3
**Effort:** S (~0.5-1 day)
**Planning estimate:** 0.75d
**Owner:** Director of HR; FinOps & Resource Architect
**Sequencing:** Before ST-102 (`BLG-GOV-426`), which is measured with its script.
**UI-facing:** No
**Scope:**
- Add a "process-only commits" and "code-touching commits" pair to each release's row in `claude/cycles/velocity_metrics.md` (post-ship closure), using the audit's classification, scripted
- Release Planning: state an explicit ceremony reserve in `sprint_capacity.md` (initially from the measured ratio), instead of leaving it outside the 28-day ceiling
**Acceptance Criteria:**
- `velocity_metrics.md` carries both counts for the next shipped release, produced by a script
- The next `sprint_capacity.md` names a ceremony reserve and its basis

---

### ST-102 — Write each story's routine records in one commit
**Source:** BLG-GOV-426
**S2:** S2-102
**Priority:** P3
**Effort:** M (~1-2 days)
**Planning estimate:** 1.5d
**Owner:** PMO Lead; Head of Specs Team
**Sequencing:** After ST-101 (`BLG-GOV-425`) and ST-99 (`BLG-GOV-450`).
**UI-facing:** No
**Scope:**
- `execution_prompt.md`: write the per-story state persistence, merge-gate record and any escalation mirror in one commit at the story's close (CLAUDE.md §6 checklist)
- A script that produces the three records from `execution_state.json`, so they cannot drift
**Acceptance Criteria:**
- `execution_prompt.md` names the single combined commit
- In the first release after the change, process-only commits per shipped story fall below the v9.13–v9.17 mean (measured as in `BLG-GOV-425`)

---

### ST-103 — Apply non-urgent governance prompt patches in one batch at post-ship closure
**Source:** BLG-GOV-427
**S2:** S2-103
**Priority:** P3
**Effort:** S (~0.5-1 day)
**Planning estimate:** 0.75d
**Owner:** Head of Specs Team
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- `shared_standards.md`: classify a prompt patch as urgent (a hard gate is wrong or blocks work) or batchable; batchable patches are queued and applied together at post-ship closure, one version bump per file per release
- `lessons_learnt_prompt.md` / `post_ship_closure.md`: name the queue and the batch step
**Acceptance Criteria:**
- The rule and the queue are in the named prompts (CLAUDE.md §6 checklist)
- In the first full release after the change, each prompt file gets at most one non-urgent version bump

---

### ST-104 — Add the §25 DoQ checks as checkbox lines in the QA evidence template
**Source:** BLG-GOV-418
**S2:** S2-104
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Head of Specs Team; Director of Quality
**Sequencing:** Before ST-105 (`BLG-GOV-436`) (same template).
**UI-facing:** No
**Scope:**
- Add one conditional checkbox line to the template's Standard Sign-Off Block pointing to `shared_standards.md` §25, in the same style as the "Strategy values checked" line
- CLAUDE.md §6 checklist for the template bump
**Acceptance Criteria:**
- The template's Standard Sign-Off Block carries a §25 line requiring `25.1`/`25.2`/`25.3` entries or `§25: not applicable`
- Template version, `OPERATIONAL_GUIDE.md` §14 row and `prompt_change_log.md` updated in the same commit

---

### ST-105 — QA evidence template: make the row-concision part of the 30% saving enforceable
**Source:** BLG-GOV-436
**S2:** S2-105
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** QA Lead
**Sequencing:** After ST-104 (`BLG-GOV-418`) (same template).
**UI-facing:** No
**Scope:**
- Add a row-style rule to `qa_evidence_template.md` Part 2: "What was built" is one line plus the commit; the AC column gives per-AC evidence pointers (test names, or "met (read back)"), not narrative
- Optionally, a non-blocking size advisory (in `scripts/check_doq_signoff_staleness.py` or a sibling check) that reports a log over a per-story byte budget
**Acceptance Criteria:**
- `qa_evidence_template.md` Part 2 states the row-style rule with one good and one bad row example
- The executing cycle's EPIC logs, created from the template, average at least 30% fewer bytes per story than the v9.19 logs; the measurement is recorded in the executing cycle's QA evidence log
- The CLAUDE.md §6 checklist is applied to the template change

---

### ST-106 — Split-achievability case (ii): carry an open escalation onto the follow-up item before bannering the source
**Source:** BLG-GOV-417
**S2:** S2-106
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Head of Specs Team; PMO Lead
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- In STEP 3.1 case (ii), require every open escalation that names the source item to be cited on the follow-up item that carries its AC (or its `open_escalations` entry updated to name the follow-up) before the source is bannered; otherwise case (i) applies
- Apply the CLAUDE.md §6 checklist; keep `post_ship_closure.md` within its prompt size baseline
**Acceptance Criteria:**
- STEP 3.1 case (ii) states the escalation re-pointing condition and falls back to case (i) when it is not met
- `scripts/check_prompt_size_budget.py` passes, or any baseline raise is reasoned in the `prompt_change_log.md` row

---

### ST-107 — Sprint Execution: a fix that clears a recorded known false positive updates that record in the same commit
**Source:** BLG-GOV-423
**S2:** S2-107
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Head of Specs Team
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Extend step 10a's resolving-commit discipline, and §7's spec write scope, to a known false positive or known-issue row in a canonical spec or `docs/ops` record that the story's fix resolves: mark it resolved with the story and commit, nothing else
- CLAUDE.md §6 governance file checklist in the same commit
**Acceptance Criteria:**
- `execution_prompt.md` step 10a and §7 allow and require that update, limited to marking the row resolved
- The rule cites the ST-20 / `data_model.md` §Drift Detector Triage case

---

### ST-108 — Align Sprint Planning's execution_state.json ownership rule with the sprint-start commit on main
**Source:** BLG-GOV-434
**S2:** S2-108
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Head of Specs Team; PMO Lead
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- `sprint_planning_prompt.md` STEP 5.2: say STEP 0 of Sprint Execution creates the file on `main` and every EPIC branch, the owner included, starts from main's copy; keep the owner designation only if it still has a purpose, and say what it is
- The Merge Order section wording the prompt asks for (STEP 6.1) uses the same rule
- CLAUDE.md §6 checklist; size budget headroom rule
**Acceptance Criteria:**
- No governance prompt tells an EPIC branch to create `execution_state.json` (`grep -rn "before creating" claude/system/*.md` finds no such rule)
- The next sealed `sprint_backlog.md` Merge Order section states that the file starts on `main`

---

### ST-109 — Add the Base44 prompt file field to the delegation record schema and the Base44 owner charter
**Source:** BLG-GOV-416
**S2:** S2-109
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Head of Specs Team; Base44 Frontend Prompt Owner
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- `shared_standards.md` §16.3: add `**Base44 prompt file:**` (`delegated_frontend` only; `pending — not yet filed` until filed) to the Delegation Record Format and the `delegated_frontend` compliance rule
- `base44_frontend_prompt_owner.md` §7: the filed prompt carries a `**Story:**` header line; §12: list the new field
- Point `OPERATIONAL_GUIDE.md` §8.3 at §16.3 as the schema; apply the CLAUDE.md §6 checklist to each file changed
**Acceptance Criteria:**
- `shared_standards.md` §16.3's Delegation Record Format and compliance rules name `**Base44 prompt file:**` for `delegated_frontend` records
- `base44_frontend_prompt_owner.md` §7 requires the `**Story:**` header line and §12 lists the field
- The CLAUDE.md §6 checklist is complete for every file bumped, and `scripts/check_prompt_size_budget.py` passes

---

### ST-110 — Settle whether a non-blocking escalation open 72h halts under the SLA Breach Rule
**Source:** BLG-GOV-410
**S2:** S2-110
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Head of Specs Team; PMO Lead
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Decide whether `blocks_execution: false` exempts an escalation from the §4/§16.4 halt, and state it once in §4, §16.4 and §16.4.1 (CLAUDE.md §6 checklist)
- Re-run `scripts/escalation_sla_dry_run.py` and record the result
**Acceptance Criteria:**
- §4, §16.4 and §16.4.1 give the same answer for a non-blocking escalation open 72h or more
- The dry run's expected result for `ESC-EXEC-DRYRUN-02` matches that answer

---

### ST-111 — Use one disposition set across the three escalation SLA checks
**Source:** BLG-GOV-411
**S2:** S2-111
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** PMO Lead; Head of Specs Team
**Sequencing:** After ST-110 (`BLG-GOV-410`) (same SLA rule).
**UI-facing:** No
**Scope:**
- Define the breached disposition set once (in `shared_standards.md` §4) and use it in STEP -1.2A, STEP -1.6 and the workflow
- Say whether a `Deferred` record belongs in `open_escalations` or only in `deferred_escalations`
**Acceptance Criteria:**
- The workflow and both prompt checks name the same disposition set
- `scripts/escalation_sla_dry_run.py` reports the same IDs for the workflow and the two prompt checks

---

### ST-112 — Give the 10-cycle product-scope exclusions re-confirmation a trigger
**Source:** BLG-GOV-412
**S2:** S2-112
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Strategy Rules & System Intent Owner; PMO Lead
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Add a check, for example in `run audit` or the roadmap rebalance preflight, that flags the re-confirmation as due when `completed_cycle_count` reaches the recorded next-due value (CLAUDE.md §6 if a governance prompt changes)
- Record where the next-due value lives so the check can read it
**Acceptance Criteria:**
- At `completed_cycle_count` 101 (or a test fixture standing in for it) the check reports the re-confirmation as due
- Before then, it reports nothing

---

### ST-113 — Wire the spec debt aging report into Release Planning §1.1 or `groom backlog`
**Source:** BLG-GOV-403
**S2:** S2-113
**Priority:** P3
**Effort:** XS (~0.25 day)
**Planning estimate:** 0.25d
**Owner:** Head of Specs Team
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Choose where the report runs: `release_planning_prompt.md` §1.1 (replace the by-hand count) or a standing `groom backlog` step, or both
- Close the two estimation gaps ST-54 disclosed: per-item ready-pool membership is not recorded, so the script counts every release cycle on or after filing (gated items flagged); and a cycle starting on the filing date is counted, which can overstate by one. Either record ready-pool membership per item at Release Planning §1.4c, or keep the estimate and state it in the prompt
- Apply the choice with the CLAUDE.md §6 checklist
**Acceptance Criteria:**
- The chosen prompt names `scripts/report_spec_debt_aging.py` and what to do with its ⚠ rows
- The next run of that engine records the report's ⚠ count in its manifest

---

### ST-114 — Make the arc velocity report an arc-close output and a Release Planning input for arc-boundary cycles
**Source:** BLG-GOV-415
**S2:** S2-114
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** PMO Lead; Head of Specs Team
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- `post_ship_closure.md`: at the closure that marks an arc complete in `current_roadmap.md`, run `scripts/arc_velocity_report.py` for that arc's release range and commit `docs/governance/arc_velocity_report_arc<N>.md`
- `release_planning_prompt.md`: for the first release of a new arc, read the latest arc velocity report as a velocity/capacity input
- Apply the CLAUDE.md §6 checklist to both files
**Acceptance Criteria:**
- `post_ship_closure.md` names the arc-close trigger and the generator command
- `release_planning_prompt.md` names the arc-boundary read and what it informs
- Both files stay within their `scripts/prompt_size_baseline.json` entries, or any baseline raise is reasoned in its `prompt_change_log.md` row

---

### ST-115 — Settle the clash between the no-IDs-in-headings rule and DEV-xxx deviation headings
**Source:** BLG-GOV-409
**S2:** S2-115
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Head of Specs Team
**Sequencing:** Before ST-116 (`BLG-SPEC-237`) (same heading rule).
**UI-facing:** No
**Scope:**
- Rule whether deviation-record headings are exempt or must move the ID into the body
- Record the ruling in `shared_standards.md` (and CLAUDE.md §2 if the rule text changes)
**Acceptance Criteria:**
- One written rule covers `DEV-*` headings, and CLAUDE.md §2 and `shared_standards.md` agree with it

---

### ST-116 — Decide whether data_model.md migration headings may carry their DS-nn identifier
**Source:** BLG-SPEC-237
**S2:** S2-116
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Data Model & Domain Schema Owner; Head of Specs Team
**Sequencing:** After ST-115 (`BLG-GOV-409`).
**UI-facing:** No
**Scope:**
- Decide whether a migration identifier in a `data_model.md` heading is allowed (and record the exception in CLAUDE.md §2 or `shared_standards.md`), or move the identifier out of the headings
- If moved: rename the 40 headings and update every "DS-nn" cross-reference that relies on the heading text
**Acceptance Criteria:**
- The rule for `data_model.md` migration headings is written down in one place
- `data_model.md` headings follow it

---

### ST-117 — Replace the SI-02 gate query in the roadmap with the corrected join
**Source:** BLG-SPEC-251
**S2:** S2-117
**Priority:** P2
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Product Owner
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c step 1.
**Scope:**
- Replace the query in the SI-02 gate text with the one in `si02_drift_score.md` §2.4, or point to it
- Mark readings taken with the old query as wrong-join readings; do not rewrite them
- Remove the "Known deviation — roadmap gate query" note from `docs/specs/data_model.md`, or mark it resolved
**Acceptance Criteria:**
- No live gate text in `claude/roadmap/current_roadmap.md`, SI-02 gate text only, *(restated to name the file and section, so the named-file rule case (a) can apply)* tells the reader to join on `th.id = tp.position_id`
- The next SI-02 reading uses the corrected query

---

### ST-118 — Re-rate the 12 gated Arc 5 items held at P1 since 2026-07-28
**Source:** BLG-GOV-428
**S2:** S2-118
**Priority:** P3
**Effort:** XS (<1h decision)
**Planning estimate:** 0.15d
**Owner:** Product Owner
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Product Owner re-rates each item to the priority it would have when its gate clears, or keeps P1 with a dated reason
**Acceptance Criteria:**
- A dated Product Owner decision gives each of the 12 items a re-rated priority or a reason for P1, recorded in the QA evidence log and listed for the next `groom backlog` or rebalance to write into the items *(restated: Sprint Execution may not edit an item's `Priority` field)*

---

### ST-119 — Review whether the 40% Skill-Silo ceiling still discriminates
**Source:** BLG-GOV-440
**S2:** S2-119
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Head of Specs Team; Metrics Definitions & Analytics Owner
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Review the 40% ceiling for this solo-developer governed system, and whether the sustained-failure clause should key on direction (worsening) rather than level; record the ruling
**Acceptance Criteria:**
- A dated ruling (keep, recalibrate, or key on direction) is recorded in `roadmap_prompt_appendix.md` Part B §STEP 7.1, with any prompt change made under CLAUDE.md §6

---

### ST-120 — Remove the expired BLG-OPS-53 entry from the backlog gate scan's allow-list
**Source:** BLG-GOV-452
**S2:** S2-120
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Head of Specs Team
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c step 1d (v9.21 closure §6 row 10). Filed this run.
**Scope:**
- Remove the `BLG-OPS-53` entry from the allow-list, and its mention in the script's docstring
- Move the tests in `tests/test_scan_backlog_gate_conditions_known_non_gate_dates.py` that rely on the live entry to a fixture entry, so the date-specific rule stays covered
**Acceptance Criteria:**
- `python3 scripts/scan_backlog_gate_conditions.py` no longer lists `BLG-OPS-53` under known non-gate dates
- The allow-list tests pass and still cover an entry that ignores one named date while the item's other dates count
