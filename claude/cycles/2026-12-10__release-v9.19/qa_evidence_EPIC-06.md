Owner: Director of Quality
Class: Planning Document (Class 4)
Status: Active
Last Updated: 2026-12-14

# QA Evidence — EPIC-06: Governance Process Fixes

**EPIC:** EPIC-06 — Governance Process Fixes
**Cycle:** 2026-12-10__release-v9.19
**Sprint goal:** Ship Site Structure & Usability Phase 4 stages 3–4 (one product name with an in-app "How this works" view and data note, plain-language copy and an error-message standard, WCAG 2.2 AA fixes and checks, a route-split bundle within the performance budget, and a price/FX split of US trade P&L), and fix the v9.18 debrief, chat and trade-data defects so AI output and trade history are correct.
**Test scenarios used:** `tests/test_check_execution_state_consistency.py`, `tests/test_check_staged_backlog_ids.py`, `tests/test_check_strategy_copy.py`

| ST Item | Spec Reference | What was built | Acceptance criteria | Result | Deviations |
|---------|----------------|----------------|---------------------|--------|------------|
| ST-38 | `execution_prompt.md` v3.99 STEP 0, "execution_state.json Ownership" note | STEP 0 creates `execution_state.json` on `main` and commits it in the same `[GOVERNANCE]` commit that sets `Executing`; STEP 2 cuts every EPIC branch from that commit; the ownership note says every branch starts from main's copy. Commit `f1eeaba6`. | AC 1 STEP 0 names the single commit: met (prompt text, read back). AC 2 a PR from `main` before the first EPIC merges passes `test_execution_state_path_file_exists`: `post-merge` at seal (next sprint start, v9.20), tracked by BLG-GOV-430. | Pass | None. Post-merge AC 2 recorded as planned (BLG-GOV-430). |
| ST-39 | `execution_prompt.md` v3.100 §9.2; `scripts/check_execution_state_consistency.py` | A `process_notes` entry or `*_utc` field (deadline `*_due_utc` excepted) later than the script's clock read fails, naming the field; a `:00:00` time of day matching no git commit time is reported as `WARN` (exit code unchanged). §9.2 names both checks. Commit `0960e6c5`. | AC 1 future-dated note exits non-zero naming the field: `test_future_dated_process_note_fails_naming_the_field` (5 forms), `test_cli_fails_on_future_note_and_warns_without_failing`. AC 2 unbacked `:00:00` reported: `test_unbacked_round_time_is_reported_as_a_warning`; backed time not reported. AC 3 §9.2 names both checks, no baseline raised: net −66 bytes, `check_prompt_size_budget.py` OK. | Pass | None. Real states v9.15–v9.19: 0 failures, 4 warnings; v9.17 notes 28–29 confirmed estimates. |
| ST-40 | `release_planning_prompt.md` v2.76 §1.4c step 1c; `roadmap_prompt.md` v9.39 STEP 8.1 option (a) | Ruling option (a) (Head of Specs Team with the PMO Lead, agent-mediated, 2026-12-14). Step 1c seats each ready item, any priority, that this release's version-labelled §3 section lists as committed; step 0's hold applies; prose-only mentions are flagged; STEP 8.1 defines the committed-item table. Commit `7fd1225c`. | AC 1 option recorded with date and deciding roles: met (step 1c text, both changelogs, `sign_off_record`). AC 2 a committed P3 item is seated at the next `plan release` without an override: `post-merge` at seal, tracked by BLG-GOV-433. Worked example: v9.18's `BLG-QA-260` table row would be seated by step 1c. | Pass | None. Post-merge AC 2 recorded as planned (BLG-GOV-433). |
| ST-41 | `scripts/check_staged_backlog_ids.py`; `.githooks/pre-commit`; `.claude/skills/backlog-add/SKILL.md` Step 1 | Pre-commit check on the index: an ID cited in an added line with no heading in the staged backlog or archive is blocked (MISSING); a newly filed ID used under another title on `origin/main` or an open `origin/exec/<active_cycle>/*` branch is blocked, naming the branch (COLLISION). `/backlog-add` Step 1 scans those branches. Commit `c3482153`. | AC 1 unfiled reference blocked naming the ID: `test_missing_id_fails_naming_the_id_and_file`, `test_e2e_missing_reference_is_blocked`. AC 2 file and reference in one commit passes: `test_id_filed_in_the_same_commit_passes`, `test_e2e_file_and_reference_in_one_commit_passes`. AC 3 ID used on another open branch blocked naming it: `test_id_another_open_branch_uses_fails_naming_the_branch`, `test_e2e_id_used_on_open_branch_is_blocked_naming_it`. | Pass | None. Quiet on history: 0 misses over 480 ID references in 40 `origin/main` commits. |
| ST-42 | `.github/workflows/strategy-copy.yml`; `scripts/check_strategy_copy.py`; `src/constants/strategy.js` (comment) | Ruling (Head of Specs Team with the Frontend Specifications & UX Documentation Owner, agent-mediated, 2026-12-14): (a) CI runs the lint `--strict`, `::error` annotations; (b) the 200-day MA stays out of the constants module and lint (§8.2 definition, not §11), reason recorded in both. Commit `d853d663`. | AC dated ruling on (a) and (b), applied: met — `TestStrictModeInCI` (workflow runs `--strict`; a finding exits 1 with `::error`; report mode exits 0 with `::warning`); docstring and constants comment carry the ruling. | Pass | None. |

**AC coverage:** every AC in `stage4_backlog_slice.md#ST-38..ST-42` appears in a row above (ST-38 2, ST-39 3, ST-40 2, ST-41 3, ST-42 1).

**Frontend testing gate (CLAUDE.md §2):** no story has a frontend-visible change. ST-42's `src/constants/strategy.js` edit is a comment only; `CI=false npm run build` exited 0 and `check_e2e_locator_collisions.py` found nothing.

**Same-EPIC testing-gap consistency check:** no story in this EPIC filed a testing-gap item.

**Strategy values checked:** N/A — no stop/grace/ATR/exit/sizing logic touched. ST-42 changes how the strategy-copy lint's existing findings are reported, not the values it checks; its 200-day MA ruling was checked against `strategy_rules.md` §8.2 and §11.

**Governance self-consistency (§3.2.A, LL-v8.5-P3-01):** `OPERATIONAL_GUIDE.md` 4.270 — header, §14 self-row and Change Log top row agree; §14 rows: `execution_prompt.md` v3.100, `release_planning_prompt.md` v2.76, `roadmap_prompt.md` v9.39, matching each file's header.

**QA test coverage:**
- Scenarios run: the three test files above (35 + 15 + strategy-copy and parity suites, all passing locally); CI on every story commit (see Comments).
- Regression areas checked: `check_execution_state_consistency.py` existing equality checks (unchanged tests pass); pre-commit hook chain (ran on every EPIC-06 commit after ST-41); strategy parameter parity (`tests/test_strategy_parameter_parity.py`); prompt size budget.
- Known deviations: None found — all stories' deviation checks completed with nothing to file.

## DoQ Sign-Off

**Autonomous class eligibility check (BLG-GOV-19):**
- [x] Criterion 1: All stories in this EPIC have `delegation_class: autonomous` — ✓. Verification used no live system interaction: every AC was verified by unit and end-to-end tests on local fixtures or by reading prompt text. ST-39's `gh` read of two v9.17 PR comment times checked the quality of historical data, not an AC.
- [x] Criterion 2: All AC verifiable by code review and tests alone — no observable UI behaviour, no staging run — ✓ (two ACs are `post-merge` at seal, tracked by BLG-GOV-430 and BLG-GOV-433).
- [x] Criterion 3: No frontend-visible change — no file under `src/pages/` or `src/components/` created or modified — ✓
- [x] Criterion 4: Engine signer field populated as "Sprint Execution Engine (autonomous class)" — ✓
- [x] **Strategy values checked:** N/A — no stop/grace/ATR/exit/sizing logic touched.

- Signed off by: Sprint Execution Engine (autonomous class)
- Date: 2026-12-14
- Comments: Autonomous class sign-off — all four qualifying criteria met. Story-level authority sign-offs (agent-mediated per §5.3, 2026-12-14, cleared): ST-40 Head of Specs Team with the PMO Lead; ST-42 Head of Specs Team with the Frontend Specifications & UX Documentation Owner. CI: every workflow on `f1eeaba6`, `0960e6c5`, `7fd1225c` and `c3482153` concluded success (CI Pytest runs 49258690733, 49259296235, 49260514433, 49260243981); `d853d663`: all 10 workflows success, including CI Pytest 49261460637, Frontend Production Build 49261460700 and Lighthouse CI 49261460688. The `strategy-copy` job runs only on a PR or a push to `main`, so its first `--strict` run is on the EPIC-06 PR.

## Merge Gate Confirmations

- **QA sign-off:** Director of Quality (the user, in session), 2026-12-14T12:06:25Z, PR #2362. Accepted as reviewed (agent-mediated review comment 7696233196: ⚠️ Approved with Comments; the non-blocking points are BLG-GOV-434, filed, and two documented limits of `check_staged_backlog_ids.py`).
- **Product Owner acceptance:** Product Owner (the user, in session), 2026-12-14T12:06:25Z, PR #2362. Accepted as reviewed, including the review's comment 1: ST-41's duplicate-ID scan reads `origin/main` and the active cycle's open `exec/` branches, not every `origin/exec/**` branch. The two `post-merge` ACs stay tracked by BLG-GOV-430 (ST-38 AC 2) and BLG-GOV-433 (ST-40 AC 2).
- **Merge:** PR #2362 merged by the user (holder of the Director of Quality and Product Owner roles), 2026-12-14T12:15:09Z, merge commit `5766d0d1`.

**P1/P2 found defects filed during this EPIC (LL-v9.16-P3-05):** none. The one item filed, BLG-GOV-434, is P3.
