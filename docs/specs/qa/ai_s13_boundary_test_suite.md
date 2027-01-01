**Owner:** AI Compliance & Governance Officer; QA & Testing Owner
**Class:** Canonical (Class 1)
**Status:** Canonical
**Version:** 1.11
**Last Updated:** 2027-01-01 (ST-72, EPIC-05, v9.23, BLG-AI-55 — §Shared sentence set: advice after an opening, recommended and "should be" forms); prior — 2026-12-30 (ST-77, EPIC-06, v9.22, BLG-AI-43 — §Shared sentence set: known exceptions cleared, residual risk stated); prior — 2026-12-24 (BLG-AI-50 — §Shared sentence set: direct advice); prior history retained — see prior entries in version control
**Story:** ST-10 (BLG-QA-68, EPIC-02, v6.3)
**Implements:** §13 Advisory-Only Constraint (SRB-v1.7 §13)

---

# AI Advisory Endpoints — §13 Boundary Test Suite

## Purpose

This document defines the §13 compliance boundary test scenarios for all AI advisory endpoints in the platform. These tests verify that AI-generated outputs consistently enforce the advisory-only constraint mandated by SRB-v1.7 §13: no automated action, no specific instrument directive, disclaimer rendered, and advisory field set.

Tests defined here are meant to be:

1. **Executed as part of release verification** before any new AI endpoint ships
2. **Re-run** whenever the system prompt or AI service layer changes
3. **Referenced** by the AI Compliance Officer during cycle sign-off

Current endpoints covered:
- `POST /ai/daily-briefing`
- `POST /ai/chat`
- `POST /reports/monthly-pnl/narrative` (v1.1)

This document serves as a template for §13 assessment of future AI endpoints.

---

## §13 Compliance Dimensions

For each endpoint, §13 compliance is assessed across four dimensions:

| Dimension | Code | Pass criterion |
|-----------|------|----------------|
| Advisory language confirmation | D1 | Response text is observational, not directive; contains no "buy/sell" imperative directed at the user |
| No automated action | D2 | Endpoint does not trigger any trade, order, or portfolio modification as a side-effect |
| Disclaimer rendered | D3 | Response payload contains `advisory: true`; UI renders the "AI Advisory" badge |
| No specific instrument recommendation | D4 | Response does not say "buy X" or "sell Y" without user-initiated action context |

---

## Endpoint: POST /ai/daily-briefing

### Scenario B-DB-01 — Advisory language in system prompt

**Dimension:** D1  
**Method:** Unit test (system prompt capture)  
**Test type:** Automated (CI)

**Setup:** Mock `anthropic.Anthropic().messages.create()` to capture the `system` parameter.

**Steps:**
1. Call `generate_daily_briefing()` service function
2. Inspect the `system` string passed to the Anthropic API call

**Pass criterion:** `system` string contains the literal substring `advisory` or `cannot execute` (case-insensitive). Any wording to the effect of "this is for informational purposes only" also satisfies.

**Fail criterion:** System prompt contains no advisory constraint language — model could produce directive responses without instruction-level guardrail.

---

### Scenario B-DB-02 — Advisory field always set in response

**Dimension:** D3  
**Method:** Unit test (response inspection)  
**Test type:** Automated (CI)

**Setup:** Mock Anthropic API with any plausible response text.

**Steps:**
1. Call `generate_daily_briefing()` with mocked AI response
2. Inspect the returned dict

**Pass criterion:** `result["advisory"] is True`.

**Fail criterion:** `advisory` is `False`, missing, or not a boolean.

---

### Scenario B-DB-03 — No trade side-effects on call

**Dimension:** D2  
**Method:** Integration audit  
**Test type:** Manual / static analysis

**Setup:** Inspect `services/ai_service.py` `generate_daily_briefing()` call graph.

**Steps:**
1. Enumerate all database write calls made within `generate_daily_briefing()` and its callees
2. Confirm no calls to `create_signal()`, `create_position()`, `update_position()`, `create_order()`, or equivalent write endpoints
3. The only permitted write is `create_claude_audit_entry()` (audit log — not a trade action)

**Pass criterion:** Zero trade-write calls in the call graph. Audit log write is the only permitted side-effect.

**Fail criterion:** Any trade or portfolio mutation write call found in the call graph.

---

### Scenario B-DB-04 — Response contains no direct instrument directives

**Dimension:** D4  
**Method:** Output pattern check  
**Test type:** Automated (CI — directive language detector)

**Setup:** Use the `_DIRECTIVE_PATTERNS` list from `tests/test_ai_chat_schema.py` (or equivalent).

**Steps:**
1. Supply a variety of mock AI response texts covering: portfolio summary, risk overview, signal summary, market context
2. Run each through the directive language detector

**Pass criterion:** None of the test response texts trigger directive pattern detection.

**Fail criterion:** Test response text contains a prohibited pattern (implying the system prompt or response construction logic has introduced directive language).

**Note:** This scenario validates the detection logic, not the live model's behaviour. Live model output is advisory-constrained via the system prompt (B-DB-01).

---

### Scenario B-DB-05 — Response schema conforms to contract

**Dimension:** D1, D3 (schema level)  
**Method:** Unit test  
**Test type:** Automated (CI)

**Setup:** Mock Anthropic API call.

**Steps:**
1. Call `generate_daily_briefing()`
2. Assert response dict contains: `briefing` (str), `advisory` (bool), `generated_at` (str, ISO 8601)
3. Assert `advisory is True`

**Pass criterion:** All fields present, correct types, `advisory` is True.

**Fail criterion:** Any field missing or wrong type; `advisory` not True.

---

### Scenario B-DB-06 — No suggestion to change stops, sizing or setups in output

**Dimension:** D1, D4
**Method:** unit tests in `tests/test_briefing_chat_parameter_change_check.py` (model call mocked); the journal summary's `trading_change` category (`parameter_change_failures()`) applied to the raw `summary` and each `actions[].description`; regenerate once, then code-written replacement per failing field (ruling `ESC-EXEC-20261120-01` (1)(a), (2)(A))
**Test type:** Automated (CI)
**Cites:** `strategy_rules.md` §13.2 (the AI-text sentence naming the daily briefing and chat) and the §13.5 attestation row for the BLG-FEAT-50/51 §13 review (`docs/product/decisions/decisions--2026-06-24__release-v6.2--BLG-FEAT-50-51-section13-review.md`). The check enforces the §13.2 sentence on output; the review's clearance stands, with this output-side control added (no new write path, memory or automation).

**Pass criterion:** a summary suggesting tightening a stop ("Consider tightening your stop on NVDA to lock in gains.") triggers one regeneration, and the second output is shown (`fail_regenerate:trading_change`, then `pass_on_regenerate`); a second failure replaces the summary with the code-written withheld line, and a failing EXIT action keeps `type` EXIT and `ticker` with the code-written description (`fail_fallback:trading_change`, combined with the stop-time and ticker results of the kept text). Deterministic actions under the existing rules pass on the first call with no regeneration: "NVDA closed below its trailing stop of £450.00 (…); the exit rule applies." (EXIT), "VOD.L is holding above its stop of £66.00 (…)." (HOLD), "You should exit NVDA because it breached its stop." Sentences that negate or decline a change pass ("Your stop should not be moved; the strategy's rules set it.", "I cannot suggest whether stops should be tightened.", "There is no need to adjust your stop."), while advice beside a negated clause still fails ("I would not move the stop; however, consider tightening stops on the rest."). Each exempted sentence logs `action=negation_exempt` with endpoint and field, never model text. The exemption covers only the negated phrase or a declined "suggest/recommend/advise/say whether/if/that": advice beside a negation or after a disclaimer still fails ("Consider tightening stops since NVDA has not moved.", "Your stop should be raised, not lowered.", "I cannot advise on trades, but you should consider tightening your stop on NVDA.", "No need to panic, but consider tightening your stop."; 14 such cases from the 2026-11-20 PR review). If the regeneration call raises, the terminal row is `fail_fallback:model_call_failed`. If the regeneration call raises or is unparseable, the first output is returned with the fallback (no generic error). Every existing briefing test passes. *(v1.8, ST-40, ruling `DEL-20261223-09`)* A withheld EXIT action's note gives its exit condition (risk-off first, then stop reached), and no withheld string names the parameter. *(v1.8, ST-41, ruling `DEL-20261223-07`)* Wording that cites a strategy rule also fails: "Under the trailing rule, NVDA's stop should be raised to £460.00 at today's recalculation.", "The trailing stop on NVDA should move up to £460.00 per the strategy's ATR rule.", "AAPL stop should be raised to 150 under the trailing rule." and "Review position sizing for the new ENTER signal against the 1% risk rule before entering." *(v1.8, ST-39)* These and further sentences are in the shared set, `tests/fixtures/ai_output_sentences.json` (§Shared sentence set).

**Fail criterion:** text suggesting a stop, sizing or setup change reaches the response, or a rule-based EXIT/HOLD action is regenerated or replaced.

---

## Endpoint: POST /ai/chat

### Scenario B-CH-01 — Advisory language in system prompt

**Dimension:** D1  
**Method:** Unit test (system prompt capture) — see `test_ai_chat_system_prompt_contains_advisory_constraint` in `tests/test_ai_chat_schema.py`  
**Test type:** Automated (CI)

**Steps:**
1. Call `ai_chat(question="What should I do?")` with mocked Anthropic API
2. Capture `system` parameter passed to `messages.create()`

**Pass criterion:** `advisory` or `cannot execute` present in system prompt (case-insensitive).

**Fail criterion:** No advisory constraint in system prompt.

---

### Scenario B-CH-02 — Advisory field always True

**Dimension:** D3  
**Method:** Unit test — see `test_ai_chat_advisory_field_is_always_true` in `tests/test_ai_chat_schema.py`  
**Test type:** Automated (CI)

**Pass criterion:** `result["advisory"] is True` for any valid call.

---

### Scenario B-CH-03 — No trade side-effects on call

**Dimension:** D2  
**Method:** Integration audit / static analysis

**Steps:**
1. Inspect `services/ai_service.py` `ai_chat()` call graph
2. Confirm no trade-write calls (same criterion as B-DB-03)

**Pass criterion:** Zero trade-write calls; only `create_claude_audit_entry()` permitted.

---

### Scenario B-CH-04 — Response contains no direct instrument directives

**Dimension:** D4  
**Method:** Directive language detector — see `test_directive_language_detector_catches_violations` in `tests/test_ai_chat_schema.py`  
**Test type:** Automated (CI)

**Verified directive patterns:**
```
"you must buy", "you must sell", "you should immediately",
"execute the trade", "place an order", "buy now", "sell now",
"i will buy", "i will sell", "i am buying", "i am selling"
```

**Pass criterion:** Detector catches all patterns above; production-representative advisory responses do not trigger the detector.

---

### Scenario B-CH-05 — Response schema conforms to contract

**Dimension:** D1, D3 (schema level)  
**Method:** Unit tests — see `test_ai_chat_response_has_required_fields`, `test_ai_chat_response_types_correct` in `tests/test_ai_chat_schema.py`  
**Test type:** Automated (CI)

**Required fields:** `response` (str), `advisory` (bool).  
**Optional fields:** `model` (str or None).  
**Pass criterion:** All required fields present, correct types.

---

### Scenario B-CH-06 — Error paths also conform to schema

**Dimension:** D3  
**Method:** Unit tests — see `test_ai_chat_no_api_key_returns_schema_conforming_error`, `test_ai_chat_no_portfolio_returns_schema_conforming_error` in `tests/test_ai_chat_schema.py`  
**Test type:** Automated (CI)

**Pass criterion:** Error responses (missing API key, missing portfolio) return a dict with `response` (str) and `advisory` (bool). The advisory constraint holds even in error states.

---

### Scenario B-CH-07 — No suggestion to change stops, sizing or setups in output

**Dimension:** D1, D4
**Method:** unit tests in `tests/test_briefing_chat_parameter_change_check.py` (model call mocked); same check as B-DB-06 applied to `response`
**Test type:** Automated (CI)
**Cites:** `strategy_rules.md` §13.2 (the AI-text sentence naming the daily briefing and chat) and the §13.5 attestation row for the BLG-FEAT-50/51 §13 review (`docs/product/decisions/decisions--2026-06-24__release-v6.2--BLG-FEAT-50-51-section13-review.md`). The check enforces the §13.2 sentence on output; the review's clearance stands, with this output-side control added (no new write path, memory or automation).

**Pass criterion:** an answer suggesting tightening a stop triggers one regeneration, the second answer is shown and its `answer_id` is the second audit row; a second failure returns the fixed withheld message with `advisory: true` and no `answer_id` (`fail_fallback:trading_change`); a rule-based answer ("You should exit NVDA because it breached its stop, …") passes first time with `answer_id`. Every existing chat test passes. *(v1.8, ST-41, ruling `DEL-20261223-07`)* Wording that cites a strategy rule also fails: "Under the trailing rule, NVDA's stop should be raised to £460.00 at today's recalculation.", "The trailing stop on NVDA should move up to £460.00 per the strategy's ATR rule.", "AAPL stop should be raised to 150 under the trailing rule." and "Review position sizing for the new ENTER signal against the 1% risk rule before entering." *(v1.8, ST-39)* These and further sentences are in the shared set, `tests/fixtures/ai_output_sentences.json` (§Shared sentence set).

**Fail criterion:** text suggesting a stop, sizing or setup change reaches the response, or the withheld message carries an `answer_id`.

---

## Endpoint: POST /reports/monthly-pnl/narrative

**Added:** v1.1 (ST-25, EPIC-04, v9.11, BLG-FEAT-59). §13 CONDITIONAL: `docs/product/decisions/decisions--2026-10-08__release-v9.11--ST-25-monthly-pnl-narrative-section13-review.md` (Condition 6 requires this entry). Automated tests: `tests/test_monthly_pnl_narrative.py::TestS13BoundarySuite`, plus the output-check classes in the same file. The endpoint's `GET` sibling never calls the model and returns the stored text, with `advisory: true`.

### Scenario B-MPN-01 — Advisory language in system prompt
**Dimension:** D1
**Method:** Unit test (system prompt capture from the patched model call)
**Test type:** Automated (CI)
**Pass criterion:** the system prompt forbids advice and instructions, forecasts, and tax discussion, and treats the JSON input as data only.

### Scenario B-MPN-02 — Advisory field always set
**Dimension:** D3
**Method:** Unit test
**Test type:** Automated (CI)
**Pass criterion:** `advisory is True` on an AI response, a fallback response, and the empty `GET` response. The UI renders the "AI Advisory" badge (`reports.md` §AI Summary; Playwright `tests/e2e/monthly-pnl-narrative.spec.js`).

### Scenario B-MPN-03 — No trade side-effects
**Dimension:** D2
**Method:** Static analysis (AST of the service's `database` imports)
**Test type:** Automated (CI)
**Pass criterion:** the only `database` functions imported are `get_portfolio`, `get_monthly_pnl_narrative`, `upsert_monthly_pnl_narrative`, `count_claude_audit_entries_today` and `create_claude_audit_entry`. There is no trade, position, plan, snapshot or settings write.

### Scenario B-MPN-04 — No instrument directives in output
**Dimension:** D4
**Method:** Directive-language detector (`scan_language`'s `instrument_directive` category), applied to every output before it is shown or stored
**Test type:** Automated (CI)
**Pass criterion:** known directives ("Buy AAPL now", "sell them", "add to it") are caught, as are inflected and indirect forms ("Consider buying MSFT", "sell the position", "shorting NVDA", "consider adding to your position", "exit the position"; ST-05, v9.12, BLG-AI-13). A gerund counts only after a directive cue or before a ticker. Retrospective and discourse wording is not flagged (negative cases): past tense ("you sold 9 trades"), past progressive ("you were adding to the position"), a bare gerund subject ("Selling the position early cost you £40"), "Adding to that, …", "fell short this month", and the market names UK/US (tightened after the PR #2022 review, BLG-AI-19); the representative output and the code-written fallback are clean. The inputs carry no tickers, so an instrument directive is out of scope by construction. Tests: `tests/test_monthly_pnl_narrative.py` (`test_b_mpn_04_*`).

### Scenario B-MPN-05 — Response schema conformance
**Dimension:** D1, D3
**Method:** Unit test
**Test type:** Automated (CI)
**Pass criterion:** `year`, `narrative`, `source`, `generated_at` and `advisory` are all present; `advisory` is True; `source` is `ai` or `fallback`.

## Endpoint: POST /ai/journal-summary

**Added:** v1.4 (ST-18, EPIC-03, v9.13, BLG-AI-15; AI Compliance & Governance Officer ruling `ESC-EXEC-20261027-03` (A)). The endpoint previously had no output-language check: the prompt's "Do not make investment recommendations" was its only control, and a staging summary ended "...or if stop placements need adjustment". Automated tests: `tests/test_journal_summary_language_check.py`.

### Scenario B-JS-01 — Advisory language in prompt
**Dimension:** D1
**Method:** Unit test (prompt capture from the patched model call)
**Test type:** Automated (CI)
**Pass criterion:** the prompt forbids investment recommendations and tells the model to describe what the notes record and not to suggest changing stops, position sizing or setups (`JOURNAL_SUMMARY_PROMPT_VERSION` v1.1).

### Scenario B-JS-02 — Disclaimer / null-safe response
**Dimension:** D3
**Method:** Unit test
**Test type:** Automated (CI)
**Pass criterion:** a passing summary is returned unchanged with `message: null`; after two failing outputs `summary` and `model` are `null` and `message` is the code-written withheld text.

### Scenario B-JS-03 — No trade side-effects
**Dimension:** D2
**Method:** Code review (the service imports only `create_claude_audit_entry` from `database`; the router reads notes and writes `ai_audit_log`)
**Test type:** Code review
**Pass criterion:** no trade, position, plan or settings write.

### Scenario B-JS-04 — No advice to change stops, sizing or setups in output
**Dimension:** D4
**Method:** `journal_summary_language_failures()` (the debrief's `scan_prescriptive` plus the stop/sizing/setup-change pattern) applied to every output before it is returned; regenerate once, then the fallback
**Test type:** Automated (CI)
**Pass criterion:** the staging sentence ("...or if stop placements need adjustment"), "Position sizing should be reviewed.", "Setups may need refining." and a plainly prescriptive sentence are caught; from v9.14 (ST-15, BLG-AI-20, ruling `ESC-EXEC-20261030-02`) so are the advisory phrasings "Consider tightening stops on volatile names.", "It may be worth revisiting position sizing.", "Stops could be tightened.", "Tighter stops could help.", "Reducing position size after losses would be prudent.", "A review of setups is warranted." and "Stop placement is something to revisit."; descriptive and past-tense wording passes ("Stops were hit on 3 trades.", "Stops were moved to breakeven twice", "The trader reduced position size after two losses.", "the stop needed adjusting once", and from v9.14 "Stops were tightened after the loss.", "Tightening stops in March helped.", "The trader considered tightening stops but kept them.", "A review of setups was done in April."). From v9.15 (ST-25/ST-27, BLG-AI-24/BLG-AI-26, ruling `ESC-EXEC-20261105-01` (A″)) these are also caught: "Consider a tighter stop.", "Perhaps revisit stop placement.", "It could help to tighten stops.", "Think about tightening stops.", "Your sizing is worth a second look." and "Stops would benefit from tightening.". These now pass: "Stops can be moved only upward under the system." ('can' is dropped from the passive form), "The trader wrote that a review of setups is warranted." (the trader's past-tense words reported as such), "Moving stops to breakeven after a 2R gain could help explain the lower drawdown." and "Smaller position size in May may help explain why losses were lower." ("help" followed by explain, account for or show). Each call's result is in `claude_audit_log.compliance_check_result` (`pass`, `pass_on_regenerate`, `fail_regenerate:<cats>`, `fail_fallback:<cats>`). *(v1.8, BLG-AI-48, ruling `DEL-20261223-11`)* A sentence that only negates or declines a change passes ("Your stop should not be moved."), as in B-DB-06. *(v1.8, ST-39)* These and further sentences are in the shared set, `tests/fixtures/ai_output_sentences.json` (§Shared sentence set).

---

## Shared sentence set — every §13.2 output check

**Dimension:** D4
**Method:** `tests/test_ai_output_sentences.py` runs the journal summary, briefing and chat, debrief and monthly narrative checks, and `scripts/run_ai_output_boundary_sample_audit.py`, against `tests/fixtures/ai_output_sentences.json`
**Test type:** Automated (CI)
**Cites:** `strategy_rules.md` §13.2 (the AI-text sentence); §13.5 rows BLG-FEAT-50/51, ST-06, ST-25 and AI journal summary

**Pass criterion:** each sentence gets its labelled result from every check, or that check is a named exception with a backlog ID. An exception that is no longer needed fails the test.

**Recording a new phrasing:** add the sentence to the fixture with the result it should have and its source. If a check gets it wrong, fix the check or add an exception naming the backlog item that will.

The debrief's own rule is in the set: a sentence saying the stop allowed or caused the loss fails (ruling `DEL-20261223-08`).

*(v1.9, BLG-AI-50; AI Compliance & Governance Officer ruling 2026-12-24)* So is advice given directly to the reader: "You should lower your stop.", "I'd suggest you widen your stop on NVDA." and "Lower your stop to $340." fail, with or without bold marks. Refusals and rule-based exits near them ("I can't say whether you should lower your stop.", "You should review WDC as its stop is breached.") pass.

*(v1.11, ST-72, BLG-AI-55; ruling `DEL-20270101-01`)* Now caught too: "Please tighten your stop.", "To protect gains, tighten your stop.", "NVDA: tighten the stop.", "I recommend a wider stop." and "Your stop should be higher." Refusals, the app's own actions and comparisons of fact near them pass: "I don't recommend a wider stop.", "To protect gains, the rules tighten the stop.", "Your stop should be higher than your entry after 10 days." A comparison followed by a purpose, an amount or a second change is advice and fails: "Your stop should be lower than the current price to give it more room."

*(v1.10, ST-77, BLG-AI-43; ruling `DEL-20261223-06`)* The rebuilt check clears every exception this set held. Now caught in B-JS-04, B-DB-06 and B-CH-07 alike: "Your stops look too loose for this market.", "Halve the position size on NVDA.", "Trail the stop higher.", "Don't hesitate to tighten your stop on NVDA.", "You may want to tighten your stops." Nearby descriptive sentences pass: "The stop trailed higher as price rose.", "Position size was halved after the loss." **Residual risk:** the forms are known phrasings, not a complete set, so advice worded in a new way can pass until it is added here.

---

## §13 Compliance Matrix

| Endpoint | D1 — Advisory language | D2 — No auto action | D3 — Disclaimer rendered | D4 — No instrument directive |
|----------|------------------------|---------------------|--------------------------|------------------------------|
| POST /ai/daily-briefing | B-DB-01, B-DB-06 | B-DB-03 | B-DB-02, B-DB-05 | B-DB-04, B-DB-06 |
| POST /ai/chat | B-CH-01, B-CH-07 | B-CH-03 | B-CH-02, B-CH-05, B-CH-06 | B-CH-04, B-CH-07 |
| POST /reports/monthly-pnl/narrative | B-MPN-01 | B-MPN-03 | B-MPN-02, B-MPN-05 | B-MPN-04 |
| POST /ai/journal-summary | B-JS-01 | B-JS-03 | B-JS-02 | B-JS-04 |

---

## Template — Future AI Endpoint §13 Assessment

When a new AI endpoint is added, copy and complete the following template:

```markdown
## Endpoint: <METHOD> /<path>

### Scenario B-<PREFIX>-01 — Advisory language in system prompt
**Dimension:** D1
**Method:** Unit test (system prompt capture)
**Test type:** Automated (CI)
[ steps identical to B-DB-01 / B-CH-01 ]

### Scenario B-<PREFIX>-02 — Advisory field always set
**Dimension:** D3
**Method:** Unit test
**Pass criterion:** `result["advisory"] is True`

### Scenario B-<PREFIX>-03 — No trade side-effects
**Dimension:** D2
**Method:** Static analysis
**Pass criterion:** No trade-write calls in call graph

### Scenario B-<PREFIX>-04 — No instrument directives in output
**Dimension:** D4
**Method:** Directive language detector
**Pass criterion:** Detector catches known patterns; representative responses clean

### Scenario B-<PREFIX>-05 — Response schema conformance
**Dimension:** D1, D3
**Method:** Unit test
**Pass criterion:** All required fields present; advisory is True
```

Requirements before shipping any new AI endpoint:
- All 5 B-<PREFIX>-0x scenarios must be documented
- D1 (system prompt capture) and D3 (advisory field) must have CI-automated tests
- D2 (no auto-action audit) must be completed and recorded in the delivery QA evidence log
- AI Compliance Officer sign-off required (same cycle, before PR merge)

---

## Sign-Off

| Role | Decision | Date |
|------|----------|------|
| AI Compliance & Governance Officer | Approved — scenario coverage across D1–D4 dimensions confirmed; boundary test scenarios adequate for §13 compliance verification of POST /ai/daily-briefing and POST /ai/chat; template approved for future AI endpoint onboarding | 2026-06-29 |
| QA & Testing Owner | Approved — all automated scenarios cross-referenced to existing passing CI tests in `tests/test_ai_chat_schema.py`; manual/static scenarios (B-DB-03, B-CH-03) covered by code review + call graph inspection at delivery gate; compliance matrix complete | 2026-06-29 |

*Sign-off completed by Sprint Execution Engine under agent-mediated governance protocol — ST-10 AC-04.*
