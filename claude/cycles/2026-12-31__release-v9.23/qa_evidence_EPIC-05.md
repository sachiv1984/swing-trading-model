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
| ST-72 | `docs/specs/api_contracts/ai_endpoints.md` v1.55, `POST /ai/daily-briefing` check 4 | The trading-change check catches plain advice. `92e4cdb27` | AC 1: ruling `DEL-20270101-01` committed in `222c3503a`, before the code. AC 2: `test_sentence_gets_its_expected_result` runs every ruled sentence and variant through all five checks. AC 3: `tests/test_trading_change_corpus.py` is unchanged and passes, and no earlier label in `ai_output_sentences.json` changed | Pass | None |
| ST-73 | `docs/specs/api_contracts/ai_thesis_generation.md` v2.6.0, Draft check | The plan draft check fails the wording staging drafts still had. `92e4cdb27` | AC 1: `test_the_six_sentences_ruled_on_2026_12_31`. AC 2: `test_wording` (both original sentences fail, both plain ones pass). AC 3: post-merge, 10 staging drafts (BLG-AI-53) | Pass | None |
| ST-74 | `docs/specs/api_contracts/ai_endpoints.md` v1.56; `docs/specs/frontend/pages/positions.md` | A stop in grace is said to be held by rule. `92e4cdb27` | AC 1: ruling `DEL-20270101-02` committed in `222c3503a`, before the code. AC 2: `test_both_contexts_and_the_note_by_day`, UK and US, days 1, 3, 10 and 11. AC 3: the same test, and `test_which_answers_say_the_stop_is_held`. AC 4: post-merge, staging briefing (BLG-AI-56) | Pass | None |
| ST-76 | `docs/ops/ci_pipeline_baseline.md` §12 | A Playwright shard stops after 10 failed tests. `c79ea2976` | AC 1: run 53201035352, on a throwaway branch whose every page failed, took 6 min 46 s and failed. AC 2: all 8 shard logs say "This shard stopped early after 10 failed tests". AC 3: 2,028 tests before (run 53197493122) and after (run 53201004884) | Pass | None |
| ST-78 | `docs/ops/render_free_plan_decision_2026-12-22.md` v1.1 | A 429 while a check wakes the API is tried again. `521a338ae` | AC 1: with the old workflow name put back, `test_no_workflow_waits_for_one_that_does_not_exist` failed; it passes on the present name. AC 2: the 429 tests in `tests/test_api_warm_up.py` and `tests/test_market_data_volume_check.py`. AC 3: post-merge, a run started by a deploy (BLG-OPS-254) | Pass | None |
