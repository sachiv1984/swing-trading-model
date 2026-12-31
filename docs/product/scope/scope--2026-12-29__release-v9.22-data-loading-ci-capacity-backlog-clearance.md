Owner: Head of Specs Team
Class: Planning Document (Class 4)
Status: Superseded
Release: v9.22
Cycle: 2026-12-29__release-v9.22
Last Updated: 2026-12-31 (post-ship closure `2026-12-29__release-v9.22` STEP 4 — Active → Superseded); prior — 2026-12-29 (created; Release Planning `2026-12-29__release-v9.22` STEP 2)

Superseded by: v9.22 ship — 2026-12-31
Changelog: docs/product/changelog.md#v9.22
Verification report: claude/cycles/2026-12-29__release-v9.22/verification_report.md
Cycle: 2026-12-29__release-v9.22

## Release Scope — v9.22 Data Loading Speed, CI Capacity and Backlog Clearance

120 items (S2-IDs) across 8 EPICs, one per backlog item, 55.90 estimated days. Capacity is ~48–56 days for this cycle, the same doubled band as v9.21, by user instruction ("use double capacity as v9.21", 2026-12-29). Acceptance criteria are in `claude/cycles/2026-12-29__release-v9.22/stage4_backlog_slice.md`. Roadmap: `current_roadmap.md` §1 names v9.22 as the next planned release. It has no §3 section, because the Product Owner chose to plan without a rebalance (2026-12-29).

### Items in scope
| S2-ID | Epic | Description |
|-------|------|-------------|
| S2-01 | EPIC-01 | Fix the Prospective Heat Calculator: it shows no result and treats US prices as pounds (`BLG-FE-378`) |
| S2-02 | EPIC-01 | Say on the tax-year report that HMRC's share-matching rules are not applied (`BLG-FE-366`) |
| S2-03 | EPIC-01 | Make the ESLint 9 flat config load an ESLint-9-compatible react-hooks plugin (`BLG-TECH-33`) |
| S2-04 | EPIC-01 | Split src/pages/Positions.js into smaller modules (`BLG-TECH-34`) |
| S2-05 | EPIC-01 | Share the breach test and exit pills across the Positions decision-first table (`BLG-FE-289`) |
| S2-06 | EPIC-01 | Decide one basis for the Positions "To stop" % so it matches the Risk Dashboard (`BLG-SPEC-232`) |
| S2-07 | EPIC-01 | Decide where an in-grace position already below its stop sorts on Positions (`BLG-SPEC-233`) |
| S2-08 | EPIC-01 | Settle three grace display rules left open by the single grace view (`BLG-SPEC-234`) |
| S2-09 | EPIC-01 | Decide whether the grace view lists positions whose grace has just ended (`BLG-SPEC-235`) |
| S2-10 | EPIC-01 | Decide whether a fresh "Data as of" line belongs in the Positions warning strip (`BLG-SPEC-236`) |
| S2-11 | EPIC-01 | State what a Positions warning strip entry shows when its source query fails (`BLG-SPEC-244`) |
| S2-12 | EPIC-01 | Reword the Today list Stops moved rules to match how stop moves are recorded (`BLG-SPEC-238`) |
| S2-13 | EPIC-01 | Count Dashboard Card 3 with the same in-grace rule as the grace view it opens (`BLG-FE-291`) |
| S2-14 | EPIC-01 | Make the Trail Stop footnote cover positions at a loss (`BLG-FE-270`) |
| S2-15 | EPIC-01 | Today list: treat a non-array GET /positions response as an error, not an empty list (`BLG-FE-280`) |
| S2-16 | EPIC-01 | Decide whether the Exit Zone badge should follow the trade plan's R target instead of a fixed 2R (`BLG-SPEC-239`) |
| S2-17 | EPIC-01 | Add two source guards: a page-size warning and a shared grace predicate lint (`BLG-TECH-35`) |
| S2-18 | EPIC-02 | Reset the pre-entry acknowledgement when the checks change (`BLG-FE-269`) |
| S2-19 | EPIC-02 | position_form.md: decide whether Trade Entry inputs that differ from the plan snapshot make it stale (`BLG-SPEC-228`) |
| S2-20 | EPIC-02 | Label the Trade Entry Risk % and date inputs and the market Select (`BLG-FE-286`) |
| S2-21 | EPIC-02 | Carry entry price and signal from Research View's "Create Trade Plan" (`BLG-FE-283`) |
| S2-22 | EPIC-02 | Offer "Start Trade from Plan" right after a new plan is saved (`BLG-FE-284`) |
| S2-23 | EPIC-02 | Review "Plan this" placement on watchlisted cards and the "§4.1" wording in the suggested-size line (`BLG-UX-09`) |
| S2-24 | EPIC-02 | trade_plan.md §5b: drop the `HAS_AI` gate from the "Improve with AI" description (`BLG-SPEC-229`) |
| S2-25 | EPIC-02 | trade_history.md: document the `?ticker=` URL filter (`BLG-SPEC-227`) |
| S2-26 | EPIC-02 | Trade History: show the `?ticker=` banner only where the filter applies (`BLG-FE-276`) |
| S2-27 | EPIC-02 | Give the Trade History filters, AI summary and view toggle light-theme colours (`BLG-FE-285`) |
| S2-28 | EPIC-02 | Decide whether a failed Regenerate should keep the existing AI monthly summary (`BLG-FE-272`) |
| S2-29 | EPIC-02 | Decide whether the portfolio value and allocation charts removed with the legacy Dashboard should return (`BLG-FE-274`) |
| S2-30 | EPIC-02 | Analytics section link: keep the section in view while sections above it finish loading (`BLG-FE-275`) |
| S2-31 | EPIC-02 | Make the Signals "Rebalance Exit" badge meet WCAG AA contrast (`BLG-FE-267`) |
| S2-32 | EPIC-02 | Build or retire the Strategy vs backtest P&L bar chart in strategy_benchmark.md §5.2 (`BLG-SPEC-246`) |
| S2-33 | EPIC-02 | Decide whether the DashboardCard label should stay primary text or return to secondary (`BLG-UX-10`) |
| S2-34 | EPIC-02 | Move the remaining shared components onto the semantic colour tokens (`BLG-FE-288`) |
| S2-35 | EPIC-02 | Replace moment with date-fns on System Status and remove moment (`BLG-TECH-31`) |
| S2-36 | EPIC-02 | navigation.md §Default Expansion: state when the sidebar collapse state resets (`BLG-SPEC-226`) |
| S2-37 | EPIC-02 | Align dashboard.md §1A Earnings Alert click target with the shipped card (`BLG-SPEC-241`) |
| S2-38 | EPIC-03 | Find and fix the slow data loading on staging and the live app (`BLG-BE-257`) |
| S2-39 | EPIC-03 | Keep stored P&L in step with the price in the nightly job (`BLG-BE-255`) |
| S2-40 | EPIC-03 | Make the System Status endpoint test safe to run and its result meaningful (`BLG-BE-258`) |
| S2-41 | EPIC-03 | Stop a failed index download from counting as a valid momentum ranking (`BLG-BE-261`) |
| S2-42 | EPIC-03 | Write attributed provider calls off the response path and on shutdown (`BLG-BE-195`) |
| S2-43 | EPIC-03 | Retire the per-call-site Alpaca call logging now that every Alpaca call is attributed (`BLG-TECH-32`) |
| S2-44 | EPIC-03 | Decide how Regime Adherence counts a trade plan saved while the regime was unknown (`BLG-BE-196`) |
| S2-45 | EPIC-03 | Fire the risk-off regime alert for a measured market while the other market is unknown (`BLG-BE-197`) |
| S2-46 | EPIC-03 | Reject a non-positive FX override in POST /portfolio/size (`BLG-BE-199`) |
| S2-47 | EPIC-03 | Run the remaining ensure_* DDL calls once per process (`BLG-BE-200`) |
| S2-48 | EPIC-03 | Use the typographic minus in the monthly P&L summary fallback (`BLG-BE-201`) |
| S2-49 | EPIC-03 | Reuse one connection for the monthly P&L exit-condition breakdown (`BLG-BE-202`) |
| S2-50 | EPIC-03 | Move strategy v1.17 and v1.20 effective dates to their deploy dates (`BLG-BE-203`) |
| S2-51 | EPIC-03 | Return journal-summary history trade_ids as an array of UUID strings (`BLG-BE-206`) |
| S2-52 | EPIC-03 | Net R-multiple must not treat a US trade's USD risk as GBP when entry_fx_rate is NULL (`BLG-BE-209`) |
| S2-53 | EPIC-03 | Record or correct US lifecycle-state history written from v9.12 to v9.16 (`BLG-BE-210`) |
| S2-54 | EPIC-03 | Snapshot Plan vs Reality's planned entry from the linked plan, not the signal's price at exit (`BLG-BE-212`) |
| S2-55 | EPIC-03 | Align the settings table's live defaults for the fixed strategy columns (`BLG-SPEC-247`) |
| S2-56 | EPIC-03 | Cross-reference §9.1's exit refusal from §8.3 manual exit (`BLG-SPEC-243`) |
| S2-57 | EPIC-04 | Keep the scheduled trading jobs running within the private repository's CI allowance (`BLG-OPS-245`) |
| S2-58 | EPIC-04 | Run the full backend test suite in parallel jobs, once per pull-request push (`BLG-OPS-250`) |
| S2-59 | EPIC-04 | Make the backend coverage report faster: reuse the base figure and cancel superseded runs (`BLG-OPS-248`) |
| S2-60 | EPIC-04 | Skip the Lighthouse check on pull requests that cannot change the app (`BLG-OPS-249`) |
| S2-61 | EPIC-04 | Make the pinned-Python requirements check block merges (`BLG-OPS-230`) |
| S2-62 | EPIC-04 | Unit-test the detect-code-changes action's fail-safe paths (`BLG-QA-252`) |
| S2-63 | EPIC-04 | Select tests that reach runtime readers of docs/ in the docs-coupled subset (`BLG-QA-253`) |
| S2-64 | EPIC-04 | Make the visual-baseline workflow survive a modified tracked file and report the real cause (`BLG-OPS-225`) |
| S2-65 | EPIC-04 | Review the speed and value of every CI check at post-ship closure (`BLG-GOV-447`) |
| S2-66 | EPIC-05 | Probe daily that production refuses a request without the access token (`BLG-OPS-243`) |
| S2-67 | EPIC-05 | Scan every commit of a pull request for secrets, not only the first 30 (`BLG-SEC-53`) |
| S2-68 | EPIC-05 | Stop two workflows running a pull request's title as part of a command (`BLG-SEC-54`) |
| S2-69 | EPIC-05 | Correct the Alpaca key names in the rotation steps and settle the rotation interval (`BLG-SEC-55`) |
| S2-70 | EPIC-05 | Serve a disallow-all robots.txt at the GitHub Pages host root (`BLG-SEC-50`) |
| S2-71 | EPIC-05 | Rewrite API redirect Location headers in the access-layer Worker (`BLG-OPS-233`) |
| S2-72 | EPIC-05 | Make the dependency scan block only high and critical findings, and list the CVEs it ignores (`BLG-OPS-237`) |
| S2-73 | EPIC-05 | Fail CI when a deploy workflow or .env file passes a third-party secret into a REACT_APP_ variable (`BLG-QA-261`) |
| S2-74 | EPIC-05 | Confirm Render's log retention on the free plan (`BLG-OPS-242`) |
| S2-75 | EPIC-05 | Delete AI output samples after 90 days in the daily clean-up (`BLG-OPS-247`) |
| S2-76 | EPIC-05 | Decide which feature area signal generation belongs to in the cost report (`BLG-OPS-229`) |
| S2-77 | EPIC-06 | Rebuild the §13.2 trading-change check on a sentence and clause model (`BLG-AI-43`) |
| S2-78 | EPIC-06 | Have the chat report a rule-based exit as what the rule says, not as its own advice (`BLG-AI-46`) |
| S2-79 | EPIC-06 | Chat: always say when a position's stop has been breached (`BLG-AI-51`) |
| S2-80 | EPIC-06 | Stop the monthly summary describing a finished tax year as "to date" (`BLG-AI-52`) |
| S2-81 | EPIC-06 | Stop "Improve with AI" describing the planned entry as a breakout level (`BLG-AI-53`) |
| S2-82 | EPIC-06 | Give AI trade-plan generation its own §13 review and decide whether it needs an output check (`BLG-AI-54`) |
| S2-83 | EPIC-07 | Make the remaining duplicated Playwright scenario IDs unique (SC-CSV, SC-GP, SC-LS, SC-MRU, SC-TP) (`BLG-QA-250`) |
| S2-84 | EPIC-07 | Re-derive the Playwright coverage matrix spec index (55 of 159 specs missing) (`BLG-QA-259`) |
| S2-85 | EPIC-07 | Retarget the removed popover and border token tests to a live dialog (`BLG-QA-246`) |
| S2-86 | EPIC-07 | Guard positions.portfolio_id and total_cost NOT NULL in the seed/insert invariant test (`BLG-QA-249`) |
| S2-87 | EPIC-07 | Cover UK (.L) tickers in the "Plan this" flow and settle the ticker form (`BLG-QA-254`) |
| S2-88 | EPIC-07 | Mobile coverage for the Signals card action row and the Screener action cell (`BLG-QA-255`) |
| S2-89 | EPIC-07 | Fix order-dependent log capture in the sizing fail-open test (`BLG-QA-256`) |
| S2-90 | EPIC-07 | Confirm on staging that US lifecycle badges and View Trail show correctly after ST-17 (`BLG-QA-257`) |
| S2-91 | EPIC-07 | Run the Arc 2 protocol's backend write-through checks on staging once (`BLG-QA-258`) |
| S2-92 | EPIC-07 | Test the Today list Stops moved window on weekend and mid-week clocks (`BLG-QA-263`) |
| S2-93 | EPIC-07 | Make SC-JNL-17 prove the red-flag debounce restarts on each keystroke (`BLG-QA-266`) |
| S2-94 | EPIC-07 | Make the page colour token check read JSX class names, not single-line strings (`BLG-QA-267`) |
| S2-95 | EPIC-07 | Track escaped defects per release as a quality trend (`BLG-QA-273`) |
| S2-96 | EPIC-07 | Record whether the Performance CWV baseline includes the Strategy Benchmark section (`BLG-QA-274`) |
| S2-97 | EPIC-07 | Fail a QA evidence log that neither names its scenario files nor cites a full CI run (`BLG-QA-300`) |
| S2-98 | EPIC-08 | Make the P1/P2 commit check require a written acceptance, not only the item's ID (`BLG-GOV-449`) |
| S2-99 | EPIC-08 | Review sprint close reconciliation as one mechanism, and list every criterion not met as written (`BLG-GOV-450`) |
| S2-100 | EPIC-08 | Ask for the first-time-right line before the first code edit, not at commit (`BLG-GOV-451`) |
| S2-101 | EPIC-08 | Measure per-story ceremony and reserve sprint capacity for it (`BLG-GOV-425`) |
| S2-102 | EPIC-08 | Write each story's routine records in one commit (`BLG-GOV-426`) |
| S2-103 | EPIC-08 | Apply non-urgent governance prompt patches in one batch at post-ship closure (`BLG-GOV-427`) |
| S2-104 | EPIC-08 | Add the §25 DoQ checks as checkbox lines in the QA evidence template (`BLG-GOV-418`) |
| S2-105 | EPIC-08 | QA evidence template: make the row-concision part of the 30% saving enforceable (`BLG-GOV-436`) |
| S2-106 | EPIC-08 | Split-achievability case (ii): carry an open escalation onto the follow-up item before bannering the source (`BLG-GOV-417`) |
| S2-107 | EPIC-08 | Sprint Execution: a fix that clears a recorded known false positive updates that record in the same commit (`BLG-GOV-423`) |
| S2-108 | EPIC-08 | Align Sprint Planning's execution_state.json ownership rule with the sprint-start commit on main (`BLG-GOV-434`) |
| S2-109 | EPIC-08 | Add the Base44 prompt file field to the delegation record schema and the Base44 owner charter (`BLG-GOV-416`) |
| S2-110 | EPIC-08 | Settle whether a non-blocking escalation open 72h halts under the SLA Breach Rule (`BLG-GOV-410`) |
| S2-111 | EPIC-08 | Use one disposition set across the three escalation SLA checks (`BLG-GOV-411`) |
| S2-112 | EPIC-08 | Give the 10-cycle product-scope exclusions re-confirmation a trigger (`BLG-GOV-412`) |
| S2-113 | EPIC-08 | Wire the spec debt aging report into Release Planning §1.1 or `groom backlog` (`BLG-GOV-403`) |
| S2-114 | EPIC-08 | Make the arc velocity report an arc-close output and a Release Planning input for arc-boundary cycles (`BLG-GOV-415`) |
| S2-115 | EPIC-08 | Settle the clash between the no-IDs-in-headings rule and DEV-xxx deviation headings (`BLG-GOV-409`) |
| S2-116 | EPIC-08 | Decide whether data_model.md migration headings may carry their DS-nn identifier (`BLG-SPEC-237`) |
| S2-117 | EPIC-08 | Replace the SI-02 gate query in the roadmap with the corrected join (`BLG-SPEC-251`) |
| S2-118 | EPIC-08 | Re-rate the 12 gated Arc 5 items held at P1 since 2026-07-28 (`BLG-GOV-428`) |
| S2-119 | EPIC-08 | Review whether the 40% Skill-Silo ceiling still discriminates (`BLG-GOV-440`) |
| S2-120 | EPIC-08 | Remove the expired BLG-OPS-53 entry from the backlog gate scan's allow-list (`BLG-GOV-452`) |

### Items explicitly deferred
| Item | Reason | Target |
|------|--------|--------|
| `BLG-TECH-21` (P2) | Standing override: needs a dedicated release (target v10.0). Its AC names the 2027-02-16 accept-risk review date | v10.0 |
| `BLG-BE-251` (P1) | Shipped. Waits for the 2026-12-31 month-end read, from 2027-01-01 | TBD |
| `BLG-OPS-240` (P2) | Shipped. Waits for a production snapshot on or after 2027-01-01 | TBD |
| `BLG-GOV-439` (P2) | Met by this run: P3-parked is excluded from the pool and reported | groom backlog |
| `BLG-QA-293` (P2) | Waits for the next sprint plan and verification | TBD |
| `BLG-GOV-396` (P3) | AC 2 met by this run: the explicitly-ungated count and allow-list outcome are recorded | groom backlog |
| `BLG-GOV-419` (P3) | AC 2 met by this run: a gate was cleared, and the rescan shows no data-quality warning | groom backlog |
| `BLG-GOV-429` (P3) | Waits for the next rebalance | TBD |
| `BLG-QA-241` (P3) | Waits for two more runs on `main` | TBD |
| `BLG-OPS-212` (P3) | Waits for the first staging momentum run | TBD |
| `BLG-OPS-246` (P3) | A live look on 29 to 31 December | TBD |
| `BLG-OPS-228` (P3) | Needs four scheduled runs. Three have run (2026-12-15, 21 and 28); the next is due about 2027-01-04 | TBD |
| `BLG-OPS-241` (P3) | Needs two full weeks after `BLG-OPS-238`, which merged on 2026-12-23 | TBD |
| `BLG-OPS-207` (P3) | No invoice exists: production runs on Render's free plan | TBD |
| `BLG-OPS-236` (P3) | No fixed pillow version exists: 13.0.0 is still the latest (checked 2026-12-29) | TBD |
| `BLG-QA-275` (P3) | Its AC needs `BLG-BE-227`, which is open and P3-parked | TBD |
| `BLG-AI-32` (P3) | Replaced by `BLG-AI-43`; closes when that ships | TBD |
| `BLG-AI-33` (P3) | Replaced by `BLG-AI-43`; closes when that ships | TBD |
| `BLG-AI-34` (P3) | Replaced by `BLG-AI-43`; closes when that ships | TBD |
| `BLG-AI-40` (P3) | Replaced by `BLG-AI-43`; closes when that ships | TBD |
| `BLG-BE-198` (P3) | Already met: v9.16 ST-16 (`be22f8136`, `BLG-BE-175`), with `tests/test_exit_null_fill_price.py` | groom backlog |
| `BLG-SPEC-223` (P3) | Already met: v9.21 ST-71 (`85efbf90c`) added the endpoint to all three documents | groom backlog |
| `BLG-FEAT-101` (P3) | Already met: "Plan this" shipped on New signals rows at v9.18 ST-11 (`BLG-UX-13`, TL-30, Product Owner decision 2026-11-18) | groom backlog |
| `BLG-FE-279` (P3) | Already met: `BLG-FE-295` (v9.17) hides Signal Context when the ticker changes, with SC-TPSP-09 | groom backlog |
| `BLG-FEAT-73` (P1, gated) | SI-02 not met: 5 linked closed trades of the 20 needed (production, 2026-12-29) | Gate |
| 24 further ready items (12.35 days) | Capacity | TBD |
| 91 P3-parked and P4 items (40.85 days) | Outside the ready pool (§1.4c P3 split) | TBD |

### Supersession note
*To be completed at Post-Ship Closure — do not populate at planning time.*

Superseded by: [TBD]
Changelog: [TBD]
Verification report: [TBD]
Cycle: 2026-12-29__release-v9.22
