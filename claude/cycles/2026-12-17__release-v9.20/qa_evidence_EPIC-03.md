Owner: Director of Quality
Class: Planning Document (Class 4)
Status: Active
Last Updated: 2026-12-21

# QA Evidence — EPIC-03: AI Output and Trade Data Correctness

**EPIC:** EPIC-03 — AI Output and Trade Data Correctness · **Cycle:** 2026-12-17__release-v9.20 · **Sprint goal:** `sprint_goal.md`
**Test scenarios used:** `tests/test_debrief_service.py`, `tests/test_ai_prompt_template_golden_fixtures.py`, `tests/test_chat_regime_context.py`, `tests/test_trade_r_basis.py`, `tests/test_plan_vs_reality.py`, `tests/e2e/plan-vs-reality.spec.js`, `tests/test_trading_change_ruling_a3.py`, `tests/test_journal_summary_language_check.py`, `tests/test_briefing_chat_parameter_change_check.py`
**Rules:** `claude/system/templates/qa_evidence_template.md` Part 2 (result values, AC coverage, gates, sign-off formats).

| ST Item | Spec Reference | What was built | Acceptance criteria | Result | Deviations |
|---------|----------------|----------------|---------------------|--------|------------|
| ST-14 | `trade_endpoints.md` 2.11.0 §POST /trades/{trade_id}/debrief; `strategy_rules.md` §13.2, §13.5 ST-06 row | The focus-area prompt labels every figure with its unit and role (price currency, GBP P&L including the exchange-rate move, P&L % on the GBP cost, stop at exit not the exit price, note figures belong to the note); `PROMPT_VERSION` v1.3. `ec39ce1c` | AC 1 (DELL/SNDK sentences) and AC 2 (≥ 11 of 12 runs show a sentence that passes §13.2 and the prescriptive scan): post-merge at seal — the real-model re-run needs `ANTHROPIC_API_KEY`, which the execution environment lacks; DEL-20261221-01, the user chose post-merge, tracked by BLG-AI-41. Prompt-side evidence: `TestPromptLabelsEveryFigure` (DELL and SNDK real figures). AC 3 number check unchanged: no Condition 2 code touched; `test_debrief_service.py` numeric-check cases unchanged and passing | Pass | None. AC 1–2 post-merge (BLG-AI-41) |
| ST-15 | `ai_endpoints.md` 1.43 §POST /ai/chat; `strategy_rules.md` §13.2, §13.5 BLG-FEAT-50/51 row | The chat context gains the market regime per market (shared `_regime_context_lines()` with the briefing) and labels the risk-off flag ("market risk-off exit (strategy_rules.md §8.2): flagged / not flagged, as of the last risk-off run"); chat and briefing position prices and stops in the market's own currency (user decision 2026-12-21). `CHAT_PROMPT_VERSION` v1.4, `BRIEFING_PROMPT_VERSION` v1.5. Review fix: "MA200" is a non-ticker word. `7ba5af61` | AC 1: `test_chat_regime_context.py` (regime per market, no raw `risk_off=`). AC 2: risk-off + flagged and risk-off + unflagged cases in the same file. AC 3 (5 real chat answers after release, STEP 12.7): post-merge at seal, BLG-AI-42. AC 4: `ai_endpoints.md` 1.43 cites §13.2's AI-text sentence and the §13.5 BLG-FEAT-50/51 row and states no §13 clause names the regime or the flag | Pass | None. AC 3 post-merge (BLG-AI-42) |
| ST-16 | `trade_endpoints.md` 2.12.0 §GET /trades/{trade_id}/plan-vs-reality; `metrics_definitions.md` 1.43.0 §Debrief R Achieved Against the Plan Target; `trade_history.md` 1.27 §Plan vs Reality R Basis | One shared helper (`services/trade_r_basis.py`) gives the panel and the debrief the same plan choice and R basis; the response gains `r_basis` and `r_stop`; the panel shows "Measured from your planned stop of $868.00" under R Achieved. Pass B fix: a zero plan stop no longer fails the endpoint with 500. `7cfbc8dc` | AC 1 MU +2.24R / +0.04R from real figures: `TestMuInThePanel`; Playwright SC-PVR-06a. AC 2 no plan stop, stop at or above entry, stop 0, no or 0 target, abandoned plan keep current figures: `test_cases_that_keep_their_current_figures`; SC-PVR-06b (no basis line). AC 3: not recomputed — `trade_history.plan_vs_reality` has no writer, the endpoint computes on read, production held 0 non-null values in 26 rows (read-only check 2026-12-21); recorded in `trade_endpoints.md` and `metrics_definitions.md`. AC 4 parity: `test_panel_and_debrief_show_the_same_r` | Pass | None |
| ST-17 | `trade_endpoints.md` 2.11.0; `metrics_definitions.md` 1.42.0 §Debrief Stop-Hit Tolerance | The debrief summary names a stop as hit only when the exit is at or below the stop × 1.02 (T = 2%, ruling ESC-EXEC-20261221-01); otherwise "exited at $X (<exit reason>)"; the prompt states whether the recorded stop closed the trade, and the trailing-stop rule became conditional. `f0e4e13a` | AC 1 INTC real figures do not say the $60.83 stop was hit: `TestStopNamedOnlyWhenItClosedTheTrade`. AC 2 DELL real figures still say the stop was hit; boundary 100/102/102.01. AC 3 production count recorded in BLG-BE-246: 18 stop exits, 2 not counted, both with a stored debrief (read-only, 2026-12-21) | Pass | None |
| ST-18 | `ai_endpoints.md` 1.44 §POST /ai/journal-summary; `strategy_rules.md` §13.2, §13.5 AI journal summary row | Trading-change check under ruling A‴ (ESC-EXEC-20261221-02, clarified twice after the pre-commit reviews): form (6) keeps A″'s reach with a not-an-object exclusion; reported speech limited to the trader, you or the notes/journal, up to ", so/but/therefore/yet/and"; shared by the journal summary, briefing and chat. `e4f8012c` | AC 1 ruling recorded before the code change, answering §13.2 and the §13.5 AI journal summary row: ESC-EXEC-20261221-02 (2026-12-21T14:06:14Z, clarifications recorded before the matching code). AC 2 each BLG-AI-30 sentence gets the ruled result: `test_trading_change_ruling_a3.py`. AC 3 every ST-15, v9.13 ST-18 and v9.15 ST-25/ST-27 case keeps its result: `test_journal_summary_language_check.py` unchanged and passing | Pass | None |
| ST-19 | `ai_endpoints.md` 1.44 §POST /ai/journal-summary, §POST /ai/daily-briefing | Past-tense "Cut …" passes (list-item "Cut …" fails); "e.g.", "i.e.", "etc.", "vs.", "approx." and a single line break do not end a sentence unless a capital letter follows; the contract's past-tense statement corrected. `e4f8012c` | AC 1 ruling recorded before the code change: ESC-EXEC-20261221-02 (covers both, as the sealed plan allows). AC 2 each BLG-AI-31 sentence gets the ruled result: `test_trading_change_ruling_a3.py`. AC 3 earlier cases keep their results: as ST-18 | Pass | None |

**Checks:** AC coverage ST-14 3, ST-15 4, ST-16 4, ST-17 3, ST-18 3, ST-19 3 · Frontend testing gate ST-16 basis line: Playwright SC-PVR-06a–c (`tests/e2e/plan-vs-reality.spec.js`), passing locally against a production build and in CI · Testing-gap consistency none filed · Governance self-consistency N/A — no governance prompt changed · AI evidence below

## AI evidence

- **ST-14:** debrief `PROMPT_VERSION` v1.2 → v1.3 (golden fixture updated). Boundary-language sample: the real-model re-run is post-merge (BLG-AI-41); the summary text is code-written and its new sentences ("exited at $1,058.60 (Stop Loss Hit) after 16 days.") pass `scan_prescriptive`/`scan_prediction` in the tests.
- **ST-15:** `CHAT_PROMPT_VERSION` v1.3 → v1.4, `BRIEFING_PROMPT_VERSION` v1.4 → v1.5 (system prompt text and hashes unchanged; context lines only). Boundary-language sample: none from a live model (no `ANTHROPIC_API_KEY`); the 5 real answers are reviewed post-release (BLG-AI-42).
- **ST-17:** covered by ST-14's v1.3 bump (one combined bump).
- **ST-18/ST-19:** prompt versions unchanged (the output check changed, not a prompt). Samples: every BLG-AI-30/31 sentence and the reviews' sentences, in tests.

**QA test coverage:** Scenarios run: the files above; full backend suite with a stub database URL at `e4f8012c`: 4584 passed, 0 failed (local `test_backend_import_path_isolation.py` deselected: it trips on the git-ignored local `backend/mutants/` tree; CI runs it); a differential sweep of `main`'s §13.2 check against the new one; Playwright `plan-vs-reality.spec.js` and `trade-debrief.spec.js` locally (33/33); CI on every story commit · Regression areas: debrief summary and prompt, plan vs reality, chat and briefing context, the §13.2 check on all three AI surfaces, golden fixtures · Known deviations: None found — all stories' deviation checks completed with nothing to file

## DoQ Sign-Off

- [ ] All acceptance criteria verified against canonical spec
- [ ] No unresolved P0 or P1 deviations
- [ ] Regression areas checked
- [ ] Direct URL construction (not via api.*) exposes its URL-base variable: N/A — `PlanVsReality.js` keeps its existing `API_URL` fetch; no new URL construction
- [ ] Strategy values checked: ST-16 — §5 initial stop (R basis falls back to `positions.initial_stop`); ST-17 — §7 trailing stop and §8 exits (stop-exit naming, 2% tolerance applies to wording only, no exit rule changed)
- Signed off by: <pending — Director of Quality>
- Date: <pending>
- Comments: CI: every workflow success on `ec39ce1c`, `f0e4e13a` (CI Pytest 50823267811, Playwright 50823267788), `7ba5af61` (CI Pytest 50826573495), `7cfbc8dc` (CI Pytest 50828977306, Playwright 50828977232) and `e4f8012c` (CI Pytest 50837097640). Story-level authority rulings, cleared in session 2026-12-21: AI Compliance & Governance Officer — ESC-EXEC-20261221-01 (ST-17 T = 2%) and ESC-EXEC-20261221-02 (ruling A‴ for ST-18/ST-19, with two clarifications and an implementation note); user decisions: ST-14 re-run post-merge, A‴ applied to all three AI surfaces, native currency symbol in chat and briefing contexts, production read for ST-16/ST-17. Post-merge AC trackers: BLG-AI-41 (ST-14 AC 1–2), BLG-AI-42 (ST-15 AC 3).

## Merge Gate Confirmations

- **QA sign-off:** <pending>
- **Product Owner acceptance:** <pending>
- **Merge:** <pending>
- **P1/P2 found defects filed during this EPIC:** none
