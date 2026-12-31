Owner: Director of Quality
Class: Planning Document (Class 4)
Status: Active
Last Updated: 2026-12-30

# QA Evidence — EPIC-08: Governance Process and Record Fixes

**EPIC:** EPIC-08 — Governance Process and Record Fixes · **Cycle:** 2026-12-29__release-v9.22 · **Sprint goal:** `sprint_goal.md`
**Test scenarios used:** `tests/test_check_p1p2_acceptance.py`, `tests/test_first_edit_first_time_right.py`, `tests/test_scan_backlog_gate_conditions_known_non_gate_dates.py`, `tests/test_governance_process_scripts.py`, `tests/test_skill_silo_trend.py`, `tests/test_escalation_sla_dry_run.py`, `tests/test_arc_velocity_report.py`
**Rules:** `claude/system/templates/qa_evidence_template.md` Part 2 (result values, AC coverage, gates, sign-off formats).

All stories are delivered by commit `8993cef8f`. "Read back" means that the text was read in the file after the edit.

| ST Item | Spec Reference | What was built | Acceptance criteria | Result | Deviations |
|---------|----------------|----------------|---------------------|--------|------------|
| ST-98 | `execution_prompt_appendix.md` STEP 4 | The P1/P2 check needs a written acceptance or "fixed" | AC 1, AC 2: `test_check_p1p2_acceptance.py`. AC 3: `test_the_prompt_states_the_same_rule` | Pass | None |
| ST-99 | `execution_prompt_appendix.md` §5.1 | One close reconciliation step; `list_unmet_criteria.py` | AC 1: 8-row table; each rule it replaced is listed by ID in the changelog (v3.109). AC 2: the script on v9.21 lists ST-12, ST-22, ST-34 and ST-87 | Pass | None |
| ST-100 | `.claude/skills/first-time-right/SKILL.md` | Hook that blocks a first code edit with no recorded line | AC 1, AC 2: `test_first_edit_first_time_right.py` | Pass | None |
| ST-101 | `velocity_metrics.md`; `sprint_planning_prompt.md` STEP 1.1 | `count_process_commits.py`; ceremony reserve | AC 1, AC 2: post-merge, BLG-GOV-425. The table has v9.13 to v9.21 | Pass | None |
| ST-102 | `execution_prompt.md` step 4a | `write_story_records.py`; one records commit per story and per merge | AC 1: read back; script tests in `test_governance_process_scripts.py`. AC 2: post-merge, BLG-GOV-426 | Pass | None |
| ST-103 | `shared_standards.md` §11 | Urgent and batchable patches; `prompt_patch_queue.md` | AC 1: read back in §11, `lessons_learnt_prompt.md` §6 and `post_ship_closure.md` STEP 8. AC 2: post-merge, BLG-GOV-427 | Pass | None |
| ST-104 | `qa_evidence_template.md` Part 1 | §25 line in the sign-off block | AC 1: read back, and used below. AC 2: same commit | Pass | None |
| ST-105 | `qa_evidence_template.md` Part 2 | Row Style rule; `report_qa_log_size.py` | AC 1: read back. AC 2: measured below; next release, BLG-GOV-436. AC 3: same commit | Pass | None |
| ST-106 | `post_ship_closure.md` STEP 3.1 | Case (ii) needs open escalations carried over, else case (i) | AC 1: read back. AC 2: size check passes, no baseline raised | Pass | None |
| ST-107 | `execution_prompt.md` step 10a, §7 | A fix marks the known-issue row it clears as resolved | AC 1, AC 2: read back | Pass | None |
| ST-108 | `sprint_planning_prompt.md` STEP 5.2, 6.1 | `execution_state.json` starts on `main` | AC 1: the grep finds no such rule in a prompt. AC 2: post-merge, BLG-GOV-434 | Pass | None |
| ST-109 | `shared_standards.md` §16.3 | `Base44 prompt file` field | AC 1, AC 2: read back. AC 3: §6 checklist done; size check passes | Pass | None |
| ST-110 | `shared_standards.md` §4 | Only a blocking escalation halts at 72 hours | AC 1: read back in §4, §16.4, §16.4.1. AC 2: `test_escalation_sla_dry_run.py` (DRYRUN-02 does not halt) | Pass | None |
| ST-111 | `shared_standards.md` §4 | `Open` only, in the workflow and both prompts | AC 1: read back. AC 2: `test_escalation_sla_dry_run.py`; all three report DRYRUN-01 and -02. Workflow run 52815380118 passed | Pass | None |
| ST-112 | `roadmap_prompt.md` STEP -1.5.6 | `check_exclusions_review_due.py` | AC 1, AC 2: `test_governance_process_scripts.py`; `--count 101` reports it, 98 prints nothing | Pass | None |
| ST-113 | `release_planning_prompt.md` §1.1 | Runs the aging report and says what to do with ⚠ rows | AC 1: read back. AC 2: post-merge, BLG-GOV-403 | Pass | None |
| ST-114 | `post_ship_closure.md` STEP 2; `release_planning_prompt.md` STEP 4.5 | Arc velocity report at arc close, read by the next release plan | AC 1, AC 2: read back. AC 3: size check passes, no baseline raised | Pass | None |
| ST-115 | `shared_standards.md` §3; CLAUDE.md §2 | One rule for IDs in headings | AC 1: read back in both | Pass | None |
| ST-116 | `shared_standards.md` §3; `data_model.md` | The same rule covers `DS-nn` | AC 1: read back. AC 2: no story or backlog ID is left in a `data_model.md` heading; four were moved to a line below | Pass | None |
| ST-117 | `current_roadmap.md` §5, SI-02 gate text | Corrected join; old readings marked | AC 1: grep finds no old join in the roadmap. AC 2: post-merge, BLG-SPEC-251 | Pass | None |
| ST-118 | This log, below | Product Owner decision on 12 items | AC 1: decision below | Pass | None |
| ST-119 | `roadmap_prompt.md` §7.1; appendix Part B §STEP 7.1 | Clause keys on direction, with a 60% limit | AC 1: ruling dated 2026-12-30, read back; `test_skill_silo_trend.py` | Pass | None |
| ST-120 | `scan_backlog_gate_conditions.py` | Expired BLG-OPS-53 entry removed | AC 1: the scan lists only BLG-FEAT-92. AC 2: `test_scan_backlog_gate_conditions_known_non_gate_dates.py` | Pass | None |

**Product Owner decision, 2026-12-30 (ST-118, the user, in session, DEL-20261230-11):** the gated Arc 5 items go back to their July levels, except BLG-FEAT-73, which gets a new level.
- BLG-FE-43: P1 to **P2**. BLG-FEAT-73: P1 since it was filed on 2026-07-12, now **P2** while it stays parked.
- BLG-FE-45, BLG-FE-54, BLG-FE-58, BLG-FE-59, BLG-FE-62, BLG-FE-63, BLG-FE-68, BLG-FE-69, BLG-FE-70, BLG-FE-71: P1 to **P3**.
- BLG-FE-45's own gate has passed, so it is ready at P3.
- **Still to do:** the next rebalance, or an edit that the Product Owner directs, writes these priorities into the 12 items. Sprint Execution and `groom backlog` may not. BLG-GOV-428 stays open until then.

**Notes for the reviewer**

- **ST-102's target was already met before the change.** Process-only commits per shipped story were 1.78 for v9.13 to v9.17, and 0.73 for v9.20 to v9.22, read at `46b91fa21`. Judge the next release against v9.21 (0.88). A lower figure next release does not by itself show that the new rule worked.
- **ST-105, log size:** this log has 394 bytes per story. The cycle's eight logs average 659, against 2003 in v9.19 (-67%, target -30%). The new template first applies in full next release.
- **ST-108:** `delivery_verification_prompt.md` contains "before creating" in an unrelated rule.
- **ST-116:** the ruling said that no heading is renamed. That was about `DS-nn` and `DEV-*` IDs. The four headings changed held story or backlog IDs, which the ruling keeps banned.
- **ST-101, reserve:** 0.02 days per commit is an assumption. For a release like v9.21 the reserve is about 1.5 days.
- **Code review before the commit:** 12 findings, all fixed in `8993cef8f`. They are listed in its message.
- **Unrelated test-order failures:** some selections of backend test files fail 14 trade tests that pass alone and in the full suite. This is the same kind of fault as BLG-QA-304.

- **Reviews on #2646 (`6798be39a`):** Director of Quality and Product Owner agents, both Approved with Comments (comment 8231223330), no must-fix. Fixed: DoQ 1 to 10 and 12, and PO 1 to 7. DoQ 11 is answered: `execution_prompt.md` requires `disposition` on every mirrored record. PO 8 follows the ruling, PO 9 is noted above and DoQ 13 needs no change.

**Checks:** AC coverage: all 23 stories, every AC named in its row or as post-merge · Frontend testing gate: N/A — no `src/` or `backend/` change · Testing-gap consistency: none filed · Governance self-consistency: `OPERATIONAL_GUIDE.md` 4.294 header, §14 self-row and Change Log agree; all 32 files in §14 match their headers

**QA test coverage:** Scenarios run: full backend suite, CI run 52817374931, at `3ad680c1a`; it holds every file listed above. Later commits change records only · Regression areas: commit hooks, sprint records, escalation reminder, roadmap and planning prompts · Known deviations: none found; the roadmap gate query deviation in `data_model.md` is marked resolved

## DoQ Sign-Off

- [x] All acceptance criteria verified against canonical spec, except the post-merge ones named below
- [x] No unresolved P0 or P1 deviations
- [x] Regression areas checked
- [x] Direct URL construction (not via api.*) exposes its URL-base variable: N/A — no app code changed
- [x] Strategy values checked: N/A — no stop, grace, ATR, exit or sizing logic touched
- [x] §25 checks (`shared_standards.md` §25): §25: not applicable
- Signed off by: Sprint Execution Engine (agent-mediated, Director of Quality role — §5.3)
- Date: 2026-12-30
- Comments: Signed at `8993cef8f`: CI Pytest 52815381768 and Playwright smoke 52815381854 passed. Re-checked at `3ad680c1a` after the review fixes: CI Pytest 52817374931 passed. Rulings by the user, in session, 2026-12-30: ST-110 (DEL-20261230-08), ST-111 (DEL-20261230-09), ST-115 and ST-116 (DEL-20261230-10), ST-118 (DEL-20261230-11), ST-119 (DEL-20261230-12). Post-merge: ST-101 AC 1 and 2 (BLG-GOV-425), ST-102 AC 2 (BLG-GOV-426), ST-103 AC 2 (BLG-GOV-427), ST-105 AC 2 for the next release (BLG-GOV-436), ST-108 AC 2 (BLG-GOV-434), ST-113 AC 2 (BLG-GOV-403), ST-117 AC 2 (BLG-SPEC-251). BLG-GOV-428 also stays open until the ST-118 priorities are written.

## Merge Gate Confirmations

- **QA sign-off:** Director of Quality (the user, human), given in session 2026-12-31 for PR #2646 at head `78fcd6e98`; recorded in PR comment 8248185031
- **Product Owner acceptance:** Product Owner (the user, human), given in the same answer and recorded in the same comment
- **Merge:** PR #2646 at head `78fcd6e98`, merged by the user, under the account sachiv1984, 2026-12-31T07:55:55Z, merge commit `ffe9e1fa7`. CI on that head: 50 checks passed, 6 skipped (a records-only commit; the full test runs passed at `3ad680c1a`)
- **P1/P2 found defects filed during this EPIC:** none
