Owner: Director of Quality
Class: Planning Document (Class 4)
Status: Active
Last Updated: 2026-12-29

# QA Evidence — EPIC-08: Governance Process and Record Fixes

**EPIC:** EPIC-08 — Governance Process and Record Fixes · **Cycle:** 2026-12-22__release-v9.21 · **Sprint goal:** `sprint_goal.md`
**Test scenarios used:** `tests/test_archive_resolved_escalations.py`, `tests/test_escalation_sla_dry_run.py`, `tests/test_check_p1p2_acceptance.py`, `tests/test_compute_effort_weighted_pvr.py`, `tests/test_prompt_appendix_pointers.py`, `tests/test_check_prompt_size_budget.py`
**Rules:** `claude/system/templates/qa_evidence_template.md` Part 2 (result values, AC coverage, gates, sign-off formats).

| ST Item | Spec Reference | What was built | Acceptance criteria | Result | Deviations |
|---------|----------------|----------------|---------------------|--------|------------|
| ST-77 | `state_schema.json`; `execution_prompt.md` STEP -1.2A; `post_ship_closure.md` §5 | Resolved escalations move to `claude/escalations/resolved_archive.json`, by script. `32bf76079`, `e0d6e17c9` | AC 1: 68 records archived, none left in the state file. AC 2: guide §13 row. AC 3: both prompts name open and deferred records only. AC 4: `validate_state_schema.py` VALID. AC 5: 71,419 to 6,865 bytes. AC 6: hook output byte-identical | Pass | None |
| ST-78 | `execution_prompt.md` STEP 4 and §7 | `check_p1p2_acceptance.py` fails a new P0–P2 with no acceptance row. `d313f2198`, `e0d6e17c9` | AC 1: `test_check_p1p2_acceptance.py`. AC 2: pre-commit hook and a CI job. AC 3: STEP 4 names it. It applies only while the cycle is `Executing`; an item whose Source names no cycle counts as this cycle's | Pass | None |
| ST-79 | `release_planning_prompt.md`; `backlog_management_prompt.md`; `ready_pool_history.md` | P3 splits into P3-next and P3-parked; only P3-next counts in the ready pool. `47c1651e9` | AC 1, first part: both prompts define the split and its cap. Second part is `post-merge` | Pass | None. BLG-GOV-439 stays open for the post-merge part |
| ST-80 | `sprint_planning_prompt.md`; `delivery_verification_prompt.md` STEP 6.5 | A production-only ACs table at planning; read-only production checks at verification. `a2946ae80`, `e0d6e17c9` | AC 1, first part: both prompts carry the step; the three fixed queries ran on a throwaway local Postgres, not production. `data_status` is not stored, so query 1 reads the stored calendar. Second part is `post-merge` | Pass | None. BLG-QA-293 stays open for the post-merge part |
| ST-81 | `strategy_rules.md` §13.5; `section13_reattestation_log.md` | First semi-annual re-attestation. `454443c45` | AC 1: 13 of 13 roster features attested 2026-12-29; BLG-BE-136 decided the same day (resolved: trigger removed at v9.10), recorded in the log because the item is archived. Ruling DEL-20261229-04. Roster tests: 930 passed, 14 skipped | Pass | None. BLG-AI-54 (P3) filed: AI trade-plan review |
| ST-82 | `roadmap_prompt.md` §2.4, §7.2, and appendix STEP 9 | History rows are computed read-only and appended at STEP 9. `5c4a9818b`, `e0d6e17c9` | AC 1: both sections name the append and the write-plan row. AC 2 is `post-merge` | Pass | None. BLG-GOV-429 stays open for AC 2 |
| ST-83 | `execution_prompt.md`; `execution_prompt_appendix.md` | Core and appendix. `c419e9d41`, `e0d6e17c9` | AC 1: 67,086 bytes now (cap 68,500). AC 2: appendix has a Class 6 header and rows in guide §13 and §14. AC 3: `test_prompt_appendix_pointers.py`; STEP 3.2 and STEP 4 onward are reached by mandatory pointers. AC 4: 33 rows in sync, guide 4.291. The review found that the split had dropped two limits on autonomous sign-off; both are restored | Pass | None |
| ST-84 | `shared_standards.md`; `shared_standards_appendix.md` | Core and appendix. `da0b6dd1e` | AC 1: 66,170 bytes now (cap 68,500). AC 2: appendix has a Class 6 header and rows in guide §13 and §14. AC 3: `test_prompt_appendix_pointers.py`; every heading kept in the core. AC 4: 33 rows in sync, guide 4.291 | Pass | None |
| ST-85 | `post_ship_closure.md`; `post_ship_closure_appendix.md` | Core and appendix. `5f86fb1dc`, `e0d6e17c9` | AC 1: 67,426 bytes now (cap 68,500). AC 2: appendix has a Class 6 header and rows in guide §13 and §14. AC 3: `test_prompt_appendix_pointers.py`; every STEP kept in the core. AC 4: 33 rows in sync, guide 4.291 | Pass | None |
| ST-86 | `release_planning_prompt.md`; `release_planning_prompt_appendix.md` | Core and appendix. `373da739c` | AC 1: under 68,500 bytes. AC 2: STEP 5 to 10 reached by a mandatory table, `test_prompt_appendix_pointers.py`. AC 3: 33 rows in sync | Pass | None |
| ST-87 | `compute_effort_weighted_pvr.py`; `roadmap_prompt.md` §2.4 | `--window` argument. `5c4a9818b` | AC 1: prints 0.327, 155/155. AC 2: the no-argument output is unchanged by this story, but prints 0.024 and 0.104 where the AC says 0.021 and 0.093. ST-48 (v9.14) had already corrected those two | Pass_with_deviation | AC 2's two figures were out of date when written. BLG-GOV-402 (ST-90) records the correction; nothing remains to do |
| ST-88 | `post_ship_closure.md` STEP 12.8 | Closure appends the role-share row. `ad7d93a39` | AC 1 is `post-merge`; the step is in place and the script runs on v9.20 | Pass | None. BLG-GOV-394 stays open for AC 1 |
| ST-89 | `release_planning_prompt.md` §1.3a | Two more gate-scan sections are read. `47c1651e9` | AC 1: both sections and their dispositions named. AC 2 is `post-merge` | Pass | None. BLG-GOV-396 stays open for AC 2 |
| ST-90 | `product_value_ratio_history.md` | Footnote on two corrected readings. `77e5207b5` | AC 1: footnote gives both corrections and cites ST-48 / BLG-SPEC-191. AC 2: the diff changes no History row | Pass | None |

**Checks:** AC coverage: all 14 stories, every AC named in its row · Frontend testing gate: N/A — no `src/` file changed · Testing-gap consistency: none filed · Governance self-consistency: `OPERATIONAL_GUIDE.md` 4.291 header, §14 self-row and Change Log agree · AI evidence: ST-81 re-attests AI features; no prompt template or AI output changes

**QA test coverage:** Scenarios run: every path under "Test scenarios used", and the full backend suite locally · Regression areas: prompt pointers and size, escalation records, backlog hooks, effort-weighted PVR · Known deviations: ST-87 AC 2, two out-of-date figures

## DoQ Sign-Off

- [x] All acceptance criteria verified against canonical spec
- [x] No unresolved P0 or P1 deviations
- [x] Regression areas checked
- [x] Direct URL construction (not via api.*) exposes its URL-base variable: N/A — no `src/` file changed
- [x] Strategy values checked: ST-80 — §6.3 (10-day grace period) and §9.1 (split to confirm), in the stop check query; no strategy logic changed
- Signed off by: Sprint Execution Engine (agent-mediated, Director of Quality role — §5.3)
- Date: 2026-12-29
- Comments: Signed by the engine that built the work; no separate review agent was used for the sign-off. ST-81 rests on the user's rulings of 2026-12-29, given as Strategy Rules & System Intent Owner (DEL-20261229-04). A high code review of the whole diff had 5 findings, all fixed in `e0d6e17c9`. The agent-mediated PR review (comment 8190689561) found 2 more small gaps, in ST-78 and ST-80, both fixed in `8140cce99`. Local full run at `454443c45`: 6,054 passed, 2 failed. Both failures came from the leftover local `backend/mutants/` folder and pass on a clean export; `00e932654` makes the scans skip that folder. The tests touched by both fix commits were rerun and pass; the full suite on the final head is left to CI, whose result is recorded on the PR. Post-merge trackers: BLG-GOV-439, BLG-QA-293, BLG-GOV-429, BLG-GOV-394, BLG-GOV-396.

## Merge Gate Confirmations

- **QA sign-off and Product Owner acceptance:** given by the user, holding both roles, in session 2026-12-29, before the merge and for the merged head `ab7d476b9`, on condition that CI passed; recorded in PR comment 8190855443. The agent-mediated reviews are PR comment 8190689561 (both Approved with Comments), followed up in comment 8190808993.
- **Merge:** PR #2517, 2026-12-29T15:53:33Z, merge commit `4871236a2`, run by the engine under the user's GitHub account (sachiv1984) at the user's request. All 48 checks had passed on `ab7d476b9`, including Pytest runs 52554679036 and 52554672633.
- **P1/P2 found defects filed during this EPIC:** none
