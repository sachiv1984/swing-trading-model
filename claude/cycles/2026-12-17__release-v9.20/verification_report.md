Owner: Director of Quality
Class: Planning Document (Class 4)
Status: Active — Signed off 2026-12-22
Last Updated: 2026-12-22
Cycle: 2026-12-17__release-v9.20

---

# Delivery Verification Report — 2026-12-17__release-v9.20

## §1 — Verification Status

```
Status: Verified_with_deviations
Sprint goal: Put access control in front of the site and the API, which closes the last open row of the DL-089 Phase 4 programme plan. Fix the WCAG 2.2 Level A and 320 px reflow failures that v9.19 recorded, including the three core-journey forms. Correct the v9.19 debrief, chat, Plan vs Reality and production-operations defects so that AI output, trade figures and production records are right.
Cycle: 2026-12-17__release-v9.20
Backlog slice source: claude/cycles/2026-12-17__release-v9.20/stage4_backlog_slice.md (with stage4_backlog_slice_addendum.md)
Verification run: 2026-12-22T18:53:40Z
Mode: standard
```

The preflight checks all passed. The branch is `main` and `execution_state.json` is sealed (`sealed: true`). `amended_backlog_slice_path` is empty, so the authoritative slice is `stage4_backlog_slice.md`, which matches `execution_state.json.backlog_slice_source`. All three fields of the `sprint_close.md` readiness statement say Yes. Six QA evidence logs were found for the six merged EPICs, each signed and dated. Every EPIC has a `pr_number`, and `gh pr view` confirms that all six PRs (#2403–#2408) are `MERGED` at the times recorded.

The status is `Verified_with_deviations`, not `Verified`. One P1 found condition (`BLG-OPS-238`) and seven P2 items are open. Each has a recorded acceptance by the Product Owner and the Director of Quality (§4). No result is `Fail` and no P0 is open.

## §2 — Traceability Matrix

The slice holds ST-01 to ST-36. Its mention of "ST-38" refers to v9.19 ST-38 (the remainder carried as `BLG-GOV-430`) and is not a story of this cycle. All 36 stories are `merged`, and none has empty `spec_references`.

| ST Item | Title | Outcome | Spec Reference | Backlog Entry |
|---------|-------|---------|---------------|---------------|
| ST-01 | Make sortable table column headers work from the keyboard | merged | `trade_history.md#Keyboard Sorting and Row Expansion` (+5) | N/A |
| ST-02 | Let Trade History rows expand from the keyboard | merged | `trade_history.md#Keyboard Sorting and Row Expansion` (+2) | N/A |
| ST-03 | Give every chart a text alternative | merged | `design_system.md#Accessibility`; chart-text-alternatives decision record (+6) | N/A |
| ST-04 | Stop the Signals card and two Performance rows scrolling the page sideways at 320 px | merged | `signals.md#320 px Reflow (v9.20 design gate)` (+3) | N/A |
| ST-05 | Bring the Exit dialog, Trade Plan and Trade Entry forms into line with the error-message standard | merged | `design_system.md#Error Messages`; `exit_modal.md#Error Messages` (+5) | N/A |
| ST-06 | Make the WCAG 2.2 Daily Position Monitor journey reliable and end its quarantine | merged | `docs/testing/flaky_test_quarantine_process.md` (+2) | N/A |
| ST-07 | Trade Reflections says "No closed trades yet" when a ticker search has no match | merged | `journal.md`; `reflections.md` (+1) | N/A |
| ST-08 | Assert the ST-25 colour changes that have no Playwright coverage | merged | v9.13 coloured-button-fills decision record (+1) | N/A |
| ST-09 | Put access control in front of the front end and the API | merged | `access_control_runbook.md#3. Owner Set-Up (Human-Delegation)`; `threat_model.md#2. Attack Surfaces` (+2) | N/A (post-merge `BLG-SEC-48` ✓) |
| ST-10 | Add the read-only Supabase MCP sign-in to the credential register | merged | `credential_policy.md#1.2 Supabase MCP Sign-In` | N/A |
| ST-11 | Turn on row-level security for every table the backend creates, and check it in CI | merged | `data_model.md#DS-46` (+3) | N/A (post-merge `BLG-BE-247` ✓) |
| ST-12 | Remove dead Base44 client methods and the unused bearer-token path | merged | `credential_policy.md#1.1` (+2) | N/A |
| ST-13 | Run the secret scan before a PR opens, and stop example UUIDs failing it | merged | `execution_prompt.md#3.2.B Pre-PR secret scan` (+3) | N/A |
| ST-14 | Label what each number in the debrief prompt is | merged | `trade_endpoints.md#POST /trades/{trade_id}/debrief` (+1) | N/A (post-merge `BLG-AI-41` ✓) |
| ST-15 | Give the chat the market regime and label the risk-off flag it reads | merged | `ai_endpoints.md#POST /ai/chat` (+2) | N/A (post-merge `BLG-AI-42`, met 2026-12-22) |
| ST-16 | Make the Plan vs Reality panel compare R with the plan target on the plan's stop | merged | `trade_endpoints.md#GET /trades/{trade_id}/plan-vs-reality`; `metrics_definitions.md` (+3) | N/A |
| ST-17 | Stop the debrief summary saying a stop was hit when the exit was far above it | merged | `metrics_definitions.md#Debrief Stop-Hit Tolerance` (+2) | N/A |
| ST-18 | Journal summary check: form (6) noun false positives and reported-speech gaps | merged | `ai_endpoints.md#POST /ai/journal-summary` (+5) | N/A |
| ST-19 | Journal summary check: past-tense "cut" and abbreviation or line-break sentence ends | merged | `ai_endpoints.md#POST /ai/journal-summary` (+5) | N/A |
| ST-20 | Find why Yahoo failures rose to 286 a week | merged | `data_pipeline_cost_baseline.md#4 Market data failure baseline` (+3) | N/A |
| ST-21 | Correct the hosting docs that say production is on Render Starter | merged | `render_free_plan_decision_2026-12-22.md`; `scheduled_workflows_inventory.md#Wake-up rule` (+2) | N/A |
| ST-22 | Application log retention policy expansion | merged | `application_log_retention_policy.md` (+2) | N/A |
| ST-23 | Re-run the production database storage snapshot quarterly | merged | `cloud_infra_spend_by_epic.md#Database Storage Growth Trend` (+2) | N/A |
| ST-24 | First live run of check_data_model_drift.py's default-mismatch comparison | merged | `data_model.md#Drift Detector Triage` (+3) | N/A |
| ST-25 | Grace-period warning numbers days differently from the Positions page | merged | `notifications.md#Grace Period Warning Message` (+2) | N/A |
| ST-26 | Daily Portfolio Summary notification carries only an open-position count | merged | `notifications.md#Daily Portfolio Summary Message` (+2) | N/A |
| ST-27 | Log and count failed red-flag override writes | merged | `health_endpoints.md#GET /health` (+1) | N/A |
| ST-28 | Add a seventh exit_reason, "Rebalance Exit" | merged | `data_model.md#DS-47`; `exit_modal.md#Exit Reason` (+3) | N/A |
| ST-29 | Trade Plan edit: clear the stored pre-entry snapshot when the form has no result | merged | `trade_plan.md#5e. Pre-Entry Snapshot on Save` (+1) | N/A |
| ST-30 | Give the Positions grace view a trade plan link for every in-grace position | merged | `grace_period_alert_endpoint.md#GET /positions/grace-period-alerts` (+1) | N/A |
| ST-31 | Add Playwright coverage for 15 uncovered state-changing actions | merged | `state_changing_action_coverage.md#Primary Actions` | N/A |
| ST-32 | Fix the intermittent viewport check in the grace-panel deep-link test | merged | `positions.md#Position Deep Link` (+1) | N/A |
| ST-33 | Fail unfiled cycle escalations and unmerged stories under a merged EPIC | merged | `execution_prompt.md#9.2 State Update Rule (Hard Requirement)` (+2) | N/A |
| ST-34 | Skill-Silo rolling-average automation | merged | `roadmap_prompt.md#7.1 Skill-Silo Alert` (+3) | N/A (post-merge `BLG-GOV-200`; ⚠ cross-reference added this run, §5) |
| ST-35 | QA evidence log template consolidation | merged | `qa_evidence_template.md` (+1) | N/A |
| ST-36 | Register the Help page spec in the Specs Index | merged | `Specs_Index.md#8b. Full Spec File Registry` (+1) | N/A |

Full `spec_references` for each story are listed in `sprint_close.md` § Items Done. Sprint close confirmed that all 126 paths resolve.

`Traceability gaps: 0 | Items returned: 0 | Backlog entries added this run: 0` (one cross-reference line was added to an existing item, `BLG-GOV-200`, §5)

## §3 — QA Evidence Summary

| EPIC | Items | Pass | Fail | Sign-off | Notes |
|------|-------|------|------|----------|-------|
| EPIC-01 | 8 | 8 | 0 | ✓ agent-mediated DoQ (§5.3) 2026-12-18; human QA sign-off 2026-12-18 | All `Pass`. Found P3s `BLG-SPEC-246` (ST-03) and `BLG-FE-359` (ST-05) filed |
| EPIC-02 | 5 | 5 | 0 | ✓ agent-mediated DoQ (§5.3) 2026-12-18; human QA + PO 2026-12-21 | ST-09 `Pass_with_deviation` (AC 3, `BLG-SEC-48`); ST-11 production re-read post-merge (`BLG-BE-247`) |
| EPIC-03 | 6 | 6 | 0 | ✓ agent-mediated DoQ (§5.3) 2026-12-22; human QA + PO 2026-12-22 | ST-14 AC 1–2 post-merge (`BLG-AI-41`); ST-15 AC 3 post-merge, met 2026-12-22 (`BLG-AI-42`) |
| EPIC-04 | 5 | 5 | 0 | ✓ agent-mediated DoQ (§5.3) 2026-12-22; human QA + PO 2026-12-22 | ST-20, ST-21, ST-22 and ST-24 `Pass with notes`, each with a substantive comment; found P1/P2 `BLG-OPS-238`/`-239`/`-240` |
| EPIC-05 | 8 | 8 | 0 | ✓ agent-mediated DoQ (§5.3) 2026-12-22; human QA + PO 2026-12-22 | ST-28 (`BLG-FE-360`) and ST-31 (`BLG-QA-289`) `Pass_with_deviation`; ST-29 and ST-32 `Pass with notes`; P1 `BLG-FE-361` fixed before merge |
| EPIC-06 | 4 | 4 | 0 | ✓ autonomous class 2026-12-18 (BLG-GOV-19 C1–C4 recorded); human QA 2026-12-18 | ST-34 `Pass_with_deviation`: the AC 2 wording is settled by an Owner ruling with no remainder; AC 4 post-merge (`BLG-GOV-200`) |
| **Total** | **36** | **36** | **0** | | |

**Sign-off tiers (STEP -1.3):** EPIC-01 to EPIC-05 use the compliant agent-mediated format (`Sprint Execution Engine (agent-mediated, Director of Quality role — §5.3)`). EPIC-06 uses the autonomous-class format, and its DoQ block records all four BLG-GOV-19 criteria; EPIC-06 has no `src/pages` or `src/components` change. No sign-off needs Tier 2 treatment.

**STEP 2.1–2.3:**
- Every `Pass_with_deviation` comment names its AC gap and its tracking item.
- ST-34 uses the no-remainder variant (LL-v9.9-P4-01). The cited ruling exists in two places: in `claude/economics/skill_silo_history.md` §Purpose (Metrics Definitions & Analytics Owner, 2026-12-18) and in the ST-34 notes in `execution_state.json` (2026-12-18T08:37:16Z). It covers AC 2's "rolling 3-rebalance average" wording specifically. AC 4 is seal-marked post-merge (LL-v9.13-P3-03).
- ST-28's narrowing does not contradict its canonical spec. `exit_modal.md` v1.4 §Exit Reason says the option is "Not pre-selected from anywhere yet". Only the design record describes pre-selection, so the ESC-CLOSE-20260930-03 exemption applies.
- No AC was narrowed in an evidence log without a tracker or ruling.
- The v9.19 Phase 4 patch LL-v9.19-P4-01 held: no Result value carries a post-merge qualifier.

## §4 — Deviation Register

No canonical-spec `DEV-*` record was filed this sprint (`sprint_close.md` § Deviations Filed This Sprint), so the Known Deviations sync (LL-v2.3-CL-03) has nothing to check. The register below lists the `Pass_with_deviation` grades and the found P1/P2 defects (LL-v9.13-P4-01, LL-v9.19-P3-02). Each tracking item's `**Priority:**` was read from `backlog.md` during this run.

| Deviation Ref | ST Item | Priority | Description | Disposition | Backlog Item |
|---------------|---------|----------|-------------|-------------|-------------|
| ST-09 AC 3 (Pass_with_deviation) | ST-09 | P3 (tracker P2) | `credential_policy.md` §1.1 cannot say "in place" until runbook §3 Part B is done; AC 1–2 are post-merge as marked at the seal | Accepted — PO + DoQ 2026-12-21T08:06:01Z | `BLG-SEC-48` (P2, open) |
| ST-28 scope (Pass_with_deviation) | ST-28 | P3 | No pre-selection from the Month-End Exit card, because no path opens the Exit dialog from it (PO ruling 2026-12-22) | Recorded | `BLG-FE-360` (P3) |
| ST-31 method (Pass_with_deviation) | ST-31 | P3 | Inventory rebuilt from a targeted call log, not a full-suite run (user ruling 2026-12-22) | Recorded | `BLG-QA-289` (P3) |
| ST-34 AC 2 wording (Pass_with_deviation) | ST-34 | P3 | Settled by an Owner ruling with no remainder; AC 4 post-merge | Recorded (no remainder for AC 2) | `BLG-GOV-200` (P3, AC 4 only) |
| Found: `BLG-OPS-238` | ST-20 | P1 | Yahoo refuses the production token, so earnings, sector and gap-risk data are missing | Accepted — PO + DoQ 2026-12-22T11:48:30Z; v9.21 | `BLG-OPS-238` (P1, open) |
| Found: `BLG-FE-361` | ST-29 | P1 | Update Plan after a first save cleared the stored snapshot | Resolved before merge (`bdb8361f`); carve-out LL-v8.6-P4-03 | `BLG-FE-361` (P1, ✅ complete) |
| Found: `BLG-OPS-239` | ST-21 | P2 | The nightly-stop staleness check misfires after free-plan restarts | Accepted — PO + DoQ 2026-12-22T11:48:30Z; v9.21 | `BLG-OPS-239` (P2, open) |
| Found: `BLG-OPS-240` | ST-23 | P2 | `api_call_log` is 24 MB, 57% of the production database | Accepted — PO + DoQ 2026-12-22T11:48:30Z; v9.21 | `BLG-OPS-240` (P2, open) |
| Found: `BLG-AI-44` | ST-14 (post-merge) | P2 | The debrief focus sentence repeats note dates | Accepted — PO + DoQ 2026-12-22T18:09:38Z; v9.21 | `BLG-AI-44` (P2, open) |
| Found: `BLG-OPS-234` | ST-09 (post-merge) | P2 | `deploy.yml` does not check the Worker secret's type; preview URLs are on | Accepted — PO + DoQ 2026-12-22T18:09:38Z; secret rotated 2026-12-21; v9.21 | `BLG-OPS-234` (P2, open) |
| Found: `BLG-OPS-235` | ST-09 (post-merge) | P2 | The post-grace stop-health check reads `current_stop`, which `GET /positions` does not return | Accepted — PO + DoQ 2026-12-22T18:09:38Z; v9.21 | `BLG-OPS-235` (P2, open) |

**Hard blocks:** none are unaccepted. No P0 is open. One P1 (`BLG-OPS-238`) and the P2s above each have a PO + DoQ acceptance and a confirmed backlog item.

**Acceptance records (P1/P2):**
- `BLG-SEC-48`: the user, as Product Owner and Director of Quality, on PR #2405 at 2026-12-21T08:06:01Z (`qa_evidence_EPIC-02.md` § Merge Gate Confirmations).
- `BLG-OPS-238`, `BLG-OPS-239`, `BLG-OPS-240`: the user, as PO and DoQ, for PR #2407 at 2026-12-22T11:48:30Z. `BLG-OPS-238` was raised from P2 to P1 for v9.21 by Product Owner ruling (`qa_evidence_EPIC-04.md`). Rationale: ST-20's AC was to find the cause and add the back-off; restoring the data is separate work.
- `BLG-AI-44`, `BLG-OPS-234`, `BLG-OPS-235`: the user, as PO and DoQ, at sprint close at 2026-12-22T18:09:38Z (`qa_evidence_EPIC-03.md`, `qa_evidence_EPIC-02.md`). They were found by post-merge checks and are targeted at v9.21.
- `BLG-FE-361`: fixed before merge and accepted as fixed by the DoQ at 2026-12-22T17:34:08Z (`qa_evidence_EPIC-05.md`). It is entered for traceability only.

Other found items are P3 and each is filed: `BLG-SPEC-246`, `BLG-FE-359`, `BLG-SPEC-248`, `BLG-GOV-436`, `BLG-OPS-236`.

## §5 — Outstanding Items and Deferred Execution Blockers

### (a) Outstanding items carried to backlog

| Item | Type | Outcome | Backlog ref |
|------|------|---------|-------------|
| `DEL-20261218-01` / ST-09 AC 1–3 | Delegation, post-merge AC | Open. Runbook §3 Part B has started (first Worker deploy 2026-12-21); the §5 live checks are not recorded. The DL-089 Phase 4 access-control row stays open | `BLG-SEC-48` ✓ (references v9.20) |
| ST-11 production RLS re-read | Post-merge AC | Open for one re-read after the merged backend deploys | `BLG-BE-247` ✓ (references v9.20) |
| `DEL-20261221-01` / ST-14 AC 1–2 | Delegation, post-merge AC | Re-run 2026-12-22: AC 1 met for SNDK (DELL not testable); AC 2 not met (8 of 12) until the v1.4 prompt (`BLG-AI-44`) | `BLG-AI-41` ✓ (references v9.20) |
| ST-34 AC 4 | Post-merge AC | Can only be met at the next rebalance (its row appended and the printed figure reported, recorded in that cycle's run manifest) | `BLG-GOV-200` ⚠ **cross-reference added this run**: the item had no reference to this cycle or to ACs 1–3 having shipped |
| `BLG-GOV-430` (v9.19 ST-38 AC 2) | Carried check from v9.19 | **Met but not bannered.** The sprint-start commit `8a2efc57` put `execution_state.json` on `main` with status `Executing` (STEP 0 process note). `sprint_backlog.md` said to banner the item; it is not bannered and `sprint_close.md` does not mention it | `BLG-GOV-430`: banner it at post-ship closure STEP 3.1 |
| `ESC-EXEC-20260910-01` (v9.3) | Deferred escalation, not this cycle's | Unchanged. Deferred, non-blocking; its trigger is `DEL-20261030-04` / `BLG-GOV-399` | `BLG-GOV-178` / `BLG-AI-06` / `BLG-GOV-399` ✓ |

This cycle's escalations (`ESC-EXEC-20261221-01`, `-20261221-02`, `-20261222-01`, `-20261222-02`) are all Resolved. No backlog item was filed by this run. The `BLG-GOV-200` cross-reference asks for its evidence in the executing cycle's run manifest, as that item's AC 4 already does (LL-v9.19-Release-03).

### (b) Deferred execution blocker dispositions

No deferred execution blockers. `deferred_execution_blockers` is empty in `state.json`.

### Stale parked items

STEP 4.3 was skipped: the slice has no `parked` items.

## §6 — Test Coverage Assessment

| EPIC | `test_scenarios` | Status |
|------|------------------|--------|
| EPIC-01 | 8 files | All 8 named in "Scenarios run" (SC-KSH, SC-THK, SC-CTA, SC-PHR, SC-FES, SC-JNL, SC-CBF, wcag22 journeys) |
| EPIC-02 | 6 files | All named |
| EPIC-03 | 8 files | All named |
| EPIC-04 | 9 files | All named |
| EPIC-05 | 17 files | 12 named by path. Four are cited only by scenario ID: `positions-grace-view` (SC-POSGV), `grace-panel-position-link` (SC-GPL), `positions-exit-modal` (SC-PEM), `trade-plan-ack-reset` (SC-TPAR). **`tests/e2e/notifications.spec.js` (SC-NOTIF) is not cited at all** — see TSG-v920-01 |
| EPIC-06 | 3 files | All named |

All 51 `test_scenarios` paths exist on disk. No story replaced a core algorithm, model or scoring function, so the algorithm-replacement advisory does not apply. ST-17 and ST-18/19 change rules within the existing check and debrief services, and their earlier scenario files ran unchanged.

**TSG-v920-01, EPIC-05, `notifications.spec.js`.** ST-25 (`514a0d17`) edited this file, but `qa_evidence_EPIC-05.md` does not cite it in "Scenarios run" or in any AC. It still ran. The DoQ block records the full 8-shard Playwright suite green at `39bc612e`, and the merge head `d6d78dd6` passed Playwright E2E run 51123514735. ST-25's ACs are evidenced by SC-AHV-05 and `test_alerts_service.py`. So the gap is in what the log cites; no test is missing. No new scenario is needed, and no `TEST-GAP` item was filed. The citation gap is recorded as a Phase 4 friction item.

### Test Scenario Gaps — Structured Register

| gap_id | EPIC | Description | Qualifying reason | Disposition |
|--------|------|-------------|-------------------|-------------|
| TSG-v920-01 | EPIC-05 | `tests/e2e/notifications.spec.js` is in `test_scenarios` but not cited as run in the QA log | Available but not cited; it did run in the full CI Playwright suite at the merge head | `not_applicable`: no scenario is missing, and the coverage is confirmed by CI run 51123514735. The citation gap goes to lessons learnt (Phase 4), not to a `TEST-GAP` item |

## §7 — System Status Confirmation

**Confirmed, with the routine status-line update.** The `## Sprint: 2026-12-17__release-v9.20` section of `docs/System_status_report.md`:
- lists all six merged EPICs under "Capabilities now live", with their spec references;
- correctly shows no returned or deferred stories and names the four open post-merge trackers;
- notes each `Pass_with_deviation` and found P1/P2 in the Deviations column of its EPIC row.

The only change made was the status line: `Sprint_Complete — pending verification` became `Verified_with_deviations — 2026-12-22` (BLG-GOV-170). No correction was needed.

## §9 — Sign-off Block

## Director of Quality Sign-off

- [x] Traceability complete (or gaps documented with rationale)
- [x] QA evidence reviewed and accepted
- [x] Deviation register reviewed; all P0/P1/P2 dispositions confirmed
- [x] Test coverage gaps actioned (backlog items created)
- [x] System status report confirmed accurate
- [x] Deferred execution blockers dispositioned

Signed off by: Director of Quality (the user, human, in session)
Date: 2026-12-22
Comments: Signed off in session at delivery verification. The P1/P2 dispositions in §4 were accepted earlier (2026-12-21 and 2026-12-22) and are confirmed here. TSG-v920-01 is recorded as not_applicable, a gap in what the log cites with coverage confirmed by CI.

## Product Owner Acceptance

- [x] Outstanding items confirmed in backlog
- [x] P1/P2 deviation acceptances confirmed (if any)
- [x] Deferred execution blocker outcomes acknowledged
- [x] Next cycle cleared to open

Accepted by: Product Owner (the user, human, in session)
Date: 2026-12-22
Comments: Accepted in session. The open P1/P2 items and post-merge trackers in §4–§5 are acknowledged for v9.21. The next cycle is cleared to open.
