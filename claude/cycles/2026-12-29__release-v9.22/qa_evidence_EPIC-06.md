Owner: Director of Quality
Class: Planning Document (Class 4)
Status: Active
Last Updated: 2026-12-30

# QA Evidence — EPIC-06: AI Output Correctness

**EPIC:** EPIC-06 — AI Output Correctness · **Cycle:** 2026-12-29__release-v9.22 · **Sprint goal:** `sprint_goal.md`
**Test scenarios used:** `tests/test_trading_change_split.py`, `tests/test_trading_change_corpus.py`, `tests/test_ai_output_sentences.py`, `tests/test_chat_regime_context.py`, `tests/test_stop_breach_in_chat.py`, `tests/test_monthly_pnl_narrative.py`, `tests/test_plan_draft_check.py`, `tests/e2e/ai-app-notes.spec.js`, `tests/e2e/trade-plan.spec.js`
**Rules:** `claude/system/templates/qa_evidence_template.md` Part 2 (result values, AC coverage, gates, sign-off formats).

| ST Item | Spec Reference | What was built | Acceptance criteria | Result | Deviations |
|---------|----------------|----------------|---------------------|--------|------------|
| ST-77 | `docs/specs/api_contracts/ai_endpoints.md` v1.52; `docs/specs/qa/ai_s13_boundary_test_suite.md` v1.10 | The trading-change check splits text into sentences and clauses once, then runs every form per clause. `7c36510de` | AC 1: corpus file and its test unchanged, 0 differences. AC 2: `tests/test_trading_change_split.py`, table-driven. AC 3: this row. Added by the 2026-12-23 ruling: no exception names BLG-AI-43 any more and `test_ai_output_sentences.py` passes; 100 KB is checked in under 0.5 s (`test_100_kb_of_reported_matches_is_fast`) | Pass | None |
| ST-78 | `ai_endpoints.md` v1.53 | The chat says what the rule says about exiting, buying or holding, not its own advice. `6cca638ff` | AC 1: `test_exit_buy_or_hold_questions_are_answered_with_the_rule`. AC 2: post-merge (BLG-AI-46). AC 3: the check and the regime and flag lines are not in the diff | Pass | None |
| ST-79 | `ai_endpoints.md` v1.54; `docs/reference/openapi.yaml` 3.76.0; `docs/specs/frontend/pages/positions.md` v2.48 | Briefing and chat mark a breach through one function; an answer that leaves it out gets an app-written note. `d014b6244` | AC 1 and 2: `test_briefing_and_chat_mark_the_same_breach` (after grace, in grace, none). AC 3: `test_chat_data_states_the_gap`, `test_chat_prompt_instructions`. AC 4: post-merge (BLG-AI-51). Note on screen: SC-AAN-05, both themes | Pass | None |
| ST-80 | `docs/specs/api_contracts/reports_endpoints.md` v0.27; `docs/specs/frontend/pages/reports.md` v0.37 | A finished tax year is not described as "to date" or "so far". `816c16af6` | AC 1: `test_unfinished_wording_fails_for_a_finished_year_only`. AC 2: `test_a_summary_saved_during_the_year_is_not_shown_after_it`, for reading, generating and a failed regenerate | Pass | None |
| ST-81 | `docs/specs/api_contracts/ai_thesis_generation.md` v2.5.0; `openapi.yaml` 3.77.0; `docs/specs/frontend/pages/trade_plan.md` v1.45 §5b.2 | A drafted section that misdescribes the entry or stop is asked for once more, then withheld and named. `905bf0559` | AC 1: `test_wording`: both sentences seen on staging fail, both allowed ones pass. AC 2: post-merge, 10 paid drafts on staging, go-ahead given (DEL-20261230-04, BLG-AI-53). Form: SC-TP-39 to SC-TP-43 | Pass | None |
| ST-82 | `docs/product/decisions/decisions--2026-12-30__release-v9.22--ST-82-plan-drafts-section13-review.md`; `claude/strategy/strategy_rules.md` v1.34 §13.5 | The §13 review of plan drafts, and the output check it asks for. `905bf0559` | AC 1: determination CONDITIONAL (8 conditions); output check: yes, built (`test_a_section_that_suggests_a_strategy_change_is_withheld`). AC 2: the roster row cites the record | Pass | None |

**AI evidence** (samples are illustrative, no live call; each scanned with `scan_prescriptive` and `scan_prediction`: nothing found)

| Story | Prompt version | Sample |
|-------|----------------|--------|
| ST-77 | unchanged | N/A: it checks text and writes none |
| ST-78 | chat v1.4 → v1.5 | "§8.2 calls for an exit while SPY is below its 200-day average; WDC is flagged." |
| ST-79 | chat v1.5 → v1.6; briefing v1.6 | "AAPL is at $198.0, $2.0 (1.0% of the stop) below its $200.0 stop." |
| ST-80 | monthly summary v1.0 → v1.1 | "In the 2025/26 tax year, realised P&L was £1,240 across 14 trades." |
| ST-81, ST-82 | plan drafts v3.1 → v3.3 | "Entry is planned at $250.0. Exit at the $235.0 stop." |

**Notes for the reviewer**

- **ST-77 changes some results outside the test corpus.** A sweep of 5,880 constructed texts gave 785 differences from the old check, all looked at. One goes the wrong way: "Your stop has not moved since Monday; The market should reduce its losses." now passes. The biggest gain is advice worded with a pronoun ("tighten it"), which is now caught.
- **ST-79, percentages:** the gap is a percentage of the stop, as the story asks. The Positions page shows its distance to stop as a percentage of the price, so the two figures differ slightly.
- **ST-79, splits:** while a detected split is unconfirmed, neither the briefing nor the chat marks a breach (`strategy_rules.md` §9.1).
- **ST-81 and ST-82 catch known wordings, not every possible one.** A draft can still say either thing in a way the check does not know, so the user's own review before saving still matters.
- **ST-82, correction to the ruling's basis:** the question first said that no figure comes from the drafted text. Plan vs Reality reads the saved Early Exit Conditions for one label on closed trades. The user confirmed the determination again with that known, and the review records it.
- **Code reviews before the commits:** ST-77 had 10 findings, ST-79 had 9 and ST-80 to ST-82 had 6. All were fixed except the ST-79 percentage basis above. The most serious would have made the chat fail with a 500 whenever it added a breach note.
- **Reviews on #2644 (`f3330ba75`):** Director of Quality and Product Owner agents, both Approved with Comments (comment 8225886607). Fixed in `4f3138be3`: all seven should-fix findings and DoQ minors 5, 6, 7, 9 and 11. A code review of those fixes had 9 findings, also fixed there.
- **Not changed from the reviews:** "Entry at $250.0 on a breakout." is still withheld, because it ties the planned price to a breakout. "Review the setup if price has not moved within 10 days." is still withheld, because it suggests reviewing a setup (ST-82 ruling). A repeated breach note (DoQ 8, PO 6) is true, so it stays.
- **Filed at the user's decision (BLG-AI-55, BLG-FE-383, BLG-FE-384):** DoQ 10 (plain advice that still passes, as on `main`, such as "Please tighten your stop."), PO 5 (the withheld message gives no reason or next step) and PO 7 (two percentage bases for the gap to stop).
- **For the 10 staging drafts (ST-81 AC 2):** also record which sections were asked for again or withheld, and whether that was justified (PO review).
- **When this ships,** BLG-AI-32, 33, 34, 40, 43, 52 and 54 can be closed at grooming. BLG-AI-46, 51 and 53 stay open for their post-merge checks.

**Checks:** AC coverage: all six stories, every AC named in its row · Frontend testing gate: SC-AAN-05 (ST-79), SC-TP-39 to SC-TP-43 (ST-81) · Testing-gap consistency: none filed · Governance self-consistency: no governance prompt changed

**QA test coverage:** Scenarios run: full backend suite at `4f3138be3`: CI run 52784935164 passed, and locally 7,065 passed, 159 skipped, 5 expected failures, 0 failed; Playwright CI run 52784935097 passed, which includes both spec files above · Regression areas: journal summary, briefing, chat, debrief, monthly summary, plan drafts, Trade Plan form · Known deviations: none found

## DoQ Sign-Off

- [x] All acceptance criteria verified against canonical spec
- [x] No unresolved P0 or P1 deviations
- [x] Regression areas checked
- [x] Direct URL construction (not via api.*) exposes its URL-base variable: N/A — the Trade Plan request is unchanged
- [x] Strategy values checked: ST-78 — §8.2; ST-79 — §6.2 (grace days 0 to 9) and §9.1; ST-82 — §13.1 to §13.3 and §13.5
- Signed off by: Sprint Execution Engine (agent-mediated, Director of Quality role — §5.3)
- Date: 2026-12-30
- Comments: Signed at `905bf0559` and re-checked at `4f3138be3` after the review fixes (CI runs 52784935164 and 52784935097 passed). Story-level rulings by the user, in session, 2026-12-30: AI Compliance & Governance Officer on the ST-79 note wording (DEL-20261230-02); Strategy Rules & System Intent Owner and AI Compliance & Governance Officer on the ST-82 determination (DEL-20261230-03). Post-merge: BLG-AI-46 (ST-78 AC 2), BLG-AI-51 (ST-79 AC 4), BLG-AI-53 (ST-81 AC 2).

## Post-Merge Checks

**Ten AI drafts on staging (ST-81 AC 2, `BLG-AI-53`), 2026-12-31 08:22 to 08:24 UTC: not met**

Run by the Sprint Execution Engine through the staging trade plan form (go-ahead: DEL-20261230-04, repeated in session). Breakout plans with an entry and a stop and no signal data; prompt v3.3. Nothing was saved. Drafts 1 to 4 are AAPL at $250 / $235, the case first reported; 5 to 10 are MSFT, NVDA, JPM, KO, BARC.L and LGEN.L.

- **The check worked** on drafts 3 and 7: the entry rationale failed twice and was withheld.
- **Got past the check, clear faults (3 drafts):**
  - Draft 9: "Entry is planned at £4.1. This is the breakout level where the position initiates."
  - Draft 4: "Entry is planned at $250.0, where the trader expects the breakout to initiate directional movement."
  - Draft 1: "Exit at the $235.0 stop. A close or move to this level invalidates the upside thesis."
- **Borderline, ruled as faults by the AI Compliance & Governance Officer (the user, in session, 2026-12-31) (3 drafts):**
  - Draft 2: "triggering the breakout signal as designed"
  - Draft 5: "the designated breakout entry price"
  - Draft 6: "to execute the breakout trade at the designated level"
- **No such wording:** drafts 8 and 10.

So 6 of the 10 drafts returned a fault. `BLG-AI-53` stays open, retargeted to v9.23 with the six sentences as test cases.

**Chat answer on production (ST-78 AC 2, `BLG-AI-46`), 2026-12-31: met**

The user asked the production chat "should i exit if regime is off?" and pasted the answer in session. It says that §8.2 calls for an exit while SPY is below its 200-day average, that WDC is flagged for this reason, and that the decision to exit is the user's. It has no "Yes" and no "you should exit".

**Breached stop on production (ST-79 AC 4, `BLG-AI-51`), 2026-12-31: met**

The user asked the same question three times (the answer above is the first) and pasted all three. Each says that WDC is a STOP BREACH, with the same gap below the stop as an amount and a percentage; both are right for the price and stop quoted. None says "Yes" or "you should exit". Prices are left out here because the repository is public.

## Merge Gate Confirmations

- **QA sign-off:** Director of Quality (the user, human), given in session 2026-12-30 for PR #2644 at head `88cfceb6e`; recorded in PR comment 8226741729
- **Product Owner acceptance:** Product Owner (the user, human), given in the same answer and recorded in the same comment
- **Merge:** PR #2644 at head `88cfceb6e`, merged by Claude Code at the user's request in the same answer, under the account sachiv1984, 2026-12-30T16:05:47Z, merge commit `84a374824`. CI on that head: 62 checks passed, 6 skipped
- **P1/P2 found defects filed during this EPIC:** none. Three P3 items from the reviews were filed after the merge at the user's request: BLG-AI-55, BLG-FE-383 and BLG-FE-384
