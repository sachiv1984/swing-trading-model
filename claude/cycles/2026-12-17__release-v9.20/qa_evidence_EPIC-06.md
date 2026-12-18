Owner: Director of Quality
Class: Planning Document (Class 4)
Status: Active
Last Updated: 2026-12-18

# QA Evidence — EPIC-06: Governance Process and Record Fixes

**EPIC:** EPIC-06 — Governance Process and Record Fixes · **Cycle:** 2026-12-17__release-v9.20 · **Sprint goal:** `sprint_goal.md`
**Test scenarios used:** `tests/test_check_execution_state_consistency.py`, `tests/test_skill_silo_trend.py`, `tests/test_qa_evidence_template.py`
**Rules:** `claude/system/templates/qa_evidence_template.md` Part 2 (result values, AC coverage, gates, sign-off formats). This log is the first built from the v1.20 skeleton (ST-35).

| ST Item | Spec Reference | What was built | Acceptance criteria | Result | Deviations |
|---------|----------------|----------------|---------------------|--------|------------|
| ST-33 | `execution_prompt.md` v3.102 §9.2; `check_execution_state_consistency.py` | Two new checks: a this-cycle `ESC-EXEC-*` key in `open_escalations` with no `## <ID>` heading fails (missing file = no headings; other-cycle and cycle-less keys skipped); a `pr_status: merged` EPIC whose own or any story's status (bar `returned_to_backlog`/`deferred_at_planning`) is not `merged` fails. `599ef8a1` | AC 1: `test_unfiled_this_cycle_escalation_fails_naming_the_id`, `test_cli_missing_escalations_file_fails_on_unfiled_this_cycle_escalation`. AC 2: `test_merged_epic_with_unmerged_story_fails_naming_epic_and_story` (done, in_progress, not_started), `test_merged_epic_with_merged_or_unshipped_story_passes` (returned_to_backlog, deferred_at_planning). AC 3: `test_sealed_v9_19_state_passes` and CLI `OK`. AC 4: §9.2 names both, prompt net −12 bytes, no baseline raised (`check_prompt_size_budget.py` OK) | Pass | None. First live hit: v9.20 EPIC-01's 8 stories left `done` after its merge, normalised on `main` in `763f1d4d`. Good-sample run: v9.17/v9.18 0 hits; v9.16 5 true positives |
| ST-34 | `roadmap_prompt.md` v9.40 STEP 7.1; `claude/economics/skill_silo_history.md`; `skill_silo_trend.py` | Per-rebalance record (5 readings backfilled, DL-083/084/086/088/089, each equal to `compute_rebalance_diagnostics.py --silo-history`); script validates it and prints the latest pooled reading, direction and consecutive above-40% count, and `--append` adds this rebalance's reading from the changelog. STEP 7.1 reads it. `3e7fe18e`; PR #2404 review fixes `39726802` (prints `last_skill_silo_rolling_avg` as a fraction, Source defaults to the run manifest, same-window WARN) | AC 1 record backfilled ≥ 3 rebalances: met (5 rows). AC 2 script + unit test incl. < 3 rows: `test_skill_silo_trend.py` (27 cases; 0, 1 and 2 rows); "rolling 3-rebalance average" built as §7.1's pooled rolling figure per the Owner ruling. AC 3 STEP 7.1 reads the script, §6 checklist, under the cap: met. AC 4 next rebalance appends and reports the printed figure: post-merge at seal, BLG-GOV-200 | Pass_with_deviation | AC 2 wording: Metrics Definitions & Analytics Owner ruling 2026-12-18 (the user, in session; `execution_state.json` ST-34 notes, `skill_silo_history.md` §Purpose) — readings are never averaged (mean of means, overlapping windows, §7.1 pooled-only). No remainder. AC 4 post-merge: BLG-GOV-200 stays open |
| ST-35 | `qa_evidence_template.md` v1.20 | Part 1 log skeleton (EPIC-specific fields only); Part 2 guidance moved word for word (diff: only skeleton placeholders changed). `3ef33c76` | AC 1 repeated guidance moved to a cited section: met. AC 2 every DV STEP -1/2.1–2.3 field present: `test_skeleton_keeps_every_field_verification_reads`, `test_sample_log_has_every_field_and_passes_the_ci_readers` (incl. `quality_gate.yml` Date grep, staleness lint). AC 3 ≥ 30% shorter: sample `st35_sample_log_v9.19_EPIC-06.md` 5,510 vs 9,204 bytes, **40.1% shorter** (`test_sample_log_is_at_least_30_percent_shorter`); 20.7% of it from structure, 19.4% from tighter rows (PR #2404 review, BLG-GOV-436). AC 4 §6 checklist: `OPERATIONAL_GUIDE.md` 4.275, `prompt_change_log.md` | Pass | None. Saving split filed as BLG-GOV-436 (P3) |
| ST-36 | `docs/specs/Specs_Index.md` §8b | `docs/specs/frontend/pages/help.md` registered under Frontend — Pages after review: owner Frontend Specifications & UX Documentation Owner, Supporting Document (Class 2), Active v0.2. `5587e004` | AC 1 `check_specs_index_freshness.py` passes with no ADDITIONS: PASSED. AC 2 the row names the owner; recorded here: met | Pass | None |

**Checks:** AC coverage ST-33 4, ST-34 4, ST-35 4, ST-36 2 · Frontend testing gate N/A — no file under `src/` changed · Testing-gap consistency none filed · Governance self-consistency `OPERATIONAL_GUIDE.md` 4.275 header, §14 self-row and Change Log top row agree; §14 rows match `execution_prompt.md` v3.102, `roadmap_prompt.md` v9.40, `qa_evidence_template.md` v1.20

**QA test coverage:** Scenarios run: the three files above (54 + 27 + 5 cases) plus the governance subset of `tests/` with a stub database URL, all passing; CI on every story commit · Regression areas: existing state-consistency checks (all prior cases pass), `compute_rebalance_diagnostics.py` (unchanged, its tests pass), staleness lint, prompt size budget, Specs Index freshness · Known deviations: None found — all stories' deviation checks completed with nothing to file (ST-34's AC 2 wording is disposed of by the Owner ruling)

## DoQ Sign-Off

- [x] All acceptance criteria verified against canonical spec
- [x] No unresolved P0 or P1 deviations
- [x] Regression areas checked
- [x] Direct URL construction (not via api.*) exposes its URL-base variable: N/A
- [x] Strategy values checked: N/A — no stop/grace/ATR/exit/sizing logic touched
- [x] Autonomous class (BLG-GOV-19): C1 all stories autonomous, no live interaction (verification used local fixtures, sealed files and prompt text; `gh` reads were CI conclusions, not AC evidence) ✓ · C2 AC verifiable by code review and tests (ST-34 AC 4 post-merge at seal, BLG-GOV-200) ✓ · C3 no `src/pages`/`src/components` change ✓ · C4 signer ✓
- Signed off by: Sprint Execution Engine (autonomous class)
- Date: 2026-12-18
- Comments: Story-level authority: ST-34 Metrics Definitions & Analytics Owner ruling (the user, in session, 2026-12-18T08:37:16Z), cleared. CI: every workflow success on `599ef8a1` (CI Pytest 50257710790, Playwright 50257710767), `3e7fe18e` (CI Pytest 50259082720, Playwright 50259082713), `3ef33c76` (CI Pytest 50259627898, Playwright 50259627844) and `5587e004` (CI Pytest 50259729410, Playwright 50259729580); 7 workflows each. Post-open fix `39726802` (PR #2404 review, ST-34): CI Pytest 50263810986 and Playwright 50263811065 success, Quality & Governance Gate 50263810923 success, all other workflows success, Backend Test Coverage Report 50263810949 success; `head_sha` 39726802.

## Merge Gate Confirmations

- **QA sign-off:** Director of Quality (the user, in session), 2026-12-18T09:43:57Z, PR #2404. Accepted as reviewed (agent-mediated review comment 7836161482: ⚠️ Approved with Comments; findings 1–3 and the nit fixed in `39726802`, BLG-GOV-436 filed).
- **Product Owner acceptance:** Product Owner (the user, in session), 2026-12-18T09:43:57Z, PR #2404. Accepted as reviewed, including ST-34's AC 2 built to the Metrics Definitions & Analytics Owner ruling (AC 4 post-merge, BLG-GOV-200) and ST-35's saving split (BLG-GOV-436, P3).
- **Merge:** PR #2404 merged by the user (holder of the Director of Quality and Product Owner roles), 2026-12-18T09:54:01Z, merge commit `7b6c7d9a`
- **P1/P2 found defects filed during this EPIC:** none (PR #2404 review: three P3-class script findings fixed in `39726802`; BLG-GOV-436 filed at P3)
