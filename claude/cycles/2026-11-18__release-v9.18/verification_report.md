Owner: Director of Quality
Class: Planning Document (Class 4)
Status: Active — Signed off
Last Updated: 2026-12-10
Cycle: 2026-11-18__release-v9.18

---

# Delivery Verification Report — 2026-11-18__release-v9.18

## 1. Verification Status

```
Status: Verified_with_deviations
Sprint goal: Ship Site Structure & Usability Phase 4 stages 1–2 (Level A keyboard and label fixes, truthful Telegram alert delivery, a one-line quiet-day Dashboard, the two navigation moves, and a readable, linked Weekly Digest with this week's loop), put the first-time-right checks in place before v9.19's design gate, and make position figures correct across native entry, live FX and stock splits.
Cycle: 2026-11-18__release-v9.18
Backlog slice source: claude/cycles/2026-11-18__release-v9.18/stage4_backlog_slice.md (read with its additive stage4_backlog_slice_addendum.md; no amended_backlog_slice_path)
Verification run: 2026-12-10T11:20:32Z
Mode: standard
```

All 40 stories are merged. There is no P0 deviation, no P1, no `Fail` result and no traceability gap. Two P3 canonical-spec deviations from ST-33 are recorded (`DEV-EPIC06-ST33-01`, `DEV-EPIC06-ST33-02`), both accepted as-is by Product Owner ruling. ST-30's `Pass_with_deviation` gap (`BLG-QA-276`, AC 1 staging check) was met on 2026-12-10, before this run, and is registered `Resolved post-merge`. Twelve P2 found defects and follow-ups are open, and the Product Owner and Director of Quality accepted each one with a rationale before its EPIC merged. One seal-marked post-merge AC is still open, as planned (`BLG-GOV-421`, ST-23 AC 3). One new backlog item was filed this run: `BLG-OPS-224` (§5).

**Preflight (STEP -1).**
- Branch `main`, in sync with `origin/main`.
- `execution_state.json` is `sealed: true` (2026-11-27T17:12:46Z). This is a single-file cycle, with no `execution_state/` directory.
- `.claude_current_state.json` status is `Sprint_Complete`, so the lifecycle guard passes. Its `verification_status`, `closure_status` and `post_ship_complete` fields still held v9.17's values (`verification_utc` 2026-11-17). No v9.18 verification report existed, so this is a first run, not a re-run (see Phase 4 lessons learnt).
- There is no amended slice. The slice pointer matches `execution_state.json.backlog_slice_source`.
- `sprint_close.md` Verification Readiness Statement: all three fields are `Yes`.
- All 7 merged EPICs have a QA evidence log signed `Sprint Execution Engine (agent-mediated, Director of Quality role — §5.3)`, which is a compliant format. Each log is dated, has every checkbox ticked, and has a `## Merge Gate Confirmations` section recording the human DoQ/PO confirmation and the merge.
- All 7 EPICs have a non-null `pr_number`. GitHub shows each PR (#2307, #2309 to #2314) as `MERGED`, at the times recorded in `sprint_close.md`.
- All required input files in Section 4 are present.

## 2. Traceability Matrix

| ST Item | Title | Outcome | Spec Reference | Backlog Entry |
|---------|-------|---------|----------------|---------------|
| ST-01 | Make the four mouse-only controls keyboard-operable | merged | `design_system.md#Accessibility`; `keyboard-operable-controls.spec.js`; `accessibility-axe-scan.spec.js` | N/A |
| ST-02 | Link the Exit dialog's labels to their inputs | merged | `design_system.md#Accessibility`; `accessibility-axe-scan.spec.js` | N/A |
| ST-03 | Say Telegram, not email, and show when an alert was not sent | merged | `alerts_endpoints.md#GET /notifications`; `notifications.md#Notification List`; `decision_record.md`; `test_notification_delivery_status.py`; `notification-delivery-truth.spec.js` | N/A |
| ST-04 | Fix Alert History compact values | merged | `notifications.md#Alert History Values (v0.12 — ST-04, BLG-FE-228)`; `decision_record.md`; `alert-history-values.spec.js` | N/A |
| ST-05 | Re-review the accepted open-access risk | merged | `credential_policy.md#1.1 Frontend API Key: Write Scope and Accepted Risk` | N/A |
| ST-06 | Measure Core Web Vitals and update the performance budget | merged | `performance_budget.md`; `run_lighthouse.mjs`; `check_bundle_size.py`; `lighthouse-ci.yml`; `test_check_bundle_size.py` | N/A |
| ST-07 | Revise navigation.md and design_system.md for the Phase 4 target state | merged | `design_system.md#Design Direction`; `navigation.md` | N/A |
| ST-08 | Move Strategy Benchmark into Performance and Ticker Universe into Settings | merged | `navigation.md#Page Placement`; `performance.md#4.1 Strategy vs Backtest Section (v1.3 — ST-08, BLG-FE-323)`; `strategy_benchmark.md`; `ticker_universe.md`; `settings.md#3. Preferences` | N/A |
| ST-09 | Make the quiet-day Dashboard a single line | merged | `dashboard.md#Quiet-Day Collapse (v4.4 — ST-09, BLG-UX-11)` | N/A |
| ST-10 | Use one grace-period definition across the Dashboard | merged | `dashboard.md#4B. One Grace Definition (v4.4 — ST-10, BLG-FE-308)`; `risk_dashboard.md` | N/A |
| ST-11 | Offer "Plan this" on the Today list's New signals rows | merged | `dashboard.md#1B. Today List`; `signals.md` | N/A |
| ST-12 | Show machine-checkable checklist items as automatic status | merged | `trade_plan.md#6. Pre-Trade Entry Checklist (v3.2 — PT-05; split v1.30 — ST-12, BLG-UX-19)`; `red_flag_journal.md` | N/A |
| ST-13 | Filter Trade History and Journal by rules followed or broken | merged | `metrics_definitions.md#Rules Followed (per closed trade)`; `trade_endpoints.md#GET /trades`; `trade_history.md#Rules Filter (v1.18 — ST-13, BLG-FE-320)` | N/A |
| ST-14 | Rename the Weekly Digest's journal completion figure | merged | `digest_endpoints.md#GET /digest/weekly`; `metrics_definitions.md#Journal Completion Rate`; `weekly_digest.md`; `test_weekly_digest_data.py`; `test_weekly_digest_postgres.py`; `weekly-digest.spec.js` | N/A |
| ST-15 | Rewrite the Weekly Digest as a readable weekly summary | merged | `weekly_digest.md`; `weeklyDigest.js`; `weeklyDigest.test.js`; `weekly-digest.spec.js` | N/A |
| ST-16 | Link the Weekly Digest figures to their pages | merged | `weekly_digest.md`; `navigation.md#Onward Links`; `digest_endpoints.md#GET /digest/weekly`; `weekly-digest.spec.js`; `test_weekly_digest_data.py`; `test_weekly_digest_postgres.py` | N/A |
| ST-17 | Measure the core loop and show this week's loop on the Weekly Digest | merged | `metrics_definitions.md#Core Loop Metrics`; `digest_endpoints.md#POST /digest/events`; `data_model.md#DS-43`; `weekly_digest.md`; `dashboard.md`; `weekly-digest.spec.js`; `dashboard-today-list.spec.js`; `test_digest_events_router.py`; `test_weekly_digest_postgres.py` | N/A |
| ST-18 | Design gate data-source, writer and worked-example checks | merged | `design_gate_prompt.md#2.2 Design work (if needed)`; `design_gate_preapproval_checks_dry_run_2026-11-23.md` | N/A |
| ST-19 | Unit-test pure frontend logic in CI | merged | `positionUrgency.test.js`; `exitCondition.test.js`; `knownFailing.js`; `frontend-unit-tests.yml`; `frontend_development_guide.md#14. Unit Tests for Pure Modules` | N/A |
| ST-20 | Fail the axe scan on incomplete colour-contrast results | merged | `accessibility-axe-scan.spec.js#runAxeScan`; `accessibility-axe-scan.spec.js#SC-AXEINC-01`; `accessibility-axe-scan.spec.js#SC-AXEINC-02` | N/A |
| ST-21 | Script the locator-collision check and run it from commit-check | merged | `check_e2e_locator_collisions.py`; `execution_prompt.md#3.1.A step 13`; `SKILL.md#Check 13` | N/A |
| ST-22 | Require the pre-commit code review in execution_prompt.md | merged | `execution_prompt.md#3.1.A step 2c` | N/A |
| ST-23 | Enforce the prompt size budget on direct commits to main | merged | `pre-commit`; `check_prompt_size_budget.py`; `prompt-size-budget.yml`; `post_ship_closure.md#STEP 8`; `roadmap_prompt.md#STEP 11 write scope`; `test_check_prompt_size_budget.py` | N/A |
| ST-24 | Count an item as shipped only on a ✅ COMPLETE banner line | merged | `scan_backlog_gate_conditions.py`; `test_scan_backlog_gate_conditions_gating_item_shipped.py` | N/A |
| ST-25 | Use one native-entry function on every position path | merged | `data_model_positions_dictionary.md`; `test_fx_market_matrix.py` | N/A |
| ST-26 | Use the live FX rate, not a hard-coded 1.27 | merged | `position_endpoints.md#GET /positions/compliance`; `test_fx_market_matrix.py` | N/A |
| ST-27 | Handle a stock split on an open position | merged | `strategy_rules.md#9.1 Stock split on an open position`; `data_model.md#DS-42`; `position_endpoints.md#POST /positions/{position_id}/split-adjustment/confirm`; `positions.md#Split Detected State`; `test_stock_split_adjustment.py`; `positions-split-detected.spec.js` | N/A |
| ST-28 | Tag lifecycle transitions caused by the v9.12 currency correction | merged | `data_model.md#Lifecycle Transition Reasons`; `test_lifecycle_basis_correction.py` | N/A |
| ST-29 | Keep GET /settings working when the change-log read fails | merged | `settings_endpoints.md#GET /settings`; `test_settings_change_log.py` | N/A |
| ST-30 | Make the Reports unrealised P&L match the Positions basis | merged | `reports.md#Unrealised P&L Card`; `reports_endpoints.md#GET /reports/tax-year`; `reports-unrealised-live-basis.spec.js`; `test_reports_integration.py` | N/A |
| ST-31 | Cache the Trade Entry ATR preview per ticker and market | merged | `position_form.md#ATR (14-day)`; `trade-entry-atr-preview.spec.js` | N/A |
| ST-32 | Finish the on-demand Yahoo failure diagnosis (remainder) | merged | `data_pipeline_cost_baseline.md#4. Weekly Baseline` | N/A |
| ST-33 | Show "earnings unknown" when an earnings or gap-risk lookup fails | merged | `earnings_endpoints.md#GET /earnings/{ticker}`; `position_endpoints.md#GET /positions/{position_id}/gap-risk`; `positions.md#Earnings Unknown (v2.30 — ST-33, BLG-FE-294)`; `screener_results.md`; `watchlist.md#Earnings Cell (v0.11 — ST-33, BLG-FE-294)`; `earnings-unknown.spec.js` | N/A |
| ST-34 | Let the visual-baseline workflow push regenerated snapshots | merged | `update-visual-snapshots.yml` | N/A |
| ST-35 | Seed staging's UK positions with the .L suffix | merged | `test_seed_uk_ticker_suffix.py`; `seed_portfolio_trades.sql` | N/A |
| ST-36 | Build the E2E bundle once per Playwright run | merged | `playwright.yml`; `playwright.config.js`; `build_e2e_bundle.js` | N/A |
| ST-37 | Keep a bare root pytest out of the mutmut pilot tests | merged | `conftest.py`; `setup.cfg` | N/A |
| ST-38 | Run the settings change-log SQL against real Postgres in CI | merged | `test_settings_change_log_postgres.py`; `data_model.md#DS-33 — Add settings_change_log (v2.62, 2026-10-15)` | N/A |
| ST-39 | Check daily briefing and chat output against §13.2 | merged | `ai_endpoints.md#POST /ai/daily-briefing`; `ai_endpoints.md#POST /ai/chat`; `ai_s13_boundary_test_suite.md`; `strategy_rules.md#13.2`; `test_briefing_chat_parameter_change_check.py` | N/A |
| ST-40 | Decide whether the debrief may say more than one restating sentence | merged | `strategy_rules.md#13.2`; `decisions--2026-08-17__release-v8.9--ST-06-section13-review.md` | N/A |

`Traceability gaps: 0 | Items returned: 0 | Backlog entries added this run: 0`

Every story is `merged`. Every story's `spec_references` is non-empty, and every story has `deviations_filed = true`. No slice item was returned or deferred at planning. The single backlog entry added this run (`BLG-OPS-224`) is an outstanding-item entry under §5, not a returned story.

## 3. QA Evidence Summary

| EPIC | Items | Pass | Fail | Sign-off | Notes |
|------|-------|------|------|----------|-------|
| EPIC-01 | 6 | 6 (ST-04 Pass with notes) | 0 | ✓ DoQ (agent-mediated §5.3) 2026-11-19; human DoQ/PO 2026-11-19T16:37:34Z, 67 s after the merge (confirmation by merge, `ESC-CLOSE-20261103-01`) | ST-05 remedies `BLG-SEC-48`, `BLG-SEC-49` (P2, accepted); process P2 `BLG-GOV-430` (accepted) |
| EPIC-07 | 2 | 2 (ST-39 Pass with notes) | 0 | ✓ DoQ 2026-11-20; human 2026-11-20T16:38:02Z | Found P2s `BLG-FE-328`, `BLG-BE-226`, `BLG-AI-35`, `BLG-BE-228` (accepted); ST-40 AC 1 met in-sprint (`BLG-GOV-378` ✅) |
| EPIC-04 | 7 | 7 | 0 | ✓ DoQ 2026-11-23; human 2026-11-24T07:59:51Z | ST-23 AC 3 post-merge (seal-marked, `BLG-GOV-421`); follow-up P2 `BLG-QA-281` (accepted) |
| EPIC-05 | 7 | 7 (ST-27 Pass with notes; ST-30 Pass_with_deviation) | 0 | ✓ DoQ 2026-11-23; human 2026-11-23T15:05:40Z | ST-30 → `BLG-QA-276` (met 2026-12-10); found P2 `BLG-BE-229` fixed before merge; P2 `BLG-BE-231` (accepted) |
| EPIC-06 | 7 | 7 (ST-32, ST-35 Pass with notes; ST-33 Pass_with_deviation) | 0 | ✓ DoQ 2026-11-24; human 2026-11-24T13:01:53Z | `DEV-EPIC06-ST33-01`, `-02` (P3); ST-32 AC 2–3 post-merge met in-sprint (`BLG-OPS-217` ✅); found P2 `BLG-OPS-223` (accepted) |
| EPIC-02 | 7 | 7 | 0 | ✓ DoQ 2026-11-27; human 2026-11-27T09:04:29Z | — |
| EPIC-03 | 4 | 4 | 0 | ✓ DoQ 2026-11-27; human 2026-11-27T16:43:07Z | Found P2 `BLG-FE-339` (EPIC-02 code, accepted) |

**STEP 2.1 / 2.3 checks.**
- Every `Result` is a recognised value: `Pass`, `Pass with notes` or `Pass_with_deviation`. ST-07's "Pass — documentation-only story; verified by document review" is a `Pass` with a note.
- Each `Pass with notes` has a substantive comment:
  - ST-04: the addendum's real-UK-row staging check ran after the commit, once a `.L` row existed. The ACs were met as written.
  - ST-27: all 6 ACs met. The open part is from the slice Scope, not an AC (`BLG-FE-329`), plus `BLG-BE-230` (P3). Found P2 `BLG-BE-229` was fixed on the branch.
  - ST-32: three features had no traffic in the measured week (Product Owner decisions in the log).
  - ST-35: the watchlist exception is recorded in the log.
  - ST-39: discloses that the negation exemption was built 25 minutes before the officer confirmed it, inside the scope later confirmed. Its wording-only ACs use CLAUDE.md §2's FI-P3-02 code-review exception.
- Each `Pass_with_deviation` names its AC gap and how it is disposed of:
  - **ST-30:** AC 1 staging match moved post-merge by the Product Owner (2026-11-23) and tracked by `BLG-QA-276`, filed before PR #2310 opened. **Met** 2026-12-10T10:17–10:18Z (`qa_evidence_EPIC-05.md` §Post-Merge Staging Check: run 1 matched to the penny; run 2 differed by 60p from a live BARC price move, which the AC allows). Bannered ✅ COMPLETE in `b63c356a`. Under LL-v9.16-P4-01 it is registered `Resolved post-merge` and keeps its grade.
  - **ST-33:** `DEV-EPIC06-ST33-01` and `-02`, both disposed of by recorded Product Owner rulings (`qa_evidence_EPIC-06.md` §Product Owner decisions, 2026-11-24). This is the no-remainder variant (LL-v9.9-P4-01). This engine confirmed that ruling 1 covers the retry AC (60-second hold) and ruling 2 covers the expanded-row wording, so each ruling covers its own narrowed AC. No backlog item is needed. The only residual is spec wording, which the Known Deviations entries carry ("fold the wording into §Earnings Unknown at the next design gate touching it").
- All 7 sign-off blocks have every checkbox ticked, and each carries a Merge Gate Confirmations record.

**Found-defect rule (LL-v9.11-P4-01 / LL-v9.13-P4-01).** Applied at every grade. The comments on ST-05, ST-20, ST-27, ST-32, ST-39, ST-40 and ST-15/16 name found or follow-up items filed at P2. Each takes §7's PO + DoQ acceptance path, and each has a dated acceptance record (§4). No found defect was filed at P1.

**Seal-marked post-merge ACs (LL-v9.13-P3-03).** ST-23 AC 3 (`BLG-GOV-421`), ST-32 AC 2–3 (`BLG-OPS-217`) and ST-40 AC 1 (`BLG-GOV-378`, conditional) were marked `post-merge` in the sealed `sprint_backlog.md`, each with its tracker named. They are planned remainders, checked in §5, not deviations. ST-30 AC 1 was moved post-merge at a merge gate, not at seal, so it is graded `Pass_with_deviation` (above).

**STEP 2.2.** No AC was narrowed or omitted without a filed deviation, tracker or ruling. ST-19 AC 3 ("the testing standards doc") was met in `frontend_development_guide.md` §14 under a Director of Quality ruling (2026-11-23) that names it as that document. It is a placement ruling, not a narrowing.

**Frontend testing gate (CLAUDE.md §2).** Every observable frontend AC in EPIC-01, -02, -03, -05 and -06 has Playwright coverage run in CI, or a recorded staging run (ST-04, ST-30, ST-35). ST-39's withheld-message text is wording-only and uses the FI-P3-02 exception. EPIC-04 changes test and CI files, and EPIC-07 changes no frontend file. No AC is recorded as "code review only" for visual behaviour.

## 4. Deviation Register

Two canonical-spec `DEV-*` records were filed this sprint. The register also covers each found defect and P2 follow-up listed in `sprint_close.md` "Deviations Filed This Sprint". Priorities are read from `backlog.md`.

| Deviation Ref | ST Item | Priority | Description | Disposition | Backlog Item |
|---------------|---------|----------|-------------|-------------|--------------|
| `DEV-EPIC06-ST33-01` | ST-33 | P3 | A failed earnings or gap-risk lookup is held 60 seconds, then retried, not retried on every render. It is still never cached for the session | Recorded. Accepted as-is (PO ruling 2026-11-24; no remainder). Known Deviations entries present in `positions.md`, `screener_results.md`, `watchlist.md` | — (ruling; no remainder) |
| `DEV-EPIC06-ST33-02` | ST-33 | P3 | The Positions expanded row shows "Unknown" under its "Earnings" label, not "Earnings: unknown" | Recorded. Accepted as-is (PO ruling 2026-11-24; no remainder). Known Deviations entry present in `positions.md` | — (ruling; no remainder) |
| QA-ST30 | ST-30 | P3 | AC 1 staging check moved post-merge | **Resolved post-merge** 2026-12-10 (LL-v9.16-P4-01) | `BLG-QA-276` (P3, ✅ complete) |
| FD-ST05 | ST-05 | **P2** | ST-05's own remedies: access control in front of the site and API; `noindex` and robots.txt | **Accepted** (PO + DoQ, 2026-11-19T16:37:34Z) | `BLG-SEC-48` (v9.20), `BLG-SEC-49` (v9.19), open |
| FD-EPIC01 | — (process) | **P2** | Sprint start set `Executing` on `main` without the state file | **Accepted** (PO + DoQ, 2026-11-19T16:37:34Z) | `BLG-GOV-430` (open) |
| FD-ST39 | ST-39 | **P2** | Dashboard briefing "Ask the AI" sends a string `context` and is rejected | **Accepted** (PO + DoQ, 2026-11-20T16:38:02Z) | `BLG-FE-328` (open) |
| FD-ST40 | ST-40 | **P2** | Debrief R basis mismatch; focus sentence dropped on went-to-plan trades; duplicate INTC `trade_history` row | **Accepted** (PO + DoQ, 2026-11-20T16:38:02Z) | `BLG-BE-226`, `BLG-AI-35`, `BLG-BE-228` (open) |
| FD-ST20 | ST-20 | **P2** | Non-strict axe scans' page-content incomplete contrast still to triage | **Accepted** (PO + DoQ, 2026-11-24T07:59:51Z) | `BLG-QA-281` (open) |
| FD-ST27a | ST-27 | **P2** | View Trail compared a US position's GBP entry with its USD price | Fixed before merge (`bcb13736`); ✅ COMPLETE. Nothing carried | `BLG-BE-229` (complete) |
| FD-ST27b | ST-27 | **P2** | No notification when a split is detected | **Accepted** (PO + DoQ, 2026-11-23T15:05:40Z) | `BLG-BE-231` (open) |
| FD-ST32 | ST-32 | **P2** | The weekly market-data volume check times out on the production report | **Accepted** (PO + DoQ, 2026-11-24) | `BLG-OPS-223` (open) |
| FD-ST15/16 | ST-15 / ST-16 | **P2** | Trade History does not always restore the stored rules option (EPIC-02 code; SC-RF-08 flaky) | **Accepted** (PO + DoQ, 2026-11-27) | `BLG-FE-339` (open) |

### Hard Blocks

- P0: none.
- P1: none.
- P2 open: twelve items (`BLG-SEC-48`, `BLG-SEC-49`, `BLG-GOV-430`, `BLG-FE-328`, `BLG-BE-226`, `BLG-AI-35`, `BLG-BE-228`, `BLG-QA-281`, `BLG-BE-231`, `BLG-OPS-223`, `BLG-FE-339`, plus the process item `BLG-GOV-431`, which is not a found defect). Each found-defect P2 has a recorded PO + DoQ acceptance with a rationale and a confirmed backlog item. `BLG-BE-229` is fixed and closed. EPIC-04's unfiled DoQ finding 1 (locator-collision script noise) was fixed on the branch in `a82923c8`.

### Acceptance Records

| Item | Priority | Accepted by | When | Rationale | Source |
|------|----------|-------------|------|-----------|--------|
| `BLG-SEC-48`, `BLG-SEC-49` | P2 | Product Owner and Director of Quality (the user, holding both roles) | 2026-11-19T16:37:34Z | ST-05's own planned remedies. `BLG-SEC-48` is M-sized infrastructure for v9.20. `BLG-SEC-49` takes under 1 h and cuts discoverability meanwhile (earliest v9.19 slot) | `qa_evidence_EPIC-01.md` Merge Gate Confirmations |
| `BLG-GOV-430` | P2 | PO and DoQ | 2026-11-19T16:37:34Z | Accepted for v9.19, before the next sprint start. The pre-commit hook blocks the failure meanwhile | `qa_evidence_EPIC-01.md` |
| `BLG-FE-328` | P2 | PO and DoQ | 2026-11-20T16:38:02Z | Pre-existing since ST-12. The floating chat works. Accepted for v9.19 | `qa_evidence_EPIC-07.md` |
| `BLG-BE-226`, `BLG-AI-35`, `BLG-BE-228` | P2 | PO and DoQ | 2026-11-20T16:38:02Z | All pre-existing. Each needs a ruling, logging or the user's go-ahead first. Accepted for v9.19. `BLG-BE-228` kept at P2 | `qa_evidence_EPIC-07.md` |
| `BLG-QA-281` | P2 | PO and DoQ | 2026-11-24T07:59:51Z | Not an ST-20 AC gap. It widens the strict set. Accepted for v9.19 | `qa_evidence_EPIC-04.md` |
| `BLG-BE-229` | P2 | PO and DoQ | 2026-11-23T15:05:40Z | Fixed on the branch | `qa_evidence_EPIC-05.md` |
| `BLG-BE-231` | P2 | PO and DoQ | 2026-11-23T15:05:40Z | Follow-up, target TBD. A detected split pauses that stop until Positions is opened | `qa_evidence_EPIC-05.md` |
| `BLG-OPS-223` | P2 | PO and DoQ | 2026-11-24 | Fails loudly with a Telegram message. The report was obtained by hand | `qa_evidence_EPIC-06.md` |
| `BLG-FE-339` | P2 | PO and DoQ | 2026-11-27 | Pre-existing, about 1 run in 4, no data loss. Accepted for v9.19 | `qa_evidence_EPIC-03.md` Decisions item 4 |

### Known Deviations Sync (LL-v2.3-CL-03)

- Both `DEV-*` records have Known Deviations entries in their canonical specs. Each entry carries priority, description, canonical requirement, target ("next design gate touching this section"), owner (Frontend Specifications & UX Documentation Owner) and backlog reference ("Accepted as-is (Product Owner ruling)"). `DEV-EPIC06-ST33-01` is in `positions.md`, `screener_results.md` and `watchlist.md`. `DEV-EPIC06-ST33-02` is in `positions.md`, the only page it affects. `earnings_endpoints.md` states the 60-second hold. Nothing needs to go to Post-Ship Closure STEP 5.
- ST-30's `DEV-REPORTS-ST06-01` (`reports.md`, pre-existing) is marked resolved by ST-30 (AC 3).
- The P2 found defects are pre-existing gaps or follow-ups, not divergences from the cited specs. Their backlog entries, together with this register, are the tracking record (`ESC-CLOSE-20260923-02` extension).

## 5. Outstanding Items and Deferred Execution Blockers

### (a) Outstanding items carried to backlog

| Item | Type | Outcome | Backlog ref |
|------|------|---------|-------------|
| ST-23 AC 3 | Seal-marked post-merge AC | Open, as planned. Met only if post-ship closure `2026-11-18__release-v9.18` raises no prompt size baseline in a later PR | `BLG-GOV-421` ✓ |
| ST-32 AC 2 and AC 3 | Seal-marked post-merge AC | Met in-sprint (Yahoo failures 665 → 21 a week; §4 v1.4). Bannered ✅ COMPLETE at sprint close | `BLG-OPS-217` ✓ |
| ST-40 AC 1 | Conditional post-merge AC | Met in-sprint (production sample supplied 2026-11-20). Bannered ✅ COMPLETE at sprint close | `BLG-GOV-378` ✓ |
| ST-30 AC 1 | Post-merge AC moved at the merge gate | Met 2026-12-10. Bannered ✅ COMPLETE (`b63c356a`) | `BLG-QA-276` ✓ |
| ST-17 and ST-27 production migrations at deploy | Planned Human-Delegation (sealed plan) | No record shows either ran or was confirmed, and no backlog entry tracked them. Both tables self-create on first use (`CREATE TABLE IF NOT EXISTS`), so the risk is low. Phase 3 Carry-Forward #4 handed the `loop_events` check to this engine, which has no production access. **Added this run** | `BLG-OPS-224` ⚠ added |
| Shipped source items not yet bannered (`BLG-GOV-422`, `BLG-QA-262`, `BLG-QA-260`, `BLG-BE-208`, `BLG-BE-213`, `BLG-BE-223`, `BLG-FE-294` and the other story sources) | Met by this sprint's stories | ✅ banners due at post-ship closure STEP 3.1 | ✓ |
| Delegations `DEL-20261120-01`, `DEL-20261124-01`, `DEL-20261124-02` | Human-Delegation | Unblocked in session; terminal | N/A |
| Nine `ESC-EXEC-*` records for this cycle | This cycle's escalations | All `Resolved` in session | N/A |
| `ESC-EXEC-20260910-01` (cycle v9.3) | Prior-cycle Deferred escalation, non-blocking | Not from this cycle. Its trigger (`DEL-20261030-04`) is still unmet | `BLG-GOV-399` ✓ |

`delegated_items` and `blocked_items` are empty. The 59 follow-ups filed during execution are listed in `sprint_close.md` and are not repeated here.

### (b) Deferred execution blocker dispositions

There are no deferred execution blockers: `state.json.deferred_execution_blockers` is `[]`.

### Stale parked items (STEP 4.3)

Skipped. The authoritative slice contains no `parked` items.

## 6. Test Coverage Assessment

Every EPIC has a populated `test_scenarios` list. All 63 listed files exist on disk, and each is cited in its EPIC's QA evidence log, either under "Scenarios run" or in the per-story evidence.

No story replaced a core algorithm, model or scoring function, so the AUD-2026-06-22-007 advisory does not apply. ST-27 adds split adjustment applied on read, and ST-25/ST-26 consolidate existing entry and FX paths without changing the formula. These are covered by `test_stock_split_adjustment.py`, `positionUrgency.split.test.js` and `test_fx_market_matrix.py`.

| EPIC | Scenario files | Cited as run | Status |
|------|----------------|--------------|--------|
| EPIC-01 | 6 | 6 | Covered |
| EPIC-02 | 23 | 23 | Covered (`test_rules_followed_db.py` runs in CI Phase B only) |
| EPIC-03 | 11 | 11 | Covered |
| EPIC-04 | 7 | 7 | Covered |
| EPIC-05 | 9 | 9 | Covered |
| EPIC-06 | 6 | 6 | Covered |
| EPIC-07 | 1 | 1 | Covered |

### Test Scenario Gaps — Structured Register

No test scenario gaps identified. Table N/A.

These known coverage remainders already have their own backlog items, so they are not new gaps: `BLG-QA-281` (non-strict axe contrast), `BLG-FE-339` (SC-RF-08 flake), `BLG-QA-280` (ESLint Jest override) and `BLG-QA-282` (mutmut pilot failure).

## 7. System Status Confirmation

**Corrected.** `docs/System_status_report.md` § Sprint 2026-11-18__release-v9.18 lists all 7 merged EPICs, with spec cells built from `spec_references` (LL-v9.17-P4-01 held: no spec cell needed correcting). It records "None" under "Capabilities deferred or returned", which is correct, and shows the P3 deviations and accepted P2s against their capability rows.

Corrections made this run:
1. `**Status:**` line updated from `Sprint_Complete — pending verification` to `Verified_with_deviations — 2026-12-10` (routine, BLG-GOV-170).
2. EPIC-01 Deviations cell: "None" now names the accepted P2s (`BLG-SEC-48`, `BLG-SEC-49`, `BLG-GOV-430`), matching how the other EPIC rows list theirs.
3. EPIC-05 Deviations cell: records that `BLG-QA-276` was met on 2026-12-10.
4. `**Last Updated:**` header updated (current entry plus 2 prior, per `shared_standards.md` §16.14).

## 9. Sign-off Block

## Director of Quality Sign-off

- [x] Traceability complete (or gaps documented with rationale)
- [x] QA evidence reviewed and accepted
- [x] Deviation register reviewed; all P0/P1/P2 dispositions confirmed
- [x] Test coverage gaps actioned (backlog items created)
- [x] System status report confirmed accurate
- [x] Deferred execution blockers dispositioned

Signed off by: Director of Quality (the user, in session)
Date: 2026-12-10
Comments: Signed off as Verified_with_deviations. The two P3 ST-33 deviations are recorded under the no-remainder variant (Product Owner rulings 2026-11-24), with Known Deviations entries in all affected specs. ST-30's `BLG-QA-276` is resolved post-merge. The twelve P2 acceptances are re-confirmed. `BLG-OPS-224` is accepted as the tracker for the unconfirmed production migrations. The System Status Report corrections are confirmed.

## Product Owner Acceptance

- [x] Outstanding items confirmed in backlog
- [x] P1/P2 deviation acceptances confirmed (if any)
- [x] Deferred execution blocker outcomes acknowledged
- [x] Next cycle cleared to open

Accepted by: Product Owner (the user, in session)
Date: 2026-12-10
Comments: Accepted. Outstanding items are confirmed in the backlog (`BLG-GOV-421` open as planned; `BLG-OPS-224` added; shipped source items awaiting post-ship banners). The P2 acceptances are re-confirmed. There are no deferred execution blockers. The next cycle is cleared to open.
