Owner: Director of Quality
Class: Planning Document (Class 4)
Status: Active
Last Updated: 2026-12-29

# QA Evidence — EPIC-04: CI Capacity and Speed

**EPIC:** EPIC-04 — CI Capacity and Speed · **Cycle:** 2026-12-29__release-v9.22 · **Sprint goal:** `sprint_goal.md`
**Test scenarios used:** `tests/test_ci_code_changes.py`, `tests/test_pytest_parts.py`, `tests/test_generate_backend_coverage_report.py`, `tests/test_requirements_resolve_pinned_python.py`, `tests/test_rebase_onto_origin.py`, `tests/test_check_repo_visibility.py`, `tests/test_ci_usage_report.py`, `tests/test_review_ci_check_timings.py`
**Rules:** `claude/system/templates/qa_evidence_template.md` Part 2 (result values, AC coverage, gates, sign-off formats).

| ST Item | Spec Reference | What was built | Acceptance criteria | Result | Deviations |
|---------|----------------|----------------|---------------------|--------|------------|
| ST-57 | `docs/ops/scheduled_workflows_inventory.md` "If the repository becomes private" | Daily visibility alert, forecast, 7-day test artifacts, fewer duplicate runs. `0ee836e4c` | AC 1: the forecast (about 18,700 billed minutes a month, about 890 MB) and its calculation are recorded; it fits while the repository is public, the Product Owner's decision, and not the free private plan. AC 2 (as corrected at planning): `tests/test_check_repo_visibility.py`; forecast recorded; first live run after the merge passed (dispatched, 52619942587); the first scheduled run is post-merge (BLG-OPS-245). AC 3: the five required checks read back from GitHub on 2026-12-29. AC 4 (public now): the inventory, `arc2_compute_cost_review.md` and the usage report script state the actual visibility and the private case (`tests/test_ci_usage_report.py`) | Pass | None |
| ST-58 | `docs/ops/ci_pipeline_baseline.md` §13 | Phase B in three parts and one final job. `0ee836e4c` | AC 1: collected lists compared, single run 6,305 and three parts 6,305, identical (counted by the reviewer at `135354875`); `tests/test_pytest_parts.py` keeps every file in exactly one part. AC 2: whole workflow 231s, 207s and 209s on three branch pushes; the first green pull-request run, 52613595859, took 213s with the coverage job, and two more are to be recorded (BLG-OPS-250) (before: 308s, 348s, 386s), §13. AC 3: a deliberate failure in part 2 failed the final check (run 52607357422, branch since deleted); blocking the merge needs the check to be required, post-merge (BLG-OPS-250). AC 4: the final job passes when nothing had to run (`test_phase_b_passes_only_when_its_parts_did_or_had_nothing_to_run`); the first docs-only pull request is post-merge (BLG-OPS-250) | Pass | None |
| ST-59 | `docs/ops/ci_pipeline_baseline.md` §13 | The parts measure coverage; `main` stores it, pull requests compare. `0ee836e4c` | AC 1: no second suite run remains (`backend-coverage-report.yml` deleted); the change against `main` first shows after a `main` run has stored a figure, post-merge (BLG-OPS-248). AC 2: the workflow's `concurrency` group is per pull request, `cancel-in-progress`; a newer push to #2639 cancelled run 52611630702. AC 3: `test_report_without_base_shows_not_available`; seen live on #2639, a head-only comment (73.4%) from run 52613595859 | Pass | None |
| ST-60 | `docs/specs/frontend/performance_budget.md` v2.3 §4.1 | Lighthouse skips a pull request that cannot change the app. `0ee836e4c` | AC 1: `test_only_changes_that_cannot_affect_the_app_skip_lighthouse` (8 cases), short, empty and failed lists run it; the skip on a real pull request is post-merge (BLG-OPS-249). AC 2: Director of Quality agreement (the user, in session), 2026-12-29, in §4.1 and `sign_off_record` | Pass | None |
| ST-61 | N/A — CI tooling | The requirements check reports on every pull request. `dc7f5385f`, `53c239d61` | AC 1: post-merge, once the owner makes the check required (BLG-OPS-230). AC 2: `test_a_pull_request_resolves_only_when_it_could_change_the_answer`; no path filter remains; a passing check once required is post-merge (BLG-OPS-230). First live run: 52611746107 on #2639 resolved both files and passed | Pass | None |
| ST-62 | `docs/ops/ci_pipeline_baseline.md` §11 | The changed-files logic is a script. `0ee836e4c` | AC 1: `tests/test_ci_code_changes.py` covers pull request, push, new branch, file limits and API failure, each failure giving `code=true`. AC 2: live runs, PR 2518 `true`, docs-only PR 2144 `false`, exec push `true` (52607252676); the wiring tests pass; push runs on `main` are post-merge (BLG-QA-252) | Pass | None |
| ST-63 | N/A — test tooling | Backend document readers are found by a scan. `0ee836e4c` | AC 1: `test_a_test_that_reaches_a_document_through_the_backend_is_selected`. AC 2: `test_every_backend_mention_of_a_document_folder_belongs_to_a_reader` | Pass | None |
| ST-64 | N/A — CI tooling | Rebase with autostash and one message per cause; `build/404.html` untracked. `4a2d2673d`, `62f734fcc` | AC 1: run 52607355467 pushed a baseline with `build/404.html` modified, on a throwaway `exec/` branch since deleted. AC 2: `test_a_conflict_is_reported_as_one_and_undone` | Pass | None |
| ST-65 | `post_ship_closure.md` v2.60 STEP 12.9; `docs/ops/ci_pipeline_baseline.md` §8.2 | Closure review of every check's time and value. `46340bb5b` | AC 1: post-merge, at this release's closure (BLG-GOV-447). AC 2: `test_a_sustained_overrun_is_named`, `test_one_slow_run_is_not_sustained`. AC 3: `test_unread_timings_or_a_missing_limit_are_never_a_pass` | Pass | None |

**Notes for the reviewer**

- **Can only be seen on a pull request or on `main`:** the coverage comment, the cancelled run, the four workflows leaving a push to the pull request's run, and the first visibility check. Trackers for every post-merge AC: BLG-OPS-245 (ST-57), BLG-OPS-250 (ST-58), BLG-OPS-248 (ST-59), BLG-OPS-249 (ST-60), BLG-OPS-230 (ST-61), BLG-QA-252 (ST-62), BLG-GOV-447 (ST-65).
- **Pytest runs on both the push and the pull request.** A newer push can cancel the pull request's run, and each story needs a finished result for its own commit. The code review found this.
- **Found by the sign-off review and fixed before the pull request:** ST-61 asked for the exact pin, Python 3.11.0, which has no build for the current runner image, so the check would have failed whenever it had to resolve. It now uses 3.11, as before, and a test keeps it that way.
- **First pull-request run of Phase B failed (52611746274)** on `tests/test_epic_pr_review_hook.py`, a test added to `main` outside this EPIC that used a local folder path. Fixed on `main` in `ea80d544c`.
- **Reviews on #2639 (`dca9e8759`):** Director of Quality and Product Owner agents, both Approved with Comments. Their findings on this EPIC's code are fixed: the closure review names workflows it could not judge, the coverage comment only updates its own, and the 1-day artifacts are in the usage report's warning.
- **Billing page:** read by the owner on 2026-12-29 (DEL-20261229-01); figures in `scheduled_workflows_inventory.md`.
- **Old artifacts are left to expire,** by the owner's choice.
- **BLG-QA-256 is also fixed** (`0ee836e4c`): the test passes alone, in the subset the item names (1,207 passed), in its part and in CI. The item was not filed this cycle, so it has no banner; close it at backlog reconciliation.
- **The throwaway branch's Playwright failure** (run 52607357440) is the baseline image deleted for the ST-64 proof.

**Checks:** AC coverage: all nine stories, every AC named in its row · Frontend testing gate: N/A, no visible change · Testing-gap consistency: none filed · Governance self-consistency: `OPERATIONAL_GUIDE.md` 4.293 in the header, the §14 self-row and the Change Log

**QA test coverage:** Scenarios run: full suite, CI run 52610845191 (6,306 tests, final code) and the files above · Regression areas: all CI workflows, Phase B, Lighthouse, post-ship closure · Known deviations: none found

## DoQ Sign-Off

- [x] All acceptance criteria verified against canonical spec
- [x] No unresolved P0 or P1 deviations
- [x] Regression areas checked
- [x] Direct URL construction (not via api.*) exposes its URL-base variable: N/A
- [x] Strategy values checked: N/A — no stop, grace, ATR, exit or sizing logic touched
- Signed off by: Sprint Execution Engine (agent-mediated, Director of Quality role — §5.3)
- Date: 2026-12-29
- Comments: Approved at `53c239d61` after one blocked round: the ST-61 Python version defect is fixed, and CI Pytest run 52610845191 passed all 6,306 tests. Post-merge ACs are tracked by BLG-OPS-245 (ST-57), BLG-OPS-250 (ST-58), BLG-OPS-248 (ST-59), BLG-OPS-249 (ST-60), BLG-OPS-230 (ST-61), BLG-QA-252 (ST-62) and BLG-GOV-447 (ST-65). Before merge, record from this PR a green requirements-check run (ST-61), and a cancelled superseded run and the coverage comment (ST-59).

## Post-Merge Checks

Read from GitHub on 2026-12-31 by the Sprint Execution Engine, at sprint close.

- **ST-57 AC 2: met.** The first scheduled visibility check on `main` ran on 2026-12-30 (run 52756573561) and reported the repository as public (BLG-OPS-245).
- **ST-58 AC 2: met.** Phase B took under 300s in 19 of the 20 completed pull-request runs since 2026-12-29 21:11 UTC, including many in a row (178s to 266s; the exception took 326s, run 52640339445). The whole workflow, with waiting for a runner, took over 300s in 7 of those 20 runs (304s to 397s).
- **ST-58 AC 3: met.** The final Phase B check is required on `main` (read back today), and a failing part fails it (run 52607357422).
- **ST-58 AC 4: open.** No docs-only pull request has been opened since the change (BLG-OPS-250).
- **ST-59 AC 1: met.** The comments on #2640, #2642, #2645 and #2646 show the change against a stored `main` figure, from one suite run (BLG-OPS-248).
- **ST-60 AC 1: open.** Every pull request since the change also touched files outside the list, so all ran Lighthouse (BLG-OPS-249).
- **ST-61 AC 1 and AC 2: met.** The check is required on `main` (read back today). #2646 changed no requirements file and got a passing check (run 52818599686). As with every required check, an administrator can still override it (BLG-OPS-230).
- **ST-62 AC 2: met.** On `main`, the push of merge `ffe9e1fa7` ran all three Phase B parts (run 52927153986), and the records-only push `f97c16aa0` skipped them (run 52927316994) (BLG-QA-252).
- **ST-65 AC 1: open.** Due at this release's post-ship closure (BLG-GOV-447).

## Merge Gate Confirmations

- **QA sign-off:** Director of Quality (the user, human), given in session 2026-12-29 for PR #2639 at head `1b6b1fd30`; recorded at 21:39 UTC in PR comment 8200728643
- **Product Owner acceptance:** Product Owner (the user, human), given in the same answer and recorded in the same comment
- **Merge:** PR #2639, sachiv1984 (the user), 2026-12-29T21:40:40Z, merge commit `c4ae187f8`
- **P1/P2 found defects filed during this EPIC:** none
