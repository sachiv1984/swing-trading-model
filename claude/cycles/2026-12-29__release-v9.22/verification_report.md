Owner: Director of Quality
Class: Planning Document (Class 4)
Status: Active — Signed off 2026-12-31
Last Updated: 2026-12-31
Cycle: 2026-12-29__release-v9.22

---

# Delivery Verification Report — 2026-12-29__release-v9.22

## §1 — Verification Status

```
Status: Verified_with_deviations
Sprint goal: Make the data pages load on staging within 5 seconds and the backend tests finish within 5 minutes on a pull request, fix the P2 defects in the heat calculator, stored P&L, endpoint test and month-end ranking, and clear the rest of the 120-story slice.
Cycle: 2026-12-29__release-v9.22
Backlog slice source: claude/cycles/2026-12-29__release-v9.22/stage4_backlog_slice.md (with stage4_backlog_slice_addendum.md)
Verification run: 2026-12-31T09:26:49Z
Mode: standard
```

All preflight checks passed. The branch is `main`, `execution_state.json` is sealed, and the slice path matches `backlog_slice_source` (no amendment). All three readiness fields in `sprint_close.md` say Yes. Each of the eight merged EPICs has a signed, dated QA evidence log, and GitHub confirms that its PR is `MERGED` at the recorded merge commit.

The status is `Verified_with_deviations` for two reasons:
- ST-81's staging check failed: 6 of 10 AI plan drafts still had the fault the story set out to remove (P3, `BLG-AI-53`).
- Four found P2 defects are open. Each has a recorded acceptance from the Product Owner and the Director of Quality (§4).

No result is `Fail`, no P0 is open, and all four production database reads passed (§7).

**The sprint goal is met, with one qualification.** The backend tests themselves took under 5 minutes in 19 of 20 pull-request runs. With the wait for a runner included, 7 of the 20 took longer, up to 6 min 37 s (`sprint_close.md`).

## §2 — Traceability Matrix

All 120 slice stories have a record, and all 120 are merged. None was returned or deferred.

| ST Item | Title | Outcome | Spec Reference | Backlog Entry |
|---------|-------|---------|---------------|---------------|
| ST-01 | Fix the Prospective Heat Calculator: it shows no result and treats US prices as pounds | merged | `docs/specs/frontend/pages/risk_dashboard.md#7. Component: Prospective Heat Indicator` (+2) | N/A |
| ST-02 | Say on the tax-year report that HMRC's share-matching rules are not applied | merged | `docs/specs/api_contracts/reports_endpoints.md#GET /reports/tax-year` | N/A |
| ST-03 | Make the ESLint 9 flat config load an ESLint-9-compatible react-hooks plugin | merged | `package.json` | N/A |
| ST-04 | Split src/pages/Positions.js into smaller modules | merged | `docs/specs/frontend/pages/positions.md#Decision-First Table (v2.25)` (+1) | N/A |
| ST-05 | Share the breach test and exit pills across the Positions decision-first table | merged | `docs/specs/frontend/pages/positions.md#Urgency Order` (+1) | N/A |
| ST-06 | Decide one basis for the Positions "To stop" % so it matches the Risk Dashboard | merged | `docs/specs/frontend/pages/positions.md#Stop Distance` (+2) | N/A |
| ST-07 | Decide where an in-grace position already below its stop sorts on Positions | merged | `docs/specs/frontend/pages/positions.md#Urgency Order` | N/A |
| ST-08 | Settle three grace display rules left open by the single grace view | merged | `docs/specs/frontend/pages/positions.md#Grace Period View` (+1) | N/A |
| ST-09 | Decide whether the grace view lists positions whose grace has just ended | merged | `docs/specs/frontend/pages/positions.md#Grace Period View` (+1) | N/A |
| ST-10 | Decide whether a fresh "Data as of" line belongs in the Positions warning strip | merged | `docs/specs/frontend/pages/positions.md#Warning Strip` | N/A |
| ST-11 | State what a Positions warning strip entry shows when its source query fails | merged | `docs/specs/frontend/pages/positions.md#Warning Strip` | N/A |
| ST-12 | Reword the Today list Stops moved rules to match how stop moves are recorded | merged | `docs/specs/frontend/pages/dashboard.md#1B` (+1) | N/A |
| ST-13 | Count Dashboard Card 3 with the same in-grace rule as the grace view it opens | merged | `docs/specs/frontend/pages/dashboard.md#4B` | N/A |
| ST-14 | Make the Trail Stop footnote cover positions at a loss | merged | `docs/specs/frontend/pages/positions.md#Trail Stop Action` | N/A |
| ST-15 | Today list: treat a non-array GET /positions response as an error, not an empty list | merged | `docs/specs/frontend/pages/dashboard.md#1B` | N/A |
| ST-16 | Decide whether the Exit Zone badge should follow the trade plan's R target instead of a fixed 2R | merged | `docs/specs/position_lifecycle_states_registry.md` (+1) | N/A |
| ST-17 | Add two source guards: a page-size warning and a shared grace predicate lint | merged | spec_reference_not_applicable: Tooling only: a CI warning and a lint rule; no product behaviour or spec changes | N/A |
| ST-18 | Reset the pre-entry acknowledgement when the checks change | merged | `docs/specs/frontend/components/position_form.md#Pre-Entry Checks` (+1) | N/A |
| ST-19 | position_form.md: decide whether Trade Entry inputs that differ from the plan snapshot make it stale | merged | `docs/specs/frontend/components/position_form.md#Pre-Entry Checks` | N/A |
| ST-20 | Label the Trade Entry Risk % and date inputs and the market Select | merged | `docs/specs/frontend/components/position_form.md` | N/A |
| ST-21 | Carry entry price and signal from Research View's "Create Trade Plan" | merged | `docs/specs/frontend/pages/research_view.md#4.7` (+1) | N/A |
| ST-22 | Offer "Start Trade from Plan" right after a new plan is saved | merged | `docs/specs/frontend/pages/trade_plan.md#10.1` (+1) | N/A |
| ST-23 | Review "Plan this" placement on watchlisted cards and the "§4.1" wording in the suggested-size line | merged | `docs/specs/frontend/pages/signals.md` | N/A |
| ST-24 | trade_plan.md §5b: drop the `HAS_AI` gate from the "Improve with AI" description | merged | `docs/specs/frontend/pages/trade_plan.md#5b` | N/A |
| ST-25 | trade_history.md: document the `?ticker=` URL filter | merged | `docs/specs/frontend/pages/trade_history.md` | N/A |
| ST-26 | Trade History: show the `?ticker=` banner only where the filter applies | merged | `docs/specs/frontend/pages/trade_history.md` | N/A |
| ST-27 | Give the Trade History filters, AI summary and view toggle light-theme colours | merged | `docs/specs/frontend/pages/trade_history.md` | N/A |
| ST-28 | Decide whether a failed Regenerate should keep the existing AI monthly summary | merged | `docs/specs/frontend/pages/reports.md` (+1) | N/A |
| ST-29 | Decide whether the portfolio value and allocation charts removed with the legacy Dashboard should return | merged | spec_reference_not_applicable: Product decision recorded on the backlog item; nothing built | N/A |
| ST-30 | Analytics section link: keep the section in view while sections above it finish loading | merged | `docs/specs/frontend/pages/analytics.md#19.1` | N/A |
| ST-31 | Make the Signals "Rebalance Exit" badge meet WCAG AA contrast | merged | `docs/specs/frontend/pages/signals.md` | N/A |
| ST-32 | Build or retire the Strategy vs backtest P&L bar chart in strategy_benchmark.md §5.2 | merged | `docs/specs/frontend/pages/strategy_benchmark.md` | N/A |
| ST-33 | Decide whether the DashboardCard label should stay primary text or return to secondary | merged | `docs/specs/frontend/design_system.md` | N/A |
| ST-34 | Move the remaining shared components onto the semantic colour tokens | merged | `docs/specs/frontend/design_system.md` | N/A |
| ST-35 | Replace moment with date-fns on System Status and remove moment | merged | `docs/specs/frontend/pages/system_status.md` | N/A |
| ST-36 | navigation.md §Default Expansion: state when the sidebar collapse state resets | merged | `docs/specs/frontend/pages/navigation.md` | N/A |
| ST-37 | Align dashboard.md §1A Earnings Alert click target with the shipped card | merged | `docs/specs/frontend/pages/dashboard.md` | N/A |
| ST-38 | Find and fix the slow data loading on staging and the live app | merged | `docs/ops/api_performance_baseline.md#56` | N/A |
| ST-39 | Keep stored P&L in step with the price in the nightly job | merged | `docs/specs/api_contracts/position_endpoints.md` | N/A |
| ST-40 | Make the System Status endpoint test safe to run and its result meaningful | merged | `docs/specs/api_contracts/health_endpoints.md` (+3) | N/A |
| ST-41 | Stop a failed index download from counting as a valid momentum ranking | merged | `docs/specs/api_contracts/signal_endpoints.md` (+1) | N/A |
| ST-42 | Write attributed provider calls off the response path and on shutdown | merged | `docs/specs/api_contracts/ops_endpoints.md` | N/A |
| ST-43 | Retire the per-call-site Alpaca call logging now that every Alpaca call is attributed | merged | `docs/specs/api_contracts/ops_endpoints.md` (+1) | N/A |
| ST-44 | Decide how Regime Adherence counts a trade plan saved while the regime was unknown | merged | `docs/specs/metrics/si02_drift_score.md` | N/A |
| ST-45 | Fire the risk-off regime alert for a measured market while the other market is unknown | merged | `docs/specs/api_contracts/alerts_endpoints.md` | N/A |
| ST-46 | Reject a non-positive FX override in POST /portfolio/size | merged | `claude/strategy/strategy_rules.md#4.1.4` (+1) | N/A |
| ST-47 | Run the remaining ensure_* DDL calls once per process | merged | `docs/ops/ensure_ddl_insert_call_sites.md` | N/A |
| ST-48 | Use the typographic minus in the monthly P&L summary fallback | merged | `docs/specs/api_contracts/ai_endpoints.md` | N/A |
| ST-49 | Reuse one connection for the monthly P&L exit-condition breakdown | merged | `docs/specs/api_contracts/reports_endpoints.md` | N/A |
| ST-50 | Move strategy v1.17 and v1.20 effective dates to their deploy dates | merged | `claude/strategy/strategy_rules.md` | N/A |
| ST-51 | Return journal-summary history trade_ids as an array of UUID strings | merged | `docs/specs/api_contracts/ai_endpoints.md` | N/A |
| ST-52 | Net R-multiple must not treat a US trade's USD risk as GBP when entry_fx_rate is NULL | merged | `docs/specs/api_contracts/trade_endpoints.md` | N/A |
| ST-53 | Record or correct US lifecycle-state history written from v9.12 to v9.16 | merged | `docs/specs/data_model.md` | N/A |
| ST-54 | Snapshot Plan vs Reality's planned entry from the linked plan, not the signal's price at exit | merged | `docs/specs/api_contracts/trade_endpoints.md` (+1) | N/A |
| ST-55 | Align the settings table's live defaults for the fixed strategy columns | merged | `docs/specs/data_model.md` | N/A |
| ST-56 | Cross-reference §9.1's exit refusal from §8.3 manual exit | merged | `claude/strategy/strategy_rules.md#8.3` | N/A |
| ST-57 | Keep the scheduled trading jobs running within the private repository's CI allowance | merged | `docs/ops/scheduled_workflows_inventory.md#if-the-repository-becomes-private` (+2) | N/A |
| ST-58 | Run the full backend test suite in parallel jobs, once per pull-request push | merged | `docs/ops/ci_pipeline_baseline.md#13` (+1) | N/A (open: `BLG-OPS-250` ✓) |
| ST-59 | Make the backend coverage report faster: reuse the base figure and cancel superseded runs | merged | `docs/ops/ci_pipeline_baseline.md#13` | N/A |
| ST-60 | Skip the Lighthouse check on pull requests that cannot change the app | merged | `docs/specs/frontend/performance_budget.md#41` | N/A (open: `BLG-OPS-249` ✓) |
| ST-61 | Make the pinned-Python requirements check block merges | merged | spec_reference_not_applicable: CI workflow and test tooling only; no canonical spec describes it. Checked against the source backlog item and the workflow itself. | N/A |
| ST-62 | Unit-test the detect-code-changes action's fail-safe paths | merged | `docs/ops/ci_pipeline_baseline.md#11` | N/A |
| ST-63 | Select tests that reach runtime readers of docs/ in the docs-coupled subset | merged | spec_reference_not_applicable: CI workflow and test tooling only; no canonical spec describes it. Checked against the source backlog item and the workflow itself. | N/A |
| ST-64 | Make the visual-baseline workflow survive a modified tracked file and report the real cause | merged | spec_reference_not_applicable: CI workflow and test tooling only; no canonical spec describes it. Checked against the source backlog item and the workflow itself. | N/A |
| ST-65 | Review the speed and value of every CI check at post-ship closure | merged | `claude/system/post_ship_closure.md#step-129` (+1) | N/A (open: `BLG-GOV-447` ✓) |
| ST-66 | Probe daily that production refuses a request without the access token | merged | `docs/ops/access_control_runbook.md#6.1` | N/A (open: `BLG-OPS-243` ✓) |
| ST-67 | Scan every commit of a pull request for secrets, not only the first 30 | merged | spec_reference_not_applicable: CI tooling: no canonical spec | N/A |
| ST-68 | Stop two workflows running a pull request's title as part of a command | merged | spec_reference_not_applicable: CI tooling: no canonical spec | N/A |
| ST-69 | Correct the Alpaca key names in the rotation steps and settle the rotation interval | merged | `docs/ops/alpaca_key_rotation_policy.md#rotation-schedule` (+1) | N/A |
| ST-70 | Serve a disallow-all robots.txt at the GitHub Pages host root | merged | `docs/operations/credential_policy.md#1.1` | N/A |
| ST-71 | Rewrite API redirect Location headers in the access-layer Worker | merged | spec_reference_not_applicable: Edge Worker: no canonical spec | N/A |
| ST-72 | Make the dependency scan block only high and critical findings, and list the CVEs it ignores | merged | spec_reference_not_applicable: CI tooling: no canonical spec | N/A |
| ST-73 | Fail CI when a deploy workflow or .env file passes a third-party secret into a REACT_APP_ variable | merged | `docs/security/api_key_security_register.md#6` | N/A |
| ST-74 | Confirm Render's log retention on the free plan | merged | `docs/ops/render_log_retention_policy.md#2` (+1) | N/A |
| ST-75 | Delete AI output samples after 90 days in the daily clean-up | merged | `docs/specs/api_contracts/ops_endpoints.md` (+2) | N/A |
| ST-76 | Decide which feature area signal generation belongs to in the cost report | merged | `docs/ops/cost_by_feature_area.md#2` | N/A |
| ST-77 | Rebuild the §13.2 trading-change check on a sentence and clause model | merged | `docs/specs/api_contracts/ai_endpoints.md#POST /ai/journal-summary` (+1) | N/A |
| ST-78 | Have the chat report a rule-based exit as what the rule says, not as its own advice | merged | `docs/specs/api_contracts/ai_endpoints.md` | N/A |
| ST-79 | Chat: always say when a position's stop has been breached | merged | `docs/specs/api_contracts/ai_endpoints.md` (+2) | N/A |
| ST-80 | Stop the monthly summary describing a finished tax year as "to date" | merged | `docs/specs/api_contracts/reports_endpoints.md` (+1) | N/A |
| ST-81 | Stop "Improve with AI" describing the planned entry as a breakout level | merged | `docs/specs/api_contracts/ai_thesis_generation.md` (+2) | N/A (open: `BLG-AI-53` ✓) |
| ST-82 | Give AI trade-plan generation its own §13 review and decide whether it needs an output check | merged | `claude/strategy/strategy_rules.md` (+2) | N/A |
| ST-83 | Make the remaining duplicated Playwright scenario IDs unique (SC-CSV, SC-GP, SC-LS, SC-MRU, SC-TP) | merged | spec_reference_not_applicable: Renames test scenario IDs and their citations; no canonical spec defines them. | N/A |
| ST-84 | Re-derive the Playwright coverage matrix spec index (55 of 159 specs missing) | merged | `docs/qa/playwright_coverage_matrix.md#2. Spec File Index` | N/A |
| ST-85 | Retarget the removed popover and border token tests to a live dialog | merged | `docs/specs/frontend/design_system.md#Modal / Dialog Theming` | N/A |
| ST-86 | Guard positions.portfolio_id and total_cost NOT NULL in the seed/insert invariant test | merged | `docs/specs/data_model.md#positions` | N/A |
| ST-87 | Cover UK (.L) tickers in the "Plan this" flow and settle the ticker form | merged | `docs/specs/frontend/pages/trade_plan.md#2. Navigation and Routes` | N/A |
| ST-88 | Mobile coverage for the Signals card action row and the Screener action cell | merged | `docs/specs/frontend/pages/signals.md` (+1) | N/A |
| ST-89 | Fix order-dependent log capture in the sizing fail-open test | merged | spec_reference_not_applicable: Test isolation in one pytest file; no spec behaviour is involved. | N/A |
| ST-90 | Confirm on staging that US lifecycle badges and View Trail show correctly after ST-17 | merged | `docs/specs/frontend/pages/positions.md` | N/A |
| ST-91 | Run the Arc 2 protocol's backend write-through checks on staging once | merged | `docs/qa/arc2_e2e_qa_protocol.md#5.1` | N/A |
| ST-92 | Test the Today list Stops moved window on weekend and mid-week clocks | merged | `docs/specs/frontend/pages/dashboard.md#1B` | N/A |
| ST-93 | Make SC-JNL-17 prove the red-flag debounce restarts on each keystroke | merged | `docs/specs/frontend/pages/journal.md` | N/A |
| ST-94 | Make the page colour token check read JSX class names, not single-line strings | merged | `docs/specs/frontend/design_system.md#Page Colour Token Sweep` | N/A |
| ST-95 | Track escaped defects per release as a quality trend | merged | `claude/cycles/velocity_metrics.md#Accepted Defects per Release` | N/A (open: `BLG-QA-273` ✓) |
| ST-96 | Record whether the Performance CWV baseline includes the Strategy Benchmark section | merged | `docs/specs/frontend/performance_budget.md#5. Baseline` | N/A |
| ST-97 | Fail a QA evidence log that neither names its scenario files nor cites a full CI run | merged | `claude/system/templates/qa_evidence_template.md` | N/A |
| ST-98 | Make the P1/P2 commit check require a written acceptance, not only the item's ID | merged | `claude/system/execution_prompt_appendix.md` | N/A |
| ST-99 | Review sprint close reconciliation as one mechanism, and list every criterion not met as written | merged | `claude/system/execution_prompt_appendix.md` | N/A |
| ST-100 | Ask for the first-time-right line before the first code edit, not at commit | merged | `.claude/skills/first-time-right/SKILL.md` | N/A |
| ST-101 | Measure per-story ceremony and reserve sprint capacity for it | merged | `claude/system/sprint_planning_prompt.md` (+3) | N/A (open: `BLG-GOV-425` ✓) |
| ST-102 | Write each story's routine records in one commit | merged | `claude/system/execution_prompt.md` (+1) | N/A (open: `BLG-GOV-426` ✓) |
| ST-103 | Apply non-urgent governance prompt patches in one batch at post-ship closure | merged | `claude/system/shared_standards.md` (+3) | N/A (open: `BLG-GOV-427` ✓) |
| ST-104 | Add the §25 DoQ checks as checkbox lines in the QA evidence template | merged | `claude/system/templates/qa_evidence_template.md` | N/A |
| ST-105 | QA evidence template: make the row-concision part of the 30% saving enforceable | merged | `claude/system/templates/qa_evidence_template.md` | N/A (open: `BLG-GOV-436` ✓) |
| ST-106 | Split-achievability case (ii): carry an open escalation onto the follow-up item before bannering the source | merged | `claude/system/post_ship_closure.md` | N/A |
| ST-107 | Sprint Execution: a fix that clears a recorded known false positive updates that record in the same commit | merged | `claude/system/execution_prompt.md` | N/A |
| ST-108 | Align Sprint Planning's execution_state.json ownership rule with the sprint-start commit on main | merged | `claude/system/sprint_planning_prompt.md` | N/A (open: `BLG-GOV-434` ✓) |
| ST-109 | Add the Base44 prompt file field to the delegation record schema and the Base44 owner charter | merged | `claude/system/shared_standards.md` (+2) | N/A |
| ST-110 | Settle whether a non-blocking escalation open 72h halts under the SLA Breach Rule | merged | `claude/system/shared_standards.md` (+1) | N/A |
| ST-111 | Use one disposition set across the three escalation SLA checks | merged | `claude/system/shared_standards.md` (+3) | N/A |
| ST-112 | Give the 10-cycle product-scope exclusions re-confirmation a trigger | merged | `claude/system/roadmap_prompt.md` | N/A |
| ST-113 | Wire the spec debt aging report into Release Planning §1.1 or `groom backlog` | merged | `claude/system/release_planning_prompt.md` | N/A (open: `BLG-GOV-403` ✓) |
| ST-114 | Make the arc velocity report an arc-close output and a Release Planning input for arc-boundary cycles | merged | `claude/system/post_ship_closure.md` (+1) | N/A |
| ST-115 | Settle the clash between the no-IDs-in-headings rule and DEV-xxx deviation headings | merged | `claude/system/shared_standards.md` (+1) | N/A |
| ST-116 | Decide whether data_model.md migration headings may carry their DS-nn identifier | merged | `claude/system/shared_standards.md` (+1) | N/A |
| ST-117 | Replace the SI-02 gate query in the roadmap with the corrected join | merged | `claude/roadmap/current_roadmap.md` (+2) | N/A (open: `BLG-SPEC-251` ✓) |
| ST-118 | Re-rate the 12 gated Arc 5 items held at P1 since 2026-07-28 | merged | `claude/cycles/2026-12-29__release-v9.22/qa_evidence_EPIC-08.md` | N/A (open: `BLG-GOV-428` ✓) |
| ST-119 | Review whether the 40% Skill-Silo ceiling still discriminates | merged | `claude/system/roadmap_prompt.md` (+2) | N/A |
| ST-120 | Remove the expired BLG-OPS-53 entry from the backlog gate scan's allow-list | merged | `scripts/scan_backlog_gate_conditions.py` | N/A |

Full `spec_references` are in `sprint_close.md` § Items Done. Every file path was checked during this run and exists. The 11 stories marked `spec_reference_not_applicable` are exempt, not gaps.

`Traceability gaps: 0 | Items returned: 0 | Backlog entries added this run: 1` (`BLG-OPS-254`, §5)

## §3 — QA Evidence Summary

| EPIC | Items | Pass | Fail | Sign-off | Notes |
|------|-------|------|------|----------|-------|
| EPIC-01 | 17 | 17 | 0 | ✓ agent-mediated DoQ (§5.3) 2026-12-30; human QA + PO 2026-12-30 | ST-04 `Pass with notes` |
| EPIC-02 | 20 | 20 | 0 | ✓ agent-mediated DoQ (§5.3) 2026-12-30; human QA + PO 2026-12-30 | All `Pass` |
| EPIC-03 | 19 | 19 | 0 | ✓ agent-mediated DoQ (§5.3) 2026-12-29; human confirmation by merge 2026-12-30 | ST-38 `Pass_with_deviation`, gap since closed (§4); ST-47 `Pass with notes` |
| EPIC-04 | 9 | 9 | 0 | ✓ agent-mediated DoQ (§5.3) 2026-12-29; human QA + PO 2026-12-29 | All `Pass`; three post-merge criteria open |
| EPIC-05 | 11 | 11 | 0 | ✓ agent-mediated DoQ (§5.3) 2026-12-30; human QA + PO 2026-12-30 | All `Pass`; ST-66 AC 1 open |
| EPIC-06 | 6 | 6 | 0 | ✓ agent-mediated DoQ (§5.3) 2026-12-30; human QA + PO 2026-12-30 | All `Pass`; ST-81 AC 2 was then run and not met (§4) |
| EPIC-07 | 15 | 15 | 0 | ✓ agent-mediated DoQ (§5.3) 2026-12-30; human QA + PO 2026-12-30 | ST-85 and ST-89 `Pass with notes`; ST-95 post-merge half open |
| EPIC-08 | 23 | 23 | 0 | ✓ agent-mediated DoQ (§5.3) 2026-12-30; human QA + PO 2026-12-31 | All `Pass`; post-merge criteria open on seven stories |
| **Total** | **120** | **120** | **0** | | |

- **Sign-off format (STEP -1.3):** all eight use the accepted agent-mediated format. None needs a counter-signature.
- **Comments:** every `Pass with notes` and `Pass_with_deviation` row says what differs.
- **Criteria check (STEP 2.2):** every criterion in the slice is named in its evidence row. ST-70 names only AC 2, because its two criteria are alternatives.
- **Out of date since signing:** `qa_evidence_EPIC-03.md` says that no P1/P2 found defect was filed. `BLG-OPS-253`, a regression from ST-38, was found after the close (§4). The log belongs to the Director of Quality and was not edited.

## §4 — Deviation Register

No canonical-spec `DEV-*` record was filed, so there is no Known Deviations entry to check. Each tracking item's priority was read from `backlog.md` during this run.

**Narrowed or unmet criteria**

| Deviation Ref | ST Item | Priority | Description | Disposition | Backlog Item |
|---------------|---------|----------|-------------|-------------|-------------|
| ST-81 AC 2 | ST-81 | P3 | 10 real drafts on staging, 2026-12-31: 6 had wording the story forbids and the check did not catch it. Three are clear faults and three were ruled faults by the AI Compliance & Governance Officer. The check withheld faulty text on 2 other drafts | Recorded. Severity ruled by the user (Director of Quality and Product Owner) at this verification | `BLG-AI-53` (P3, open, v9.23) |
| ST-38 AC 1 (Pass_with_deviation) | ST-38 | P3 | Production step timings were missing | Resolved post-merge: recorded 2026-12-31, before this run (`qa_evidence_EPIC-03.md`, Post-Merge Checks) | `BLG-BE-257` (complete) |

ST-81 does not contradict its spec: `ai_thesis_generation.md` says that the forms checked are "known phrasings, not a complete set". No Known Deviations entry is needed.

**Found P2 defects, open (4)**

| Deviation Ref | ST Item | Priority | Description | Disposition | Backlog Item |
|---------------|---------|----------|-------------|-------------|-------------|
| Found | EPIC-02 | P2 | A Playwright shard with many failures runs on instead of stopping | Accepted — PO + DoQ 2026-12-30 | `BLG-OPS-251` |
| Found | EPIC-05 | P2 | Recurring duties are missed: the first quarterly key audit was two months late | Accepted — PO + DoQ 2026-12-31 | `BLG-OPS-252` |
| Found | EPIC-05 | P2 | The Alpaca key's age is unknown, and the paper key is not in the key documents | Accepted — PO + DoQ 2026-12-31 | `BLG-SEC-56` |
| Found | EPIC-05 | P2 | The quarterly Playwright and staging re-run is overdue | Accepted — PO + DoQ 2026-12-31 | `BLG-QA-302` |

**Found P3 defect, filed by this run (1)**

| Deviation Ref | ST Item | Priority | Description | Disposition | Backlog Item |
|---------------|---------|----------|-------------|-------------|-------------|
| Found | None (dates from v9.20) | P3 | The stop health check has not run after a deploy since 2026-12-18, because the workflow it waits for was renamed that day. Its weekday run still works | Recorded; filed with the user's approval | `BLG-OPS-254` (v9.23) |

**Found P2 defect, resolved before this run (1).** The LL-v8.6-P4-03 carve-out applies. `BLG-OPS-253`: ST-38 broke the start of the Data Provider Outage Check, so its 2026-12-31 run checked nothing. It was fixed by PR #2647 (merge `14849b1ef`), and run 52936174073 then checked the missed day.

**Hard blocks:** none unaccepted.

**Acceptance records (P1/P2).** The user gave these in session, as Product Owner and Director of Quality:
- **`BLG-OPS-251`:** a known issue to fix in v9.23 (`qa_evidence_EPIC-02.md`).
- **`BLG-OPS-252`, `BLG-SEC-56`, `BLG-QA-302`:** known issues to fix in v9.23, none caused by this sprint (`qa_evidence_EPIC-05.md`; PR #2646 comment 8248185031).

**Not deviations of this sprint:** the site review of 2026-12-31 (`docs/ux/site_review_2026-12-31.md`) filed 12 findings, `BLG-FE-385` to `BLG-FE-396`. The first four are P2 for v9.23, with priorities confirmed by the user. None is an unmet criterion of a v9.22 story.

## §5 — Outstanding Items and Deferred Execution Blockers

### (a) Outstanding items carried to backlog

| Item | Type | Outcome | Backlog ref |
|------|------|---------|-------------|
| ST-81 AC 2 | Post-merge | Run and not met (§4). Retargeted to v9.23 by the user | `BLG-AI-53` ✓ |
| ST-58 AC 4 | Post-merge | Open until the first docs-only pull request | `BLG-OPS-250` ✓ |
| ST-60 AC 1 | Post-merge | Open until a pull request changes only listed files | `BLG-OPS-249` ✓ |
| ST-65 AC 1 | Post-merge | Due at this cycle's post-ship closure | `BLG-GOV-447` ✓ |
| ST-66 AC 1 | Post-merge | Open. The first scheduled run was due 2026-12-31 06:25 UTC and had not appeared by 09:22 UTC. GitHub often starts scheduled runs hours late | `BLG-OPS-243` ✓ |
| ST-95 AC 1, second half | Post-merge | Due at this cycle's post-ship closure | `BLG-QA-273` ✓ |
| ST-101 AC 1 and AC 2 | Post-merge | v9.22 figure at post-ship closure; AC 2 at the next `sprint_capacity.md` | `BLG-GOV-425` ✓ |
| ST-102 AC 2 | Post-merge | First release after the change | `BLG-GOV-426` ✓ |
| ST-103 AC 2 | Post-merge | First full release after the change | `BLG-GOV-427` ✓ |
| ST-105 AC 2 | Post-merge | Next release | `BLG-GOV-436` ✓ |
| ST-108 AC 2 | Post-merge | Next sealed `sprint_backlog.md` | `BLG-GOV-434` ✓ |
| ST-113 AC 2 | Post-merge | Next Release Planning | `BLG-GOV-403` ✓ |
| ST-117 AC 2 | Post-merge | Next SI-02 reading | `BLG-SPEC-251` ✓ |
| ST-118 priorities | Decided, not yet written | A rebalance, or an edit the Product Owner directs, writes them | `BLG-GOV-428` ✓ |
| Stop health check after a deploy | Found by this run | Filed | `BLG-OPS-254` ⚠ added |
| Production evaluation of the 2026-12-31 month-end | Carried from v9.21, last criterion of a P1 | Not due yet. Read `momentum_signal_runs.evaluated_month_end` from 2027-01-01. A ranking completed by the end of 2027-01-04 UTC counts; the exit check retries until 2027-01-07 | `BLG-BE-251` ✓ |

**Met since the sprint close, all on 2026-12-31:** ST-38 AC 1 (`BLG-BE-257`), ST-39 AC 2 and AC 3 (`BLG-BE-255`), ST-55 (`BLG-SPEC-247`), ST-78 AC 2 (`BLG-AI-46`) and ST-79 AC 4 (`BLG-AI-51`). Each is marked complete in `backlog.md`.

All 16 delegations are closed and no escalation is open.

### (b) Deferred execution blocker dispositions

No deferred execution blockers: the list in `state.json` is empty.

### Stale parked items

Not applicable: the slice has no `parked` items.

## §6 — Test Coverage Assessment

| EPIC | `test_scenarios` | Status |
|------|------------------|--------|
| EPIC-01 | 21 files | Some are not named; the log cites the full suite, CI run 52728695738, which includes them all |
| EPIC-02 | 44 files | Most are not named; the log cites the full suite, CI run 52748543315 (2,002 browser tests), which includes them all |
| EPIC-03 | 47 files | All named |
| EPIC-04 | 8 files | All named |
| EPIC-05 | 10 files | All named |
| EPIC-06 | 9 files | All named |
| EPIC-07 | 15 files | All named |
| EPIC-08 | 7 files | All named |

Every scenario path exists. ST-77 replaced the trading-change check, and all its scenario files were run. ST-94 replaced `tests/test_page_colour_tokens.py` with a Jest test, and the state file names the replacement.

### Test Scenario Gaps — Structured Register

| gap_id | EPIC | Description | Qualifying reason | Disposition |
|--------|------|-------------|-------------------|-------------|
| TSG-v9.22-01 | EPIC-06 | Six sentences from the staging drafts pass the plan draft check and have no test | A stated purpose of ST-81 that the existing tests did not catch | backlog_item_created: `BLG-AI-53` already requires a test for all six, so no separate `TEST-GAP` item was filed |
| TSG-v9.22-02 | None | Nothing tests that the workflow name a `workflow_run` trigger waits for exists | The rename of 2026-12-18 stopped the after-deploy stop check without any failure | backlog_item_created: `BLG-OPS-254` includes the test |

## §7 — System Status Confirmation

**Corrected.** The section for this cycle in `docs/System_status_report.md` lists all eight merged EPICs. Changes made:
- The status line now reads `Verified_with_deviations — 2026-12-31` (routine).
- The EPIC-03 row said that the ST-38 timings are missing. It now says that they were recorded, and names `BLG-OPS-253`.
- The EPIC-06 row now notes ST-81 AC 2.
- The deviations line under "Verification inputs ready" now matches.

### Production read checks

Database reads ran through the read-only Supabase MCP server. Each query was shown to the user before it ran. Run time is approximate: about 2026-12-31T09:22Z.

| # | Check | Result | Outcome |
|---|-------|--------|---------|
| 1 | US earnings data is fresh | Fetched 2026-12-30 22:14 UTC; 2,568 symbols | **Pass** |
| 2 | Nightly jobs ran and passed | All six jobs present and `ok`, with no error. Last runs 2026-12-31, 01:53 to 03:08 UTC | **Pass** |
| 3 | Stops were recalculated | 1 position due, 1 recalculated; oldest 2026-12-31 02:51 UTC | **Pass** |
| 4 | Planned, ST-55 AC 1: `settings` defaults | `min_hold_days` 10, `atr_period` 14, `atr_multiplier_initial` 5.0, `atr_multiplier_trailing` 2.0 | **Pass** |
| 5 | Planned, ST-66 AC 1: the daily refusal check ran | No scheduled run yet. The only run is the manual test of 2026-12-30 (52765878932) | **Not run**; `BLG-OPS-243` |
| 6 | Planned, ST-75 AC 4: the clean-up lists `ai_output_boundary_samples` | Recorded at sprint close from run 52845791790, which is still the latest | **Pass** |
| 7 | Planned, ST-78 AC 2 and ST-79 AC 4: chat answers | Recorded on 2026-12-31 before this run (`qa_evidence_EPIC-06.md`) | **Pass** |
| 8 | Planned, ST-117 AC 2: SI-02 reading | Not due until the next reading | **Not run**; `BLG-SPEC-251` |

Queries:

```sql
SELECT last_attempt_at, fetched_at, (SELECT COUNT(*) FROM jsonb_object_keys(dates)) AS symbols FROM us_earnings_calendar;
SELECT job_name, last_run_utc, last_status, last_error FROM nightly_job_runs ORDER BY job_name;
SELECT COUNT(*) AS due, COUNT(*) FILTER (WHERE p.stop_calculated_at::date >= r.last_run_utc::date) AS recalculated, MIN(p.stop_calculated_at) AS oldest FROM positions p JOIN nightly_job_runs r ON r.job_name = 'trailing_stop' WHERE p.status = 'open' AND p.entry_date::date + 10 <= r.last_run_utc::date AND NOT EXISTS (SELECT 1 FROM position_split_adjustments s WHERE s.position_id = p.id AND s.confirmed_at IS NULL);
SELECT column_name, column_default FROM information_schema.columns WHERE table_name = 'settings' AND column_name IN ('min_hold_days','atr_period','atr_multiplier_initial','atr_multiplier_trailing');
```

**Failed runs on `main` since the first merge (2):**
- **Data Provider Outage Check**, 2026-12-31 (run 52909635395): fixed, see `BLG-OPS-253` in §4.
- **Post-Deploy Stop Health Check**, 2026-12-30 15:25 UTC (run 52780311011): the API answered `HTTP 429` to the wake-up call, so no position was read. It is not evidence of a stop fault, and check 3 passed. The source of the 429 was not established. The next scheduled run had not started when this report was written.

## §9 — Sign-off Block

## Director of Quality Sign-off

- [x] Traceability complete (or gaps documented with rationale)
- [x] QA evidence reviewed and accepted
- [x] Deviation register reviewed; all P0/P1/P2 dispositions confirmed
- [x] Test coverage gaps actioned (backlog items created)
- [x] System status report confirmed accurate
- [x] Deferred execution blockers dispositioned

Signed off by: Director of Quality (the user, human, in session)
Date: 2026-12-31
Comments: Signed off in session from the engine's summary, before this report was written out. The user ruled ST-81 AC 2 a P3 and approved `BLG-OPS-254` as a P3 for v9.23.

## Product Owner Acceptance

- [x] Outstanding items confirmed in backlog
- [x] P1/P2 deviation acceptances confirmed (if any)
- [x] Deferred execution blocker outcomes acknowledged
- [x] Next cycle cleared to open

Accepted by: Product Owner (the user, human, in session)
Date: 2026-12-31
Comments: Accepted in session, in the same answer. The four open P2s, the ST-81 fault and the open post-merge criteria are acknowledged as backlog work. The next cycle is cleared to open.
