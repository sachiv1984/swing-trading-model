Owner: Director of Quality
Class: Planning Document (Class 4)
Status: Active
Last Updated: 2026-12-14

# QA Evidence — EPIC-06: Governance Process Fixes

**EPIC:** EPIC-06 — Governance Process Fixes · **Cycle:** 2026-12-10__release-v9.19 · **Sprint goal:** `sprint_goal.md`
**Test scenarios used:** `tests/test_check_execution_state_consistency.py`, `tests/test_check_staged_backlog_ids.py`, `tests/test_check_strategy_copy.py`
**Rules:** `claude/system/templates/qa_evidence_template.md` Part 2 (result values, AC coverage, gates, sign-off formats).

| ST Item | Spec Reference | What was built | Acceptance criteria | Result | Deviations |
|---------|----------------|----------------|---------------------|--------|------------|
| ST-38 | `execution_prompt.md` v3.99 STEP 0, ownership note | STEP 0 creates `execution_state.json` on `main` in the `[GOVERNANCE]` commit that sets `Executing`; branches cut from it. `f1eeaba6` | AC 1 single commit named: met (prompt read back). AC 2 PR from `main` passes `test_execution_state_path_file_exists`: post-merge at seal, BLG-GOV-430 | Pass | None |
| ST-39 | `execution_prompt.md` v3.100 §9.2; `check_execution_state_consistency.py` | Future-dated note or `*_utc` field fails (`*_due_utc` excepted); unbacked `:00:00` warns. `0960e6c5` | AC 1: `test_future_dated_process_note_fails_naming_the_field` (5 forms), `test_cli_fails_on_future_note_and_warns_without_failing`. AC 2: `test_unbacked_round_time_is_reported_as_a_warning`. AC 3: §9.2 names both, net −66 bytes, size budget OK | Pass | None. v9.15–v9.19 states: 0 failures, 4 warnings |
| ST-40 | `release_planning_prompt.md` v2.76 §1.4c step 1c; `roadmap_prompt.md` v9.39 STEP 8.1 | Ruling option (a) (Head of Specs Team with PMO Lead, agent-mediated, 2026-12-14): step 1c seats committed table rows. `7fd1225c` | AC 1 ruling recorded with date and roles: met. AC 2 committed P3 seated without override: post-merge at seal, BLG-GOV-433 | Pass | None |
| ST-41 | `check_staged_backlog_ids.py`; `.githooks/pre-commit`; `/backlog-add` Step 1 | Pre-commit blocks an unfiled cited ID (MISSING) and an ID used on `origin/main` or an open cycle branch (COLLISION). `c3482153` | AC 1: `test_missing_id_fails_naming_the_id_and_file`, `test_e2e_missing_reference_is_blocked`. AC 2: `test_id_filed_in_the_same_commit_passes`, `test_e2e_file_and_reference_in_one_commit_passes`. AC 3: `test_id_another_open_branch_uses_fails_naming_the_branch`, `test_e2e_id_used_on_open_branch_is_blocked_naming_it` | Pass | None. 0 misses over 480 IDs in 40 commits |
| ST-42 | `strategy-copy.yml`; `check_strategy_copy.py`; `src/constants/strategy.js` (comment) | Ruling (Head of Specs Team with Frontend Specs & UX Documentation Owner, agent-mediated, 2026-12-14): CI runs `--strict` with `::error`; 200-day MA stays out (§8.2, not §11). `d853d663` | AC dated ruling applied: `TestStrictModeInCI`; ruling in docstring and constants comment | Pass | None |

**Checks:** AC coverage ST-38 2, ST-39 3, ST-40 2, ST-41 3, ST-42 1 · Frontend testing gate N/A — ST-42's `strategy.js` edit is a comment; build exit 0, locator check clean · Testing-gap consistency none filed · Governance self-consistency `OPERATIONAL_GUIDE.md` 4.270 header, §14 self-row and Change Log agree; §14 rows match `execution_prompt.md` v3.100, `release_planning_prompt.md` v2.76, `roadmap_prompt.md` v9.39

**QA test coverage:** Scenarios run: the three files above, passing locally and in CI · Regression areas: existing state-consistency checks, pre-commit hook chain, strategy parameter parity, prompt size budget · Known deviations: None found — all stories' deviation checks completed with nothing to file

## DoQ Sign-Off

- [x] All acceptance criteria verified against canonical spec
- [x] No unresolved P0 or P1 deviations
- [x] Regression areas checked
- [x] Direct URL construction (not via api.*) exposes its URL-base variable: N/A
- [x] Strategy values checked: N/A — no stop/grace/ATR/exit/sizing logic touched (ST-42's MA ruling checked against §8.2 and §11)
- [x] Autonomous class (BLG-GOV-19): C1 all stories autonomous, no live interaction (ST-39's `gh` read checked historical data, not an AC) ✓ · C2 AC verifiable by code review and tests ✓ · C3 no `src/pages`/`src/components` change ✓ · C4 signer ✓
- Signed off by: Sprint Execution Engine (autonomous class)
- Date: 2026-12-14
- Comments: Story-level sign-offs (agent-mediated §5.3, 2026-12-14, cleared): ST-40 Head of Specs Team with PMO Lead; ST-42 Head of Specs Team with Frontend Specs & UX Documentation Owner. CI success on `f1eeaba6`, `0960e6c5`, `7fd1225c`, `c3482153` (CI Pytest 49258690733, 49259296235, 49260514433, 49260243981) and `d853d663` (all 10, incl. CI Pytest 49261460637, build 49261460700, Lighthouse 49261460688). `strategy-copy`'s first `--strict` run is on the PR.

## Merge Gate Confirmations

- **QA sign-off:** Director of Quality (the user, in session), 2026-12-14T12:06:25Z, PR #2362, accepted as reviewed (agent-mediated comment 7696233196; non-blocking points BLG-GOV-434 and two documented limits)
- **Product Owner acceptance:** Product Owner (the user, in session), 2026-12-14T12:06:25Z, PR #2362, incl. comment 1 (ST-41 scans `origin/main` and the active cycle's branches only); post-merge ACs tracked by BLG-GOV-430 and BLG-GOV-433
- **Merge:** PR #2362 by the user (holder of both roles), 2026-12-14T12:15:09Z, merge commit `5766d0d1`
- **P1/P2 found defects filed during this EPIC:** none (BLG-GOV-434 is P3)
