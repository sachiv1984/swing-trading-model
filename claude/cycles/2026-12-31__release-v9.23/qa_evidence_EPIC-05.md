Owner: Director of Quality
Class: Planning Document (Class 4)
Status: Active
Last Updated: 2027-01-01

# QA Evidence — EPIC-05: AI Output, Security and Operations

**EPIC:** EPIC-05 — AI Output, Security and Operations · **Cycle:** 2026-12-31__release-v9.23 · **Sprint goal:** `sprint_goal.md`
**Test scenarios used:** `tests/test_ai_output_sentences.py`, `tests/test_trading_change_corpus.py`, `tests/test_plan_draft_check.py`, `tests/test_ai_stop_recalculation_time.py`, `tests/test_ai_stop_time_check.py`, `tests/test_credential_register.py`, `tests/test_playwright_shards.py`, `tests/test_ci_code_changes.py`, `tests/test_pytest_parts.py`, `tests/test_api_warm_up.py`, `tests/test_market_data_volume_check.py`, `tests/test_workforce_checks.py`
**Rules:** `claude/system/templates/qa_evidence_template.md` Part 2 (result values, AC coverage, gates, sign-off formats).

| ST Item | Spec Reference | What was built | Acceptance criteria | Result | Deviations |
|---------|----------------|----------------|---------------------|--------|------------|
| ST-71 | `docs/governance/ai_output_review.md` | 23 production outputs of six AI features read and graded; 14 suitable, 9 unsuitable. `docs/ops/ai_output_review_v9.22.md` | AC 1: all 11 Register rows of v9.20 to v9.22 are Done. AC 2: each section names its outputs, prompt version and §13 review. AC 3: BLG-BE-265, BLG-AI-59, BLG-BE-266, BLG-AI-60, BLG-AI-61 cover all nine. Signed off by the AI Compliance & Governance Officer (the user), 2027-01-01 | Pass with notes | None. Monthly narrative: 2 outputs, one per tax year with closed trades |
| ST-72 | `docs/specs/api_contracts/ai_endpoints.md` v1.55, `POST /ai/daily-briefing` check 4 | The trading-change check catches plain advice. `92e4cdb27`, `c6d902b12`, `686d65b8a` | AC 1: ruling `DEL-20270101-01` committed in `222c3503a`, before the code. AC 2: `test_sentence_gets_its_expected_result` runs every ruled sentence and variant through all five checks. AC 3: `tests/test_trading_change_corpus.py` is unchanged and passes, and no label on main in `ai_output_sentences.json` changed. "Should be lower than your entry" is withheld, as on main; the ruling covers only "higher" | Pass | None |
| ST-73 | `docs/specs/api_contracts/ai_thesis_generation.md` v2.7.0, Draft check | The plan draft check fails the wording staging drafts still had. `92e4cdb27`; after merge `e89fb0c24`, `a5b6274e2`, `b9f0fe011` (PR #2770) | AC 1: `test_the_six_sentences_ruled_on_2026_12_31`. AC 2: `test_wording` (both original sentences fail, both plain ones pass). AC 3: met after merge, staging run 53221373258, second attempt; see After-Merge Results (BLG-AI-53) | Pass | None |
| ST-74 | `docs/specs/api_contracts/ai_endpoints.md` v1.56; `docs/specs/frontend/pages/positions.md` | A stop in grace is said to be held by rule. `92e4cdb27`, `c6d902b12`, `686d65b8a` | AC 1: ruling `DEL-20270101-02` committed in `222c3503a`, before the code. AC 2: `test_both_contexts_and_the_note_by_day`, UK and US, days 1, 3, 10 and 11. AC 3: the same test, and `test_which_answers_say_the_stop_is_held`. AC 4: met after merge, staging briefing in run 53218040348 (BLG-AI-56) | Pass | None |
| ST-75 | `docs/ops/alpaca_key_rotation_policy.md` v1.2 | Main Alpaca key rotated; paper key pair and edge secret added to the key documents; a test for unlisted keys. `3c28acdc9`, `ab004bf13` | AC 1: rotated 2027-01-01, next due 2028-01-01, in the five interval documents and `api_key_rotation_policy.md`. After the old key was revoked, prices loaded on Research (from Yahoo) and two Alpaca news calls succeeded with the new key (`api_call_log`, 22:23:39 and 22:24:00 UTC). AC 2: register entry 9, not set on production or staging, as told by the owner. AC 3: both audit rows are done. AC 4: `tests/test_credential_register.py` failed with an unlisted `POLYGON_API_KEY` added to the backend | Pass with notes | None. No Alpaca price call had been logged with the new key when this was written |
| ST-76 | `docs/ops/ci_pipeline_baseline.md` §12 | A Playwright shard stops after 10 failed tests. `c79ea2976` | AC 1: run 53201035352, on a throwaway branch whose every page failed, took 6 min 46 s and failed. AC 2: all 8 shard logs say "This shard stopped early after 10 failed tests". AC 3: 2,028 tests before (run 53197493122) and after (run 53201004884) | Pass | None |
| ST-77 | `docs/ops/ci_pipeline_baseline.md` §13, §14 | Backend test parts rebalanced; Playwright runs once per commit. `c79ea2976`, `f245f1d88` | AC 1: post-merge, 10 pull-request runs (BLG-OPS-255). AC 2: run 53202572993, attempts 1 to 3: slowest part's test step 8%, 26% and 21.5% above the mean (161, 173 and 177 s). AC 3: 7,958 tests before the new split (run 53201932549), 7,960 after, 2 of them new | Pass_with_deviation | AC 2 not met as written: two of three runs are over 20%. The owner was first told one of three, from summed test times, and confirmed the ruling on the corrected figures on 2027-01-01 (DEL-20270101-05). A different part was slowest each time, so the cause is runner speed. Ruling: the Infrastructure & Operations Owner (the user), 2027-01-01, accepts the balance corrected for runner speed. Tracker: BLG-OPS-255 |
| ST-78 | `docs/ops/render_free_plan_decision_2026-12-22.md` v1.1 | A 429 while a check wakes the API is tried again. `521a338ae` | AC 1: with the old workflow name put back, `test_no_workflow_waits_for_one_that_does_not_exist` failed; it passes on the present name. AC 2: the 429 tests in `tests/test_api_warm_up.py` and `tests/test_market_data_volume_check.py`. AC 3: met after merge, run 53216207118, started by the staging deploy of `166ca3d01` (BLG-OPS-254) | Pass | None |

## AI evidence

- **ST-72:** prompts unchanged. Sample (illustrative): "Your stop should be higher." fails the §13.2 check; "the rules tighten the stop" passes. Every sentence also runs through `scan_prescriptive`.
- **ST-73:** prompt unchanged (`v3.3`). Sample (illustrative): "to execute the breakout trade at the designated level" fails the draft check; "Entry is planned at $250.0" passes.
- **ST-74:** `BRIEFING_PROMPT_VERSION` and `CHAT_PROMPT_VERSION` v1.6 to v1.7. Sample (the app's own note): "CSCO's stop is its initial stop, held during the grace period (Day 3 of 10)." passes `scan_prescriptive` and `scan_prediction`.
- **ST-71:** v9.22 as live, no prompt change. Its four drafts that passed and one that failed also pass ST-73's new check; the gap is BLG-AI-61.

**Checks:** AC coverage: all eight stories, every AC named in its row · Frontend testing gate: N/A, no file under `src/` changed; ST-74's text is written by the backend and wording-only (FI-P3-02) · Testing-gap consistency: none filed · Governance self-consistency: no governance prompt changed · AI evidence: above

**QA test coverage:** Scenarios run: full suite, CI run 53212229326 at `86abccd92` (8,337 backend tests passed in three parts), which holds the last code and test change, `686d65b8a`; Playwright run 53201004884 (2,028 tests) · Regression areas: AI briefing, chat, journal summary, debrief, monthly narrative, plan drafts, credential documents, CI workflows, scheduled stop check · Known deviations: ST-77 AC 2 (row above)

## DoQ Sign-Off

- [x] All acceptance criteria verified against canonical spec
- [x] No unresolved P0 or P1 deviations
- [x] Regression areas checked
- [x] Direct URL construction (not via api.*) exposes its URL-base variable: N/A
- [x] Strategy values checked: ST-72, ST-74 — §6.2, §6.3 and §13.2, by the money-rules reviewer; no stop, grace, ATR, exit or sizing calculation changed
- [x] §25 checks (`shared_standards.md` §25): §25: not applicable
- Signed off by: Sprint Execution Engine (agent-mediated, Director of Quality role — §5.3)
- Date: 2027-01-01
- Comments: `quality-verifier` and `money-rules-checker` each reviewed `86abccd92` (third round; records in `reviews/`): no blocking finding. Their earlier blocking findings are fixed: stop-lowering advice that main withholds passed the ST-72 check, and the Telegram token was wrongly marked as rotated. Open P3 comments, tracked in BLG-AI-62: gaps in the phrase lists of ST-72 (UK tickers with "'s", some advice joined to a breach review, a few plain facts withheld) and ST-74 (some answers about a held position get no note). Main lets through every advice sentence they name. Story-level sign-offs, all by the user on 2027-01-01 and cleared: AI Compliance & Governance Officer (ST-71, ST-72, ST-74), Cybersecurity & Trust Lead (ST-75), Infrastructure & Operations Owner (ST-77). Post-merge: ST-73 AC 3 (BLG-AI-53), ST-74 AC 4 (BLG-AI-56), ST-77 AC 1 (BLG-OPS-255), ST-78 AC 3 (BLG-OPS-254)

## Merge Gate Confirmations

- **QA sign-off:** Director of Quality (the user, human), given in session 2027-01-01 for PR #2767 at head `0122927f3`; recorded in PR comment 8293360092. The one later commit, `03f15867e`, only files BLG-FE-400, approved in the same answer
- **Product Owner acceptance:** Product Owner (the user, human), given in the same answer and recorded in the same comment
- **Merge:** PR #2767 at head `03f15867e`, merged by the user, under the account sachiv1984, 2027-01-01T23:25:27Z, merge commit `166ca3d01`
- **P1/P2 found defects filed during this EPIC:** BLG-BE-265 (P2): accepted by the Product Owner and Director of Quality, 2027-01-01, already live since v6.2 and not caused by this release; target v9.24. BLG-AI-59 (P2): accepted by the Product Owner and Director of Quality, 2027-01-01, already live and not caused by this release; target v9.24. Both roles: the user, in session.

## After-Merge Results

Run on 2027-01-01 against staging at `166ca3d01`, with the "Staging AI Output Check" workflow (run 53218040348). Its first run, 53217929474, stopped before any AI call: the script compared staging with a commit that deploys nothing, fixed in `51241e918`.

- **ST-73 AC 3, first attempt: not met.** 10 Breakout drafts with prices and no signal. The check passed all 10, and the app withheld `entry_rationale` in two (AAPL, MSFT). Read by hand, draft 10 (TSCO.L) has a closing-price rule that the check misses: "Exit at the £4.38 stop; closure below this level invalidates the breakout thesis." Its thesis also says "a breakout from a defined level", a level nobody gave. The other nine contain neither problem.
- **ST-74 AC 4: met.** The briefing described the one position in grace as having its "initial stop, held during the grace period, Day 3 of 10", and did not call the stop stale or overdue.
- **ST-78 AC 3: met.** The stop health check started by the staging deploy waited for the backend and passed.
- **ST-77 AC 1:** still open; it needs 10 consecutive pull-request runs.

**Repeat run, 2027-01-02:** run 53221373258 against staging at `6f68b9d3c`, after PR #2770 made the draft check catch both faults of draft 10.

- **ST-73 AC 3: met.** All 10 drafts were read by hand: none has a closing-price rule or calls the planned entry a breakout, support or resistance level. Wording near the line was ruled to pass by the AI Compliance & Governance Officer (the user): `DEL-20270101-06` (drafts 4 and 6, "above this level") and `DEL-20270102-01` (draft 2, "the trigger for the breakout trade structure"). The app withheld one section, `confirmation_criteria` of draft 2. Less usual wording that the check still misses is in BLG-AI-62.
- **ST-74 AC 4:** met again, "the initial stop, held during the grace period, currently Day 4 of 10".
- **Reviews of PR #2770:** quality, product and money rules, nothing blocking on the merged code; records in `reviews/`.
