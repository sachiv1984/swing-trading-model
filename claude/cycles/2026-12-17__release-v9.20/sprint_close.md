Owner: PMO Lead
Class: Operational Record (Class 3)
Status: Active
Last Updated: 2026-12-22
Cycle: 2026-12-17__release-v9.20

---

# Sprint Close Record — 2026-12-17__release-v9.20

## Sprint Goal

Put access control in front of the site and the API, which closes the last open row of the DL-089 Phase 4 programme plan. Fix the WCAG 2.2 Level A and 320 px reflow failures that v9.19 recorded, including the three core-journey forms. Correct the v9.19 debrief, chat, Plan vs Reality and production-operations defects so that AI output, trade figures and production records are right.

## Items Done

All 36 in-scope ST items are merged to `main` across 6 EPICs and 6 PRs. None was returned or deferred. The count matches the sealed `sprint_backlog.md` ("Scope confirmed: 36 stories across 6 EPICs in a single sprint; none deferred, none conditional"). Every `### ST-xx` in `stage4_backlog_slice.md` (ST-01 to ST-36) has an `execution_state.json` entry. Every story has `acceptance_verified: true` and `deviations_filed: true`. EPICs are listed in merge order.

### EPIC-01 — Accessibility and Phone Layout Fixes (build-and-ship) (PR #2403, merged 2026-12-18T08:23:56Z, merge commit `010de826`)

| ST | Title | Classification | Commit SHA | Spec reference(s) |
|----|-------|----------------|------------|--------------------|
| ST-01 | Make sortable table column headers work from the keyboard | autonomous | `ddef9316` | `docs/specs/frontend/pages/trade_history.md#Keyboard Sorting and Row Expansion`; `docs/specs/frontend/pages/trade_history.md#Sortable Columns (v2.6, ST-11)`; `docs/specs/frontend/pages/screener_results.md#Keyboard Sorting (v9.20 design gate)`; `docs/specs/frontend/pages/performance.md#Keyboard Sorting (v9.20 design gate)`; `docs/design/2026-12-17__release-v9.20/keyboard-and-reflow/decision_record.md`; `tests/e2e/keyboard-sortable-headers.spec.js` |
| ST-02 | Let Trade History rows expand from the keyboard | autonomous | `b8a16dec` | `docs/specs/frontend/pages/trade_history.md#Keyboard Sorting and Row Expansion`; `docs/design/2026-12-17__release-v9.20/keyboard-and-reflow/decision_record.md`; `tests/e2e/trade-history-row-toggle-keyboard.spec.js` |
| ST-03 | Give every chart a text alternative | autonomous | `706d991a` | `docs/design/2026-12-17__release-v9.20/chart-text-alternatives/decision_record.md`; `docs/specs/frontend/design_system.md#Accessibility`; `docs/specs/frontend/pages/performance.md#Chart Text Alternatives (v9.20 design gate)`; `docs/specs/frontend/pages/risk_dashboard.md#Chart Text Alternatives (v9.20 design gate)`; `docs/specs/frontend/pages/settings.md#Chart Text Alternatives (v9.20 design gate)`; `docs/specs/frontend/pages/strategy_benchmark.md#Chart Text Alternatives (v9.20 design gate)`; `tests/e2e/chart-text-alternatives.spec.js`; `tests/e2e/wcag22-journeys.spec.js` |
| ST-04 | Stop the Signals card and two Performance rows scrolling the page sideways on a 320 px phone | autonomous | `706d991a` | `docs/specs/frontend/pages/signals.md#320 px Reflow (v9.20 design gate)`; `docs/specs/frontend/pages/performance.md#320 px Reflow (v9.20 design gate)`; `docs/design/2026-12-17__release-v9.20/keyboard-and-reflow/decision_record.md`; `tests/e2e/phone-reflow.spec.js` |
| ST-05 | Bring the Exit dialog, Trade Plan and Trade Entry forms into line with the error-message standard | autonomous | `a99676bf` | `docs/design/2026-12-17__release-v9.20/form-errors/decision_record.md`; `docs/specs/frontend/design_system.md#Error Messages`; `docs/specs/frontend/components/exit_modal.md#Error Messages`; `docs/specs/frontend/components/position_form.md#Validation Errors`; `docs/specs/frontend/pages/trade_plan.md#Validation and Error Summary (v9.20 design gate)`; `tests/e2e/form-error-summary.spec.js`; `tests/e2e/wcag22-journeys.spec.js` |
| ST-06 | Make the WCAG 2.2 Daily Position Monitor journey reliable and end its quarantine | autonomous | `884f7c58` | `docs/testing/flaky_test_quarantine_process.md`; `tests/e2e/fixtures/wcag22-checks.js`; `tests/e2e/wcag22-journeys.spec.js` |
| ST-07 | Trade Reflections says "No closed trades yet" when a ticker search has no match | autonomous | `acf8bb57` | `docs/specs/frontend/pages/journal.md`; `docs/specs/frontend/pages/reflections.md`; `tests/e2e/journal.spec.js` |
| ST-08 | Assert the ST-25 colour changes that have no Playwright coverage | autonomous | `acf8bb57` | `docs/design/2026-10-16__release-v9.13/coloured-button-fills/decision_record.md`; `tests/e2e/coloured-button-fills.spec.js` |

### EPIC-06 — Governance Process and Record Fixes (PR #2404, merged 2026-12-18T09:54:01Z, merge commit `7b6c7d9a`)

| ST | Title | Classification | Commit SHA | Spec reference(s) |
|----|-------|----------------|------------|--------------------|
| ST-33 | Fail unfiled cycle escalations and unmerged stories under a merged EPIC in the execution state check | autonomous | `599ef8a1` | `claude/system/execution_prompt.md#9.2 State Update Rule (Hard Requirement)`; `scripts/check_execution_state_consistency.py`; `tests/test_check_execution_state_consistency.py` |
| ST-34 | Skill-Silo rolling-average automation | autonomous | `3e7fe18e` | `claude/system/roadmap_prompt.md#7.1 Skill-Silo Alert`; `claude/economics/skill_silo_history.md`; `scripts/skill_silo_trend.py`; `tests/test_skill_silo_trend.py` |
| ST-35 | QA evidence log template consolidation | autonomous | `3ef33c76` | `claude/system/templates/qa_evidence_template.md`; `tests/test_qa_evidence_template.py` |
| ST-36 | Register the Help page spec in the Specs Index | autonomous | `5587e004` | `docs/specs/Specs_Index.md#8b. Full Spec File Registry (ST-49, BLG-SPEC-135)`; `docs/specs/frontend/pages/help.md` |

### EPIC-02 — Access Control and Credential Hygiene (PR #2405, merged 2026-12-21T08:26:30Z, merge commit `e41d20d5`)

| ST | Title | Classification | Commit SHA | Spec reference(s) |
|----|-------|----------------|------------|--------------------|
| ST-09 | Put access control in front of the front end and the API | delegated_backend | `1d9d1fc5` | `docs/ops/access_control_runbook.md#3. Owner Set-Up (Human-Delegation)`; `docs/security/threat_model.md#2. Attack Surfaces`; `edge/worker.js`; `backend/main.py` |
| ST-10 | Add the read-only Supabase MCP sign-in to the credential register | autonomous | `9148be4f` | `docs/operations/credential_policy.md#1.2 Supabase MCP Sign-In` |
| ST-11 | Turn on row-level security for every table the backend creates, and check it in CI | autonomous | `0a95af80` | `docs/specs/data_model.md#DS-46 — Row-level security on every public table (v2.76, 2026-12-18)`; `scripts/check_backend_rls.py`; `tests/test_backend_rls_postgres.py`; `tests/test_check_backend_rls.py` |
| ST-12 | Remove dead Base44 client methods and the unused bearer-token path | autonomous | `6492a396` | `docs/operations/credential_policy.md#1.1`; `scripts/check_frontend_api_calls.py`; `tests/e2e/request-auth-headers.spec.js` |
| ST-13 | Run the secret scan before a PR opens, and stop example UUIDs failing it | delegated_decision | `3709212c` | `claude/system/execution_prompt.md#3.2.B Pre-PR secret scan`; `.gitleaks.toml`; `scripts/pre_pr_secret_scan.sh`; `tests/test_gitleaks_uuid_allowlist.py` |

### EPIC-03 — AI Output and Trade Data Correctness (PR #2406, merged 2026-12-22T08:11:11Z, merge commit `daae9619`)

| ST | Title | Classification | Commit SHA | Spec reference(s) |
|----|-------|----------------|------------|--------------------|
| ST-14 | Label what each number in the debrief prompt is, so the focus sentence states it correctly | delegated_backend | `ec39ce1c` | `docs/specs/api_contracts/trade_endpoints.md#POST /trades/{trade_id}/debrief`; `backend/services/debrief_service.py` |
| ST-15 | Give the chat the market regime and label the risk-off flag it reads | autonomous | `7ba5af61` | `docs/specs/api_contracts/ai_endpoints.md#POST /ai/chat`; `docs/specs/api_contracts/ai_endpoints.md#POST /ai/daily-briefing`; `tests/test_chat_regime_context.py` |
| ST-16 | Make the Plan vs Reality panel compare R with the plan target on the plan's stop | autonomous | `7cfbc8dc` | `docs/specs/api_contracts/trade_endpoints.md#GET /trades/{trade_id}/plan-vs-reality`; `docs/specs/metrics_definitions.md#Debrief R Achieved Against the Plan Target`; `docs/specs/frontend/pages/trade_history.md#Plan vs Reality R Basis (v9.20 design gate)`; `tests/test_trade_r_basis.py`; `tests/e2e/plan-vs-reality.spec.js` |
| ST-17 | Stop the debrief summary saying a stop was hit when the exit was far above it | autonomous | `f0e4e13a` | `docs/specs/metrics_definitions.md#Debrief Stop-Hit Tolerance`; `docs/specs/api_contracts/trade_endpoints.md#POST /trades/{trade_id}/debrief`; `docs/design/2026-12-17__release-v9.20/trade-figures/decision_record.md` |
| ST-18 | Journal summary check: form (6) noun false positives and reported-speech gaps | autonomous | `e4f8012c` | `docs/specs/api_contracts/ai_endpoints.md#POST /ai/journal-summary`; `docs/specs/api_contracts/ai_endpoints.md#POST /ai/daily-briefing`; `claude/cycles/2026-12-17__release-v9.20/execution_escalations.md#ESC-EXEC-20261221-02`; `tests/test_trading_change_ruling_a3.py`; `tests/test_journal_summary_language_check.py`; `tests/test_briefing_chat_parameter_change_check.py` |
| ST-19 | Journal summary check: past-tense "cut" and abbreviation or line-break sentence ends | autonomous | `e4f8012c` | `docs/specs/api_contracts/ai_endpoints.md#POST /ai/journal-summary`; `docs/specs/api_contracts/ai_endpoints.md#POST /ai/daily-briefing`; `claude/cycles/2026-12-17__release-v9.20/execution_escalations.md#ESC-EXEC-20261221-02`; `tests/test_trading_change_ruling_a3.py`; `tests/test_journal_summary_language_check.py`; `tests/test_briefing_chat_parameter_change_check.py` |

### EPIC-04 — Production Operations and Data Records (PR #2407, merged 2026-12-22T11:58:47Z, merge commit `c89cca3f`)

| ST | Title | Classification | Commit SHA | Spec reference(s) |
|----|-------|----------------|------------|--------------------|
| ST-20 | Find why Yahoo failures rose to 286 a week, 13 times the baseline | autonomous | `c6831c29` | `docs/ops/data_pipeline_cost_baseline.md#4 Market data failure baseline`; `docs/specs/api_contracts/earnings_endpoints.md`; `backend/utils/yahoo_info.py`; `tests/test_yahoo_token_backoff.py` |
| ST-21 | Correct the hosting docs that say production is on Render Starter, and keep the free instance awake for the scheduled checks | autonomous | `1015d841` | `docs/ops/render_free_plan_decision_2026-12-22.md`; `docs/ops/scheduled_workflows_inventory.md#Wake-up rule`; `scripts/api_warm_up.py`; `tests/test_api_warm_up.py` |
| ST-22 | Application log retention policy expansion (Supabase + claude_audit_log) | autonomous | `9a0ad173` | `docs/operations/application_log_retention_policy.md`; `docs/ops/ai_audit_log_retention_policy.md`; `docs/governance/ai_audit_log_retention_policy.md` |
| ST-23 | Re-run the production database storage snapshot quarterly | autonomous | `1015d841` | `docs/ops/cloud_infra_spend_by_epic.md#Database Storage Growth Trend`; `.github/workflows/db-storage-size-snapshot.yml`; `docs/ops/scheduled_workflows_inventory.md` |
| ST-24 | First live run of check_data_model_drift.py's default-mismatch comparison | autonomous | `9a0ad173` | `docs/specs/data_model.md#Drift Detector Triage`; `docs/ops/data_model_drift_runs/2026-12-22_triage.md`; `scripts/check_data_model_drift.py`; `tests/test_check_data_model_drift.py` |

### EPIC-05 — Positions, Trade Plans, Alerts and Exits (PR #2408, merged 2026-12-22T18:03:37Z, merge commit `d005d64c`)

| ST | Title | Classification | Commit SHA | Spec reference(s) |
|----|-------|----------------|------------|--------------------|
| ST-25 | Grace-period warning numbers days differently from the Positions page | autonomous | `514a0d17` | `docs/specs/frontend/pages/notifications.md#Grace Period Warning Message`; `docs/specs/api_contracts/alerts_endpoints.md#POST /alerts/evaluate`; `docs/design/2026-12-17__release-v9.20/notification-content/decision_record.md` |
| ST-26 | Daily Portfolio Summary notification carries only an open-position count | autonomous | `9e0c62ac` | `docs/specs/frontend/pages/notifications.md#Daily Portfolio Summary Message`; `docs/specs/api_contracts/alerts_endpoints.md#POST /alerts/evaluate`; `docs/design/2026-12-17__release-v9.20/notification-content/decision_record.md` |
| ST-27 | Log and count failed red-flag override writes instead of discarding them | autonomous | `c9b09745` | `docs/specs/api_contracts/health_endpoints.md#GET /health`; `tests/test_red_flag_write_failures.py` |
| ST-28 | Add a seventh exit_reason, "Rebalance Exit", for §8.4 exits | autonomous | `ae824544` | `docs/specs/data_model.md#DS-47`; `docs/specs/metrics_definitions.md#Exit Condition Category`; `docs/specs/frontend/components/exit_modal.md#Exit Reason`; `docs/specs/api_contracts/reports_endpoints.md#GET /reports/monthly-pnl`; `docs/design/2026-12-17__release-v9.20/rebalance-exit-reason/decision_record.md` |
| ST-29 | Trade Plan edit: clear the stored pre-entry snapshot when the form has no result | autonomous | `e53a13e4` | `docs/specs/frontend/pages/trade_plan.md#5e. Pre-Entry Snapshot on Save`; `docs/specs/api_contracts/trade_plan_endpoints.md#PUT /trade-plans/{id}` |
| ST-30 | Give the Positions grace view a trade plan link for every in-grace position | autonomous | `91cce7bf` | `docs/specs/api_contracts/grace_period_alert_endpoint.md#GET /positions/grace-period-alerts`; `docs/specs/frontend/pages/positions.md#Grace Period View` |
| ST-31 | Add Playwright coverage for 15 uncovered state-changing actions | autonomous | `39bc612e` | `docs/testing/state_changing_action_coverage.md#Primary Actions` |
| ST-32 | Fix the intermittent viewport check in the grace-panel deep-link test | autonomous | `30e74348` | `docs/specs/frontend/pages/positions.md#Position Deep Link`; `docs/testing/flaky_test_quarantine_process.md#Currently-Known Flaky Tests (at story implementation time)` |

## Items Returned to Backlog

None. All 36 stories merged.

## Items Delegated and Outstanding

All four delegation records have a terminal outcome. Both Human-Delegations planned at the seal (ST-09 provider set-up and live checks; ST-14 real-model debrief re-run) have a delegation record and a named tracker:

| Delegation | Story | Outcome |
|------------|-------|---------|
| `DEL-20261218-01` | ST-09 (access-control owner set-up and §5 live checks) | Unblocked for the in-sprint part, recorded at this close. Part A was done 2026-12-18. Part B started after the merge (first Worker deploy 2026-12-21, run 50764929008). The §5 checks and AC 3 are not yet recorded, so AC 1–3 stay post-merge under `BLG-SEC-48` |
| `DEL-20261218-02` | ST-11 AC 3 (staging RLS enable) | Resolved 2026-12-18T13:00:56Z: 41/41 staging tables with RLS on |
| `DEL-20261218-03` | ST-13 (UUID allowlist ruling) | Resolved: ruling given 2026-12-18 |
| `DEL-20261221-01` | ST-14 AC 1–2 (regenerate six production debriefs) | Post-merge, as the sealed plan allows. 2026-12-22 production re-run: AC 1 met for SNDK (DELL not testable); AC 2 not met, 8 of 12 show a sentence. `BLG-AI-41` stays open for the v1.4 prompt fix `BLG-AI-44` |

Post-merge ACs marked at the seal that are still open (planned; each story is graded on its in-sprint ACs, LL-v9.13-P3-03):

| Story | AC | Tracking item | Status |
|-------|----|---------------|--------|
| ST-09 | AC 1–2: site and API refuse unauthenticated requests; the owner's browser, CI and scheduled jobs still work. AC 3 (not marked at the seal; graded `Pass_with_deviation`) | `BLG-SEC-48` (P2) | Open. Runbook §3 Part B is in progress |
| ST-11 | Production RLS re-read after the merged backend deploys | `BLG-BE-247` (P2) | Open on purpose for one re-read. All three ACs are met with dates in `qa_evidence_EPIC-02.md` |
| ST-14 | AC 1–2: production debrief re-run | `BLG-AI-41` (P2) | Open. AC 2 is not met at v1.3; `BLG-AI-44` makes the fix |
| ST-34 | AC 4: the next rebalance appends a reading and reports the printed figure | `BLG-GOV-200` (P3) | Open. Can only be met at the next rebalance |

Post-merge tracker met in-cycle: `BLG-AI-42` (ST-15 AC 3, five production chat answers reviewed 2026-12-22, `docs/ops/ai_output_review_v9.20.md`) was closed in `b4d0d44a`. The other trackers named at the seal (`BLG-BE-246` ST-17, `BLG-OPS-208` ST-23, `BLG-SPEC-208` ST-24) had their ACs done in-sprint. They are the stories' own source items, so post-ship closure banners them. No other post-merge tracker has all its ACs met, so no banner was added at this close (LL-v9.16-P3-06).

## QA Evidence Logs Produced

| EPIC | File | Sign-off | Date |
|------|------|----------|------|
| EPIC-01 | `qa_evidence_EPIC-01.md` | Sprint Execution Engine (agent-mediated, Director of Quality role, §5.3); human QA sign-off given in session 2026-12-18 | 2026-12-18 |
| EPIC-02 | `qa_evidence_EPIC-02.md` | Sprint Execution Engine (agent-mediated, Director of Quality role, §5.3); human QA sign-off and PO acceptance 2026-12-21T08:06:01Z | 2026-12-18 |
| EPIC-03 | `qa_evidence_EPIC-03.md` | Sprint Execution Engine (agent-mediated, Director of Quality role, §5.3), on the user's direction; human QA sign-off and PO acceptance 2026-12-22T07:44:56Z | 2026-12-22 |
| EPIC-04 | `qa_evidence_EPIC-04.md` | Sprint Execution Engine (agent-mediated, Director of Quality role, §5.3); human QA sign-off and PO acceptance 2026-12-22T11:48:30Z | 2026-12-22 |
| EPIC-05 | `qa_evidence_EPIC-05.md` | Sprint Execution Engine (agent-mediated, Director of Quality role, §5.3); human QA sign-off and PO acceptance 2026-12-22T17:34:08Z | 2026-12-22 |
| EPIC-06 | `qa_evidence_EPIC-06.md` | Sprint Execution Engine (autonomous class); human QA sign-off 2026-12-18T09:43:57Z | 2026-12-18 |

Every file has a `## Merge Gate Confirmations` section with a non-blank sign-off date. Each PR was merged by the user, who holds the Director of Quality and Product Owner roles, after a human QA sign-off and PO acceptance recorded in session.

## Process Notes

Rolled up from `execution_state.json` `process_notes` (12 entries before this close) and this close:

- **Sprint start (2026-12-17T16:03:30Z):** `execution_state.json` was initialised from the slice and addendum with all 36 stories. GitHub issues #2367–#2402 already existed from `sync gh`.
- **Merge order:** EPIC-01 → EPIC-06 (2026-12-18) → EPIC-02 (2026-12-21) → EPIC-03 → EPIC-04 → EPIC-05 (2026-12-22). No CLAUDE.md §8 conflict-resolution merge was needed: the only merge commits this cycle are the six PR merges.
- **EPIC-01 stories normalised late:** PR #2403 merged 2026-12-18T08:23:56Z, but the merge write left ST-01–ST-08 `done`. They were set `merged` at 08:28:27Z. ST-33's new check (BLG-GOV-435) caught this before it shipped, and the check now fails on it.
- **ST-01 Lighthouse:** failed at Chrome launch (infrastructure) and passed on re-run.
- **ST-09 Part B after merge:** the first Worker deploy (2026-12-21) removed a plain-text `EDGE_SHARED_SECRET`, and wrangler's config diff printed the old value to a public run log. The log was deleted and the secret rotated the same day. Filed as `BLG-OPS-234`. The same Part B workflow check found `BLG-OPS-235`.
- **EPIC-03 dependency scan:** pillow CVE-2026-137940 (no fix available) was accepted by the Cybersecurity & Trust Lead and Head of Engineering on 2026-12-22 and ignored in both scans. Removal is tracked by `BLG-OPS-236`.
- **EPIC-05 review P1:** `BLG-FE-361` (Update Plan after a first save cleared the stored snapshot) was found at the PR #2408 review and fixed before merge in `bdb8361f`.
- **Orphaned post-merge commit checks:** run at each EPIC's merge record and again at this close (`git log origin/main..origin/exec/2026-12-17__release-v9.20/EPIC-0n`). All six were empty, so nothing needed reconciling. No local exec branch has unpushed commits.
- **At this close (2026-12-22):**
  - `DEL-20261218-01` was still `Pending` although ST-09 had merged. Its terminal outcome was recorded (STEP 5.0).
  - Three P2s from post-merge checks had no PO and DoQ acceptance: `BLG-AI-44` (EPIC-03), `BLG-OPS-234` and `BLG-OPS-235` (EPIC-02). The user accepted all three as Product Owner and Director of Quality at 2026-12-22T18:09:38Z, recorded in `qa_evidence_EPIC-03.md` and `qa_evidence_EPIC-02.md`. This is the second cycle in a row this gap was caught at close (see lessons learnt).
  - `merge_commit` and `merged_utc` were added for EPIC-02, EPIC-03, EPIC-04, EPIC-05 and EPIC-06 from `gh pr view`, matching EPIC-01. `pr_status` was already `merged` for all six (STEP 5.0A).
- **`spec_references` path check (LL-v9.10-P4-01):** all 126 entries resolve, so no correction was needed.
- **`deviations_filed`:** `true` for all 36 stories, so no correction was needed.

## Deviations Filed This Sprint

No canonical-spec `DEV-*` record was filed this sprint.

Four stories are graded `Pass_with_deviation`. None is P0. Each severity matches the DoQ assessment in its QA evidence log. Each tracking item's `**Priority:**` was read from `backlog.md` (LL-v9.12-P4-01). Found defects filed at P1 or P2 are also listed (LL-v9.13-P4-01), each with its PO and DoQ acceptance record (LL-v9.15-P4-02). Every P1/P2 item in `backlog.md` whose `**Source:**` names this cycle has a row (LL-v9.19-P3-02).

| Story | Grade | Gap or found defect | Deviation severity | Tracking item | Tracking item priority | PO + DoQ acceptance |
|-------|-------|---------------------|--------------------|---------------|------------------------|---------------------|
| ST-09 | Pass_with_deviation | AC 3 not met: `credential_policy.md` §1.1 cannot say "in place" until runbook §3 Part B. AC 1–2 post-merge as marked at the seal | P3 | `BLG-SEC-48` | P2 | PO and DoQ, 2026-12-21T08:06:01Z (`qa_evidence_EPIC-02.md`). **Open** (Part B in progress) |
| ST-28 | Pass_with_deviation | Scope narrowed: no pre-selection from a Month-End Exit card, because no path opens the Exit dialog from it (PO ruling 2026-12-22) | P3 | `BLG-FE-360` | P3 | n/a (P3). PO ruling recorded |
| ST-31 | Pass_with_deviation | Inventory updated from a targeted call log, not a full-suite run (the user's ruling, 2026-12-22) | P3 | `BLG-QA-289` | P3 | n/a (P3). Ruling recorded |
| ST-34 | Pass_with_deviation | AC 2 wording settled by an Owner ruling (no remainder); AC 4 post-merge as marked at the seal | P3 | `BLG-GOV-200` | P3 | n/a (P3) |
| ST-29 (PR #2408 review) | Pass | Found defect: Update Plan after a first save cleared the stored snapshot | P1 | `BLG-FE-361` | P1 | PO and DoQ, 2026-12-22T17:34:08Z (`qa_evidence_EPIC-05.md`). **Fixed by ST-29 (`bdb8361f`)**, bannered; not open |
| ST-20 | Pass | Found condition: Yahoo refuses the token in production, so earnings, sector and gap-risk data are missing | P1 (filed P2, raised by PO ruling) | `BLG-OPS-238` | P1 | PO and DoQ, 2026-12-22T11:48:30Z (`qa_evidence_EPIC-04.md`). v9.21. **Open** |
| ST-21 | Pass | Found defect: the nightly-stop staleness check misfires after free-plan restarts | P2 | `BLG-OPS-239` | P2 | PO and DoQ, 2026-12-22T11:48:30Z (`qa_evidence_EPIC-04.md`). v9.21. **Open** |
| ST-23 | Pass | Found condition: `api_call_log` is 24 MB, 57% of the production database | P2 | `BLG-OPS-240` | P2 | PO and DoQ, 2026-12-22T11:48:30Z (`qa_evidence_EPIC-04.md`). v9.21. **Open** |
| ST-14 (after merge, 2026-12-22) | Pass | Found defect: the debrief focus sentence repeats note dates | P2 | `BLG-AI-44` | P2 | PO and DoQ, 2026-12-22T18:09:38Z, at this close (`qa_evidence_EPIC-03.md`). Found by a post-merge check; BLG-AI-41 stays open. v9.21. **Open** |
| ST-09 (after merge, 2026-12-21) | Pass_with_deviation | Found defect: `deploy.yml` does not check the Worker secret's type; preview URLs are on | P2 | `BLG-OPS-234` | P2 | PO and DoQ, 2026-12-22T18:09:38Z, at this close (`qa_evidence_EPIC-02.md`). Secret rotated 2026-12-21. v9.21. **Open** |
| ST-09 (after merge, 2026-12-21) | Pass_with_deviation | Found defect: the post-grace stop-health check reads `current_stop`, which `GET /positions` does not return (false alarm) | P2 | `BLG-OPS-235` | P2 | PO and DoQ, 2026-12-22T18:09:38Z, at this close (`qa_evidence_EPIC-02.md`). Predates this cycle. v9.21. **Open** |

`BLG-AI-42` and `BLG-BE-246` (both P2, filed at v9.19 and accepted there) were fixed this cycle by ST-15 and ST-17. `BLG-BE-247` (P2) is ST-11's own source item, filed at planning, and is not a found defect.

## Open Escalations

None for this cycle. `ESC-EXEC-20261221-01` (ST-17), `ESC-EXEC-20261221-02` (ST-18/ST-19), `ESC-EXEC-20261222-01` (ST-21) and `ESC-EXEC-20261222-02` (ST-22) are all Resolved, and each has a heading in `execution_escalations.md`. The only unresolved escalation in `.claude_current_state.json` is `ESC-EXEC-20260910-01` (v9.3, Deferred, non-blocking). No ST item in this cycle owns it.

## Net Outcome vs Sprint Goal

**Partly met.** All 36 stories shipped in about five days (first story commit 2026-12-17, last merge 2026-12-22T18:03:37Z):
- **Access control (EPIC-02):** built and merged: the Cloudflare Worker behind Cloudflare Access, the Render shared-secret lock, the edge header in every production caller, RLS on every backend table, and credential hygiene. The switch-on (runbook §3 Part B) started on 2026-12-21 and its §5 checks are not yet recorded. So the DL-089 Phase 4 access-control row is **not yet closed**. `BLG-SEC-48` tracks it.
- **WCAG 2.2 and 320 px reflow (EPIC-01):** keyboard sorting and row expansion, chart text alternatives, the 320 px overflow fixes, the three core-journey forms, and a reliable WCAG 2.2 Daily Position Monitor journey are all merged. **Met.**
- **Correctness (EPIC-03, EPIC-04, EPIC-05):** debrief prompt labels, chat regime context, Plan vs Reality R basis, stop-exit naming, journal-summary check fixes, Rebalance Exit, grace-day numbering, the Daily Summary figures, and the production operations records are merged. The debrief focus sentence is still missing on 4 of 12 production re-runs (`BLG-AI-41`/`BLG-AI-44`). Production earnings and sector data are still missing while Yahoo refuses the token (`BLG-OPS-238`, P1 for v9.21). **Met in code, partly met in production.**

## System Status Report corrections

`docs/System_status_report.md` has no SC-* scenario count cells and no `execution_prompt.md` version reference, so STEP 5.1.B needed no correction. The `## Sprint: 2026-12-17__release-v9.20` section was added (STEP 5.3A).

## Verification Readiness Statement
| Field | Status |
|-------|--------|
| All spec references populated in execution_state.json | Yes |
| All P1–P3 deviations filed and backlog references updated | Yes |
| QA evidence logs complete and DoQ sign-off non-blank for all EPICs | Yes |
