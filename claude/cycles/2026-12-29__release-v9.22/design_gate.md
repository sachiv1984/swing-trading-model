**Owner:** PMO Lead
**Class:** Planning Document (Class 4)
**Status:** Active
**Last Updated:** 2026-12-29
**Cycle:** 2026-12-29__release-v9.22

# Design Gate Record — 2026-12-29__release-v9.22

## Gate Status: PASSED

Completed: 2026-12-29
PMO Lead: confirmed
Head of UX & Design: confirmed (agent-mediated, Design Gate Engine)
Product Owner: confirmed (the user, in session, 2026-12-29). The Product Owner approved all 11 design records, the spec changes and the classifications, and made the decisions below. ST-16 and ST-19 are also recorded as the Strategy Rules & System Intent Owner's rulings, given by the user in that capacity:
- **ST-28:** a failed Regenerate keeps the stored AI summary, with a note, when the figures are the same and it still passes today's checks.
- **ST-16:** the Exit Zone badge stays at a fixed 2R.
- **ST-19:** the checks run again when shares, entry price or stop differ from the plan by more than 5%.
- **ST-06 to ST-11, ST-14 and ST-19:** the small display changes are built in v9.22, not filed for later.
- **ST-10 and ST-11:** the Positions strip shows only real warnings, and a failed check says so with Retry.
- **ST-29:** the portfolio value view returns (a Dashboard line and a Performance chart, both later items); the allocation chart does not.
- **ST-32:** the yearly profit bar chart is retired.

All 120 items are classified and cleared. None is blocked.

| Classification | Count | Items |
|----------------|-------|-------|
| Design Required | 26 | ST-01, ST-02, ST-06, ST-07, ST-08, ST-09, ST-10, ST-11, ST-12, ST-14, ST-16, ST-18, ST-19, ST-21, ST-22, ST-23, ST-26, ST-28, ST-30, ST-31, ST-32, ST-33, ST-40, ST-46, ST-79, ST-81 |
| Design Pre-Approved | 11 | ST-05, ST-13, ST-15, ST-20, ST-24, ST-25, ST-27, ST-29, ST-34, ST-36, ST-37 |
| Design Not Applicable | 83 | All other items |

**Classification notes:**
- **ST-46 is Design Required although the slice marks it as not UI-facing.** Without a message for its new reason code, the sizing widget would show nothing.
- **ST-13 and ST-27 are Pre-Approved because the change has shipped.** A test remains on each.
- **ST-29 is Pre-Approved.** The decision was made here and nothing is built in this release.
- **ST-16 and ST-32 are Design Required** because their decision could have changed the screen. Both were decided here, with no display change.
- **ST-34 and ST-36 are Pre-Approved with a condition**, and 11 items are Not Applicable with a condition (addendum).

## Item Classification Summary

| Item ID | Title | Classification | Rationale | Design Artefact | Frontend Spec | Gate Status | Confirmed by |
|---------|-------|----------------|-----------|-----------------|---------------|-------------|--------------|
| ST-01 (BLG-FE-378) | Fix the Prospective Heat Calculator: it shows no result and treats US prices as pounds | Design Required | Broken panel; new Market input, error state | `docs/design/2026-12-29__release-v9.22/heat-calculator/decision_record.md` | `pages/risk_dashboard.md` v0.1.18 → v0.1.19 (§7); `pages/research_view.md` v1.5 → v1.6 (data sources) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-02 (BLG-FE-366) | Say on the tax-year report that HMRC's share-matching rules are not applied | Design Required | New statement on the page, PDF and CSV | `docs/design/2026-12-29__release-v9.22/tax-share-matching/decision_record.md` | `pages/reports.md` v0.35 → v0.36 (§Disclaimer Banner) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-03 (BLG-TECH-33) | Make the ESLint 9 flat config load an ESLint-9-compatible react-hooks plugin | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-04 (BLG-TECH-34) | Split src/pages/Positions.js into smaller modules | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-05 (BLG-FE-289) | Share the breach test and exit pills across the Positions decision-first table | Design Pre-Approved | Shared code; pills and test unchanged | N/A | `pages/positions.md` v2.45 (locked) | ✅ Cleared | Head of UX & Design + Product Owner |
| ST-06 (BLG-SPEC-232) | Decide one basis for the Positions "To stop" % so it matches the Risk Dashboard | Design Required | Displayed figure changes source | `docs/design/2026-12-29__release-v9.22/positions-stop-cells/decision_record.md` §1 | `pages/positions.md` v2.44 → v2.45 (§Stop Distance) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-07 (BLG-SPEC-233) | Decide where an in-grace position already below its stop sorts on Positions | Design Required | Row order and cell wording change | `docs/design/2026-12-29__release-v9.22/positions-stop-cells/decision_record.md` §2 | `pages/positions.md` v2.44 → v2.45 (§Urgency Order) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-08 (BLG-SPEC-234) | Settle three grace display rules left open by the single grace view | Design Required | Wording and day count | `docs/design/2026-12-29__release-v9.22/grace-and-warning-strip/decision_record.md` §4 | `pages/positions.md` v2.44 → v2.45 (§Grace Period View, §Grace Days Remaining Column); `pages/risk_dashboard.md` v0.1.18 → v0.1.19 (§5.2) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-09 (BLG-SPEC-235) | Decide whether the grace view lists positions whose grace has just ended | Design Required | Which rows are listed and counted | `docs/design/2026-12-29__release-v9.22/grace-and-warning-strip/decision_record.md` §3 | `pages/positions.md` v2.44 → v2.45 (§Grace Period View); `pages/risk_dashboard.md` v0.1.18 → v0.1.19 (§5.2) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-10 (BLG-SPEC-236) | Decide whether a fresh "Data as of" line belongs in the Positions warning strip | Design Required | When the strip shows | `docs/design/2026-12-29__release-v9.22/grace-and-warning-strip/decision_record.md` §1–§2 | `pages/positions.md` v2.44 → v2.45 (§Warning Strip) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-11 (BLG-SPEC-244) | State what a Positions warning strip entry shows when its source query fails | Design Required | New failed-check state | `docs/design/2026-12-29__release-v9.22/grace-and-warning-strip/decision_record.md` §2 | `pages/positions.md` v2.44 → v2.45 (§Warning Strip) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-12 (BLG-SPEC-238) | Reword the Today list Stops moved rules to match how stop moves are recorded | Design Required | Empty-state copy; spec rules corrected | `docs/design/2026-12-29__release-v9.22/today-list-copy/decision_record.md` | `pages/dashboard.md` v4.22 → v4.23 (§1B, §4 Card 5, §4A) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-13 (BLG-FE-291) | Count Dashboard Card 3 with the same in-grace rule as the grace view it opens | Design Pre-Approved | Shipped at v9.18; a test remains | N/A | `pages/dashboard.md` v4.23 (locked: §4 Card 3) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-14 (BLG-FE-270) | Make the Trail Stop footnote cover positions at a loss | Design Required | Footnote wording | `docs/design/2026-12-29__release-v9.22/positions-stop-cells/decision_record.md` §3 | `pages/positions.md` v2.44 → v2.45 (§Trail Stop Action) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-15 (BLG-FE-280) | Today list: treat a non-array GET /positions response as an error, not an empty list | Design Pre-Approved | Implements the failed-source state as written | N/A | `pages/dashboard.md` v4.23 (locked: §1B States) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-16 (BLG-SPEC-239) | Decide whether the Exit Zone badge should follow the trade plan's R target instead of a fixed 2R | Design Required | Possible badge change; decided at this gate: fixed 2R | `docs/design/2026-12-29__release-v9.22/positions-stop-cells/decision_record.md` §4 | `pages/positions.md` v2.44 → v2.45 (§Position Lifecycle State Badge) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-17 (BLG-TECH-35) | Add two source guards: a page-size warning and a shared grace predicate lint | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-18 (BLG-FE-269) | Reset the pre-entry acknowledgement when the checks change | Design Required | Changed interaction | `docs/design/2026-12-29__release-v9.22/pre-entry-checks/decision_record.md` §1–§2 | `components/position_form.md` v1.18 → v1.19 (§Pre-Entry Checks); `pages/trade_plan.md` v1.41 → v1.42 (§5e) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-19 (BLG-SPEC-228) | position_form.md: decide whether Trade Entry inputs that differ from the plan snapshot make it stale | Design Required | New rule for when the panel shows | `docs/design/2026-12-29__release-v9.22/pre-entry-checks/decision_record.md` §3 | `components/position_form.md` v1.18 → v1.19 (§Pre-Entry Checks) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-20 (BLG-FE-286) | Label the Trade Entry Risk % and date inputs and the market Select | Design Pre-Approved | Accessible names only; nothing visible | N/A | `components/position_form.md` v1.19 (locked) | ✅ Cleared | Head of UX & Design + Product Owner |
| ST-21 (BLG-FE-283) | Carry entry price and signal from Research View's "Create Trade Plan" | Design Required | Link carries more data | `docs/design/2026-12-29__release-v9.22/plan-path/decision_record.md` §1 | `pages/research_view.md` v1.5 → v1.6 (§4.7) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-22 (BLG-FE-284) | Offer "Start Trade from Plan" right after a new plan is saved | Design Required | Action in a new place | `docs/design/2026-12-29__release-v9.22/plan-path/decision_record.md` §2 | `pages/trade_plan.md` v1.41 → v1.42 (§10.1) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-23 (BLG-UX-09) | Review "Plan this" placement on watchlisted cards and the "§4.1" wording in the suggested-size line | Design Required | Placement change | `docs/design/2026-12-29__release-v9.22/plan-path/decision_record.md` §3 | `pages/signals.md` v0.13 → v0.14 (§"Plan this" Action) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-24 (BLG-SPEC-229) | trade_plan.md §5b: drop the `HAS_AI` gate from the "Improve with AI" description | Design Pre-Approved | Spec text catches up with the app | N/A | `pages/trade_plan.md` v1.42 (edited in-story) | ✅ Cleared | Head of UX & Design + Product Owner |
| ST-25 (BLG-SPEC-227) | trade_history.md: document the `?ticker=` URL filter | Design Pre-Approved | Spec text catches up with the app | N/A | `pages/trade_history.md` v1.29 (edited in-story) | ✅ Cleared | Head of UX & Design + Product Owner |
| ST-26 (BLG-FE-276) | Trade History: show the `?ticker=` banner only where the filter applies | Design Required | Banner wording | `docs/design/2026-12-29__release-v9.22/review-pages/decision_record.md` §1 | `pages/trade_history.md` v1.28 → v1.29 (§Calendar View) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-27 (BLG-FE-285) | Give the Trade History filters, AI summary and view toggle light-theme colours | Design Pre-Approved | Shipped at v9.17; a test remains | N/A | `pages/trade_history.md` v1.29 (locked) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-28 (BLG-FE-272) | Decide whether a failed Regenerate should keep the existing AI monthly summary | Design Required | New outcome and note | `docs/design/2026-12-29__release-v9.22/review-pages/decision_record.md` §2 | `pages/reports.md` v0.35 → v0.36 (§AI Summary) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-29 (BLG-FE-274) | Decide whether the portfolio value and allocation charts removed with the legacy Dashboard should return | Design Pre-Approved | Decision made at this gate; nothing is built in this release | `docs/design/2026-12-29__release-v9.22/review-pages/decision_record.md` §3 | None: `BLG-FE-380` and `BLG-FE-381` carry the later builds | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-30 (BLG-FE-275) | Analytics section link: keep the section in view while sections above it finish loading | Design Required | Timing of a scroll and focus move | `docs/design/2026-12-29__release-v9.22/review-pages/decision_record.md` §4 | `pages/analytics.md` v2.5 → v2.6 (§19.1) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-31 (BLG-FE-267) | Make the Signals "Rebalance Exit" badge meet WCAG AA contrast | Design Required | Badge colour named in the spec | `docs/design/2026-12-29__release-v9.22/colour-and-labels/decision_record.md` §2 | `pages/signals.md` v0.13 → v0.14 (§Month-End Exit Badge) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-32 (BLG-SPEC-246) | Build or retire the Strategy vs backtest P&L bar chart in strategy_benchmark.md §5.2 | Design Required | Chart built or retired; decided at this gate: retired | `docs/design/2026-12-29__release-v9.22/review-pages/decision_record.md` §3 | `pages/strategy_benchmark.md` v0.14 → v0.15 (§5.2 retired) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-33 (BLG-UX-10) | Decide whether the DashboardCard label should stay primary text or return to secondary | Design Required | Label colour | `docs/design/2026-12-29__release-v9.22/colour-and-labels/decision_record.md` §3 | `pages/dashboard.md` v4.22 → v4.23 (§Heading Outline) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-34 (BLG-FE-288) | Move the remaining shared components onto the semantic colour tokens | Design Pre-Approved | Token swap with no intended visual change | N/A | design system tokens (locked) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-35 (BLG-TECH-31) | Replace moment with date-fns on System Status and remove moment | Design Not Applicable | Date text must read the same | N/A | N/A | ✅ Cleared (condition in addendum) | Head of UX & Design + Product Owner |
| ST-36 (BLG-SPEC-226) | navigation.md §Default Expansion: state when the sidebar collapse state resets | Design Pre-Approved | Spec states shipped behaviour | N/A | `navigation.md` (edited in-story) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-37 (BLG-SPEC-241) | Align dashboard.md §1A Earnings Alert click target with the shipped card | Design Pre-Approved | Spec text catches up with the app | N/A | `pages/dashboard.md` v4.23 (edited in-story) | ✅ Cleared | Head of UX & Design + Product Owner |
| ST-38 (BLG-BE-257) | Find and fix the slow data loading on staging and the live app | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-39 (BLG-BE-255) | Keep stored P&L in step with the price in the nightly job | Design Not Applicable | Displayed P&L becomes current; layout unchanged | N/A | N/A | ✅ Cleared (condition in addendum) | Head of UX & Design + Product Owner |
| ST-40 (BLG-BE-258) | Make the System Status endpoint test safe to run and its result meaningful | Design Required | New status, count and note | `docs/design/2026-12-29__release-v9.22/system-status-skipped-checks/decision_record.md` | `pages/system_status.md` v1.5 → v1.6 (§Endpoint Test Results) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-41 (BLG-BE-261) | Stop a failed index download from counting as a valid momentum ranking | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-42 (BLG-BE-195) | Write attributed provider calls off the response path and on shutdown | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-43 (BLG-TECH-32) | Retire the per-call-site Alpaca call logging now that every Alpaca call is attributed | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-44 (BLG-BE-196) | Decide how Regime Adherence counts a trade plan saved while the regime was unknown | Design Not Applicable | Condition if a displayed figure or label changes | N/A | N/A | ✅ Cleared (condition in addendum) | Head of UX & Design + Product Owner |
| ST-45 (BLG-BE-197) | Fire the risk-off regime alert for a measured market while the other market is unknown | Design Not Applicable | Alert timing; no screen changes | N/A | N/A | ✅ Cleared (condition in addendum) | Head of UX & Design + Product Owner |
| ST-46 (BLG-BE-199) | Reject a non-positive FX override in POST /portfolio/size | Design Required | A refused rate needs a message, or the widget shows nothing | none needed: one row in an existing message table | `components/position_form.md` v1.18 → v1.19 (message table); `pages/trade_plan.md` v1.41 → v1.42 (§10.7) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-47 (BLG-BE-200) | Run the remaining ensure_* DDL calls once per process | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-48 (BLG-BE-201) | Use the typographic minus in the monthly P&L summary fallback | Design Not Applicable | Minus sign in generated text | N/A | N/A | ✅ Cleared (condition in addendum) | Head of UX & Design + Product Owner |
| ST-49 (BLG-BE-202) | Reuse one connection for the monthly P&L exit-condition breakdown | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-50 (BLG-BE-203) | Move strategy v1.17 and v1.20 effective dates to their deploy dates | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-51 (BLG-BE-206) | Return journal-summary history trade_ids as an array of UUID strings | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-52 (BLG-BE-209) | Net R-multiple must not treat a US trade's USD risk as GBP when entry_fx_rate is NULL | Design Not Applicable | A displayed R figure is corrected | N/A | N/A | ✅ Cleared (condition in addendum) | Head of UX & Design + Product Owner |
| ST-53 (BLG-BE-210) | Record or correct US lifecycle-state history written from v9.12 to v9.16 | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-54 (BLG-BE-212) | Snapshot Plan vs Reality's planned entry from the linked plan, not the signal's price at exit | Design Not Applicable | A displayed comparison is corrected | N/A | N/A | ✅ Cleared (condition in addendum) | Head of UX & Design + Product Owner |
| ST-55 (BLG-SPEC-247) | Align the settings table's live defaults for the fixed strategy columns | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-56 (BLG-SPEC-243) | Cross-reference §9.1's exit refusal from §8.3 manual exit | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-57 (BLG-OPS-245) | Keep the scheduled trading jobs running within the private repository's CI allowance | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-58 (BLG-OPS-250) | Run the full backend test suite in parallel jobs, once per pull-request push | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-59 (BLG-OPS-248) | Make the backend coverage report faster: reuse the base figure and cancel superseded runs | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-60 (BLG-OPS-249) | Skip the Lighthouse check on pull requests that cannot change the app | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-61 (BLG-OPS-230) | Make the pinned-Python requirements check block merges | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-62 (BLG-QA-252) | Unit-test the detect-code-changes action's fail-safe paths | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-63 (BLG-QA-253) | Select tests that reach runtime readers of docs/ in the docs-coupled subset | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-64 (BLG-OPS-225) | Make the visual-baseline workflow survive a modified tracked file and report the real cause | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-65 (BLG-GOV-447) | Review the speed and value of every CI check at post-ship closure | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-66 (BLG-OPS-243) | Probe daily that production refuses a request without the access token | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-67 (BLG-SEC-53) | Scan every commit of a pull request for secrets, not only the first 30 | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-68 (BLG-SEC-54) | Stop two workflows running a pull request's title as part of a command | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-69 (BLG-SEC-55) | Correct the Alpaca key names in the rotation steps and settle the rotation interval | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-70 (BLG-SEC-50) | Serve a disallow-all robots.txt at the GitHub Pages host root | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-71 (BLG-OPS-233) | Rewrite API redirect Location headers in the access-layer Worker | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-72 (BLG-OPS-237) | Make the dependency scan block only high and critical findings, and list the CVEs it ignores | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-73 (BLG-QA-261) | Fail CI when a deploy workflow or .env file passes a third-party secret into a REACT_APP_ variable | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-74 (BLG-OPS-242) | Confirm Render's log retention on the free plan | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-75 (BLG-OPS-247) | Delete AI output samples after 90 days in the daily clean-up | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-76 (BLG-OPS-229) | Decide which feature area signal generation belongs to in the cost report | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-77 (BLG-AI-43) | Rebuild the §13.2 trading-change check on a sentence and clause model | Design Not Applicable | AI output check; screens unchanged | N/A | N/A | ✅ Cleared (condition in addendum) | Head of UX & Design + Product Owner |
| ST-78 (BLG-AI-46) | Have the chat report a rule-based exit as what the rule says, not as its own advice | Design Not Applicable | AI wording; screens unchanged | N/A | N/A | ✅ Cleared (condition in addendum) | Head of UX & Design + Product Owner |
| ST-79 (BLG-AI-51) | Chat: always say when a position's stop has been breached | Design Required | New note kind in chat answers | `docs/design/2026-12-29__release-v9.22/ai-notes-and-drafts/decision_record.md` §2 | `pages/positions.md` v2.44 → v2.45 (§App-Written Notes) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-80 (BLG-AI-52) | Stop the monthly summary describing a finished tax year as "to date" | Design Not Applicable | AI wording; screens unchanged | N/A | N/A | ✅ Cleared (condition in addendum) | Head of UX & Design + Product Owner |
| ST-81 (BLG-AI-53) | Stop "Improve with AI" describing the planned entry as a breakout level | Design Required | New partial-draft state | `docs/design/2026-12-29__release-v9.22/ai-notes-and-drafts/decision_record.md` §3 | `pages/trade_plan.md` v1.41 → v1.42 (§5b.2) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-82 (BLG-AI-54) | Give AI trade-plan generation its own §13 review and decide whether it needs an output check | Design Not Applicable | §13 review; condition if a check is adopted | N/A | N/A | ✅ Cleared (condition in addendum) | Head of UX & Design + Product Owner |
| ST-83 (BLG-QA-250) | Make the remaining duplicated Playwright scenario IDs unique (SC-CSV, SC-GP, SC-LS, SC-MRU, SC-TP) | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-84 (BLG-QA-259) | Re-derive the Playwright coverage matrix spec index (55 of 159 specs missing) | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-85 (BLG-QA-246) | Retarget the removed popover and border token tests to a live dialog | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-86 (BLG-QA-249) | Guard positions.portfolio_id and total_cost NOT NULL in the seed/insert invariant test | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-87 (BLG-QA-254) | Cover UK (.L) tickers in the "Plan this" flow and settle the ticker form | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-88 (BLG-QA-255) | Mobile coverage for the Signals card action row and the Screener action cell | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-89 (BLG-QA-256) | Fix order-dependent log capture in the sizing fail-open test | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-90 (BLG-QA-257) | Confirm on staging that US lifecycle badges and View Trail show correctly after ST-17 | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-91 (BLG-QA-258) | Run the Arc 2 protocol's backend write-through checks on staging once | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-92 (BLG-QA-263) | Test the Today list Stops moved window on weekend and mid-week clocks | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-93 (BLG-QA-266) | Make SC-JNL-17 prove the red-flag debounce restarts on each keystroke | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-94 (BLG-QA-267) | Make the page colour token check read JSX class names, not single-line strings | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-95 (BLG-QA-273) | Track escaped defects per release as a quality trend | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-96 (BLG-QA-274) | Record whether the Performance CWV baseline includes the Strategy Benchmark section | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-97 (BLG-QA-300) | Fail a QA evidence log that neither names its scenario files nor cites a full CI run | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-98 (BLG-GOV-449) | Make the P1/P2 commit check require a written acceptance, not only the item's ID | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-99 (BLG-GOV-450) | Review sprint close reconciliation as one mechanism, and list every criterion not met as written | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-100 (BLG-GOV-451) | Ask for the first-time-right line before the first code edit, not at commit | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-101 (BLG-GOV-425) | Measure per-story ceremony and reserve sprint capacity for it | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-102 (BLG-GOV-426) | Write each story's routine records in one commit | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-103 (BLG-GOV-427) | Apply non-urgent governance prompt patches in one batch at post-ship closure | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-104 (BLG-GOV-418) | Add the §25 DoQ checks as checkbox lines in the QA evidence template | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-105 (BLG-GOV-436) | QA evidence template: make the row-concision part of the 30% saving enforceable | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-106 (BLG-GOV-417) | Split-achievability case (ii): carry an open escalation onto the follow-up item before bannering the source | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-107 (BLG-GOV-423) | Sprint Execution: a fix that clears a recorded known false positive updates that record in the same commit | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-108 (BLG-GOV-434) | Align Sprint Planning's execution_state.json ownership rule with the sprint-start commit on main | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-109 (BLG-GOV-416) | Add the Base44 prompt file field to the delegation record schema and the Base44 owner charter | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-110 (BLG-GOV-410) | Settle whether a non-blocking escalation open 72h halts under the SLA Breach Rule | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-111 (BLG-GOV-411) | Use one disposition set across the three escalation SLA checks | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-112 (BLG-GOV-412) | Give the 10-cycle product-scope exclusions re-confirmation a trigger | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-113 (BLG-GOV-403) | Wire the spec debt aging report into Release Planning §1.1 or `groom backlog` | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-114 (BLG-GOV-415) | Make the arc velocity report an arc-close output and a Release Planning input for arc-boundary cycles | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-115 (BLG-GOV-409) | Settle the clash between the no-IDs-in-headings rule and DEV-xxx deviation headings | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-116 (BLG-SPEC-237) | Decide whether data_model.md migration headings may carry their DS-nn identifier | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-117 (BLG-SPEC-251) | Replace the SI-02 gate query in the roadmap with the corrected join | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-118 (BLG-GOV-428) | Re-rate the 12 gated Arc 5 items held at P1 since 2026-07-28 | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-119 (BLG-GOV-440) | Review whether the 40% Skill-Silo ceiling still discriminates | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-120 (BLG-GOV-452) | Remove the expired BLG-OPS-53 entry from the backlog gate scan's allow-list | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |

## Blocked Items

None.

## Pre-Approval Checks

The full tables are in each design record under `docs/design/2026-12-29__release-v9.22/`. Each block below names its record's section and says how each gap is closed. Every gap is closed by a story in the slice or by an artefact or spec change; filing a backlog item closed none.

### ST-01 — Heat calculator

`heat-calculator` §2.
- **Data sources:** none missing; the panel read a field the endpoint never returns.
- **Writers:** the UK default holds; both callers now send `market`.
- **Worked examples:** 7 rows, including the pill thresholds. No date rule.
- **Dependent states:** valid, invalid, failed, edited since.
- **Callers:** `base44Client.js:300`, `Research.js:137`. **Gap closed:** Research View added (addendum).

### ST-02 — Share-matching statement

`tax-share-matching` §3.
- **Data sources:** static text.
- **Writers:** the "no matching" claim holds (`reports_service.py:880–886`).
- **Worked examples:** 3 rows across page, PDF and CSV. No date rule.
- **Dependent states:** as the disclaimer banner.
- **Callers:** `main.py:1136`, `:1145`.

### ST-06, ST-07, ST-14, ST-16 — Stop distance, grace order, trail footnote, Exit Zone

`positions-stop-cells` §5.
- **Data sources:** **gap closed by ST-06:** `stop_distance_pct` added to `GET /positions`.
- **Writers:** the FX premise does not hold (addendum); the 2R test exists in one place.
- **Worked examples:** 11 rows, including exactly 5.0%, price equal to stop, last grace day, split pending and exactly 2R. Weekend and UTC midnight covered.
- **Dependent states:** grace, split, risk-off, badge state.
- **Callers:** all readers of the shared module listed; the Risk Dashboard already uses the server figure.

### ST-08, ST-09, ST-10, ST-11 — Grace view and warning strip

`grace-and-warning-strip` §5.
- **Data sources:** every in-grace position is covered; extra alert rows are dropped.
- **Writers:** the stored state and the live flag can differ; the view uses the live flag.
- **Worked examples:** grace days 10, 3, 2, 1, 0 and `null` on four surfaces; data age under, at and well over 4 hours, and unknown. Weekend and UTC midnight covered.
- **Dependent states:** entries, dismissed drawdown, loading and failed sources, `?grace=open`.
- **Callers:** **gap closed in ST-11:** a second drawdown query under the same key (`Positions.js:1140`).

### ST-12 — Stops moved and Recent Activity

`today-list-copy` §2.
- **Data sources:** **gap closed by the copy change:** `GET /trades` returns closed trades only.
- **Writers:** "only the nightly job moves stops" is false (`position_service.py:700`, `:886`); spec corrected.
- **Worked examples:** 9 clock rows: weekday, weekend, Monday, just after UTC midnight, a week old, position closed.
- **Dependent states:** quiet-day line; empty card.
- **Callers:** `TodayList.js:195–212`, `RecentActivityCard.js:46`.

### ST-18, ST-19 — Pre-entry checks

`pre-entry-checks` §4.
- **Data sources:** the plan snapshot holds all three planned values, or `null`.
- **Writers:** snapshot writers listed; claim holds.
- **Worked examples:** 10 rows on difference, including exactly 5% and exactly 24 h; 5 rows on result changes.
- **Dependent states:** save, toggle, Trade Plan save.
- **Callers:** both forms and the unit test; `ComplianceRecheckModal` is separate and unchanged.

### ST-21, ST-22, ST-23 — Plan path

`plan-path` §4.
- **Data sources:** **two contract gaps closed in-story** (addendum): signal status values; planned prices.
- **Writers:** a plan link writes nothing.
- **Worked examples:** 8 rows. No date rule.
- **Dependent states:** plan status; signal status.
- **Callers:** all `planThisUrl` callers; the Start Trade handler.

### ST-26, ST-28, ST-30, ST-32 — Trade History, monthly summary, section link, charts

`review-pages` §5.
- **Data sources:** **gap closed by ST-28:** `kept_previous`.
- **Writers:** one writer of the summary; the bar chart was never built.
- **Worked examples:** 8 Regenerate outcomes; 5 section-link cases. Hash and tax-year boundary covered.
- **Dependent states:** view, page idle state.
- **Callers:** `SectionIndex` also serves Trade Plan. **Gap closed by ST-30:** the lost scroll rule and its missing test.

### ST-31, ST-33 — Badge and card label

`colour-and-labels` §4.
- **Data sources:** none missing.
- **Writers:** no `stop_exit` signal exists; that badge is removed from the spec.
- **Worked examples:** both themes measured. No threshold or date rule.
- **Dependent states:** signal status; card state.
- **Callers:** nine cards through `DashboardCard.js:43`.

### ST-40 — System Status

`system-status-skipped-checks` §2.
- **Data sources:** **gap closed by ST-40:** the skipped count, status and reason.
- **Writers:** only the server decides what is skipped.
- **Worked examples:** 5 rows, including all skipped and none skipped. No date rule.
- **Dependent states:** environment: production, staging, unknown.
- **Callers:** `SystemStatus.js:234`.

### ST-46 — Refused exchange rate

No separate record: one new row in an existing message table.
- **Data sources:** `reason` from `POST /portfolio/size`; the story adds `INVALID_FX_RATE` to `portfolio_endpoints.md`.
- **Writers:** the reason code is written only by the sizing service.
- **Worked examples:** a US rate of 0 or below shows "Enter an exchange rate above zero" on all three surfaces; 0.0001 is accepted; an empty rate uses the live rate; a UK request ignores the rate. No date rule.
- **Dependent states:** the amber message replaces the result, as for the other user-input reasons.
- **Callers:** `PositionSizingWidget.js:127`, `WhatIfSizingPreview.js:98`, `PlanSuggestedSize.js:71`, all through `AMBER_MESSAGES`.

### ST-79, ST-81 — Chat breach note and draft sections

`ai-notes-and-drafts` §4.
- **Data sources:** **gaps closed in-story:** the `stop_breach` kind; `withheld_fields`.
- **Writers:** only code writes notes; one endpoint drafts plans.
- **Worked examples:** 9 rows on the note, including price equal to stop and days 9 and 10; 6 rows on drafts. Weekend prices and UTC days covered.
- **Dependent states:** withheld answer; message cleared on the next click.
- **Callers:** chat route, both chat surfaces, the briefing's breach text, the plan route.

## §13 Boundary Pre-Check

**AI-calling items: no flags.** No item adds an AI-calling endpoint, so the AI endpoint security checklist is not triggered. Each item that touches an existing AI call has a covering §13 review:
- **Monthly summary:** ST-28, ST-48, ST-80. `docs/product/decisions/decisions--2026-10-08__release-v9.11--ST-25-monthly-pnl-narrative-section13-review.md`.
- **Briefing, chat and the shared check:** ST-77, ST-78, ST-79. `docs/product/decisions/decisions--2026-06-24__release-v6.2--BLG-FEAT-50-51-section13-review.md` (`strategy_rules.md` §13.2 AI-text sentence; §13.5 BLG-FEAT-50/51 row). ST-77 also touches the journal summary: `docs/product/decisions/decisions--2026-11-03__release-v9.15--ST-28-journal-summary-section13-reread.md`.
- **Trade-plan draft:** ST-81, ST-82. Covered by the §13.5 plan-generation row; the feature has no review of its own. ST-82 is that review. ST-81 only narrows what the draft may say, so it can go first, as the slice orders.

**Non-AI notes** (recorded, not blocking):
- **ST-07:** order and wording only; an in-grace position is never given an exit suggestion.
- **ST-16:** the badge is a display marker, not a target.

## Notes

### Invocation

The user asked for the design gate "the same as v9.21" after release planning. Read as `run design-gate --cycle 2026-12-29__release-v9.22`, the only active cycle (state `Release_Planning_Complete`).

### Post-gate-correction addendum

`claude/cycles/2026-12-29__release-v9.22/stage4_backlog_slice_addendum.md` was created with 28 entries. Sprint Planning and Sprint Execution read it with the sealed slice. No entry adds or removes an item.

### Capacity to re-check at Sprint Planning

The plan holds 55.90 of 56 days. Building the small changes in-story adds about 1.4 days, and ST-28 now includes a build. ST-12, ST-13, ST-16, ST-23, ST-29, ST-31 and ST-32 are partly or wholly done and should offset this. Sprint Planning re-estimates these stories before it seals.

### Artefacts produced and specs updated

- **Design artefacts:** 11 decision records under `docs/design/2026-12-29__release-v9.22/`.
- **Frontend specs:** 12 updated, each logged in `prompt_change_log.md`: `positions.md` 2.45, `risk_dashboard.md` 0.1.19, `dashboard.md` 4.23, `trade_plan.md` 1.42, `signals.md` 0.14, `trade_history.md` 1.29, `reports.md` 0.36, `analytics.md` 2.6, `strategy_benchmark.md` 0.15, `system_status.md` 1.6, `research_view.md` 1.6, `components/position_form.md` 1.19.

The specs describe the design as it will be after the stories ship. Until then the app behaves as before.

### Obligations passed to Sprint Execution (outside this gate's write scope)

- **New API fields,** each with its contract and `openapi.yaml` in the same commit: `stop_distance_pct` on `GET /positions` (ST-06); `kept_previous` (ST-28); `summary.skipped` and the `skipped` status (ST-40); `INVALID_FX_RATE` (ST-46); the `stop_breach` note kind (ST-79); `withheld_fields` (ST-81). No new route, so the endpoint count does not change.
- **`design_system.md` rule 5** (ST-33) and **`position_lifecycle_states_registry.md`** (ST-16).
- **Copy:** run `scripts/check_ui_copy_forbidden_phrases.py` and `scripts/check_strategy_copy.py` on every new text.
- **AI Compliance & Governance Officer:** confirms the ST-79 note wording in-story.

### Observations for filing (outside this gate's write scope; `/backlog-add` at Sprint Planning)

- **Research View may pick the wrong signal when a ticker has two on the same day.** The comment says a `new` signal is preferred, but the reversed sort puts it last (`backend/routers/research.py:171–175`). ST-21 follows the returned signal, so its link would then carry no entry price.
