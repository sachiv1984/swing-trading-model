**Owner:** Head of UX & Design
**Class:** Design Decision Record
**Status:** Approved
**Cycle:** 2026-12-22__release-v9.21
**Stories:** ST-08 (BLG-UX-07), ST-40 (BLG-AI-38) — EPIC-01, EPIC-04

# Decision Record — App-Written Text in AI Briefing and Chat Answers

## 1. Scope of this record

Code writes three kinds of text into AI answers. Today each renders exactly like the model's prose:

| Kind | Written by | Fields |
|------|-----------|--------|
| Stop-time note "({TICKER} stop last recalculated …)" | `_append_missing_stop_times` (`ai_service.py:247–303`) | briefing `summary`, `actions[i].description`; chat `response` |
| Ticker caveat "(Note: {T} is not one of your open positions…)" | `_summary_ticker_caveat` (`ai_service.py:407–428`) | briefing `summary` |
| Withheld replacement | `BRIEFING_SUMMARY_WITHHELD`, `BRIEFING_ACTION_WITHHELD`, `CHAT_WITHHELD_MESSAGE` (`ai_service.py:769–778`), placed at `:1124–1126`, `:1429`, `:1446` | briefing `summary`, `actions[i].description`; chat `response` |

ST-08 carries this text in separate fields and styles it as added by the app. ST-40 rewords the three withheld strings.

Spec impact: `pages/dashboard.md` v4.16 (§5 AI Daily Briefing Card, §App-Written Notes); `pages/positions.md` v2.37 (§Ask the AI Widget, §App-Written Notes; the same widget appears on Signals). Sprint Execution updates `ai_endpoints.md` and `openapi.yaml` (ST-08 scope) in-story.

## 2. Product Owner decision (the user, in session, 2026-12-22)

All three kinds are treated as app-written text: the two note kinds and the withheld replacements. Model text fields carry model text only.

## 3. Response shape (ST-08)

Each text field gains a sibling list of notes. Each note is `{ "kind": "stop_time" | "ticker_outside_context" | "withheld", "text": "…" }`.

| Endpoint | Model text field | New notes field |
|----------|------------------|-----------------|
| `POST /ai/daily-briefing` | `summary` | `summary_notes` |
| same | `actions[i].description` | `actions[i].description_notes` |
| `POST /ai/chat` | `response` | `response_notes` |

- **Withheld:** the model text field is `""` and its notes list starts with one `withheld` note. Today's checks already run only on kept model text (`ai_service.py:1110–1112`), so a withheld field gets no other note.
- Notes come in the order the code produces them today: stop-time notes first, then the ticker caveat.
- The note text drops its surrounding parentheses and the "Note: " prefix, because the styling now marks it. "(NVDA stop last recalculated 2026-12-21 22:30 UTC)" becomes "NVDA stop last recalculated 2026-12-21 22:30 UTC."
- Model text is never edited, reordered or removed. The boundary-sample hook and `claude_audit_log` still receive the raw model output, and `compliance_check_result` values are unchanged.
- Nothing is stored: briefings and chat answers are not cached (`ai_service.py` has no cache), so no legacy shape needs reading.

## 4. Display (ST-08)

Under each field's model text, each note sits on its own line, `data-testid="ai-app-note"` with `data-kind="{kind}"`:

- An `Info` icon (`aria-hidden`), then "**Added by the app:**" (`font-medium`), then the note text, all `text-xs text-app-muted`. The token gives slate-600 in light mode and slate-400 in dark mode on the card backgrounds, as used for labels across the app (`design_system.md` §Light-Theme Colour Tokens), so it passes AA in both themes. An axe scan covers both themes (ST-08 AC 2).
- A field whose model text is `""` (withheld) shows only its note line or lines.
- Briefing actions: "[EXIT] NVDA — {description}". When the description is withheld, "[EXIT] NVDA" is followed directly by the note line.
- Surfaces: the Dashboard AI Daily Briefing card (summary under "Market Context", and actions); the briefing card's Ask the AI answer; and `AiChatWidget`, on Positions and Signals. All use one component, `AppNote`, in `src/components/ai/AppNote.js`.

## 5. Withheld copy (ST-40) — drafts for the AI Compliance & Governance Officer's re-ruling

The current strings are ruled verbatim (`ESC-EXEC-20261120-01`), so ST-40 AC 1 needs the Officer's re-ruling before the change. The drafts below meet the story's three scope points. The Officer may change the wording; this design fixes the slots, not the final words.

| Slot | Today | Draft |
|------|-------|-------|
| Briefing summary | "The AI summary was withheld because it suggested changing a stop, position size or setup." | "The AI summary isn't shown because it didn't pass the strategy-advice check. Select Regenerate for a new summary." |
| Action, EXIT, `risk_off_exit` true | "Description withheld because it suggested changing a stop, position size or setup." | "Exit condition met: market risk-off." |
| Action, EXIT, post-grace price at or below the stop | same | "Exit condition met: stop reached." |
| Action, any other type or no condition | same | "Description not shown: it didn't pass the strategy-advice check." |
| Chat | "The answer was withheld because it suggested changing a stop, position size or setup. Please ask again or rephrase your question." | "The assistant doesn't advise on changing the strategy's settings. It can explain your positions, signals, stops and the strategy's rules." |

- The EXIT reasons are code-written from the deterministic snapshot the briefing was built from (`get_positions`, `ai_service.py:1005`): each position's `risk_off_exit`, and the post-grace stop test (stored price at or below the stored stop, grace over), the same test as `getExitCondition` (`exitCondition.js`). Risk-off wins when both hold, as in the predicate.
- No withheld string names the parameter the model wanted to change (ST-40 AC 3), and none invites a rephrase.
- All strings must pass `scripts/check_ui_copy_forbidden_phrases.py`.

## 6. Pre-approval checks (design gate STEP 2.2)

**Data sources**

| Field shown | View and population | Endpoint | Contract | Whole population? | How closed |
|-------------|---------------------|----------|----------|-------------------|------------|
| Notes | Briefing card; every briefing | `POST /ai/daily-briefing` | `ai_endpoints.md` v1.44 §POST /ai/daily-briefing (summary, actions) | No notes field today | **Gap, in the story's scope:** ST-08 adds `*_notes` (§3), with the contract and `openapi.yaml` updated in the same commit |
| Notes | Chat surfaces; every answer | `POST /ai/chat` | `ai_endpoints.md` §POST /ai/chat (response) | as above | as above |
| EXIT reason | Briefing actions | the briefing's position snapshot (`risk_off_exit`, stored `current_price`, `current_stop`, `entry_date`) | read by `generate_daily_briefing` with `get_positions(portfolio_id, status="open")` (`ai_service.py:1005`) | Yes, every open position | — |

**Writers**

| Claim | Writers found | Holds? | How closed |
|-------|---------------|--------|------------|
| "Only code appends to the three fields" | `ai_service.py:299–300` (stop time), `:1121–1122` (caveat), `:1124–1126`, `:1429` and `:1446` (withheld). The journal summary's `JOURNAL_SUMMARY_WITHHELD_MESSAGE` (`:739`) is a different endpoint and outside both stories | Yes | — |
| "Model text is never edited" | `_finalise` blanks a failing field before the checks and replaces it after (`:1110–1127`). No other write | Yes | — |

**Worked examples** (no date rule)

| Input | Briefing card | Briefing chat answer | Chat widget (Positions, Signals) |
|-------|---------------|----------------------|----------------------------------|
| No notes | model text only | model text only | model text only |
| Summary cites NVDA's stop without its time | summary, then "Added by the app: NVDA stop last recalculated 2026-12-21 22:30 UTC." | n/a | n/a |
| Chat answer about NVDA's stop without its time | n/a | answer, then the stop-time note | answer, then the stop-time note |
| Summary names ZZZ (outside the context) | summary, then "Added by the app: ZZZ is not one of your open positions or today's top signals." | n/a | n/a |
| Summary withheld | under Market Context: note only, Officer's summary string | n/a | n/a |
| EXIT NVDA withheld, risk-off | "[EXIT] NVDA", then "Added by the app: Exit condition met: market risk-off." | n/a | n/a |
| EXIT NVDA withheld, stop reached and risk-off | the risk-off line | n/a | n/a |
| HOLD AAPL withheld | "[HOLD] AAPL", then the "Description not shown…" line | n/a | n/a |
| Every action withheld, mixed types | each line carries its own reason; not all identical | n/a | n/a |
| Chat withheld | n/a | note only, Officer's chat string | note only, same string |
| Stop-time note and caveat together | two note lines, stop time first | n/a | n/a |

**Dependent states**

| Rule | Depends on | State | Result |
|------|------------|-------|--------|
| Note line shown | `*_notes` | empty / one or more | none / one line each |
| EXIT reason | position condition | risk-off / stop reached / none | risk-off line / stop line / generic line |
| Card | briefing state | loading / error / empty / ready | unchanged states; notes only in ready |

**Callers**

| Changed | Callers | Covered |
|---------|---------|---------|
| `POST /ai/daily-briefing` response | `AiDailyBriefing.js:81` (via `base44Client.js:427`) | Yes |
| `POST /ai/chat` response | `AiDailyBriefing.js:107`, `AiChatWidget.js:115` (Positions, Signals) | Yes |
| The three withheld constants | `ai_service.py:1124–1126`, `:1429`, `:1446`; backend tests asserting them (`grep -rn "_WITHHELD" tests/`) | Updated in ST-40 |
| Stop-time and caveat appenders | `_check_briefing_stop_times`, the chat path, `_finalise` | Return notes instead of appending (ST-08) |

## 7. Sequencing

ST-08 (EPIC-01) changes the shape; ST-40 (EPIC-04) changes the strings and adds the EXIT reasons. Whichever lands second rebases onto the first. If ST-40 lands first, its strings go in the current fields and ST-08 moves them into `withheld` notes (addendum).

## 8. Approval

Head of UX & Design: approved (agent-mediated, Design Gate Engine), 2026-12-22. Product Owner: decision in §2 (the user, in session, 2026-12-22). ST-40's final wording: AI Compliance & Governance Officer, in-story (AC 1).
