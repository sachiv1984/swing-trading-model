**Owner:** API Contracts & Documentation Owner
**Class:** Canonical (Class 1)
**Status:** Canonical
**Version:** 1.56
**Last Updated:** 2027-01-01 (ST-74, EPIC-05, v9.23, BLG-AI-56 — a stop in grace is said to be held by rule, not "not recalculated since entry"); prior — 2027-01-01 (ST-72, EPIC-05, v9.23, BLG-AI-55 — §13.2 trading-change check catches plain advice after an opening, a recommendation or "should be"); prior — 2026-12-30 (ST-79, EPIC-06, v9.22, BLG-AI-51 — chat states stop breaches and the gap to the stop; `stop_breach` note); prior history retained — see prior entries in version control
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md

---

# AI Endpoints — API Contract

This document specifies AI-powered endpoints for the Momentum Trading Assistant.

All AI output is **display-only** and must NOT be used as input to any signal, scoring, compliance, or recommendation calculation. This constraint is mandated by SRB-v1.7 (2026-03-02) and is a hard architectural rule.

---

## Table of Contents

- [POST /ai/journal-summary](#post-aijournal-summary)
- [POST /ai/daily-briefing](#post-aidaily-briefing)
- [POST /ai/chat](#post-aichat)
- [POST /ai/chat/{answer_id}/rating](#post-aichatanswer_idrating)
- [POST /ai/check-daily-cost](#post-aicheck-daily-cost)
- [POST /ai/check-endpoint-anomalies](#post-aicheck-endpoint-anomalies)
- [GET /ai/claude-audit-log](#get-aiclaude-audit-log)
- [GET /ai/monthly-cost](#get-aimonthly-cost)
- [GET /ai/monthly-cost-by-feature](#get-aimonthly-cost-by-feature)

---

## POST /ai/journal-summary

Accepts a set of closed trade IDs or a date range, retrieves the associated journal entry/exit notes, and calls an external LLM API to produce a plain-text summary of themes and patterns across those notes. Returns summarised text.

**§13 Status:** CONDITIONALLY COMPLIANT — SRB-v1.7 (2026-03-02). AI output is read-only display; it does not feed into any signal, scoring, or recommendation pipeline.

**Idempotency**

- Read-only — no trade or database state is modified. Safe to repeat; each call independently re-summarises the same input via a fresh LLM call (no caching, no dedup).

### Request

```
POST /ai/journal-summary
Content-Type: application/json
```

#### Request body

```json
{
  "trade_ids": ["3fa85f64-5717-4562-b3fc-2c963f66afa6", "9b2e7c1d-0a4f-4e6b-8d3c-5f1a2b3c4d5e"],
  "date_from": "2026-01-01",
  "date_to": "2026-03-31"
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `trade_ids` | array of string (UUID) | Optional | Specific closed trade IDs (`trade_history.id`) to summarise. If provided, `date_from`/`date_to` are ignored. Integers and non-UUID strings are rejected with HTTP 422. |
| `date_from` | string (YYYY-MM-DD) | Optional | Start date for trade filter (inclusive). Used when `trade_ids` not provided. |
| `date_to` | string (YYYY-MM-DD) | Optional | End date for trade filter (inclusive). Used when `trade_ids` not provided. |

At least one of `trade_ids` or a date range (`date_from` and/or `date_to`) must be provided. If neither is provided, returns HTTP 422.

Only closed trades (with `exit_date` set) are included in the summary. If no matching trades are found, returns HTTP 200 with `summary: null` and `message` explaining the absence.

### Response — 200 OK

```json
{
  "summary": "Across the selected trades, recurring themes include...",
  "trade_count": 8,
  "model": "claude-haiku-4-5-20251001",
  "cached": false,
  "message": null
}
```

| Field | Type | Description |
|-------|------|-------------|
| `summary` | string or null | LLM-generated summary text. `null` if no journal notes found or LLM unavailable. |
| `trade_count` | integer | Number of closed trades whose notes were included. |
| `model` | string | LLM model identifier used. |
| `cached` | boolean | Reserved for future caching; always `false` in v1.0. |
| `message` | string or null | Informational message when `summary` is null (e.g. "No journal notes found for the selected trades."). |

### Response — 200 OK when the LLM is unreachable

When the external LLM API is unreachable or returns an error, the endpoint returns HTTP 200 with `summary: null` and a `message` field. It does not propagate a server error.

```json
{
  "summary": null,
  "trade_count": 0,
  "model": null,
  "cached": false,
  "message": "AI summarisation is currently unavailable. Please try again later."
}
```

*(Heading corrected v9.11, ST-32, BLG-SPEC-175: it previously named a 503 status, but the endpoint returns HTTP 200 with this body. This is an informational response, not an error envelope.)*

### Response — 200 OK when the summary fails the language check

*(ST-18, v9.13, BLG-AI-15; AI Compliance & Governance Officer ruling `ESC-EXEC-20261027-03` (A).)* Every model output is checked before it is returned. *(v1.46, BLG-AI-48)* A sentence that only negates or declines a change ("Your stop should not be moved.") passes, by the rule in `POST /ai/daily-briefing` check 4, but not when another change word is left outside the negated or declined phrase, in a summary this check would otherwise fail: "Your stop should not be moved. The market should reduce its losses." fails here only. It fails on the debrief's prescriptive scan (`scan_prescriptive`) or on wording that suggests changing stops, position sizing or setups: a subject (stop(s), stop-loss, stop placement/level/distance, position size/sizing, setup(s)), then within 40 characters a present-tense or modal word (needs, should, ought, requires, warrants, may/might need, could use), then within 25 characters a change verb (adjust, change, tighten, widen, loosen, revise, revisit, reconsider, rethink, review, modify, refine, move, reduce, increase, cut, lower, raise), in one sentence. From v9.14 (ST-15, BLG-AI-20; ruling `ESC-EXEC-20261030-02`) it also fails, as `trading_change`, on advisory phrasings with the same subjects and change verbs: "consider/try" + change verb + subject ("Consider tightening stops"); "worth" + change verb ("worth revisiting position sizing", "Stops are worth revisiting"); subject + modal + "be" + change verb ("Stops could be tightened"); a change gerund, "review/revision/rethink of" or "tighter/wider/smaller/larger/lower/higher" before the subject, then "would/could/might/may be prudent/wise/better/sensible/helpful/advisable", "could/may/might/would help" or "is/are warranted/needed/advisable/recommended" ("Tighter stops could help.", "A review of setups is warranted."); and subject + "is/are something to" + change verb. From v9.15 (ST-25/ST-27, BLG-AI-24/BLG-AI-26; ruling `ESC-EXEC-20261105-01` (A″)): the passive form no longer takes "can" ("Stops can be moved only upward" passes); "could/may/might/would help" does not match when followed by explain, account for or show; a match after a past-tense reporting clause in the same sentence or clause ("The trader wrote that …", also noted, recorded, said, mentioned, commented, felt, thought, believed, concluded) passes — from v9.20 only when the speaker is the trader, you, or the notes or journal (after the, your or the trader's, or opening the clause — "the review notes" are not the trader's; "I" and "my notes" are the model's and are not exempt); a match that starts inside the reported clause does not cover advice after the break ("The trader noted that stops were fine, but stops should be tightened." fails), and only up to a ", so", ", but", ", therefore", ", yet" or ", and" after the reported clause, so "Overall, the review concluded that position sizing should be reduced." and "The trader noted that losses were small, so consider tightening stops." fail (A‴ (2)); and five more forms fail. They are: "consider/try/think about" + comparative + subject ("Consider a tighter stop."), and "think about" + change verb + subject. Then a sentence- or clause-initial imperative change verb, optionally after a bullet ("-", "*", "•", "1." or "1)") or after "perhaps/maybe" ("Perhaps revisit stop placement."). From v9.20 (A‴ (1), as clarified twice on 2026-12-21 after the pre-commit reviews) this form keeps its 40-character reach but does not match when the word right after the verb shows the first word is a noun: was, were, has, had, of, in or to; "notes"/"note" followed by a reporting verb (mention, say, show, record, …); or "from" followed within 30 characters by a past-tense verb directly before the subject (the verb after a plain word, not "from" or a determiner, and the subject not followed by "to", so "Move from a fixed stop to a trailing stop." fails). So "Change from fixed to trailing stops.", "Review is needed on stop placement." and "Adjust notes on stop placement." still fail, while "Review notes mention stop placement several times.", "Change was made to stops in April." and "Increase from 1% risk lifted position size." pass while "Tighten trailing stops." and "Reduce NVDA's position size." fail. It takes "lower" only after "perhaps/maybe", and "cut" only after "perhaps/maybe" or at the start of a bullet or numbered item, so "Lower stops led to fewer exits." and "Cut position size after the March drawdown, per the notes." pass, and "Perhaps cut position size." and "- Cut position size on NVDA." fail. Then "could/may/might/would help to" + change verb + subject; subject + "is/are" (or "may/might/could/would be") "worth a/another (second/closer/fresh) look"; and subject + modal + "benefit from" + change gerund ("Stops would benefit from tightening."). **Sentence ends (v9.20, A‴ (3)):** ".", "!", "?" and ";" end a sentence or clause, except in "e.g.", "i.e.", "etc.", "vs." and "approx."; a single line break does not end one, while a blank line, or a line break followed by a bullet or numbered item, does. So "Stops, e.g. on breakouts, could be tightened." and "Consider tightening\nstops." fail; "Exits varied, e.g. cut size on two setups after the March losses." and "The trader noted that\nstops could be tightened." pass. A line start is still tried for the sentence-initial imperative, so "Entries were fine\nTighten stops." fails as before. The sentence-initial imperative is also tried after any of those abbreviations ("Exits varied, e.g. tighten your stops." fails); an imperative ("consider …", a change verb) straight after a line break or abbreviation is not covered by an earlier reported clause, while a lowercase modal continuation is ("The trader noted that entries were fine\nstops should be tightened." passes, as ruled); an item number at a line start, after a bullet, after a word and colon, or after a sentence end on the same line (and a single digit between a word and a capital) starts a new sentence, so "Entries were fine. 1. Cut position size." fails in the briefing and chat as in the journal summary ("…noted that entries were fine: 1. Consider tightening stops." fails); and the "." of a line-leading item number ("1.") is not a sentence end. A line break or one of those abbreviations followed by a capital letter starts a new sentence for the sentence-initial imperative, and ends the reported-speech exemption; it also ends a gap, except that a ticker after an abbreviation does not ("Stops on breakouts, e.g. NVDA, could be tightened." fails). In the briefing and chat, any line break or abbreviation ends a declined-suggestion clause, as before v9.20. So "The trader noted that entries were fine\nTighten your stops." and "Entries were fine, setups etc. Tighten your stops." fail (clarification, 2026-12-21). The same sentence ends apply to the briefing and chat check below. Past tense ("needed", "reduced", "were tightened", and from v9.20 a sentence-initial "Cut …" not after "perhaps/maybe") is descriptive and passes; before v9.20 a sentence-initial past-tense "Cut …" failed (BLG-AI-31). *(ST-18/ST-19, v9.20, BLG-AI-30/BLG-AI-31; AI Compliance & Governance Officer ruling `ESC-EXEC-20261221-02` (A‴), amending (A″); §13 answer: narrows and tightens the check §13.2's AI-text sentence and the §13.5 AI journal summary row rely on; no §13 clause changes.)* **How the check is built (v1.52, ST-77, BLG-AI-43; `backend/services/trading_change_check.py`):** the text is split once into sentences, and each sentence into the model's own, reported and declined clauses, by the rules above; every form then runs on each own clause. All ruled results are unchanged (the pinned corpus did not move). A "." inside a number or ticker ("1.5%", "BARC.L") does not end a sentence. Reported speech also covers words quoted straight after the speaker (`You wrote: "stops could be tightened".`) and a closing attribution to the trader, you or the notes ("Stops … would benefit from tightening, the trader wrote."), which covers the last clause only; "as the trader noted" does not exempt advice. **Forms added (ruling `DEL-20261223-06`: each sentence's label in `tests/fixtures/ai_output_sentences.json`):** "you might/could/may want to" + change; "it would be wise/better … to" + change; "one option is to" + change; "going forward", "note:" and similar lead-ins before an imperative; "use/trade/keep" + a tighter, smaller, closer or half size or stop; "a tighter stop is better / worth considering"; "could help" + change without "to"; "can be" + change + "to limit/protect/…"; "stops look too loose/tight/…"; halve, double, trim, shrink, scale and trail; "don't hesitate to" and "why not" + change; and a pronoun or bare gerund whose nearest earlier subject, in the same sentence or the one before, is a stop, position size or setup ("…should not be widened; it should be tightened.", "Tightening it would help."). "It could move lower", which may be the price, passes. A failing output is regenerated once; if the second also fails, the endpoint returns HTTP 200 with:

```json
{
  "summary": null,
  "trade_count": 8,
  "model": null,
  "cached": false,
  "message": "The AI summary was withheld because it did not pass the advisory-language check. Your journal notes are unchanged; please try again later."
}
```

### Error responses

| Status | Condition |
|--------|-----------|
| 422 | Neither `trade_ids` nor a date range provided, or a `trade_ids` element is not a UUID string (e.g. an integer). |
| 401 | Missing or invalid API key. |

### Implementation constraints (hard rules — SRB-v1.7)

- AI summary output **must not** be stored in the database or used as input to any calculation.
- External LLM API key must be read from environment variable `ANTHROPIC_API_KEY`. No secrets in code.
- Model: `claude-haiku-4-5-20251001` (`ai_models.CLAUDE_HAIKU_4_5`, `MODEL_VERSION`). The endpoint is Haiku-only: there is no override, by environment variable or argument (`docs/governance/ai_model_version_pinning_policy.md` prohibits runtime overrides), so the audit row's Haiku cost rates below always match the model called. (v9.16 ST-21, BLG-SPEC-195: the "Override via `AI_MODEL` env var" sentence described an override removed in v4.2.)
- If LLM API is unreachable: return HTTP 200 with `summary: null` and informational `message`. Do not raise HTTP 500.
- Endpoint is read-only: no trade data is modified.
- **Claude audit row (ST-06, v9.12, BLG-OPS-183):** each model call writes one `claude_audit_log` row: `endpoint` `POST /ai/journal-summary`, the model ID, `prompt_version` (`v1.1` from ST-18; `v1.0` before), tokens, `cost_usd` (Haiku 4.5 at $1/M input and $5/M output tokens), `latency_ms`, `prompt_hash` (SHA-256 of an empty system prompt plus the prompt, first 16 hex characters) and `response_length`. A call that fails after retries writes a row with `compliance_check_result = 'model_call_failed'` and no cost. No summary text is stored, so the "must not be stored" rule above still holds. Before v9.12 the journal summary wrote only `ai_audit_log`, which has no cost column, so its spend was missing from the daily cost alert, `GET /ai/monthly-cost`, `GET /ai/monthly-cost-by-feature` and the endpoint anomaly check. An audit failure is logged and never affects the summary.
- **Language check result (ST-18, v9.13):** each row's `compliance_check_result` is `pass` (first output passed), `pass_on_regenerate` (second output passed), `fail_regenerate:<categories>` (first output failed; a second call follows) or `fail_fallback:<categories>` (second output failed; the fallback above is returned), with categories `prescriptive` and/or `trading_change` joined by `+`. `model_call_failed` is unchanged. Logs carry the categories only, never summary text. The boundary-sample hook receives each attempt's raw output. The prompt tells the model to describe what the notes record and not to suggest changing stops, position sizing or setups (`JOURNAL_SUMMARY_PROMPT_VERSION` v1.1).

---

## POST /ai/daily-briefing

Assembles a read-only context object from live portfolio state and calls `claude-sonnet-4-6` to produce a plain-English daily summary and ordered action list. Advisory-only — display-only, not integrated with any trade execution path.

**§13 Status:** PASS — SRB-v1.7. LLM output is advisory-only, display-only. Does not modify positions, signals, or trade plans. See `docs/product/decisions/decisions--2026-06-24__release-v6.2--BLG-FEAT-50-51-section13-review.md`.

**System prompt (`BRIEFING_PROMPT_VERSION` v1.1, ST-07, BLG-AI-09, v9.11; v1.2, ST-08):** the model-facing instruction states that the output is advisory only, that the model cannot execute trades and nothing it writes is acted on automatically, and that each action item is a recommendation for the user to decide on, never an instruction. Before v1.1 only the response payload (`advisory: true`) and the UI (`AiDisclaimer`) carried the boundary. The version is logged to `claude_audit_log.prompt_version` and pinned by `tests/fixtures/ai_prompt_template_golden_fixtures.json`; the chat prompt is versioned separately (`CHAT_PROMPT_VERSION`).

**Stop recalculation time (ST-08, BLG-BE-141, v9.11; briefing v1.2, chat v1.1):** each position line in the briefing and chat context carries the time its stop was last recalculated (`positions.stop_calculated_at`, DS-22). When that is NULL, a position in its grace period reads "initial stop, held during the grace period (Day 3 of 10)", counting the entry day as Day 1, without the bracket when the day is not known; after grace it reads "stop not recalculated since entry" (*v1.56*, ST-74, BLG-AI-56; AI Compliance & Governance Officer ruling 2027-01-01, `DEL-20270101-02`). Both system prompts tell the model to state that time, or that the stop is held during the grace period, whenever it mentions a stop or a stop breach (briefing and chat v1.7). This is a prompt-side control: a model response that omits the time is not rejected. Asserted by `tests/test_ai_stop_recalculation_time.py`.

**Story:** ST-06 (BLG-FEAT-50, EPIC-02, v6.2)

**Idempotency**

- Read-only — no writes to `positions`, `signals`, `trade_plans`, or any strategy table. Safe to repeat, subject to the endpoint's own 10 req/min rate limit.

### Request

```
POST /ai/daily-briefing
Content-Type: application/json
```

No request body required.

### Response — 200 OK

```json
{
  "summary": "Your portfolio has 3 open positions. NVDA is near its trailing stop — monitor closely today. Markets are risk-on with two strong new signals.",
  "summary_notes": [
    { "kind": "stop_time", "text": "NVDA stop last recalculated 2026-06-24 22:30 UTC." }
  ],
  "actions": [
    { "type": "MONITOR", "ticker": "NVDA", "description": "Within 3% of trailing stop — watch closely.",
      "description_notes": [{ "kind": "stop_time", "text": "NVDA stop last recalculated 2026-06-24 22:30 UTC." }] },
    { "type": "ENTER", "ticker": "AAPL", "description": "Rank #1 momentum signal today.", "description_notes": [] }
  ],
  "generated_at": "2026-06-25T08:30:00Z",
  "advisory": true,
  "model": "claude-sonnet-4-6"
}
```

| Field | Type | Description |
|-------|------|-------------|
| `summary` | string or null | Plain-English portfolio summary (2–4 sentences): model text only. `""` when withheld (check 4). `null` if LLM unavailable. |
| `summary_notes` | array | *(v1.45)* Code-written notes for `summary` (§App-written notes). `[]` when there are none. |
| `actions` | array | Ordered action list. Empty array if no actions or LLM unavailable. |
| `actions[].type` | string | One of: `EXIT`, `ENTER`, `MONITOR`, `HOLD`. |
| `actions[].ticker` | string | Ticker symbol the action applies to. |
| `actions[].description` | string | Human-readable description of the action: model text only. `""` when withheld (check 4). |
| `actions[].description_notes` | array | *(v1.45)* Code-written notes for `description` (§App-written notes). `[]` when there are none. |
| `generated_at` | string (ISO 8601) | UTC timestamp of generation. |
| `advisory` | boolean | Always `true`. Client must verify this field; render error if absent or false. |
| `model` | string or null | Model identifier used. `null` if LLM unavailable. |
| `error` | string or null | Error message when LLM unavailable (`summary` will be `null`). |

### App-written notes

*(v1.45, ST-08, v9.21, BLG-UX-07.)* Text that code writes about a model answer is returned beside the model's text, never inside it, so a client can show who wrote what. `summary_notes`, `actions[].description_notes` and, on `POST /ai/chat`, `response_notes` are lists of `{ "kind", "text" }`, in display order:

| `kind` | Written when | `text` |
|--------|--------------|--------|
| `stop_time` | Check 2: the field cites a stop without its recalculation time. One note per ticker | `<TICKER> stop last recalculated YYYY-MM-DD HH:MM UTC.`; with no time, `<TICKER>'s stop is its initial stop, held during the grace period (Day <n> of 10).` in grace and `<TICKER> stop not recalculated since entry.` after it (*v1.56*) |
| `stop_breach` | *(v1.54, chat only)* The answer is about a position whose stored price is at or below its stop and does not say so. One note per position, before any `stop_time` note | `<TICKER>'s price is at or below its stop.`, followed in grace (days 0–9) by ` Stops are not enforced during the grace period.` |
| `ticker_outside_context` | Check 3: the summary names a ticker outside the context. After any `stop_time` notes | `<TICKER> is not one of your open positions or today's top signals.` or `<T1>, <T2> are not among your open positions or today's top signals.` |
| `withheld` | Check 4: the field's text was withheld. The field is `""` and this is its only note | The withheld text given in check 4 |

Before v1.45 these texts were appended to, or replaced, the model's text, in brackets.

### Context assembled by backend

- Current portfolio state: open position count, "available cash £X", and "starting capital £Y" only when `initial_cash` is above 0 (ST-03, v9.12, BLG-AI-12 — the earlier "cash £X of £Y" was read as a target cash level)
- Per-position: ticker, market, current price, trailing stop with its last recalculation time (ST-08, v9.11), risk-off flag, and a stop-breach flag that says grace is running on days 0–9 (`strategy_rules.md` §6.2; before v1.46 the entry day was not counted as grace, BLG-BE-252). *(v1.43, ST-15, BLG-AI-42; `BRIEFING_PROMPT_VERSION` v1.5)* Price and stop are written with the market's own symbol (`$` for US, `£` for UK), since `positions.current_price` and `current_stop` are stored in the market's currency; before v9.20 both were written with `£`
- Today's top-5 momentum signals (most recent signal date)
- Market regime: SPY and FTSE MA200 status
- Month-end rebalance check

### Post-generation checks (code-authored, deterministic)

Applied to the parsed model output before it is returned. The boundary-sample hook (§AI Output Boundary-Language Sampling Hook) always receives the raw model output, before any check.

1. **Actions limited to context tickers (ST-02, v9.12, BLG-AI-11).** An action is returned only if its `ticker` is an open position or one of the top-5 signals in the context. Tickers are compared in normalised form: upper case, with a trailing `.L` removed, so `VOD` matches a held `VOD.L` and the reverse (ST-15, v9.13, BLG-AI-17). Any other action, including one with no ticker or a placeholder such as `NEW_SIGNAL`, is dropped and logged as a warning (type and ticker only). The system prompt also tells the model that actions may only name snapshot tickers (`BRIEFING_PROMPT_VERSION` v1.3).
2. **Stop recalculation time (ST-04, v9.12, BLG-AI-10; AI Compliance & Governance Officer ruling `ESC-EXEC-20261013-01`).** `summary` and each `actions[].description` are checked separately. A sentence containing "stop"/"stops" cites a stop, attributed to each open-position ticker it names (whole word) and, for an action, to the action's own `ticker`. Attribution uses the same normalised form as check 1, so "VOD" in the text cites a held `VOD.L` (ST-15, v9.13); the note names the ticker as held. If that position's `stop_calculated_at` date (`YYYY-MM-DD`) appears nowhere in the field, or, when it is NULL, the field does not say that the initial stop is held during the grace period (in grace) or "not recalculated since entry" (after grace; *v1.56*), code adds a `stop_time` note to the field's notes (§App-written notes), once per ticker. Model text is never edited or removed. A stop citation with no attributable ticker is logged and no note is added. Each miss is logged as a warning (endpoint, field, ticker, action, prompt version; never response text). The check fails open: an error returns the model text unchanged. The time, in the note, in the context sent to the model and in the date compared here, is `stop_calculated_at` converted to UTC; a naive value is treated as UTC (ST-20, v9.14, BLG-BE-165).
   - `claude_audit_log.compliance_check_result` for the call: `pass` (no miss), `stop_time_missing_appended`, `stop_time_missing_unattributed` (only unattributed misses), or `stop_time_check_error`. It is `NULL` when the model response could not be parsed (the fallback is returned, as before).
3. **Summary tickers outside the context (ST-17, v9.13, BLG-AI-16; AI Compliance & Governance Officer ruling `ESC-EXEC-20261027-02` (B)).** The raw model `summary` is scanned for ticker-like tokens (`[A-Z][A-Z0-9_]{1,14}`, optional `.X`/`.XX` suffix, whole word). A token is known if, normalised as in check 1, it is an open position or a context signal; or it appears as a whole word in the context sent to the model; or it is in the code's `_NON_TICKER_WORDS` list (UK, US, USD, GBP, GBX, EXIT, ENTER, MONITOR, HOLD, ATR, ETF, AI, UTC, SPY, FTSE, RISK, OFF, STOP, BREACH, OK, YTD; and, from v9.14 ST-16 (BLG-AI-21), the indicator, earnings, macro and exchange acronyms RSI, MACD, EMA, SMA, VWAP, EPS, PE, IPO, CEO, CFO, GDP, CPI, PPI, PMI, FOMC, FED, ECB, BOE, NB, NYSE, LSE, NASDAQ; and, from v9.15 ST-26 (BLG-AI-25), the time, chat and abbreviation words EOD, EOW, EOM, IMO, IMHO, FYI, NOTE, TBD, ASAP, Q1, Q2, Q3, Q4, FY, YOY, VIX, GMT, BST; and, from v9.20 ST-15 (BLG-AI-42), MA written with a 1–3 digit period, such as MA200 or MA50, which the chat context's regime lines now carry); or it is one of the four words ruled by context (`_CONTEXT_NON_TICKER_WORDS`) in its usual non-ticker usage. **Ticker collisions (v9.16 ST-20, BLG-AI-28; AI Compliance & Governance Officer ruling `ESC-EXEC-20261110-01`, option (A), with its 2026-11-10 clarification):** PM, MA and ON are also scan-universe tickers (Philip Morris, Mastercard, ON Semiconductor), and AM is ruled with PM. Each is a non-ticker only in its usual usage, read from the text directly before it: PM and AM after a clock time, an hour 1–12 with optional minutes ("3 PM", "3:30 PM", "9 AM"; not "100 PM shares" or "Q3 PM"); MA after a number or period ("200 MA", "50-day MA") or a determiner (the, its, a, an, their: "above the MA"); ON after RISK ("RISK ON"). Anywhere else it is a ticker: "PM rallied after earnings." is caveated unless PM is held, a context signal or in the context. Before v9.16, AM, PM, MA and ON were unconditional non-ticker words. Other entries that are listed symbols outside the scan universe (IMO, NOTE, BST) stay unconditional. For any other token, code adds one `ticker_outside_context` note to `summary_notes` (§App-written notes), naming each token once in order of first appearance. Model text is never edited. Each hit is logged as a warning (endpoint, field, token, `action=caveat_appended`, prompt version; never response text). The check fails open. `compliance_check_result` keeps the stop-time value and adds the result: `ticker_outside_context_appended` when the stop-time value is `pass`; otherwise `<stop-time value>+ticker_outside_context_appended`; on a check error `<stop-time value>+ticker_check_error`. `actions` are still governed by check 1. `BRIEFING_PROMPT_VERSION` stays v1.3.

4. **§13.2 parameter-change check (ST-39, v9.18, BLG-AI-29; AI Compliance & Governance Officer ruling `ESC-EXEC-20261120-01`, (1)(a) and (2)(A)).** `strategy_rules.md` §13.2 says AI-written text describing the user's data, naming the daily briefing, must not suggest changing stops, position sizing, setups or any other strategy parameter. The raw model `summary` and each `actions[].description` (after check 1) are checked with the journal summary's `trading_change` category (`trading_change_check.py`, see `POST /ai/journal-summary`): wording that suggests changing stops, sizing or setups fails. The `prescriptive` category does not apply, so a recommendation under the existing rules ("NVDA closed below its trailing stop; the exit rule applies", "You should exit NVDA because it breached its stop") passes. An action's `type` (EXIT/ENTER/MONITOR/HOLD) and `ticker` are never checked.
   - **First output fails:** the model is called once more with the same prompt (one regeneration per request, whatever the number of failing fields). Checks 1–3 apply to the output that is returned.
   - **Second output fails:** each failing field becomes `""` with one `withheld` note (§App-written notes), and the rest of the second output is returned. A failing `summary`'s note is `The AI summary isn't shown because it didn't pass the strategy-advice check. Select Regenerate for a new summary.` A failing action keeps its `type` and `ticker`. Its note for an `EXIT` is a reason from the same position rows the briefing was built from, when one holds: `Exit condition met: market risk-off.` (the position's risk-off flag; it wins when both hold) or `Exit condition met: stop reached.` (price at or below the stop, grace over). Neither applies while a stock split is unconfirmed. For any other action, or when no condition holds, the note is `Description not shown: it didn't pass the strategy-advice check.` No string names the parameter (v1.46, ST-40, BLG-AI-38; ruling `DEL-20261223-09`). Checks 2 and 3 run only on the model text that is kept, never on a withheld field.
   - **Audit:** one `claude_audit_log` row per model call. `compliance_check_result` is `fail_regenerate:trading_change` for a failing first output. For the returned output it is the check 2–3 value, unchanged when the first output passed; prefixed `pass_on_regenerate` when the second output passed; prefixed `fail_fallback:trading_change` when it failed (for example `pass_on_regenerate`, `pass_on_regenerate+stop_time_missing_appended`, `fail_fallback:trading_change`, `fail_fallback:trading_change+ticker_outside_context_appended`). Each failure is logged as a warning (attempt, field names, categories, prompt version; never model text). The boundary-sample hook receives each attempt's raw output.
   - **Negated or declined changes pass** (every §13.2 check from v1.46, BLG-AI-48; ruling `DEL-20261223-11`). The text is checked per sentence (`;` ends a clause). The exemption covers only the negated phrase itself: each "not/never/n't [need to] [be] <change verb>" and "no need to <change verb>" phrase, with a second verb after "or"/"nor" (v1.52: "should not be moved or tightened"), is removed and the rest of the sentence is checked again, so "Your stop should not be moved.", "Your stop shouldn't be moved.", "it does not need to be tightened" and "There is no need to adjust your stop." pass, while advice beside a negation fails ("Consider tightening stops since NVDA has not moved.", "Your stop should be raised, not lowered."). A declined suggestion counts only as "can't/won't/don't/not able to/unable to … suggest/recommend/advise (on)/say whether/if/that", and the text before it, and after any following clause break (but, though, although, however, yet, still, so, instead, which, then or therefore; a comma, dash, colon or opening bracket; a spaced hyphen; or, from v1.52, an "and" after a clause with its own verb, as in "whether losses were small and stops should be tightened"), is still checked: "I cannot suggest whether stops should be tightened." passes; "I can't say whether NVDA will recover, but your stop should be tightened." fails; "I can't recommend changes to your strategy, but your stop could be tightened." fails. Each exempted sentence is logged as a warning (`§13.2 check: endpoint=<endpoint> field=<field> action=negation_exempt`; never model text), so exemptions can be counted at §13.5 re-attestation (confirmed by the AI Compliance & Governance Officer, 2026-11-20; narrowed to that confirmed scope after PR review, 2026-11-20). **Wording that cites a strategy rule is withheld too** ("NVDA's stop should be raised to £460.00 under the trailing rule."): the model is given only the stored stop, never a computed next stop, so the figure cannot be verified (ruling `DEL-20261223-07`, BLG-AI-39). **Advice given directly to the reader fails** *(v1.47, BLG-AI-50; AI Compliance & Governance Officer ruling 2026-12-24)*: "you should/must/need to/ought to/have to/had better" or "I/we would", a change verb, then its object within four words ("You should lower your stop.", "I would raise the NVDA stop."); "I/we [would] recommend/suggest/advise" a change ("I'd suggest lowering your stop."); and "Lower your/the stop" at a sentence start. It passes straight after a question word ("Whether you should lower your stop is set by your rules.") or a denial ("I'm not suggesting you should lower your stop."), and when the subject belongs to another clause ("You should review WDC as its stop is breached."). `**` and `__` marks, and `*` around a word or phrase (v1.48, BLG-FE-375), are removed before the check, so "lower your **stop**" reads as "lower your stop". The journal summary uses the same forms. **Plain advice after an opening, a recommendation or "should be" fails** *(v1.55, BLG-AI-55; AI Compliance & Governance Officer ruling 2027-01-01, `DEL-20270101-01`)*: "Please/Kindly" and a change ("Please tighten your stop."); a change after an introductory phrase and its comma ("To protect gains, tighten your stop.") or after a ticker label ("NVDA: tighten the stop."); a recommended comparative ("I recommend a wider stop.", "I suggest a smaller position size."); and a stop or size that "should be", "must be" or "needs to be" higher, lower, wider or similar ("Your stop should be higher."). These pass: a negated or declined change ("I don't recommend a wider stop."), what the app or the rules do ("Your stop should be higher once the nightly run recalculates it."), and a comparison of fact ("Your stop should be higher than your entry after 10 days."). **The forms are not a complete set.** They cover known phrasings, so advice worded in a new way can still pass (residual risk). `tests/fixtures/ai_output_sentences.json` is the one set of labelled sentences that every §13.2 check and the sample audit run against in CI; a known miss is a named exception there (none since v1.52). To record a new phrasing, add it there. The trading-change forms themselves are shared by all three checks, so the v9.20 ruling (A‴) changes to form (6), reported speech and sentence ends (see `POST /ai/journal-summary`) apply to the briefing and chat too (user decision 2026-12-21); the per-sentence split here uses the same sentence ends.
   - **Regeneration fails:** if the second model call raises or returns an unparseable response after a failing first output, the first output is returned with the terminal fallback above (failing fields withheld), instead of the generic error. The failed call's row is `fail_fallback:model_call_failed` (the monthly narrative's terminal-row convention), so counting `fail_fallback:` rows counts every withheld output; an unparseable second output's row is `fail_fallback:trading_change` (with any check 2–3 value).
   - **Prompt:** the system prompt adds "Recommend actions under the strategy's existing rules only: do not suggest changing stops, position sizing, setups or any other strategy setting." `BRIEFING_PROMPT_VERSION` v1.3 → v1.4.
   - This adds an output-side control to the BLG-FEAT-50/51 §13 review (`decisions--2026-06-24__release-v6.2--BLG-FEAT-50-51-section13-review.md`, Criterion 3 and Binding Condition 5); the regeneration is a further call to the same model within the same request, with no new write path, memory or automation (Binding Conditions 2, 4 and 9 unaffected).

### Rate limiting

| Limit | Scope | Response |
|-------|-------|----------|
| 10 requests/minute | Per client IP | HTTP 429 with `Retry-After` header |

### Response — 429 Too Many Requests

Returned when the per-IP rate limit is exceeded.

```
HTTP/1.1 429 Too Many Requests
Retry-After: 42
Content-Type: application/json
```

```json
{
  "status": "error",
  "message": "Rate limit exceeded. Try again later."
}
```

| Header | Description |
|--------|-------------|
| `Retry-After` | Seconds until the oldest request in the window expires; client should wait this long before retrying. |

### Error responses

| Status | Condition |
|--------|-----------|
| 200 | Always returns 200 when rate limit not exceeded. LLM errors return `summary: null` with `error` message. |
| 401 | Missing or invalid API key. |
| 429 | Rate limit exceeded (10 req/min/IP). `Retry-After` header present. |

### Implementation constraints (SRB-v1.7)

- Uses `claude-sonnet-4-6` model.
- Token usage logged to `claude_audit_log` via `create_claude_audit_entry`.
- No writes to `positions`, `signals`, `trade_plans`, or any strategy table.
- `advisory: true` is always present in the response.
- Rate limit implementation: in-memory sliding-window (`backend/services/rate_limiter.py`). Limit applies per client IP. Single-process scope; sufficient for single-instance Render deployment.

---

## POST /ai/chat

Accepts a user question with optional context (ticker, position_id) and returns a response grounded in the full live portfolio and signal state. Stateless per request — no session memory stored or returned across calls. Advisory-only, display-only.

**§13 Status:** PASS — SRB-v1.7. LLM output is advisory-only, display-only. No integration with trade execution. See `docs/product/decisions/decisions--2026-06-24__release-v6.2--BLG-FEAT-50-51-section13-review.md`.

**§13 review the chat answers to (v1.43, ST-15, BLG-AI-42):** `strategy_rules.md` §13.2's AI-text sentence, which names the chat (AI-written text must not suggest changing stops, position sizing, setups or any other strategy parameter), and the §13.5 re-attestation table's BLG-FEAT-50/51 row (AI Advisory Layer — daily briefing + chat; the v6.2 decision record above). No §13 clause names the market regime or the risk-off flag: both are deterministic data read from `check_market_regime()` and `positions.risk_off_exit` and passed into the context, not new AI behaviour. The post-release review applies (post-ship closure STEP 12.7): 5 real chat answers to regime questions are reviewed and recorded in `docs/governance/ai_output_review.md` (post-merge, tracked by BLG-AI-42).

**Story:** ST-08 (BLG-FEAT-51, EPIC-02, v6.2)

**Idempotency**

- Read-only and stateless — no conversation state or portfolio data is written. Safe to repeat, subject to the endpoint's own 30 req/min rate limit.

### Request

```
POST /ai/chat
Content-Type: application/json
```

#### Request body

```json
{
  "question": "Which of my positions is closest to its trailing stop?",
  "context": {
    "ticker": "NVDA",
    "position_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6"
  }
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `question` | string | Yes | The user's question. |
| `context` | object | No | Optional focus: `ticker` (string) and/or `position_id` (UUID). Injected into system prompt context. |

### Response — 200 OK

```json
{
  "response": "NVDA is currently closest to its trailing stop, sitting 2.8% above the stop level of $450.00.",
  "response_notes": [
    { "kind": "stop_time", "text": "NVDA stop last recalculated 2026-06-24 22:30 UTC." }
  ],
  "advisory": true,
  "model": "claude-sonnet-4-6",
  "answer_id": "3f2b7c1e-9a4d-4e21-8c55-0d6f1a2b3c4d"
}
```

| Field | Type | Description |
|-------|------|-------------|
| `response` | string | AI-generated answer grounded in live portfolio state: model text, or a fixed fallback message. `""` when withheld (§13.2 check below). |
| `response_notes` | array | *(v1.45)* Code-written notes for `response` (`POST /ai/daily-briefing` §App-written notes): `stop_breach`, `stop_time` or `withheld`. `[]` when there are none. |
| `advisory` | boolean | Always `true`. |
| `model` | string or null | Model identifier used. |
| `answer_id` | string (UUID), optional | *(ST-22, v9.13, BLG-FE-208)* The `claude_audit_log` row id for this answer, used by `POST /ai/chat/{answer_id}/rating`. Present only for a model answer whose audit row was written; absent on fixed messages ("Unable to get a response…", "Unable to load portfolio data.", the not-configured message, "I was unable to generate a response.", and from v9.18 (ST-39) the §13.2 withheld message). |

### Stateless behaviour

Each call is independent — the backend loads fresh portfolio and signal state on every request. No conversation history is stored server-side. In-memory display history in the frontend is cleared on widget close.

### Context injected into system prompt

- Open position count, available cash and starting capital, each labelled; starting capital is omitted when it is 0 or missing (the same line as `POST /ai/daily-briefing`; ST-19, v9.13, BLG-AI-14 — previously "Cash: £X of £Y initial capital")
- *(v1.43, ST-15, BLG-AI-42)* Market regime, from the same source as `POST /ai/daily-briefing` (`utils.pricing.check_market_regime()`): a label line, then US (SPY vs its 200-day MA) and UK (FTSE vs its 200-day MA), each Risk-On, Risk-Off or Unknown (index data unavailable); "Market regime: Unknown (data unavailable)" when the regime cannot be read. Both markets are always listed
- Per-position: ticker, market, current price and trailing stop in the market's own currency (`$` for US, `£` for UK; *v1.43* — before v9.20 both were written with `£`), the stop's last recalculation time (`stop_calculated_at` — ST-08, v9.11; when NULL, the in-grace or after-grace wording above, *v1.56*), P&L in GBP, and the risk-off flag as "market risk-off exit (strategy_rules.md §8.2): flagged / not flagged, as of the last risk-off run" (*v1.43*; before, a raw `risk_off=True/False`). The flag is `positions.risk_off_exit`, set by the nightly risk-off job (`POST /positions/risk-off-alerts`), so a position in a risk-off market can still read "not flagged" until that job runs; the regime line above lets the two be told apart. `CHAT_PROMPT_VERSION` v1.4
- *(v1.54, ST-79, BLG-AI-51)* Per-position, after the risk-off flag: the gap between price and stop, computed by code ("price is $2.55 (5.0% of the stop) below its stop", "gap to stop not available" without a price or stop), and the same stop-breach flag as `POST /ai/daily-briefing`, from one function: `[STOP BREACH]`, or in grace (days 0–9) `[STOP BREACH (grace Nd remaining — stop not enforced, do not force exit yet)]`. While a detected split is unconfirmed (`strategy_rules.md` §9.1) there is no flag in either and no gap in the chat. The model is told to state a breach whenever it mentions the position and never to calculate a gap itself. `CHAT_PROMPT_VERSION` v1.6
- Latest top-5 momentum signals
- Optional: focused ticker from `context.ticker`

**Questions about exiting, buying or holding (v1.53, ST-78, BLG-AI-46).** The system prompt tells the model to report what the strategy rule says and whether the position is flagged ("Strategy rule §8.2 calls for an exit while SPY is below its 200-day average; WDC is flagged."), and not to answer "yes", "no" or "you should" in its own voice. This is an instruction to the model, not a check on its answer. `CHAT_PROMPT_VERSION` v1.5.

### Post-generation stop-time check (ST-04, v9.12)

The same code-authored check as `POST /ai/daily-briefing` check 2, applied to `response` (the note goes in `response_notes`; `compliance_check_result` takes the same values; the sampling hook receives the raw output). **Focus ticker (ST-16, v9.13, BLG-AI-18; AI Compliance & Governance Officer ruling `ESC-EXEC-20261027-01` (B)):** when `context.ticker` is set and, normalised, is an open position, a stop sentence that names no held ticker is attributed to it (so "Your stop is at £450" asked from a position gets that position's note); a sentence naming a held ticker is attributed only to the tickers it names, and a non-held focus ticker changes nothing. A sentence naming any other ticker-like token (as in daily briefing check 3: a token match that is not a known non-ticker word, including check 3's context rule for AM, PM, MA and ON, compared normalised) is not attributed to the focus ticker and stays unattributed, so with focus `MU`, "TSLA's stop was hit last week." gets no MU note (ST-17, v9.14, BLG-AI-22; condition 3 as amended by ruling `ESC-EXEC-20261030-03`). Because the list includes time, chat and abbreviation words from v9.15 (ST-26, BLG-AI-25), "Your stop was hit at 3 PM." or "Your stop held after Q3 earnings." with focus `MU` held gets the MU note. **Ticker collisions (v9.16 ST-20, BLG-AI-28; ruling `ESC-EXEC-20261110-01` (A)):** PM, MA and ON are tickers outside their usual usage, so with focus `MU` held and PM not held, "PM's stop was hit last week." gets no MU note and stays unattributed, while "Your stop was hit at 3 PM.", "Your stop is above the 50-day MA." and "Your stop held while RISK ON." still get it. A held collision ticker (e.g. PM held) is cited by its own note first. The warning line then ends `attribution=focus`. `CHAT_PROMPT_VERSION` was unchanged by this check; it was v1.2 from ST-19 (cash labelling) and is v1.3 from v9.18 (ST-39, the §13.2 check below).

### Post-generation stop-breach check (v1.54, ST-79)

Runs on an answer that passed the §13.2 check. The answer is about every open position it names (whole word, `.L` folded), or, when it names no open position, about the held `context.ticker`, else the open positions the question names, in upper or lower case (a one-letter ticker, or one that is also an everyday word such as `IT`, counts only in capitals). If such a position's stored price is at or below its stop and the answer does not say so, `response_notes` gains a `stop_breach` note. "Says so" means wording such as "breached", "below its stop" or "stop was hit" that belongs to that ticker and is not denied ("has not breached"), conditional ("if it falls below") or past ("but recovered"). When unsure, the note is added: it states a stored fact. Each note is logged as a warning (ticker and state only); `compliance_check_result` is unchanged. The check fails open.

### Post-generation §13.2 parameter-change check

The same check as `POST /ai/daily-briefing` check 4 (ruling `ESC-EXEC-20261120-01`), applied to the raw model `response` before the stop-time check. A failing first answer is regenerated once. A failing second answer is withheld: `response` is `""` and `response_notes` holds one `withheld` note, `The assistant doesn't advise on changing the strategy's settings. It can explain your positions, signals, stops and the strategy's rules.` (v1.46, ST-40; ruling `DEL-20261223-09`), returned with `advisory: true` and `model` and **without** `answer_id`, so it cannot be rated. The stop-time check runs only on an answer that passed. The negation exemption of briefing check 4 applies. If the regeneration call raises, the withheld note is returned (row `fail_fallback:model_call_failed`), never the first answer. `compliance_check_result` per model call: `fail_regenerate:trading_change`, then for the returned answer the stop-time value (first answer passed), `pass_on_regenerate` or `pass_on_regenerate+<stop-time value>` (second answer passed), or `fail_fallback:trading_change` (withheld). `answer_id` is the audit row id of the answer actually shown. The fixed "I was unable to generate a response." text is not checked. The system prompt adds "Do not suggest changing stops, position sizing, setups or any other strategy setting." `CHAT_PROMPT_VERSION` v1.2 → v1.3.

### Rate limiting

| Limit | Scope | Response |
|-------|-------|----------|
| 30 requests/minute | Per client IP | HTTP 429 with `Retry-After` header |

### Response — 429 Too Many Requests

Returned when the per-IP rate limit is exceeded.

```
HTTP/1.1 429 Too Many Requests
Retry-After: 28
Content-Type: application/json
```

```json
{
  "status": "error",
  "message": "Rate limit exceeded. Try again later."
}
```

| Header | Description |
|--------|-------------|
| `Retry-After` | Seconds until the oldest request in the window expires. |

### Error responses

| Status | Condition |
|--------|-----------|
| 200 | Always returns 200 when rate limit not exceeded. LLM errors return a `response` error string. |
| 422 | `question` field missing. |
| 401 | Missing or invalid API key. |
| 429 | Rate limit exceeded (30 req/min/IP). `Retry-After` header present. |

### Implementation constraints (SRB-v1.7)

- Uses `claude-sonnet-4-6` model.
- Token usage logged to `claude_audit_log` via `create_claude_audit_entry`.
- No writes to any table. Conversation state is not persisted.
- `advisory: true` always present.
- Rate limit implementation: in-memory sliding-window (`backend/services/rate_limiter.py`). Limit applies per client IP. Single-process scope; sufficient for single-instance Render deployment.

---

## POST /ai/chat/{answer_id}/rating

**Added:** v1.31 (ST-22, EPIC-03, v9.13, BLG-FE-208). Design source: `docs/design/2026-10-16__release-v9.13/chat-answer-rating/decision_record.md`. UI: `positions.md` §AI Trade Advisor Widget §Answer Rating. Storage: `data_model.md` DS-35 (`chat_answer_ratings`).

Stores the user's useful / not-useful rating for one chat answer. One rating per answer: a second is rejected, never overwritten. The rating feeds the Response Acceptance Rate (`metrics_definitions.md` § AI Chat Engagement) and changes nothing else. It is not an input to any signal, score or recommendation (§13; decision record §3).

### Request

| Parameter | In | Type | Description |
|-----------|----|------|-------------|
| `answer_id` | path | UUID | The `answer_id` returned by `POST /ai/chat` |

```json
{ "rating": "useful" }
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `rating` | string | Yes | `useful` or `not_useful` |

### Response — 201 Created

```json
{
  "status": "ok",
  "data": { "answer_id": "3f2b7c1e-9a4d-4e21-8c55-0d6f1a2b3c4d", "rating": "useful", "rated_at": "2026-10-27T09:30:00+00:00" }
}
```

### Response — 409 Conflict (already rated)

The stored rating is returned so the UI can show it.

```json
{
  "status": "error",
  "message": "This answer has already been rated.",
  "data": { "answer_id": "3f2b7c1e-9a4d-4e21-8c55-0d6f1a2b3c4d", "rating": "useful", "rated_at": "2026-10-27T09:30:00+00:00" }
}
```

### Error responses

| Status | Condition |
|--------|-----------|
| 404 | `{"status": "error", "message": "Chat answer not found."}`: no `claude_audit_log` row with this id for `POST /ai/chat`, or the row is a failed call (`model_call_failed`) or, from v9.18 (ST-39), an answer withheld by the §13.2 check (`compliance_check_result` starting `fail_`). An `answer_id` that is not a UUID gets the general `"Not found"` (`conventions.md` §3) |
| 422 | `rating` is missing or not `useful` / `not_useful` |
| 401 | Missing or invalid API key |

### Implementation constraints

- Router → `ai_service.rate_chat_answer()` → `database.create_chat_answer_rating()`. The insert uses `ON CONFLICT (answer_id) DO NOTHING`; when nothing is inserted, the stored row is returned with 409.
- The table is created on first use by `database.ensure_chat_answer_ratings_table()` (DS-35 Up Migration, idempotent).
- Registered in `backend/routers/test.py` with the zero UUID, which returns 404 and writes nothing.

---

## POST /ai/check-daily-cost

Checks the previous UTC day's final Claude API spend, then today's, against the configured daily cost threshold. For each day over the threshold, sends a Telegram alert naming that day (at most once per UTC day).

**Day boundary (ST-41, v9.14, BLG-OPS-186):** until v9.14 the check summed today's spend only. The last scheduled run of a day is 18:15 UTC (often later), and the next run starts a new day, so spend after that run was never compared with its own day's threshold, a blind spot of about 6 hours a day. Every call now also sums the previous UTC day, whose total is final once midnight has passed, and alerts for it if it is over the threshold and has not already been alerted. A day's alert can therefore arrive after midnight, at the first run of the next day.

**Scheduler (ST-06, v9.12, BLG-OPS-183):** `.github/workflows/ai-daily-cost-check.yml`, GitHub Actions, cron `15 */6 * * *` (every 6 hours) plus `workflow_dispatch`, using the `API_URL`/`API_KEY` repository secrets (the same pattern as `ai-endpoint-anomaly-check.yml`; Render cron needs a paid tier). Before v9.12 no scheduler called this endpoint, and none runs outside this repository (confirmed by the Infrastructure & Operations Owner, 2026-10-13, `DEL-20261013-02`). Every 6 hours rather than daily because scheduled runs start hours late and the total is per calendar day; the per-day de-duplication means repeat checks send no second alert. **Last successful run:** run 38374258055 (workflow_dispatch, 2026-10-13T09:09:07Z, head 90099bec, conclusion success), endpoint response `{"total_cost_usd":0.0,"request_count":0,"threshold_usd":1.0,"threshold_exceeded":false,"alert_sent":false}`. At that time production (deployed at `90099bec`) had no `claude_audit_log` rows for the day; the first, a journal summary costing $0.001628, was written at 09:12:10 (`DEL-20261013-02`).

**§13 Status:** N/A — operational monitoring endpoint. No AI output generated; no display surface.

**Idempotency**

- Read-only against `claude_audit_log`; the audit log itself is not written by this endpoint. The alert is de-duplicated per UTC day (BLG-OPS-172, v9.9): a repeated call on a day an alert was already sent returns `alert_sent: false` and sends nothing; the only write is that day's alert fingerprint. The fingerprint (`scheduled_alert_dedup`, key `daily_cost_alert`) holds the latest alerted day. Days are checked oldest first, so a day counts as already alerted when the stored day is that day or later (ST-41, v9.14).

### Request

```
POST /ai/check-daily-cost
Content-Type: application/json
```

No request body required. Threshold is read from the `AI_DAILY_COST_THRESHOLD` environment variable (default: `1.00` USD/day).

### Response — 200 OK

```json
{
  "status": "ok",
  "total_cost_usd": 0.42,
  "request_count": 7,
  "threshold_usd": 1.00,
  "threshold_exceeded": false,
  "alert_sent": false,
  "previous_day": {
    "date": "2026-10-29",
    "total_cost_usd": 1.20,
    "request_count": 31,
    "threshold_exceeded": true,
    "alert_sent": true
  }
}
```

| Field | Type | Description |
|-------|------|-------------|
| `status` | string | Always `"ok"` on a 200 (ST-28, v9.13). |
| `total_cost_usd` | float | Sum of `cost_usd` in `claude_audit_log` for today, the current UTC day (`generated_at` from 00:00 UTC today up to 00:00 UTC tomorrow). Covers every Claude-calling feature. |
| `request_count` | integer | Number of `claude_audit_log` rows logged today (each Claude call, including a failed call's row). |
| `threshold_usd` | float | Configured daily cost threshold (from `AI_DAILY_COST_THRESHOLD` env var). |
| `threshold_exceeded` | boolean | `true` when `total_cost_usd >= threshold_usd`. |
| `alert_sent` | boolean | `true` when threshold exceeded AND Telegram credentials (`TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`) are configured and alert delivery succeeded. |
| `previous_day` | object | The previous UTC day's final total, checked before today's (ST-41, v9.14). Fields: `date` (ISO date), `total_cost_usd`, `request_count`, `threshold_exceeded` and `alert_sent`, with the same meanings as the top-level fields for that day. `alert_sent` is `false` when that day was already alerted. |

When `TELEGRAM_BOT_TOKEN` or `TELEGRAM_CHAT_ID` is absent, no alert is sent even if the threshold is exceeded (`alert_sent: false`).

### Error responses

| Status | Condition |
|--------|-----------|
| 401 | Missing or invalid API key. |
| 503 | The cost query failed, for today or the previous day (ST-28, v9.13, BLG-OPS-187). Body: `{"status": "error", "error": "cost_query_failed", "message": "...", "threshold_usd": 1.0}`. No totals are returned and no alert is evaluated. The failure is logged with its traceback. |

**Failing loudly (ST-28, v9.13, BLG-OPS-187):** until v9.13 a cost-query error was swallowed and reported as `total_cost_usd: 0.0` with a 200, so a broken query looked like a quiet day and the scheduler's step passed. Now the query error reaches the service, which logs it and returns the 503 above. `ai-daily-cost-check.yml` calls the endpoint with `curl --fail-with-body`, so a 503 (or any non-2xx, an unreachable API or missing `API_URL`/`API_KEY` secrets) fails the step, and a final `if: failure()` step sends a Telegram message with the run link (`TELEGRAM_BOT_TOKEN`/`TELEGRAM_CHAT_ID`; a `::warning::` if they are not set).

### Implementation constraints

- Daily spend is sourced from `claude_audit_log` only (ST-06, v9.12, BLG-OPS-183). Until v9.12 it read `gemini_audit_log`, which only plan and thesis generation write, so briefing, chat, journal summary, debrief and the monthly P&L narrative never counted. Plan and thesis generation write both tables, so `gemini_audit_log` is deliberately not added: each call is counted once.
- Threshold configurable via `AI_DAILY_COST_THRESHOLD` env var; default `1.00` USD.
- Telegram alert format includes: date (the day the spend belongs to, which is the previous day for an alert sent after midnight), daily spend, request count, threshold.
- If the previous day's alert is due but fails to send (network error), today's alert is not sent on that call either, so the stored fingerprint stays before the previous day and the next call retries both, oldest first (ST-41, v9.14).
- If Telegram delivery fails (network error), `alert_sent: false`; endpoint still returns 200.
- No write operations: audit log is read-only for this endpoint.

---

## POST /ai/check-endpoint-anomalies

Runs the per-endpoint cost/latency anomaly check across the 6 AI-invoking endpoints (`POST /ai/journal-summary`, `POST /ai/daily-briefing`, `POST /ai/chat`, `POST /trade-plans/generate-plan`, `POST /trades/{trade_id}/debrief`, `POST /reports/monthly-pnl/narrative`). It checks every endpoint with rows in `claude_audit_log`, so a new one is covered without a change here. Sends a Telegram alert if any endpoint's cost or latency fires. Intended to be called by a daily scheduler (GitHub Actions cron — `.github/workflows/ai-endpoint-anomaly-check.yml`).

**§13 Status:** N/A — operational monitoring endpoint. No AI output generated; no display surface.

**Idempotency**

- Read-only against `claude_audit_log`; no state is written. **Undefined behaviour:** a repeated/double-submitted call while `firing_count > 0` re-sends the summarising Telegram alert — there is no de-duplication or already-alerted guard. Filed as BLG-OPS-173.

### Request

```
POST /ai/check-endpoint-anomalies
Content-Type: application/json
```

No request body required.

### Response — 200 OK

```json
{
  "checked_utc": "2026-09-14T07:00:03+00:00",
  "cost_anomalies": [
    {"endpoint": "POST /ai/chat", "metric": "cost", "is_anomaly": false, "recent_value": 0.11, "baseline_value": 0.10, "multiplier": 1.1, "reason": "within_normal_range"}
  ],
  "latency_anomalies": [],
  "firing_count": 0,
  "alert_sent": false,
  "latency_data_source": "claude_audit_log"
}
```

| Field | Type | Description |
|-------|------|-------------|
| `checked_utc` | string | UTC timestamp the check ran, ISO 8601. |
| `cost_anomalies` | array | One entry per endpoint with `>=1` request in the combined recent+baseline window, from `check_cost_anomaly` (recent 24h avg cost vs trailing 7-day baseline avg cost, per `endpoint` tag in `claude_audit_log`). |
| `latency_anomalies` | array | Entries from `check_latency_anomaly`, sourced from `claude_audit_log.latency_ms` (recent 24h p95 vs trailing 7-day baseline p95, per endpoint — ST-13, BLG-OPS-161, v9.5). One entry per endpoint with `>=1` row carrying a non-null `latency_ms` in the combined window; rows written before this column existed (NULL) are excluded, not treated as 0ms. |
| `firing_count` | integer | Count of entries across both arrays with `is_anomaly: true`. |
| `alert_sent` | boolean | `true` when `firing_count > 0` AND Telegram credentials (`TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`) are configured and delivery succeeded. |
| `latency_data_source` | string | `"claude_audit_log"` — real data via this endpoint (as of v9.5; a caller-supplied `simulated_latency_feed` is not part of this endpoint's public request/response shape — that parameter exists on the underlying service function for tests/dry-runs only, where it would report `"simulated_feed"`). Never silently omitted. |

### Error responses

| Status | Condition |
|--------|-----------|
| 401 | Missing or invalid API key. |

### Implementation constraints

- Cost data source: `database.get_claude_endpoint_cost_windows()` — real `claude_audit_log` data, recent 24h vs trailing 7-day baseline, per endpoint. Below `MIN_COST_BASELINE_USD` the ratio is suppressed as noise (see `services/ai_endpoint_anomaly_service.py`).
- Latency data source: `database.get_claude_endpoint_latency_windows()` — real `claude_audit_log.latency_ms` data (ST-13, BLG-OPS-161, v9.5), recent 24h p95 vs trailing 7-day baseline p95, per endpoint. Below `MIN_LATENCY_BASELINE_MS` the ratio is suppressed as noise, same as cost. `latency_ms` is populated by every `create_claude_audit_entry()` call site going forward; historical rows predating this column remain NULL and are excluded from both windows rather than counted as 0ms.
- **`latency_ms` composition decision (ST-13, EPIC-03, v9.7, BLG-BE-129 — reviewed, kept as-is):** at each of the three call sites (`ai_service.py`'s `_create_message`, `gemini_service.py`, `debrief_service.py`), `latency_ms` is measured as the full wall-clock duration of the retried call, from before the first attempt to after the final attempt — including any backoff sleep time between retries (`utils/upstream_call.py`'s `bounded_upstream_call`). This is intentional, not split into a final-attempt-only figure: for this endpoint's anomaly-detection purpose (a p95-vs-baseline ratio meant to catch a degraded/slow upstream), the combined figure is the more useful signal — a spike in retry-driven backoff time is itself a symptom of upstream degradation the anomaly check should catch, not noise to filter out. Splitting it into two figures was considered and rejected as added complexity with no clear consumer for the final-attempt-only variant.
- On any firing anomaly, sends one Telegram message summarising all firing entries (not one message per entry).
- If Telegram delivery fails (network error) or credentials are absent, `alert_sent: false`; endpoint still returns 200.
- No write operations: `claude_audit_log` is read-only for this endpoint.

---

## GET /ai/claude-audit-log

Returns the most recent entries from the `claude_audit_log` table — the immutable audit trail of all Claude API calls made by the application. Intended for compliance monitoring and cost review (ST-05, ST-07).

**§13 Status:** N/A — operational audit query endpoint. Read-only; no AI output generated.

### Request

```
GET /ai/claude-audit-log?limit=50
GET /ai/claude-audit-log?endpoint=POST%20/ai/daily-briefing
GET /ai/claude-audit-log?date_from=2026-07-01&date_to=2026-07-13
GET /ai/claude-audit-log?endpoint=POST%20/ai/daily-briefing&date_from=2026-07-01&date_to=2026-07-13
```

#### Query parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `limit` | integer | Optional | 50 | Maximum number of records to return. Range: 1–200. |
| `endpoint` | string | Optional | none | v7.0 — ST-11, BLG-BE-51. Exact-match filter on the `endpoint` field (e.g. `POST /ai/daily-briefing`). Combines with `date_from`/`date_to` (AND). |
| `date_from` | string (`YYYY-MM-DD`) | Optional | none | v7.0 — ST-11, BLG-BE-51. Inclusive lower bound applied to `generated_at`. Combines with `date_to` and `endpoint` (AND). |
| `date_to` | string (`YYYY-MM-DD`) | Optional | none | v7.0 — ST-11, BLG-BE-51. Inclusive upper bound applied to `generated_at` (records through the end of the given day). Combines with `date_from` and `endpoint` (AND). |

Omitting `endpoint`, `date_from`, and `date_to` preserves the original unfiltered behaviour (all records, most recent `limit` rows).

### Response — 200 OK

```json
{
  "ok": true,
  "data": {
    "records": [
      {
        "id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
        "endpoint": "POST /trade-plans/generate-plan",
        "model_id": "claude-haiku-4-5-20251001",
        "prompt_version": "v3.0",
        "input_tokens": 312,
        "output_tokens": 94,
        "cost_usd": 0.00078200,
        "generated_at": "2026-05-28T12:00:00+00:00"
      }
    ],
    "count": 1
  }
}
```

| Field | Type | Description |
|-------|------|-------------|
| `id` | string (UUID) | Unique row identifier. |
| `endpoint` | string | The API endpoint that triggered the Claude call (e.g. `POST /trade-plans/generate-plan`). |
| `model_id` | string | The Claude model ID used (e.g. `claude-haiku-4-5-20251001`, pinned in `backend/ai_models.py` — ST-09, v9.11). |
| `prompt_version` | string | Internal prompt version tag (e.g. `v3.0`). |
| `input_tokens` | integer or null | Prompt token count from Claude usage response. |
| `output_tokens` | integer or null | Completion token count from Claude usage response. |
| `cost_usd` | float or null | Estimated cost in USD at time of call. |
| `generated_at` | string (ISO 8601) | UTC timestamp of the Claude API call. |

Results are ordered `generated_at DESC` (newest first).

### Error responses

| Status | Condition |
|--------|-----------|
| 401 | Missing or invalid API key. |
| 422 | `limit` out of range (< 1 or > 200). |

### Implementation constraints

- Read-only endpoint: no writes to any table.
- Returns empty `records` array (not an error) when `claude_audit_log` table is empty.
- `cost_usd` may be `null` if token counts were unavailable at log time.
- No AI-generated content is returned — audit metadata only.

---

## GET /ai/journal-summary/history

**Purpose**

Query the AI journal summary audit log. Returns metadata records for past `POST /ai/journal-summary` calls — no summary text stored, only audit metadata.

**Method & Path**

- `GET /ai/journal-summary/history`

**Request**

| Query Parameter | Type | Required | Description |
|-----------------|------|----------|-------------|
| `trade_id` | string (UUID) | No | Filter records whose `trade_ids` contains this trade UUID. A non-UUID value is rejected with 422. |
| `date_from` | date (ISO 8601) | No | Filter by `invoked_at >= date_from` |
| `date_to` | date (ISO 8601) | No | Filter by `invoked_at <= date_to` |
| `limit` | integer (1–200) | No | Maximum records to return (default: 50) |

**Response (200)**

```json
{
  "ok": true,
  "data": {
    "records": [
      {
        "run_id": "c1d2e3f4-a5b6-4c7d-8e9f-0a1b2c3d4e5f",
        "invoked_at": "2026-10-13T10:00:00",
        "trade_ids": ["3fa85f64-5717-4562-b3fc-2c963f66afa6"],
        "date_from": null,
        "date_to": null,
        "trade_count": 1,
        "model_version": "claude-haiku-4-5-20251001",
        "output_hash": "9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08",
        "summary_produced": true
      }
    ],
    "count": 1
  }
}
```

| Field | Type | Description |
|-------|------|-------------|
| `records` | array | Audit log entries, newest first |
| `count` | integer | Length of returned records array |
| `records[].run_id` | string (UUID) | Audit record ID |
| `records[].invoked_at` | string (ISO 8601) | UTC timestamp of the summary request |
| `records[].trade_ids` | array of string (UUID) or null | Trades included; `null` for a date-range request |
| `records[].date_from` / `records[].date_to` | string (date) or null | Date range used when `trade_ids` was not given |
| `records[].trade_count` | integer | Closed trades whose notes were included |
| `records[].model_version` | string or null | Model identifier used |
| `records[].output_hash` | string or null | SHA-256 of the summary text; `null` when no summary was produced |
| `records[].summary_produced` | boolean | Whether a summary was returned |

**Error responses**

| Status | Condition |
|--------|-----------|
| 422 | `limit` out of range (< 1 or > 200), or `trade_id` not a UUID |

**Backend:** `backend/routers/ai.py` (`journal_summary_history`)
**Data source:** `ai_audit_log` table (`services/ai_audit_service.py::query_audit_log`; schema migration DS-31 in `data_model.md`). *(Corrected v1.22, ST-01: this section previously named `gemini_audit_log` and a record shape (`id`, `trade_id`, `model`, `cost_usd`) the endpoint never returned.)*

---

## GET /ai/monthly-cost

Returns the current calendar month's Claude API spend total, aggregated from `claude_audit_log`. Read-only — no side effects, unlike `POST /ai/check-daily-cost`, which sends a Telegram alert as a side effect and is not suitable for a page-load fetch.

Added for ST-07 (EPIC-07, v7.6, BLG-FEAT-77), reframed per `ESC-EXEC-20260720-01`: the story's original AC assumed Gemini and Claude were two separate cost-generating providers; tracing the implementation found this codebase integrates only the Anthropic Claude API (no `google-generativeai` package, no `GEMINI_API_KEY`, `gemini_service.py` calls only `anthropic`). `claude_audit_log` is the immutable audit trail and is the authoritative single-provider cost source.

**§13 Status:** N/A — read-only cost aggregate; no AI output generated.

### Request

```
GET /ai/monthly-cost
```

No parameters.

### Response — 200 OK

```json
{
  "status": "ok",
  "data": {
    "total_cost_usd": 0.0074,
    "request_count": 6
  }
}
```

| Field | Type | Description |
|-------|------|-------------|
| `total_cost_usd` | float | Sum of `cost_usd` across all `claude_audit_log` rows with `generated_at` in the current calendar month (UTC). `0.0` if no calls this month. |
| `request_count` | integer | Count of Claude API calls logged this month. |

### Error responses

| Status | Condition |
|--------|-----------|
| 401 | Missing or invalid API key. |
| 500 | Internal failure — returns `{"total_cost_usd": 0.0, "request_count": 0}` rather than propagating the error (matches `get_daily_ai_cost`'s existing fail-safe convention), so this endpoint does not return a 500 body under normal operation. |

### Implementation constraints

- Read-only endpoint: no writes to any table.
- Uses `date_trunc('month', NOW())` (UTC) as the month boundary — not user-timezone-aware.
- Does not send any alert or notification (contrast with `POST /ai/check-daily-cost`).

---

## GET /ai/monthly-cost-by-feature

Returns the current calendar month's Claude API spend, broken down by feature — extends `GET /ai/monthly-cost` (a single total) with a per-feature (`claude_audit_log.endpoint`) breakdown.

Added for ST-14 (BLG-OPS-96, EPIC-03, v9.3). Read-only, sourced from the same `claude_audit_log` table as `GET /ai/monthly-cost`, grouped by the existing `endpoint` tag column rather than a new data-collection mechanism (RISK-03 — reuses the existing logging approach; per-feature tagging already existed on every `create_claude_audit_entry()` caller before this story, this endpoint is the first to surface it as a breakdown).

**§13 Status:** N/A — read-only cost aggregate; no AI output generated.

**Feature tag taxonomy** (current `endpoint` values in use, set by each caller at the `create_claude_audit_entry()` call site — see `backend/database.py`):

| Tag | Feature | Caller |
|-----|---------|--------|
| `POST /ai/daily-briefing` | Daily briefing | `backend/services/ai_service.py` |
| `POST /ai/chat` | AI trade advisor chat | `backend/services/ai_service.py` |
| `POST /trades/{trade_id}/debrief` | Post-trade debrief | `backend/services/debrief_service.py` |
| `POST /trade-plans/generate-plan` | Trade plan generation | `backend/services/gemini_service.py` |
| `POST /trade-plans/{plan_id}/generate-thesis` | Thesis generation: retired in v9.14, historical rows only | none |
| `POST /ai/journal-summary` | AI journal summary (from v9.12, ST-06) | `backend/services/ai_service.py` |
| `POST /reports/monthly-pnl/narrative` | Monthly P&L AI summary (from v9.11, ST-25) | `backend/services/monthly_pnl_narrative_service.py` |

### Request

```
GET /ai/monthly-cost-by-feature
```

No parameters.

### Response — 200 OK

```json
{
  "status": "ok",
  "data": {
    "features": [
      {"endpoint": "POST /ai/daily-briefing", "total_cost_usd": 0.0041, "request_count": 4},
      {"endpoint": "POST /trade-plans/generate-plan", "total_cost_usd": 0.0022, "request_count": 2}
    ]
  }
}
```

| Field | Type | Description |
|-------|------|--------------|
| `features` | array | One entry per distinct `endpoint` tag with at least 1 call this calendar month, ordered by `total_cost_usd` descending. Empty array if no calls this month. |
| `features[].endpoint` | string | The feature tag (see taxonomy table above). |
| `features[].total_cost_usd` | float | Sum of `cost_usd` for this tag, current calendar month (UTC). |
| `features[].request_count` | integer | Count of calls for this tag, current calendar month. |

### Error responses

| Status | Condition |
|--------|-----------|
| 500 | Internal failure — returns `{"features": []}` rather than propagating the error (matches `get_monthly_claude_cost`'s existing fail-safe convention), so this endpoint does not return a 500 body under normal operation. |

### Implementation constraints

- Read-only endpoint: no writes to any table.
- Uses `date_trunc('month', NOW())` (UTC) as the month boundary, same as `GET /ai/monthly-cost`.
- Reporting cycle: this month's data becomes available as soon as the first tagged call is logged — no backfill of pre-existing untagged rows (there are none; every `create_claude_audit_entry()` caller has always passed `endpoint`).

---

## GET /ai/spend-trend

Returns Claude API spend for the last 6 release cycles (oldest to newest), for the Settings page's AI spend trend chart (`settings.md` §6, extends the existing current-month spend card).

Added for ST-06 (EPIC-06, v7.8, BLG-FEAT-82). Sourced from existing `claude_audit_log` data (no new data collection) — bucketed by release-cycle date windows parsed from `docs/product/changelog.md`'s version headings (`## vX.Y — <title> — <date>`). This is a documented implementation choice, not the UX spec's literal first-choice suggestion of `claude/cycles/*/state.json`: that governance-tracking directory is an internal engineering-process artefact with no guarantee of being present in the deployed runtime environment, whereas `changelog.md` is product-facing, already deployed, and already carries a version label plus ship date per release — the UX spec itself allows "an equivalent cycle-boundary source."

**§13 Status:** N/A — read-only cost aggregate; no AI output generated.

### Request

```
GET /ai/spend-trend
```

No parameters.

### Response — 200 OK

```json
{
  "status": "ok",
  "data": [
    { "version": "v7.3", "spend_usd": 4.12 },
    { "version": "v7.4", "spend_usd": 2.87 },
    { "version": "v7.5", "spend_usd": 5.03 },
    { "version": "v7.6", "spend_usd": 3.91 },
    { "version": "v7.7", "spend_usd": 6.20 },
    { "version": "v7.8", "spend_usd": 1.45 }
  ]
}
```

| Field | Type | Description |
|-------|------|-------------|
| `data` | array | One entry per release cycle, oldest to newest (left-to-right chart X-axis order). Contains fewer than 6 entries if fewer release cycles exist in `changelog.md` — no zero-padding. Empty array if `changelog.md` is missing or has no parseable version headings. |
| `data[].version` | string | Bare version number of the release cycle (e.g. `"v7.8"`) — matches the changelog heading's version token. |
| `data[].spend_usd` | float | Sum of `cost_usd` from `claude_audit_log` for this cycle's date window: `[this cycle's ship date, next cycle's ship date)`, or `[this cycle's ship date, now)` for the most recent (open-ended) cycle. Rounded to 2 d.p. |

**Same-day release note:** when two consecutive releases share a ship date (a real occurrence in this changelog — e.g. v7.5 and v7.6 both shipped 2026-07-20), the changelog's own strictly-newest-first document ordering is used as a secondary sort key so the two resolve in correct chronological order despite the date tie.

### Error responses

| Status | Condition |
|--------|-----------|
| 401 | Missing or invalid API key. |
| 500 | Not expected under normal operation — internal failures in the DB aggregation step return `0.0` per cycle (matches `GET /ai/monthly-cost`'s fail-safe convention) rather than propagating an error. |

### Implementation constraints

- Read-only endpoint: no writes to any table.
- Cycle boundaries are date-only (`YYYY-MM-DD`, no time-of-day) — matches the granularity available in `changelog.md`.
- Does not send any alert or notification.

---

## GET /ai/spend-trend-by-feature

Returns Claude API spend for the last 6 release cycles (oldest to newest), broken down by feature within each cycle — combines `GET /ai/monthly-cost-by-feature`'s per-feature grouping with `GET /ai/spend-trend`'s multi-cycle window, so "is feature X's spend trending up over recent cycles" is answerable without manually cross-referencing both endpoints across cycles.

Added for ST-06 (BLG-OPS-153, EPIC-02, v9.5), sub-item 2 of 3 (storage projection and silent-purge-failure visibility are the other 2 — see `docs/ops/ai_audit_log_retention_policy.md`). Sourced from the same `claude_audit_log` data as `GET /ai/spend-trend` (no new data collection), same cycle-boundary parsing (`docs/product/changelog.md`).

**§13 Status:** N/A — read-only cost aggregate; no AI output generated.

**Alert-threshold tie-in (considered, not implemented):** `docs/ops/gemini_cost_tracking.md`'s existing $5/month alert threshold applies to current-month *total* spend, a different metric/cadence than this per-cycle, per-feature breakdown — not wired together here.

### Request

```
GET /ai/spend-trend-by-feature
```

No parameters.

### Response — 200 OK

```json
{
  "status": "ok",
  "data": [
    {
      "version": "v9.4",
      "features": [
        { "endpoint": "POST /ai/daily-briefing", "spend_usd": 2.10 },
        { "endpoint": "POST /ai/chat", "spend_usd": 1.05 }
      ]
    },
    {
      "version": "v9.5",
      "features": [
        { "endpoint": "POST /ai/daily-briefing", "spend_usd": 2.40 }
      ]
    }
  ]
}
```

| Field | Type | Description |
|-------|------|-------------|
| `data` | array | One entry per release cycle, oldest to newest. Fewer than 6 entries if fewer cycles exist in `changelog.md` — no zero-padding. Empty array if `changelog.md` is missing or unparseable. |
| `data[].version` | string | Bare version number of the release cycle, e.g. `"v9.5"`. |
| `data[].features` | array | Per-feature spend within this cycle's date window, descending by spend. Only features with at least one `claude_audit_log` row in the window appear — no zero-filling for features with no activity that cycle. |
| `data[].features[].endpoint` | string | Feature tag (`claude_audit_log.endpoint`) — same taxonomy as `GET /ai/monthly-cost-by-feature`. |
| `data[].features[].spend_usd` | float | Sum of `cost_usd` for this feature in this cycle's window. Rounded to 2 d.p. |

### Error responses

| Status | Condition |
|--------|-----------|
| 401 | Missing or invalid API key. |
| 500 | Not expected under normal operation — internal failures in the DB aggregation step return `[]` per cycle's `features` (matches `GET /ai/spend-trend`'s fail-safe convention) rather than propagating an error. |

### Implementation constraints

- Read-only endpoint: no writes to any table.
- Same same-day-release tie handling and date-only cycle boundaries as `GET /ai/spend-trend`.
- Does not send any alert or notification.

---

## AI Output Boundary-Language Sampling Hook (ST-23, BLG-AI-06, v9.4)

Not a new endpoint — this is internal instrumentation, not part of this contract's API surface. Documented here per this story's AC (5), which requires the mechanism to be documented in the AI-endpoint contract docs.

**Purpose:** lets `scripts/run_ai_output_boundary_sample_audit.py` draw a genuine, non-illustrative sample of real AI-generated output text for §13.2 boundary-language auditing (`claude/strategy/strategy_rules.md`), rather than the hand-authored illustrative examples used for the Q3 2026 audit (`BLG-GOV-178`, `docs/ops/ai_output_boundary_sample_audit_20260910.md`).

**Mechanism:** `backend/services/ai_output_sampling_service.py::maybe_sample_output(feature, output_text, model_version)` is reached immediately after every successful generation call across all 6 AI endpoints. Five go through the fail-safe wrapper `backend/utils/ai_sampling.py::sample_ai_output()` (v9.11); the monthly P&L narrative does not (see Failure isolation):

| Feature | Call site |
|---------|-----------|
| `POST /ai/journal-summary` | `ai_service.py::summarise_journal_notes()` |
| `POST /ai/daily-briefing` | `ai_service.py::generate_daily_briefing()` |
| `POST /ai/chat` | `ai_service.py::ai_chat()` |
| `POST /trades/{id}/debrief` (`focus_area_text` only — `summary_text` is template-built, not AI-generated) | `debrief_service.py::generate_trade_debrief()` |
| `POST /trade-plans/generate-plan` (`setup_thesis`/`entry_rationale`/`early_exit_conditions`) | `gemini_service.py::generate_full_plan()` |
| `POST /reports/monthly-pnl/narrative` (calls `maybe_sample_output()` directly) | `monthly_pnl_narrative_service.py` |

**Failure isolation (ST-03, BLG-BE-151, v9.11):** sampling must never change an AI endpoint's response. **Exception:** `POST /reports/monthly-pnl/narrative` imports and calls `maybe_sample_output()` itself, before the summary is stored, so a failed import would fail that request. The other five call sites do not import the sampling service themselves; `sample_ai_output()` imports it inside its own guard, and any failure (at import or inside the hook) is logged at WARNING with `exc_info` and returns `False`. Before v9.11 the import sat inside each endpoint's own `try`, so the PR #1921 import defect replaced good generated responses with the endpoint's generic fallback message, with nothing logged. `POST /ai/daily-briefing` and `POST /ai/chat` now also log the underlying exception (ERROR, `exc_info`) whenever they return their fallback message. Asserted for those five endpoints by `tests/test_ai_sampling_failsafe.py`.

**Gating (AC 1–2):** default **off** — sampling only happens when `AI_OUTPUT_SAMPLING_ENABLED` is explicitly truthy. Even when enabled, only a bounded fraction (`AI_OUTPUT_SAMPLING_RATE`, default `0.1` = 10%, clamped to `[0, 1]`) of calls are actually written — this is not full-content logging of every response.

**Storage:** a new `ai_output_boundary_samples` table (`docs/specs/data_model.md`) stores the actual generated text — unlike `gemini_audit_log` (hashes only) or `claude_audit_log` (no prompt/response representation at all, hash or text). This is a disclosed, narrow exception to `docs/ops/claude_api_log_hygiene_policy.md`'s general text-avoidance principle — see that document's §2.4 for the exception's own governance (90-day retention, opt-in, rate-bounded).

**Consumer path (AC 3):** `scripts/run_ai_output_boundary_sample_audit.py::load_real_samples_from_store()` reads up to 10 rows and `main()` prefers them over the illustrative fallback SAMPLE whenever the store returns at least one row.

**Genuine live sample (AC 4/AC-04) and escalation closure (AC 6) — staging-only, not completed this cycle:** per `sprint_backlog.md` ST-23's own note, drawing and scanning a genuine ≥10-output sample requires production credentials (`ANTHROPIC_API_KEY`, live DB) that this execution environment does not have — the same disclosed constraint as `ESC-EXEC-20260910-01`. This mechanism is built and unit-tested (`tests/test_ai_output_sampling_service.py`, `tests/test_run_ai_output_boundary_sample_audit.py`) so it is ready the moment a staging/production session runs it; `ESC-EXEC-20260910-01` remains **Deferred**, not Resolved, until that actually happens — closing it now would misrepresent AC 4 as met when it is only mechanically capable of being met.

---

## Known Deviations

### DEV-v9.7-ST13-01 — `latency_ms` includes retry backoff sleep time, not just the final attempt's duration (added retroactively — deviation consolidation review 2026-09-28, closing a gap where this section still read "None" despite the won't-fix disposition below)

- **Description:** at each of the three call sites (`ai_service.py`'s `_create_message`, `gemini_service.py`, `debrief_service.py`), `latency_ms` is measured as the full wall-clock duration of the retried call, from before the first attempt to after the final attempt — including any backoff sleep time between retries (`utils/upstream_call.py`'s `bounded_upstream_call`). A reader could reasonably expect `latency_ms` to reflect only the final successful attempt's duration.
- **Canonical requirement:** implicit — no section of this document specifies whether `latency_ms` should include or exclude retry backoff time; the deviation is against a reasonable reader expectation, not an explicit written requirement.
- **Priority:** P3
- **Target resolution release:** Won't fix — reviewed and kept as intentional (see Changelog v1.14)
- **Owner:** Backend Engineering Patterns Owner
- **Backlog reference:** `BLG-BE-129` (ST-13, EPIC-03, cycle `2026-09-21__release-v9.6`) — reviewed and disposed `2026-09-24` per the Implementation constraints note above and Changelog v1.14. No code change.

---

## Changelog

| Version | Date | Change |
|---------|------|--------|
| 1.56 | 2027-01-01 | ST-74 (EPIC-05, v9.23, BLG-AI-56; ruling `DEL-20270101-02`): a stop with no recalculation time in grace reads "initial stop, held during the grace period (Day 3 of 10)" in the briefing and chat context and in the `stop_time` note, and an answer that says so gets no note. After grace the wording is unchanged. Briefing and chat prompts v1.6 → v1.7. No schema change. |
| 1.55 | 2027-01-01 | ST-72 (EPIC-05, v9.23, BLG-AI-55; ruling `DEL-20270101-01`): the §13.2 trading-change check also fails plain advice after "Please", an introductory phrase or a ticker label, a recommended wider, tighter or smaller stop or size, and "your stop should be higher". Negated changes, the app's own actions and comparisons of fact still pass; "higher than your entry" fails when an instruction or purpose follows ("so raise your stop"), and every "should be lower" fails, as before v1.55. Applies to every AI text the check covers. No schema or prompt change. |
| 1.54 | 2026-12-30 | ST-79 (EPIC-06, v9.22, BLG-AI-51; wording ruled in `DEL-20261230-02`): the chat's position lines gain the briefing's stop-breach flag, from one shared function, and the computed gap between price and stop. New note kind `stop_breach` in `response_notes` when an answer about a breached position does not say so. The flag is left out of both while a split is unconfirmed. `CHAT_PROMPT_VERSION` v1.5 → v1.6; `BRIEFING_PROMPT_VERSION` v1.5 → v1.6 (the in-grace flag now says the stop is not enforced). `openapi.yaml` gains the kind. |
| 1.53 | 2026-12-30 | ST-78 (EPIC-06, v9.22, BLG-AI-46): the chat is told that a question about whether to exit, buy or hold is answered with what the strategy rule says and whether the position is flagged, not "yes" or "you should". The §13.2 check and the regime and flag lines are unchanged. `CHAT_PROMPT_VERSION` v1.4 → v1.5. |
| 1.52 | 2026-12-30 | ST-77 (EPIC-06, v9.22, BLG-AI-43; also closes BLG-AI-32, 33, 34 and 40): the §13.2 trading-change check splits the text into sentences and clauses once and runs every form per clause (`backend/services/trading_change_check.py`). Ruled results unchanged; the 36 labelled sentences that were known misses or false positives now get their labelled result in every check. No schema, prompt or `openapi.yaml` change. |
| 1.51 | 2026-12-29 | ST-51 (EPIC-03, v9.22, BLG-BE-206): `GET /ai/journal-summary/history` `records[].trade_ids` is an array of UUID strings (or `null`), as documented. It was returned as one string, `"{...}"`. ST-40 (BLG-BE-258): `POST /ai/chat/{answer_id}/rating` answers 404, not 422, for an ID that is not a UUID. |
| 1.50 | 2026-12-29 | ST-71 (EPIC-07, v9.21, BLG-SPEC-211): the retired `generate-thesis` endpoint is out of the anomaly check, the cost example and the sampling table; the monthly P&L narrative, live since v9.11, is listed in its place. Wording only: the check already reads whatever endpoints the audit log holds. |
| 1.49 | 2026-12-29 | BLG-FE-376: every §13.2 language check (briefing, chat, journal summary, debrief, monthly narrative and the sample audit script) reads the text without its bold, italic, code, heading and quote marks, through one function (`backend/utils/ai_text_marks.py`). "# Widen your stop", "> Widen your stop" and "You **should** exit" now fail as the plain words do. No schema, prompt or `openapi.yaml` change. |
| 1.48 | 2026-12-24 | BLG-FE-375: italic marks are ignored by every §13.2 check, as bold marks are; the app shows `*word*` as italic. No schema, prompt or `openapi.yaml` change. |
| 1.47 | 2026-12-24 | BLG-AI-50 (AI Compliance & Governance Officer ruling 2026-12-24): direct advice ("You should lower your stop.", "I'd suggest lowering …", "Lower your stop …") fails every §13.2 check; bold marks are ignored by the checks. BLG-FE-374: the app shows `**word**` in briefing and chat text as bold; the response text itself is unchanged. No schema, prompt or `openapi.yaml` change. |
| 1.46 | 2026-12-23 | ST-39, ST-40, ST-41 (EPIC-04, v9.21; BLG-AI-37, BLG-AI-38, BLG-AI-39, BLG-AI-48, BLG-BE-252; AI Compliance & Governance Officer rulings `DEL-20261223-07`, `-09`, `-10`, `-11`): the withheld briefing and chat strings no longer name the parameter or invite a rephrase; a withheld `EXIT` gives its condition from the position rows; rule-cited stop and sizing wording stays withheld; the journal summary passes negated and declined changes; known misses move to the shared sentence set; the briefing context counts the entry day as grace. No schema, prompt or `openapi.yaml` change. |
| 1.45 | 2026-12-23 | ST-08 (EPIC-01, v9.21, BLG-UX-07): new §App-written notes. `POST /ai/daily-briefing` gains `summary_notes` and `actions[].description_notes`, and `POST /ai/chat` gains `response_notes`. The stop-time note, the ticker caveat and the withheld text move into them, without their brackets or "Note: "; a withheld model field is `""`. Checks, logs, `compliance_check_result`, `answer_id` rules and the sampling hook are unchanged; no prompt change. The chat example's stop is in the ticker's own currency. |
| 1.44 | 2026-12-21 | ST-18/ST-19 (EPIC-03, v9.20, BLG-AI-30/BLG-AI-31; AI Compliance & Governance Officer ruling `ESC-EXEC-20261221-02` (A‴), amending (A″)): the trading-change check shared by `POST /ai/journal-summary`, `POST /ai/daily-briefing` and `POST /ai/chat` — form (6) needs the subject directly after the verb (or after up/back and a determiner); "cut" counts only after perhaps/maybe; reported speech exempts only the trader, you, I or the notes/journal, up to ", so/but/therefore/yet/and"; "e.g.", "i.e.", "etc.", "vs.", "approx." and a single line break no longer end a sentence. Clarified twice on 2026-12-21 after the pre-commit reviews: form (6) keeps A″'s 40-character reach with a narrow not-an-object exclusion (was/were/has/had/of/in/to, "notes" + a reporting verb, "from" … past-tense verb + subject), and a bullet or numbered "Cut …" fails; "I" is not an exempt speaker; a capital letter after a line break or abbreviation starts a new sentence. Corrects the past-tense statement ("Cut …" failed before) and the "journal summary check is unchanged" line. Prompt versions unchanged (no prompt text change). |
| 1.43 | 2026-12-21 | ST-15 (EPIC-03, v9.20, BLG-AI-42): `POST /ai/chat` context gains the market regime (the daily briefing's source: SPY and FTSE vs their 200-day MAs) and replaces `risk_off=` with a labelled line, "market risk-off exit (strategy_rules.md §8.2): flagged / not flagged, as of the last risk-off run"; the §13 review the chat answers to is named (§13.2 AI-text sentence; §13.5 BLG-FEAT-50/51 row). MA with a 1–3 digit period (MA200, MA50) is a known non-ticker word for check 3 and the chat focus rule, so a chat answer quoting the regime line's "MA200" keeps its stop-time note (pre-commit review). Chat and `POST /ai/daily-briefing` position prices and stops carry the market's own symbol (`$` for US) instead of `£` (user decision 2026-12-21, found in ST-15). `CHAT_PROMPT_VERSION` v1.3 → v1.4, `BRIEFING_PROMPT_VERSION` v1.4 → v1.5. Response shapes unchanged. |
| 1.42 | 2026-11-20 | ST-39 (EPIC-07, v9.18, BLG-AI-29; AI Compliance & Governance Officer ruling `ESC-EXEC-20261120-01`, (1)(a) and (2)(A)): `POST /ai/daily-briefing` check 4 and the `POST /ai/chat` §13.2 parameter-change check — `trading_change` category on the summary, action descriptions and chat answer, per sentence, with a negation/declined-suggestion exemption (each exemption logged); regenerate once, then code-written replacement per failing field (chat: withheld message, no `answer_id`); first output kept with the fallback if the regeneration fails; new `compliance_check_result` values; withheld chat rows cannot be rated; briefing prompt v1.4, chat prompt v1.3. |
| 1.41 | 2026-11-10 | ST-20 (EPIC-05, v9.16, BLG-AI-28; AI Compliance & Governance Officer ruling `ESC-EXEC-20261110-01`, option (A), with its 2026-11-10 clarification): `POST /ai/daily-briefing` check 3 and the `POST /ai/chat` focus rule — PM, MA and ON (scan-universe tickers) and AM leave the unconditional `_NON_TICKER_WORDS` list. Each is a non-ticker only after a clock time (PM, AM), after a number, period or determiner (MA), or after RISK (ON); otherwise it is a ticker: caveated in the briefing summary unless held, a context signal or in the context, and an "other ticker" for the chat focus rule ("PM's stop was hit last week." with focus MU no longer gets the MU note). Note text, `compliance_check_result` values, fail-open behaviour and prompt versions unchanged. |
| 1.40 | 2026-11-10 | ST-21 (EPIC-05, v9.16, BLG-SPEC-195): `POST /ai/journal-summary` implementation constraints — the "Override via `AI_MODEL` env var" sentence is replaced: the endpoint is Haiku-only (`claude-haiku-4-5-20251001`), with no environment or argument override, so the Haiku cost rates on its `claude_audit_log` row always match the model called. The `AI_MODEL` override was removed in v4.2 under the model-pinning policy; the unused `model` argument of `summarise_journal_notes()` is removed too. No behaviour or shape change. |
| 1.39 | 2026-11-05 | ST-25/ST-27 (EPIC-04, v9.15, BLG-AI-24/BLG-AI-26; ruling `ESC-EXEC-20261105-01` (A″), amending (A) and (A′)): `POST /ai/journal-summary` language check — "can" dropped from the passive form; "help explain/account for/show" excluded from the evaluative phrase; past-tense reported speech passes; five more advisory forms fail as `trading_change`. No prompt, version, result-value or fallback change. |
| 1.38 | 2026-11-05 | ST-26 (EPIC-04, v9.15, BLG-AI-25): `_NON_TICKER_WORDS` adds AM, PM, EOD, EOW, EOM, IMO, IMHO, FYI, NOTE, TBD, ASAP, Q1–Q4, FY, YOY, VIX, GMT and BST. The `POST /ai/chat` focus rule (ST-17) shares the list, so a stop sentence naming only these words goes to the held focus ticker again; `POST /ai/daily-briefing` check 3 no longer caveats them. Within ruling `ESC-EXEC-20261027-02` (B) condition 2 (a minimum list). No prompt, response-shape or result-value change. |
| 1.37 | 2026-10-30 | ST-15 (EPIC-03, v9.14, BLG-AI-20; ruling `ESC-EXEC-20261030-02`, extending `ESC-EXEC-20261027-03` (A)): `POST /ai/journal-summary` language check also fails, as `trading_change`, five advisory phrasing forms with no "needs/should" cue ("consider/try …", "worth …", passive modal + "be" + change verb, gerund/review-of/comparative + evaluative phrase, "is something to …"). Past tense still passes. No prompt, version, result-value or fallback change. |
| 1.36 | 2026-10-30 | ST-17 (EPIC-03, v9.14, BLG-AI-22; ruling `ESC-EXEC-20261030-03`, amending `ESC-EXEC-20261027-01` (B) condition 3): `POST /ai/chat` attributes a stop sentence to the held focus ticker only when it names no ticker-like token other than the focus ticker; otherwise it stays unattributed (`stop_time_missing_unattributed`). No prompt change. |
| 1.35 | 2026-10-30 | ST-20 (EPIC-03, v9.14, BLG-BE-165): `POST /ai/daily-briefing` and `POST /ai/chat` convert `stop_calculated_at` to UTC before formatting the "stop last recalculated … UTC" label and the date the stop-time check compares; a naive value is treated as UTC. Previously the value was printed in the database session timezone with a literal "UTC". No prompt version change. |
| 1.34 | 2026-10-30 | ST-16 (EPIC-03, v9.14, BLG-AI-21): `POST /ai/daily-briefing` check 3 — `_NON_TICKER_WORDS` adds RSI, MACD, EMA, SMA, VWAP, EPS, PE, IPO, CEO, CFO, GDP, CPI, PPI, PMI, FOMC, FED, ECB, BOE, NB, NYSE, LSE and NASDAQ (ruling `ESC-EXEC-20261027-02` (B) condition 2 names a minimum list). No response-shape or prompt change. |
| 1.31 | 2026-10-27 | ST-22 (EPIC-03, v9.13, BLG-FE-208): new `POST /ai/chat/{answer_id}/rating` — one useful / not-useful rating per chat answer, stored in `chat_answer_ratings` (DS-35); 201, 409 with the stored rating on a second attempt, 404 for an unknown or failed answer. `POST /ai/chat` returns an optional `answer_id` (the `claude_audit_log` row id) for model answers only. `openapi.yaml` 3.36.0. |
| 1.30 | 2026-10-27 | ST-18 (EPIC-03, v9.13, BLG-AI-15; ruling `ESC-EXEC-20261027-03` (A)): `POST /ai/journal-summary` checks each output (prescriptive scan plus stop/sizing/setup-change wording); a failing output is regenerated once, then a 200 with `summary: null`, `model: null` and a withheld `message` is returned. `compliance_check_result` per call: `pass`, `pass_on_regenerate`, `fail_regenerate:<cats>`, `fail_fallback:<cats>`. Prompt tightened, `JOURNAL_SUMMARY_PROMPT_VERSION` v1.0 → v1.1. Response schema unchanged (fields already nullable); no `openapi.yaml` change. |
| 1.29 | 2026-10-27 | ST-17 (EPIC-03, v9.13, BLG-AI-16; ruling `ESC-EXEC-20261027-02` (B)): `POST /ai/daily-briefing` post-generation check 3 — a ticker in the raw `summary` that is outside the context gets a code-written caveat appended; `compliance_check_result` gains `ticker_outside_context_appended` / `+ticker_outside_context_appended` / `+ticker_check_error`. No request/response schema change; no prompt change; no `openapi.yaml` change. |
| 1.28 | 2026-10-27 | ST-16 (EPIC-03, v9.13, BLG-AI-18; ruling `ESC-EXEC-20261027-01` (B)): `POST /ai/chat` stop-time check passes `context.ticker` as a focus ticker — a stop sentence naming no held ticker is attributed to the focus ticker when it is an open position; warning line adds `attribution=focus`. Briefing action tickers are compared case- and `.L`-normalised (from ST-15). `compliance_check_result` values and prompts unchanged. No request/response schema change; no `openapi.yaml` change. |
| 1.27 | 2026-10-27 | ST-19 (EPIC-03, v9.13, BLG-AI-14): `POST /ai/chat` context no longer renders "Cash: £X of £Y initial capital"; it uses the briefing's labelled line (available cash; starting capital, omitted when 0 or missing). `CHAT_PROMPT_VERSION` v1.1 → v1.2, golden fixture updated. No request/response schema change; no `openapi.yaml` change. |
| 1.26 | 2026-10-27 | ST-15 (EPIC-03, v9.13, BLG-AI-17): `POST /ai/daily-briefing` check 1 (actions limited to context tickers) and the stop-time check's ticker attribution (briefing and chat) compare tickers in normalised form — upper case, trailing `.L` removed — so a UK ticker matches with or without its suffix. No request/response schema change; no prompt change; no `openapi.yaml` change. |
| 1.25 | 2026-10-13 | ST-06 (EPIC-01, v9.12, BLG-OPS-183), from the agent-mediated Director of Quality review: `POST /ai/journal-summary` wrote no `claude_audit_log` row, so v1.24's "covers every Claude-calling feature" was not yet true for it. Each journal-summary model call now writes one (cost, tokens, prompt hash, latency; failed calls marked `model_call_failed`). The feature-tag taxonomy gains `POST /ai/journal-summary` and the previously unlisted `POST /reports/monthly-pnl/narrative` (v9.11). No request/response change. |
| 1.24 | 2026-10-13 | ST-06 (EPIC-01, v9.12, BLG-OPS-183): `POST /ai/check-daily-cost` sums today's `claude_audit_log.cost_usd` instead of `gemini_audit_log`, so all Claude spend counts toward the daily alert and plan/thesis calls count once. Scheduler named: new `.github/workflows/ai-daily-cost-check.yml` (every 6 hours); none existed. Idempotency note corrected to the BLG-OPS-172 per-day de-duplication shipped in v9.9. Response shape unchanged; `openapi.yaml` 3.28.1 description only. |
| 1.23 | 2026-10-13 | ST-02, ST-03, ST-04 (EPIC-01, v9.12; BLG-AI-11, BLG-AI-12, BLG-AI-10): `POST /ai/daily-briefing` returns only actions whose ticker is an open position or a context signal (others dropped and logged), and its context labels "available cash" and "starting capital" (omitted when 0); one combined `BRIEFING_PROMPT_VERSION` bump v1.2 → v1.3, golden fixture updated. Briefing and `POST /ai/chat` gain the post-generation stop-time check (AI Compliance & Governance Officer ruling `ESC-EXEC-20261013-01`): a cited stop without its recalculation time gets a code-written note appended, and every miss is logged and counted in `claude_audit_log.compliance_check_result`. No request/response schema change; no `openapi.yaml` change. |
| 1.22 | 2026-10-13 | ST-01 (EPIC-01, v9.12, BLG-BE-162): `POST /ai/journal-summary` `trade_ids` is an array of string (UUID), matching `trade_history.id`; it was typed integer, so every request from Trade History failed with 422. Integers are now rejected with 422. `GET /ai/journal-summary/history` `trade_id` is a UUID string, and its response fields and data source are corrected to the real `ai_audit_log` record. `ai_audit_log.trade_ids` migrated `INTEGER[]` → `UUID[]` (DS-31). `openapi.yaml` 3.28.0 in the same commit. |
| 1.21 | 2026-10-08 | ST-32 (EPIC-05, v9.11, BLG-SPEC-175): `POST /ai/journal-summary` 'LLM unreachable' heading corrected from 503 to 200 (the endpoint returns 200). Documentation only. (1.17–1.20 are EPIC-01's ST-03/07/08/09.) |
| 1.20 | 2026-10-08 | ST-09 (EPIC-01, v9.11, BLG-BE-142): Every Claude model ID is pinned in `backend/ai_models.py` (`CLAUDE_HAIKU_4_5` = `claude-haiku-4-5-20251001`, `CLAUDE_SONNET_4_6` = `claude-sonnet-4-6`); `tests/test_ai_model_ids_pinned.py` fails on a model literal elsewhere. Debrief and trade-plan generation move from the floating alias `claude-haiku-4-5` to the pinned snapshot, so `model_id`/`model_version` values recorded from v9.11 carry the dated ID. |
| 1.19 | 2026-10-08 | ST-08 (EPIC-01, v9.11, BLG-BE-141): Briefing and chat context state each stop's last recalculation time (`stop_calculated_at`) and both prompts instruct the model to quote it; `BRIEFING_PROMPT_VERSION` v1.2, `CHAT_PROMPT_VERSION` v1.1. No request/response change. |
| 1.18 | 2026-10-08 | ST-07 (EPIC-01, v9.11, BLG-AI-09): Daily briefing system prompt states advisory-only / no execution and frames actions as recommendations; `BRIEFING_PROMPT_VERSION` v1.0 → v1.1 (`claude_audit_log.prompt_version`). No request/response change. |
| 1.17 | 2026-10-08 | ST-03 (EPIC-01, v9.11, BLG-BE-151): Sampling hook failure isolation — all 6 call sites go through `utils/ai_sampling.py::sample_ai_output()`, which guards the import and the call and logs failures with `exc_info`; daily briefing and chat log the exception behind their fallback message. No endpoint or response-shape change. |
| 1.16 | 2026-10-01 | ST-33 (EPIC-05, v9.9, BLG-SPEC-168): Corrected 4 citations of the `latency_ms` composition decision (Implementation constraints note, Backlog reference line, this Changelog's own v1.14 row, and the header `Last Updated` chain) from `BLG-BE-128` to the correct `BLG-BE-129`. `BLG-BE-128` is a different item (remaining ad hoc `timeout=`/retry call sites not yet on the shared upstream helper) — its own legitimate references elsewhere are untouched. Documentation only; no code or behavioural change. |
| 1.14 | 2026-09-24 | ST-13 (EPIC-03, v9.7, BLG-BE-129): Reviewed whether `latency_ms` (recorded around retried Anthropic calls in `ai_service.py`, `gemini_service.py`, `debrief_service.py`) should exclude retry backoff sleep time. Disposition: **won't fix, documented as intentional** — the combined figure (full retried-call duration, including backoff) is the more useful signal for this endpoint's anomaly-detection purpose, since retry-driven backoff growth is itself a symptom of upstream degradation. No code change; no `openapi.yaml` change. |
| 1.13 | 2026-09-16 | ST-13 (EPIC-02, v9.5, BLG-OPS-161): `POST /ai/check-endpoint-anomalies` latency is now real-data — `claude_audit_log` gained a `latency_ms` column (populated by every `create_claude_audit_entry()` call site going forward), `latency_data_source` now reports `"claude_audit_log"` instead of `"not_available_pending_BLG-OPS-161"`. No `openapi.yaml` schema change (response shape unchanged, only field-value semantics). Infrastructure & Operations Owner sign-off. |
| 1.12 | 2026-09-16 | ST-06 (EPIC-02, v9.5, BLG-OPS-153): Added `GET /ai/spend-trend-by-feature` (per-feature, per-cycle spend breakdown — sub-item 2 of 3; the other 2 land in `docs/ops/ai_audit_log_retention_policy.md`). `openapi.yaml` and `backend/routers/test.py` updated in the same commit. FinOps & Resource Architect sign-off. |
| 1.11 | 2026-09-15 | ST-23 (EPIC-05, v9.4, BLG-AI-06): Documented the generation-time AI output boundary-language sampling hook (`ai_output_sampling_service.py`, opt-in via `AI_OUTPUT_SAMPLING_ENABLED`, rate-bounded via `AI_OUTPUT_SAMPLING_RATE`) — new `ai_output_boundary_samples` table, wired into all 6 real AI-generation call sites, consumed by `scripts/run_ai_output_boundary_sample_audit.py`. Not a new endpoint; no `openapi.yaml` change. Genuine live sample (AC 4) and `ESC-EXEC-20260910-01` closure (AC 6) remain staging-only — no production credentials in this session. |
| 1.10 | 2026-09-14 | ST-09 (EPIC-03, v9.4, BLG-OPS-151): Added `POST /ai/check-endpoint-anomalies` — wires the existing pure cost/latency anomaly detector (`services/ai_endpoint_anomaly_service.py`, ST-54/v9.2) into a scheduled job (`.github/workflows/ai-endpoint-anomaly-check.yml`, daily) and Telegram alert. Cost checked against real `claude_audit_log` data; latency has no real data source (`claude_audit_log` has no latency column — BLG-OPS-161 filed as the prerequisite gap) and is disclosed as pending via `latency_data_source`, not fabricated. `openapi.yaml` and `docs/ops/api_performance_baseline.md` §44 updated in the same commit. |
| 1.9 | 2026-09-10 | ST-14 (EPIC-03, v9.3, BLG-OPS-96): Added `GET /ai/monthly-cost-by-feature` — current calendar month's Claude API spend broken down by the existing `claude_audit_log.endpoint` feature tag (5 tags documented in the endpoint section's taxonomy table). Reuses existing tagging, no new data collection. `openapi.yaml` updated in the same commit. |
| 1.8 | 2026-07-27 | ST-06 (EPIC-06, v7.8, BLG-FEAT-82): Added `GET /ai/spend-trend` — Claude API spend for the last 6 release cycles, bucketed by date windows parsed from `docs/product/changelog.md` version headings (documented alternative to the UX spec's `claude/cycles/*/state.json` suggestion — see endpoint section for rationale). `openapi.yaml` updated in the same commit. |
| 1.7 | 2026-07-20 | ST-07 (EPIC-07, v7.6, BLG-FEAT-77): Added `GET /ai/monthly-cost` — current calendar month's Claude API spend total, sourced from `claude_audit_log`. Reframed per `ESC-EXEC-20260720-01`: original AC assumed a separate Gemini provider; no such integration exists in this codebase (confirmed: no `google-generativeai`, no `GEMINI_API_KEY`, `gemini_service.py` calls only the Anthropic API). `openapi.yaml` updated in the same commit. |
| 1.6 | 2026-07-13 | v7.0 EPIC-02 ST-11 (BLG-BE-51): Added optional `endpoint` (exact match) and `date_from`/`date_to` (inclusive, `YYYY-MM-DD`, applied to `generated_at`) query filters to `GET /ai/claude-audit-log` — independently or combined, and combinable with `limit`. No new endpoint; existing unfiltered behaviour unchanged when all three are omitted. `openapi.yaml` updated in the same commit. |
| 1.5 | 2026-06-29 | v6.3 EPIC-01 ST-03: Added per-endpoint rate limiting to `POST /ai/daily-briefing` (10 req/min/IP) and `POST /ai/chat` (30 req/min/IP). 429 + `Retry-After` documented. In-memory sliding-window implementation (`backend/services/rate_limiter.py`). AC-05: rate limit scenario tests added to `backend/routers/test.py`. |
| 1.4 | 2026-06-25 | v6.2 EPIC-02 ST-06/ST-08: Added `POST /ai/daily-briefing` (daily portfolio briefing + action list) and `POST /ai/chat` (stateless conversational advisor). Both endpoints use `claude-sonnet-4-6`, log to `claude_audit_log`, return `advisory: true`. §13 PASS per 2026-06-24 review. Head of Engineering sign-off. |
| 1.3 | 2026-06-09 | v5.3 ST-04 (BLG-SPEC-49, EPIC-01): Added `GET /ai/journal-summary/history` — AI journal summary audit log query endpoint. API Contracts & Documentation Owner sign-off. |
| 1.2 | 2026-05-28 | ST-07 (EPIC-03, v4.2): Added `GET /ai/claude-audit-log` — immutable Claude API audit trail query endpoint (BLG-GOV-63). |
| 1.1 | 2026-05-27 | ST-09 (EPIC-03, v4.1): Added `POST /ai/check-daily-cost` — Claude API daily cost threshold alert endpoint (BLG-OPS-34). |
| 1.0 | 2026-04-18 | ST-07 (EPIC-04, v2.8): Initial specification for `POST /ai/journal-summary`. Conditionally compliant per SRB-v1.7. API Contracts & Documentation Owner. |
