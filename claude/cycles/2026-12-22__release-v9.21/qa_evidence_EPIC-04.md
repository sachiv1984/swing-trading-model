Owner: Director of Quality
Class: Planning Document (Class 4)
Status: Active
Last Updated: 2026-12-24

# QA Evidence — EPIC-04: AI Output Correctness

**EPIC:** EPIC-04 — AI Output Correctness · **Cycle:** 2026-12-22__release-v9.21 · **Sprint goal:** `sprint_goal.md`
**Test scenarios used:** the EPIC's `test_scenarios` list in `execution_state.json`
**Rules:** `claude/system/templates/qa_evidence_template.md` Part 2 (result values, AC coverage, gates, sign-off formats). ACs are read with `stage4_backlog_slice_addendum.md`.

| ST Item | Spec Reference | What was built | Acceptance criteria | Result | Deviations |
|---------|----------------|----------------|---------------------|--------|------------|
| ST-31 | `strategy_rules.md` §13.2 | Dated ruling lines; BLG-AI-43 subsumes BLG-AI-32, 33, 34 and 40. `cf589d62d` | All 13 listed items carry a ruling line in `backlog.md`; BLG-AI-43 names the four, and each names its covering test (DEL-20261223-06) | Pass | None |
| ST-32 | `trade_endpoints.md` v2.13.0 | Prompt v1.4: no note dates, note numbers as written, no new differences. `174026a7f` | Prompt test, version bump, spec and golden hash: `TestPromptV14`, `tests/test_ai_prompt_template_golden_fixtures.py`. Digit check unchanged: existing cases pass. AC 2 (12 production runs) is post-merge | Pass with notes | None |
| ST-33 | `trade_endpoints.md` v2.13.0 | A note's price move is never the trade's result (prompt v1.4). `174026a7f` | AC 3: existing number-check cases pass. AC 1 and AC 2 (production re-run) are post-merge | Pass with notes | None |
| ST-34 | `trade_endpoints.md` v2.13.0 | Number words are checked; no stop history in the prompt. `174026a7f` | `TestNumberWords`: "six days earlier" fails with no source value 6 and passes with one; `TestPromptV14`. AC 3 is post-merge | Pass with notes | None |
| ST-35 | `trade_endpoints.md` v2.13.0; §13.2 | Stop-blame check, and how far below the stop the exit was sold. `174026a7f` | Ruling DEL-20261223-08 came first. `TestStopBlame`: the STX sentence regenerates once, then is omitted. `test_stop_gap_pct`, `test_gap_below_the_stop_reaches_the_prompt` | Pass | None |
| ST-39 | `ai_s13_boundary_test_suite.md` v1.8 §Shared sentence set | One labelled set for all five §13.2 features and the audit script; debrief and narrative gain the check. `492ea6984` | `tests/test_ai_output_sentences.py`: every check runs in CI; every wrong result is an exception naming BLG-AI-43; how to add a phrasing is in the suite and the test docstring | Pass | None |
| ST-40 | `ai_endpoints.md` v1.46; `dashboard.md` v4.18 | Ruled withheld copy; EXIT reasons. `492ea6984` | Ruling DEL-20261223-09. `test_withheld_strings_are_the_ruled_ones`, `test_withheld_action_reason` (13 cases). Card and widget: SC-AAN-02, SC-AAN-03b, both themes | Pass | None |
| ST-41 | `ai_endpoints.md` v1.46; suite v1.8 | Rule-cited wording stays withheld. `492ea6984` | Ruling DEL-20261223-07. The four sentences fail every check in the shared set and are in B-DB-06 and B-CH-07; existing tests keep results | Pass | None |
| ST-43 | §13.2; §13.5 ST-06 row | `docs/ops/ai_output_boundary_sample_audit_20261223.md`. `99268d06a` | 8 of 10 outputs reviewed, all debriefs, each against the §13 clauses; the new finding is BLG-AI-49. The seal makes the 10-output AC post-merge when fewer than 10 exist | Pass with notes | None |

**Returned to the backlog (2026-12-23, scope reduction under RISK-05):** ST-36, ST-37, ST-38, ST-42.

## Notes for the reviewer

- **Not covered by any real AI output:** prompt v1.4 has not been run against the model. The post-merge re-runs are its first live test.
- **Added at the user's direction (DEL-20261223-11), outside the sealed stories:** BLG-AI-48 (journal summary passes "should not be moved"), BLG-AI-49 (a manual exit's position against the stop), BLG-BE-252 (the briefing counts the entry day as grace, §6.2).
- **More debrief sentences may be omitted.** Three checks were added. Of the 8 stored production sentences, only the STX one fails the two §13.2 checks; number words also reject output 4 ("six days earlier"), as ST-34 intends.
- **Code reviews:** medium (9 findings) and low (2 findings), all fixed before the commits.
- **Independent reviews after the PR opened (2026-12-23):** one agent for the Director of Quality role and one for the Product Owner role, neither of which wrote the work; both reviewed `3013dcfc3` and returned Approved with Comments, with no failed criterion. Fixed since: a manual exit on days 0–9 is no longer described as at or below an enforced stop (§6.3); the journal summary again withholds most summaries with another change word beside a negated change, so BLG-AI-48 helps only the simplest ones; a change word inside a "not" or "whether" phrase can still pass (BLG-AI-43); the stop-blame check passes the reviewed sentences that name another cause; real trade prices removed from the audit document. The Director of Quality agent re-checked the fixes at `78032a932` and found one P2 (a sentence saying the stop let the price "keep falling" passed) and four smaller points. The P2, two of the P3s and the Nit are fixed in `41357557f`, which it approved with comments at `8170b515e` (no P1 or P2; two journal and two stop-blame wordings that still pass are exceptions under BLG-AI-43 in the shared set); the last P3 is the BLG-AI-48 limit above, kept because it errs toward withholding. Left as it is: number words that count things ("sold in two parts") still fail, since the check fails closed by ruling; the live re-test (BLG-AI-45) will show how often a sentence is omitted.
- **CI after the PR opened:** Playwright run 51404511584 failed on `a9f048f4c` (SC-POR-02 read a tooltip that was still closing). `3013dcfc3` makes the test read only the open tooltip; all 68 checks passed on it. The checks on the merged head are recorded under Merge Gate Confirmations.
- **First-time-right pass A** was recorded before the code for ST-32 to ST-35, and after the build for ST-39 to ST-41.
- **Local run:** 5,448 passed and 2 failed before the review fixes, then 997 passed on the affected files after them. The 2 failures (`tests/test_backend_import_path_isolation.py`) come from a leftover git-ignored `backend/mutants/` folder; both pass in a copy without it. CI Pytest Suite 51402119204 passed on `99268d06a`, with both tests in it.

**Checks:** AC coverage: all 9 stories, every AC named in its row · Frontend testing gate: no `src/` change; the new note text is covered by SC-AAN-02 and SC-AAN-03b, run locally against a production build on 2026-12-23 · Testing-gap consistency: none filed · Governance self-consistency: N/A (no `claude/system/` file changed) · AI evidence: debrief prompt v1.3 → v1.4, golden hash updated; other prompts unchanged

**QA test coverage:** Scenarios run: every path in `test_scenarios` · Regression areas: debrief, journal summary, daily briefing, chat, monthly narrative · Known deviations: none found

## DoQ Sign-Off

- [x] All acceptance criteria verified against canonical spec
- [x] No unresolved P0 or P1 deviations
- [x] Regression areas checked
- [x] Direct URL construction (not via api.*) exposes its URL-base variable: N/A
- [x] Strategy values checked: ST-40 and BLG-BE-252 — §6.2 grace (days 0–9), §8 exit conditions; no value changed
- Signed off by: Sprint Execution Engine (agent-mediated, Director of Quality role — §5.3)
- Date: 2026-12-23
- Comments: First approved by the engine that built the work; a separate agent-mediated Director of Quality review then approved it with comments (2026-12-23, Notes above). Post-merge ACs: BLG-AI-44 (ST-32), BLG-AI-41 (ST-33), BLG-AI-45 (ST-34), BLG-GOV-399 (ST-43)

## Merge Gate Confirmations

- **QA sign-off and Product Owner acceptance:** confirmed by merge — sachiv1984 (the user, holding both roles), 2026-12-24T08:01:13Z, merge commit `4d5adbd00`. No separate written confirmation was given. The user had been asked for both in session, with the open points listed: prompt v1.4 not yet run on the real model, wordings that still pass (BLG-AI-43), and which commits each review agent had seen. The agent-mediated reviews are PR comment 8012419034 (both Approved with Comments); the Product Owner agent saw `3013dcfc3`, before the fixes, and neither agent saw `32a3dac0c` (documents and test data only).
- **Merge:** PR #2507, sachiv1984, 2026-12-24T08:01:13Z, merge commit `4d5adbd00`; all 57 checks passed on the head, `32a3dac0c`.
- **P1/P2 found defects filed during this EPIC:** BLG-BE-252 (P2), fixed in this EPIC

## Post-Merge Checks

- **Debrief re-run (2026-12-24, production, prompt v1.4, two runs of six trades by the user):** 11 of 12 runs show a sentence and all 11 pass §13.2, the prescriptive scan and the stop-blame check. ST-32 AC 2 and ST-33 AC 1 and AC 2: met (BLG-AI-44, BLG-AI-41 complete). ST-34 AC 3: **not met**: one DELL sentence describes how the stop moved, accepted by the user as AI Compliance & Governance Officer on 2026-12-24, and BLG-AI-45 closed. Record: `docs/ops/debrief_numeric_check_failures_20261215.md` §v1.4 Production Re-run.
- **Output sampling (2026-12-24):** the user reports that sampling was switched on for the production API, which was then built from `25ba34882` (it contains the merge). Six samples were read: with the 8 debriefs reviewed before, 14 outputs, none failing a §13 clause it was not already recorded against. ST-43's AC: met (BLG-GOV-399 complete; `docs/ops/ai_output_boundary_sample_audit_20261223.md`).
- **P1/P2 defects filed by these checks:** BLG-AI-50 (P2): the §13.2 check passed direct advice ("You should lower your stop."), as it did before this EPIC. Fixed in hotfix PR #2510 (merge `2bd78e516`, 2026-12-24T09:05:07Z), with QA sign-off and Product Owner acceptance given by the user in session.
