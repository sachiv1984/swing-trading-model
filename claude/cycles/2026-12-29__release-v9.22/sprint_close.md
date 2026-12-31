Owner: PMO Lead
Class: Operational Record (Class 3)
Status: Active
Last Updated: 2026-12-31
Cycle: 2026-12-29__release-v9.22

---

# Sprint Close Record — 2026-12-29__release-v9.22

## Sprint Goal

Make the data pages load on staging within 5 seconds and the backend tests finish within 5 minutes on a pull request, fix the P2 defects in the heat calculator, stored P&L, endpoint test and month-end ranking, and clear the rest of the 120-story slice.

## Items Done

All 120 in-scope stories are merged to `main` across 8 EPICs; none was returned. The total matches the sealed `sprint_backlog.md` ("Scope confirmed: 120 stories across 8 EPICs") and `stage4_backlog_slice.md`. Every story has `acceptance_verified: true` and `deviations_filed: true`. EPICs are listed in merge order.

### EPIC-04 — CI Capacity and Speed (PR #2639, merged 2026-12-29T21:40:40Z, merge commit `c4ae187f8`)

| ST | Title | Classification | Commit SHA | Spec reference(s) |
|----|-------|----------------|------------|--------------------|
| ST-57 | Keep the scheduled trading jobs running within the private repository's CI allowance | delegated_backend | `0ee836e4c` | `docs/ops/scheduled_workflows_inventory.md#if-the-repository-becomes-private`; `docs/ops/arc2_compute_cost_review.md#2`; `docs/ops/ci_pipeline_baseline.md#13` |
| ST-58 | Run the full backend test suite in parallel jobs, once per pull-request push | delegated_backend | `0ee836e4c` | `docs/ops/ci_pipeline_baseline.md#13`; `docs/ops/ci_pipeline_baseline.md#82-budget` |
| ST-59 | Make the backend coverage report faster: reuse the base figure and cancel superseded runs | autonomous | `0ee836e4c` | `docs/ops/ci_pipeline_baseline.md#13` |
| ST-60 | Skip the Lighthouse check on pull requests that cannot change the app | delegated_decision | `0ee836e4c` | `docs/specs/frontend/performance_budget.md#41` |
| ST-61 | Make the pinned-Python requirements check block merges | delegated_backend | `53c239d61` | Not applicable: CI workflow and test tooling only; no canonical spec describes it. Checked against the source backlog item and the workflow itself. |
| ST-62 | Unit-test the detect-code-changes action's fail-safe paths | autonomous | `0ee836e4c` | `docs/ops/ci_pipeline_baseline.md#11` |
| ST-63 | Select tests that reach runtime readers of docs/ in the docs-coupled subset | autonomous | `0ee836e4c` | Not applicable: CI workflow and test tooling only; no canonical spec describes it. Checked against the source backlog item and the workflow itself. |
| ST-64 | Make the visual-baseline workflow survive a modified tracked file and report the real cause | autonomous | `62f734fcc` | Not applicable: CI workflow and test tooling only; no canonical spec describes it. Checked against the source backlog item and the workflow itself. |
| ST-65 | Review the speed and value of every CI check at post-ship closure | autonomous | `46340bb5b` | `claude/system/post_ship_closure.md#step-129`; `docs/ops/ci_pipeline_baseline.md#82-budget` |

### EPIC-03 — Backend Speed and Data Correctness (PR #2640, merged 2026-12-30T08:04:44Z, merge commit `b09ba7590`)

| ST | Title | Classification | Commit SHA | Spec reference(s) |
|----|-------|----------------|------------|--------------------|
| ST-38 | Find and fix the slow data loading on staging and the live app | autonomous | `c035f8aa0` | `docs/ops/api_performance_baseline.md#56` |
| ST-39 | Keep stored P&L in step with the price in the nightly job | autonomous | `c035f8aa0` | `docs/specs/api_contracts/position_endpoints.md` |
| ST-40 | Make the System Status endpoint test safe to run and its result meaningful | autonomous | `c035f8aa0` | `docs/specs/api_contracts/health_endpoints.md`; `docs/specs/api_contracts/digest_endpoints.md`; `docs/specs/api_contracts/conventions.md`; `docs/specs/frontend/pages/system_status.md` |
| ST-41 | Stop a failed index download from counting as a valid momentum ranking | autonomous | `c035f8aa0` | `docs/specs/api_contracts/signal_endpoints.md`; `docs/specs/data_model.md` |
| ST-42 | Write attributed provider calls off the response path and on shutdown | autonomous | `c035f8aa0` | `docs/specs/api_contracts/ops_endpoints.md` |
| ST-43 | Retire the per-call-site Alpaca call logging now that every Alpaca call is attributed | autonomous | `c035f8aa0` | `docs/specs/api_contracts/ops_endpoints.md`; `docs/ops/ai_audit_log_retention_policy.md` |
| ST-44 | Decide how Regime Adherence counts a trade plan saved while the regime was unknown | delegated_decision | `c035f8aa0` | `docs/specs/metrics/si02_drift_score.md` |
| ST-45 | Fire the risk-off regime alert for a measured market while the other market is unknown | autonomous | `c035f8aa0` | `docs/specs/api_contracts/alerts_endpoints.md` |
| ST-46 | Reject a non-positive FX override in POST /portfolio/size | autonomous | `ced570427` | `claude/strategy/strategy_rules.md#4.1.4`; `docs/specs/api_contracts/portfolio_endpoints.md` |
| ST-47 | Run the remaining ensure_* DDL calls once per process | autonomous | `c035f8aa0` | `docs/ops/ensure_ddl_insert_call_sites.md` |
| ST-48 | Use the typographic minus in the monthly P&L summary fallback | autonomous | `c035f8aa0` | `docs/specs/api_contracts/ai_endpoints.md` |
| ST-49 | Reuse one connection for the monthly P&L exit-condition breakdown | autonomous | `c035f8aa0` | `docs/specs/api_contracts/reports_endpoints.md` |
| ST-50 | Move strategy v1.17 and v1.20 effective dates to their deploy dates | autonomous | `a01b787ef` | `claude/strategy/strategy_rules.md` |
| ST-51 | Return journal-summary history trade_ids as an array of UUID strings | autonomous | `c035f8aa0` | `docs/specs/api_contracts/ai_endpoints.md` |
| ST-52 | Net R-multiple must not treat a US trade's USD risk as GBP when entry_fx_rate is NULL | autonomous | `c035f8aa0` | `docs/specs/api_contracts/trade_endpoints.md` |
| ST-53 | Record or correct US lifecycle-state history written from v9.12 to v9.16 | delegated_decision | `c035f8aa0` | `docs/specs/data_model.md` |
| ST-54 | Snapshot Plan vs Reality's planned entry from the linked plan, not the signal's price at exit | delegated_decision | `c035f8aa0` | `docs/specs/api_contracts/trade_endpoints.md`; `docs/specs/data_model.md` |
| ST-55 | Align the settings table's live defaults for the fixed strategy columns | delegated_backend | `c035f8aa0` | `docs/specs/data_model.md` |
| ST-56 | Cross-reference §9.1's exit refusal from §8.3 manual exit | autonomous | `6bf019e02` | `claude/strategy/strategy_rules.md#8.3` |

### EPIC-01 — Positions Page and Trading Screen Fixes (PR #2641, merged 2026-12-30T10:30:53Z, merge commit `c92f0561e`)

| ST | Title | Classification | Commit SHA | Spec reference(s) |
|----|-------|----------------|------------|--------------------|
| ST-01 | Fix the Prospective Heat Calculator: it shows no result and treats US prices as pounds | autonomous | `281b7aad3` | `docs/specs/frontend/pages/risk_dashboard.md#7. Component: Prospective Heat Indicator`; `docs/specs/frontend/pages/research_view.md`; `docs/specs/api_contracts/portfolio_endpoints.md#GET /portfolio/prospective-heat` |
| ST-02 | Say on the tax-year report that HMRC's share-matching rules are not applied | autonomous | `d7ece91f5` | `docs/specs/api_contracts/reports_endpoints.md#GET /reports/tax-year` |
| ST-03 | Make the ESLint 9 flat config load an ESLint-9-compatible react-hooks plugin | autonomous | `83a20953c` | `package.json` |
| ST-04 | Split src/pages/Positions.js into smaller modules | autonomous | `6fee0b31f` | `docs/specs/frontend/pages/positions.md#Decision-First Table (v2.25)`; `docs/specs/position_lifecycle_states_registry.md` |
| ST-05 | Share the breach test and exit pills across the Positions decision-first table | autonomous | `5d4b6424b` | `docs/specs/frontend/pages/positions.md#Urgency Order`; `docs/specs/frontend/pages/dashboard.md#1B` |
| ST-06 | Decide one basis for the Positions "To stop" % so it matches the Risk Dashboard | autonomous | `5d4b6424b` | `docs/specs/frontend/pages/positions.md#Stop Distance`; `docs/specs/frontend/pages/risk_dashboard.md#6`; `docs/specs/api_contracts/position_endpoints.md#GET /positions` |
| ST-07 | Decide where an in-grace position already below its stop sorts on Positions | autonomous | `5d4b6424b` | `docs/specs/frontend/pages/positions.md#Urgency Order` |
| ST-08 | Settle three grace display rules left open by the single grace view | autonomous | `5d4b6424b` | `docs/specs/frontend/pages/positions.md#Grace Period View`; `docs/specs/frontend/pages/risk_dashboard.md#5.2` |
| ST-09 | Decide whether the grace view lists positions whose grace has just ended | autonomous | `5d4b6424b` | `docs/specs/frontend/pages/positions.md#Grace Period View`; `docs/specs/frontend/pages/positions.md#Last Reviewed Column` |
| ST-10 | Decide whether a fresh "Data as of" line belongs in the Positions warning strip | autonomous | `5d4b6424b` | `docs/specs/frontend/pages/positions.md#Warning Strip` |
| ST-11 | State what a Positions warning strip entry shows when its source query fails | autonomous | `5d4b6424b` | `docs/specs/frontend/pages/positions.md#Warning Strip` |
| ST-12 | Reword the Today list Stops moved rules to match how stop moves are recorded | autonomous | `5d4b6424b` | `docs/specs/frontend/pages/dashboard.md#1B`; `docs/specs/frontend/pages/dashboard.md#4A` |
| ST-13 | Count Dashboard Card 3 with the same in-grace rule as the grace view it opens | autonomous | `5d4b6424b` | `docs/specs/frontend/pages/dashboard.md#4B` |
| ST-14 | Make the Trail Stop footnote cover positions at a loss | autonomous | `5d4b6424b` | `docs/specs/frontend/pages/positions.md#Trail Stop Action` |
| ST-15 | Today list: treat a non-array GET /positions response as an error, not an empty list | autonomous | `5d4b6424b` | `docs/specs/frontend/pages/dashboard.md#1B` |
| ST-16 | Decide whether the Exit Zone badge should follow the trade plan's R target instead of a fixed 2R | autonomous | `5d4b6424b` | `docs/specs/position_lifecycle_states_registry.md`; `docs/specs/frontend/pages/positions.md#Position Lifecycle State Badge` |
| ST-17 | Add two source guards: a page-size warning and a shared grace predicate lint | autonomous | `c73364d35` | Not applicable: Tooling only: a CI warning and a lint rule; no product behaviour or spec changes |

### EPIC-02 — Trade Plan, Trade History, Reports and Theme (PR #2642, merged 2026-12-30T13:00:47Z, merge commit `448e33adf`)

| ST | Title | Classification | Commit SHA | Spec reference(s) |
|----|-------|----------------|------------|--------------------|
| ST-18 | Reset the pre-entry acknowledgement when the checks change | autonomous | `03f8a7ce0` | `docs/specs/frontend/components/position_form.md#Pre-Entry Checks`; `docs/specs/frontend/pages/trade_plan.md#5e` |
| ST-19 | position_form.md: decide whether Trade Entry inputs that differ from the plan snapshot make it stale | autonomous | `03f8a7ce0` | `docs/specs/frontend/components/position_form.md#Pre-Entry Checks` |
| ST-20 | Label the Trade Entry Risk % and date inputs and the market Select | autonomous | `03f8a7ce0` | `docs/specs/frontend/components/position_form.md` |
| ST-21 | Carry entry price and signal from Research View's "Create Trade Plan" | autonomous | `03f8a7ce0` | `docs/specs/frontend/pages/research_view.md#4.7`; `docs/specs/api_contracts/pre_trade_research_endpoints.md` |
| ST-22 | Offer "Start Trade from Plan" right after a new plan is saved | autonomous | `03f8a7ce0` | `docs/specs/frontend/pages/trade_plan.md#10.1`; `docs/specs/api_contracts/trade_plan_endpoints.md` |
| ST-23 | Review "Plan this" placement on watchlisted cards and the "§4.1" wording in the suggested-size line | autonomous | `03f8a7ce0` | `docs/specs/frontend/pages/signals.md` |
| ST-24 | trade_plan.md §5b: drop the `HAS_AI` gate from the "Improve with AI" description | autonomous | `03f8a7ce0` | `docs/specs/frontend/pages/trade_plan.md#5b` |
| ST-25 | trade_history.md: document the `?ticker=` URL filter | autonomous | `03f8a7ce0` | `docs/specs/frontend/pages/trade_history.md` |
| ST-26 | Trade History: show the `?ticker=` banner only where the filter applies | autonomous | `03f8a7ce0` | `docs/specs/frontend/pages/trade_history.md` |
| ST-27 | Give the Trade History filters, AI summary and view toggle light-theme colours | autonomous | `03f8a7ce0` | `docs/specs/frontend/pages/trade_history.md` |
| ST-28 | Decide whether a failed Regenerate should keep the existing AI monthly summary | autonomous | `03f8a7ce0` | `docs/specs/frontend/pages/reports.md`; `docs/specs/api_contracts/reports_endpoints.md` |
| ST-29 | Decide whether the portfolio value and allocation charts removed with the legacy Dashboard should return | autonomous | `76157fbc8` | Not applicable: Product decision recorded on the backlog item; nothing built |
| ST-30 | Analytics section link: keep the section in view while sections above it finish loading | autonomous | `34baa75e9` | `docs/specs/frontend/pages/analytics.md#19.1` |
| ST-31 | Make the Signals "Rebalance Exit" badge meet WCAG AA contrast | autonomous | `03f8a7ce0` | `docs/specs/frontend/pages/signals.md` |
| ST-32 | Build or retire the Strategy vs backtest P&L bar chart in strategy_benchmark.md §5.2 | autonomous | `29dc11b36` | `docs/specs/frontend/pages/strategy_benchmark.md` |
| ST-33 | Decide whether the DashboardCard label should stay primary text or return to secondary | autonomous | `03f8a7ce0` | `docs/specs/frontend/design_system.md` |
| ST-34 | Move the remaining shared components onto the semantic colour tokens | autonomous | `fbcadac6b` | `docs/specs/frontend/design_system.md` |
| ST-35 | Replace moment with date-fns on System Status and remove moment | autonomous | `03f8a7ce0` | `docs/specs/frontend/pages/system_status.md` |
| ST-36 | navigation.md §Default Expansion: state when the sidebar collapse state resets | autonomous | `03f8a7ce0` | `docs/specs/frontend/pages/navigation.md` |
| ST-37 | Align dashboard.md §1A Earnings Alert click target with the shipped card | autonomous | `03f8a7ce0` | `docs/specs/frontend/pages/dashboard.md` |

### EPIC-05 — Security and Operations (PR #2643, merged 2026-12-30T13:51:42Z, merge commit `7359024c9`)

| ST | Title | Classification | Commit SHA | Spec reference(s) |
|----|-------|----------------|------------|--------------------|
| ST-66 | Probe daily that production refuses a request without the access token | autonomous | `efd80a5bd` | `docs/ops/access_control_runbook.md#6.1` |
| ST-67 | Scan every commit of a pull request for secrets, not only the first 30 | autonomous | `efd80a5bd` | Not applicable: CI tooling: no canonical spec |
| ST-68 | Stop two workflows running a pull request's title as part of a command | autonomous | `efd80a5bd` | Not applicable: CI tooling: no canonical spec |
| ST-69 | Correct the Alpaca key names in the rotation steps and settle the rotation interval | delegated_decision | `38be294d4` | `docs/ops/alpaca_key_rotation_policy.md#rotation-schedule`; `docs/specs/api_contracts/alpaca_integration_contract.md` |
| ST-70 | Serve a disallow-all robots.txt at the GitHub Pages host root | autonomous | `38be294d4` | `docs/operations/credential_policy.md#1.1` |
| ST-71 | Rewrite API redirect Location headers in the access-layer Worker | autonomous | `237f1cd9f` | Not applicable: Edge Worker: no canonical spec |
| ST-72 | Make the dependency scan block only high and critical findings, and list the CVEs it ignores | autonomous | `97ecd4f7b` | Not applicable: CI tooling: no canonical spec |
| ST-73 | Fail CI when a deploy workflow or .env file passes a third-party secret into a REACT_APP_ variable | autonomous | `97ecd4f7b` | `docs/security/api_key_security_register.md#6` |
| ST-74 | Confirm Render's log retention on the free plan | delegated_backend | `237f1cd9f` | `docs/ops/render_log_retention_policy.md#2`; `docs/operations/application_log_retention_policy.md` |
| ST-75 | Delete AI output samples after 90 days in the daily clean-up | autonomous | `237f1cd9f` | `docs/specs/api_contracts/ops_endpoints.md`; `docs/reference/openapi.yaml`; `docs/specs/data_model.md#ds-18` |
| ST-76 | Decide which feature area signal generation belongs to in the cost report | delegated_decision | `237f1cd9f` | `docs/ops/cost_by_feature_area.md#2` |

### EPIC-06 — AI Output Correctness (PR #2644, merged 2026-12-30T16:05:47Z, merge commit `84a374824`)

| ST | Title | Classification | Commit SHA | Spec reference(s) |
|----|-------|----------------|------------|--------------------|
| ST-77 | Rebuild the §13.2 trading-change check on a sentence and clause model | autonomous | `7c36510de` | `docs/specs/api_contracts/ai_endpoints.md#POST /ai/journal-summary`; `docs/specs/qa/ai_s13_boundary_test_suite.md#Shared sentence set — every §13.2 output check` |
| ST-78 | Have the chat report a rule-based exit as what the rule says, not as its own advice | autonomous | `6cca638ff` | `docs/specs/api_contracts/ai_endpoints.md` |
| ST-79 | Chat: always say when a position's stop has been breached | delegated_decision | `d014b6244` | `docs/specs/api_contracts/ai_endpoints.md`; `docs/reference/openapi.yaml`; `docs/specs/frontend/pages/positions.md` |
| ST-80 | Stop the monthly summary describing a finished tax year as "to date" | autonomous | `816c16af6` | `docs/specs/api_contracts/reports_endpoints.md`; `docs/specs/frontend/pages/reports.md` |
| ST-81 | Stop "Improve with AI" describing the planned entry as a breakout level | autonomous | `905bf0559` | `docs/specs/api_contracts/ai_thesis_generation.md`; `docs/reference/openapi.yaml`; `docs/specs/frontend/pages/trade_plan.md` |
| ST-82 | Give AI trade-plan generation its own §13 review and decide whether it needs an output check | delegated_decision | `905bf0559` | `claude/strategy/strategy_rules.md`; `docs/specs/api_contracts/ai_thesis_generation.md`; `docs/product/decisions/decisions--2026-12-30__release-v9.22--ST-82-plan-drafts-section13-review.md` |

### EPIC-07 — Test Coverage and Quality Records (PR #2645, merged 2026-12-30T17:31:16Z, merge commit `1bdbf6a8b`)

| ST | Title | Classification | Commit SHA | Spec reference(s) |
|----|-------|----------------|------------|--------------------|
| ST-83 | Make the remaining duplicated Playwright scenario IDs unique (SC-CSV, SC-GP, SC-LS, SC-MRU, SC-TP) | autonomous | `61b8404e3` | Not applicable: Renames test scenario IDs and their citations; no canonical spec defines them. |
| ST-84 | Re-derive the Playwright coverage matrix spec index (55 of 159 specs missing) | autonomous | `47be07d2d` | `docs/qa/playwright_coverage_matrix.md#2. Spec File Index` |
| ST-85 | Retarget the removed popover and border token tests to a live dialog | autonomous | `3451d3efa` | `docs/specs/frontend/design_system.md#Modal / Dialog Theming` |
| ST-86 | Guard positions.portfolio_id and total_cost NOT NULL in the seed/insert invariant test | autonomous | `811686395` | `docs/specs/data_model.md#positions` |
| ST-87 | Cover UK (.L) tickers in the "Plan this" flow and settle the ticker form | delegated_decision | `004251f3c` | `docs/specs/frontend/pages/trade_plan.md#2. Navigation and Routes` |
| ST-88 | Mobile coverage for the Signals card action row and the Screener action cell | autonomous | `004251f3c` | `docs/specs/frontend/pages/signals.md`; `docs/specs/frontend/pages/screener_results.md` |
| ST-89 | Fix order-dependent log capture in the sizing fail-open test | autonomous | `db8ba6b25` | Not applicable: Test isolation in one pytest file; no spec behaviour is involved. |
| ST-90 | Confirm on staging that US lifecycle badges and View Trail show correctly after ST-17 | delegated_qa | `ff5b93057` | `docs/specs/frontend/pages/positions.md` |
| ST-91 | Run the Arc 2 protocol's backend write-through checks on staging once | delegated_qa | `ff5b93057` | `docs/qa/arc2_e2e_qa_protocol.md#5.1` |
| ST-92 | Test the Today list Stops moved window on weekend and mid-week clocks | autonomous | `6a692bfb4` | `docs/specs/frontend/pages/dashboard.md#1B` |
| ST-93 | Make SC-JNL-17 prove the red-flag debounce restarts on each keystroke | autonomous | `71447ec14` | `docs/specs/frontend/pages/journal.md` |
| ST-94 | Make the page colour token check read JSX class names, not single-line strings | autonomous | `6152e956b` | `docs/specs/frontend/design_system.md#Page Colour Token Sweep` |
| ST-95 | Track escaped defects per release as a quality trend | autonomous | `ea08ace49` | `claude/cycles/velocity_metrics.md#Accepted Defects per Release` |
| ST-96 | Record whether the Performance CWV baseline includes the Strategy Benchmark section | autonomous | `57abf16a4` | `docs/specs/frontend/performance_budget.md#5. Baseline` |
| ST-97 | Fail a QA evidence log that neither names its scenario files nor cites a full CI run | autonomous | `46483a0c4` | `claude/system/templates/qa_evidence_template.md` |

### EPIC-08 — Governance Process and Record Fixes (PR #2646, merged 2026-12-31T07:55:55Z, merge commit `ffe9e1fa7`)

| ST | Title | Classification | Commit SHA | Spec reference(s) |
|----|-------|----------------|------------|--------------------|
| ST-98 | Make the P1/P2 commit check require a written acceptance, not only the item's ID | autonomous | `8993cef8f` | `claude/system/execution_prompt_appendix.md` |
| ST-99 | Review sprint close reconciliation as one mechanism, and list every criterion not met as written | autonomous | `8993cef8f` | `claude/system/execution_prompt_appendix.md` |
| ST-100 | Ask for the first-time-right line before the first code edit, not at commit | autonomous | `8993cef8f` | `.claude/skills/first-time-right/SKILL.md` |
| ST-101 | Measure per-story ceremony and reserve sprint capacity for it | autonomous | `8993cef8f` | `claude/system/sprint_planning_prompt.md`; `claude/system/post_ship_closure.md`; `claude/system/release_planning_prompt.md`; `claude/cycles/velocity_metrics.md` |
| ST-102 | Write each story's routine records in one commit | autonomous | `8993cef8f` | `claude/system/execution_prompt.md`; `claude/system/execution_prompt_appendix.md` |
| ST-103 | Apply non-urgent governance prompt patches in one batch at post-ship closure | autonomous | `8993cef8f` | `claude/system/shared_standards.md`; `claude/system/lessons_learnt_prompt.md`; `claude/system/post_ship_closure.md`; `claude/system/prompt_patch_queue.md` |
| ST-104 | Add the §25 DoQ checks as checkbox lines in the QA evidence template | autonomous | `8993cef8f` | `claude/system/templates/qa_evidence_template.md` |
| ST-105 | QA evidence template: make the row-concision part of the 30% saving enforceable | autonomous | `8993cef8f` | `claude/system/templates/qa_evidence_template.md` |
| ST-106 | Split-achievability case (ii): carry an open escalation onto the follow-up item before bannering the source | autonomous | `8993cef8f` | `claude/system/post_ship_closure.md` |
| ST-107 | Sprint Execution: a fix that clears a recorded known false positive updates that record in the same commit | autonomous | `8993cef8f` | `claude/system/execution_prompt.md` |
| ST-108 | Align Sprint Planning's execution_state.json ownership rule with the sprint-start commit on main | autonomous | `8993cef8f` | `claude/system/sprint_planning_prompt.md` |
| ST-109 | Add the Base44 prompt file field to the delegation record schema and the Base44 owner charter | autonomous | `8993cef8f` | `claude/system/shared_standards.md`; `claude/system/OPERATIONAL_GUIDE.md`; `claude/agents/base44_frontend_prompt_owner.md` |
| ST-110 | Settle whether a non-blocking escalation open 72h halts under the SLA Breach Rule | delegated_decision | `8993cef8f` | `claude/system/shared_standards.md`; `docs/ops/escalation_sla_breach_dry_run_2026-11-05.md` |
| ST-111 | Use one disposition set across the three escalation SLA checks | delegated_decision | `8993cef8f` | `claude/system/shared_standards.md`; `claude/system/execution_prompt.md`; `claude/system/release_planning_prompt.md`; `docs/ops/escalation_sla_breach_dry_run_2026-11-05.md` |
| ST-112 | Give the 10-cycle product-scope exclusions re-confirmation a trigger | autonomous | `8993cef8f` | `claude/system/roadmap_prompt.md` |
| ST-113 | Wire the spec debt aging report into Release Planning §1.1 or `groom backlog` | autonomous | `8993cef8f` | `claude/system/release_planning_prompt.md` |
| ST-114 | Make the arc velocity report an arc-close output and a Release Planning input for arc-boundary cycles | autonomous | `8993cef8f` | `claude/system/post_ship_closure.md`; `claude/system/release_planning_prompt.md` |
| ST-115 | Settle the clash between the no-IDs-in-headings rule and DEV-xxx deviation headings | delegated_decision | `8993cef8f` | `claude/system/shared_standards.md`; `CLAUDE.md` |
| ST-116 | Decide whether data_model.md migration headings may carry their DS-nn identifier | delegated_decision | `8993cef8f` | `claude/system/shared_standards.md`; `docs/specs/data_model.md` |
| ST-117 | Replace the SI-02 gate query in the roadmap with the corrected join | autonomous | `8993cef8f` | `claude/roadmap/current_roadmap.md`; `docs/specs/data_model.md`; `docs/specs/metrics/si02_drift_score.md` |
| ST-118 | Re-rate the 12 gated Arc 5 items held at P1 since 2026-07-28 | delegated_decision | `8993cef8f` | `claude/cycles/2026-12-29__release-v9.22/qa_evidence_EPIC-08.md` |
| ST-119 | Review whether the 40% Skill-Silo ceiling still discriminates | delegated_decision | `8993cef8f` | `claude/system/roadmap_prompt.md`; `claude/system/roadmap_prompt_appendix.md`; `claude/economics/skill_silo_history.md` |
| ST-120 | Remove the expired BLG-OPS-53 entry from the backlog gate scan's allow-list | autonomous | `8993cef8f` | `scripts/scan_backlog_gate_conditions.py` |

## Items Returned to Backlog

None.

## Items Delegated and Outstanding

All 16 delegation records are `Unblocked`; none is outstanding. The owner actions planned at the seal are done: the billing page (`DEL-20261229-01`), the two required checks (`DEL-20261229-02`), the settings SQL (`DEL-20261229-03`), Render's log retention (`DEL-20261230-01`), the go-ahead for paid drafts (`DEL-20261230-04`) and the staging checks (`DEL-20261230-06`, `DEL-20261230-07`). `DEL-20261231-01` was written at this close: six rulings were given in session but had been recorded only in `execution_state.json`.

Post-merge criteria still open (planned at the seal unless marked; stories are graded on their in-sprint criteria):

| Story | What is left | Tracker | Due |
|-------|--------------|---------|-----|
| ST-38 | AC 1: production step timings (accepted shortfall, see Deviations) | `BLG-BE-257` | Any time: EPIC-03 is on production |
| ST-39 | AC 2, AC 3: stored P&L on staging after a nightly run | `BLG-BE-255` | Any time: the nightly staging job ran on 2026-12-31 (run 52895873721); the values have not been read |
| ST-55 | The drift script's own run on staging and production | `BLG-SPEC-247` | Any time |
| ST-58 | AC 4: a docs-only pull request can merge | `BLG-OPS-250` | First docs-only pull request |
| ST-60 | AC 1: a pull request that skips Lighthouse | `BLG-OPS-249` | First pull request that changes only listed files |
| ST-65 | AC 1: the CI check review in a closure record | `BLG-GOV-447` | This cycle's post-ship closure |
| ST-66 | AC 1: the first scheduled daily run | `BLG-OPS-243` | Was due 2026-12-31 06:25 UTC; not seen by 08:02 UTC |
| ST-78 | AC 2: the chat's answer on production | `BLG-AI-46` | When the owner next asks it |
| ST-79 | AC 4: three answers about a breached position | `BLG-AI-51` | When a position is breached, or on staging |
| ST-81 | AC 2: 10 paid drafts on staging | `BLG-AI-53` | Any time; go-ahead given 2026-12-30 |
| ST-95 | AC 1, second half: the v9.22 row | `BLG-QA-273` | This cycle's post-ship closure |
| ST-101 | AC 1 (v9.22 figure) and AC 2 | `BLG-GOV-425` | Post-ship closure; next `sprint_capacity.md` |
| ST-102 | AC 2 | `BLG-GOV-426` | First release after the change |
| ST-103 | AC 2 | `BLG-GOV-427` | First full release after the change |
| ST-105 | AC 2 | `BLG-GOV-436` | Next release |
| ST-108 | AC 2 | `BLG-GOV-434` | Next sealed `sprint_backlog.md` |
| ST-113 | AC 2 | `BLG-GOV-403` | Next Release Planning |
| ST-117 | AC 2 | `BLG-SPEC-251` | Next SI-02 reading |

Also open: `BLG-GOV-428` (ST-118). The Product Owner's 12 new priorities are decided but not yet written into the items; a rebalance, or an edit that the Product Owner directs, does that.

The sealed plan has no carry-forward rows.

Marked complete at this close, each with its criteria met in the QA evidence: `BLG-OPS-245` (P1), `BLG-BE-258` (P2), `BLG-BE-203`, `BLG-BE-210`, `BLG-OPS-225`, `BLG-OPS-230`, `BLG-OPS-242`, `BLG-OPS-247`, `BLG-OPS-248`, `BLG-QA-252`, `BLG-QA-257`, `BLG-QA-258`. The other merged stories' source items are left to post-ship closure STEP 3.1.

## QA Evidence Logs Produced

| EPIC | File | Sign-off | Date |
|------|------|----------|------|
| EPIC-01 | `qa_evidence_EPIC-01.md` | Sprint Execution Engine (agent-mediated, Director of Quality role — §5.3); human QA sign-off and PO acceptance in session 2026-12-30 | 2026-12-30 |
| EPIC-02 | `qa_evidence_EPIC-02.md` | Sprint Execution Engine (agent-mediated, Director of Quality role — §5.3); human QA sign-off and PO acceptance in session 2026-12-30 | 2026-12-30 |
| EPIC-03 | `qa_evidence_EPIC-03.md` | Sprint Execution Engine (agent-mediated, Director of Quality role — §5.3); human confirmation by merge 2026-12-30T08:04:44Z | 2026-12-29 |
| EPIC-04 | `qa_evidence_EPIC-04.md` | Sprint Execution Engine (agent-mediated, Director of Quality role — §5.3); human QA sign-off and PO acceptance in session 2026-12-29 | 2026-12-29 |
| EPIC-05 | `qa_evidence_EPIC-05.md` | Sprint Execution Engine (agent-mediated, Director of Quality role — §5.3); human QA sign-off and PO acceptance in session 2026-12-30 | 2026-12-30 |
| EPIC-06 | `qa_evidence_EPIC-06.md` | Sprint Execution Engine (agent-mediated, Director of Quality role — §5.3); human QA sign-off and PO acceptance in session 2026-12-30 | 2026-12-30 |
| EPIC-07 | `qa_evidence_EPIC-07.md` | Sprint Execution Engine (agent-mediated, Director of Quality role — §5.3); human QA sign-off and PO acceptance in session 2026-12-30 | 2026-12-30 |
| EPIC-08 | `qa_evidence_EPIC-08.md` | Sprint Execution Engine (agent-mediated, Director of Quality role — §5.3); human QA sign-off and PO acceptance in session 2026-12-31 | 2026-12-30 |

Every file has a `## Merge Gate Confirmations` section and a non-blank sign-off date.

## Process Notes

From `execution_state.json` `process_notes`:

- 2026-12-29T20:00:45Z: STEP 0 initialised for all 8 EPICs; this invocation is scoped to EPIC-04 (--epic). spec_references for other EPICs are populated when each EPIC starts.
- EPIC-04: orphaned post-merge commit check run 2026-12-29 after PR #2639 merged; none found.
- EPIC-03: orphaned post-merge commit check run 2026-12-30 after PR #2640 merged; none found.
- 2026-12-30T09:44:15Z: EPIC-01: CI green at 45554eb5e (Playwright run 52722815416, CI Pytest run 52722815275).
- EPIC-01: orphaned post-merge commit check run 2026-12-30 after PR #2641 merged; none found.
- 2026-12-30T14:29:28Z: EPIC-06 started on main 2eb1ba227. EPIC-05: orphaned post-merge commit check after PR #2643 merged; none found.
- 2026-12-30T18:07:20Z: EPIC-08 started on main 46b91fa21. EPIC-07: orphaned post-merge commit check after PR #2645 merged; none found.
- 2026-12-31T08:03:17Z: EPIC-08: orphaned post-merge commit check after PR #2646 merged; none found.
- 2026-12-31T08:03:17Z: Sprint close. All 8 PRs confirmed MERGED; no orphaned commit on any EPIC branch; all 167 spec_references resolve; 120 stories in the slice, the backlog and this file agree.
- 2026-12-31T08:03:17Z: EPIC-02 test_scenarios: tests/test_page_colour_tokens.py corrected to src/lib/pageColourTokens.test.js, which replaced it in EPIC-07 (ST-94, 6152e956b).
- 2026-12-31T08:03:17Z: DEL-20261231-01 added for six in-session rulings (ST-44, ST-53, ST-54, ST-60, ST-69, ST-76) that were recorded in this file but not in delegation_log.md.

Also at this close:

- No `execution_escalations.md` was created: no `ESC-EXEC` record was filed.
- Two untracked leftovers were left alone and not committed: `drift_report.md` (a script's output) and `tests/_st41_guard_selftest_3fcc5820/`.

## Deviations Filed This Sprint

No canonical-spec `DEV-*` record was filed. No P0.

| Story | Grade | Gap | Deviation severity | Tracking item | Tracking item priority |
|-------|-------|-----|--------------------|---------------|------------------------|
| ST-38 | Pass_with_deviation | AC 1: production's step timings are missing, and its connection cost is an estimate. Accepted by the user, 2026-12-30 (`qa_evidence_EPIC-03.md`) | P3 (set at this close; the QA log gives none. A missing measurement, no wrong behaviour) | `BLG-BE-257` | P2 |

Found defects at P1 or P2: 4, all open and accepted.

| Found in | Defect | Severity | Tracking item | Item priority | Acceptance | Status |
|----------|--------|----------|---------------|---------------|------------|--------|
| User question, EPIC-02 | A Playwright shard with many failures runs on instead of stopping | P2 | `BLG-OPS-251` | P2 | PO and DoQ, 2026-12-30 (`qa_evidence_EPIC-02.md`) | **Open**, v9.23 |
| API key audit after EPIC-05 | Recurring duties are missed: the first quarterly key audit was two months late | P2 | `BLG-OPS-252` | P2 | PO and DoQ, 2026-12-31 (`qa_evidence_EPIC-05.md`) | **Open**, v9.23 |
| API key audit after EPIC-05 | The Alpaca key's age is unknown and the paper key is not in the key documents | P2 | `BLG-SEC-56` | P2 | PO and DoQ, 2026-12-31 (`qa_evidence_EPIC-05.md`) | **Open**, v9.23 |
| Duty check after EPIC-05 | The quarterly Playwright and staging re-run is overdue | P2 | `BLG-QA-302` | P2 | PO and DoQ, 2026-12-31 (`qa_evidence_EPIC-05.md`) | **Open**, v9.23 |

None of the four was caused by this sprint's changes.

## Open Escalations

None.

## Net Outcome vs Sprint Goal

**Met, with live checks pending.**

- **Page loads on staging:** Dashboard, Positions and Performance loaded within 5 seconds in 3 of 3 loads. Straight after a deploy, 3 of 9 loads took 5.5 to 6.4 seconds. Production has not been timed step by step.
- **Backend tests on a pull request:** the tests themselves took under 5 minutes in 19 of 20 runs since the change. Counting the wait for a runner, 7 of the 20 took longer, up to 6 min 37 s.
- **P2 defects:** the heat calculator (ST-01), stored P&L (ST-39), the endpoint test (ST-40) and the month-end ranking (ST-41) are fixed. The stored P&L fix still needs its staging check.
- **Rest of the slice:** shipped in full.

Carried from v9.21, outside this sprint: `BLG-BE-251` (P1). Its last criterion is the production evaluation of the 2026-12-31 month-end, read from 2027-01-01.

## System Status Report corrections

`docs/System_status_report.md` has no scenario count cells that this sprint changed and no current `execution_prompt.md` version reference, so STEP 5.1.B needed no correction. The section for this cycle was added.

## Verification Readiness Statement
| Field | Status |
|-------|--------|
| All spec references populated in execution_state.json | Yes |
| All P1–P3 deviations filed and backlog references updated | Yes |
| QA evidence logs complete and DoQ sign-off non-blank for all EPICs | Yes |
