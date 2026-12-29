**Owner:** Head of UX & Design
**Class:** Design Decision Record
**Status:** Approved
**Cycle:** 2026-12-29__release-v9.22
**Stories:** ST-79 (BLG-AI-51), ST-81 (BLG-AI-53) — EPIC-06

# Decision Record — Breach Note in Chat, and Draft Sections That Fail Their Check

Spec impact: `pages/positions.md` v2.45 (§App-Written Notes); `pages/trade_plan.md` v1.42 (§5b.2).

## 1. §13 basis

Neither story adds an AI feature. ST-79 is covered by `decisions--2026-06-24__release-v6.2--BLG-FEAT-50-51-section13-review.md` (`strategy_rules.md` §13.2 AI-text sentence, §13.5 BLG-FEAT-50/51 row). ST-81 narrows the AI trade-plan draft (§13.2 AI-text sentence, §13.5 plan-generation row); ST-82 gives that feature its own review and follows ST-81.

## 2. Breach note in chat

When an answer names a position whose price is at or below its stop and does not say so, the app adds a note (kind `stop_breach`):

- After grace: "{TICKER}'s price is at or below its stop."
- In grace: "{TICKER}'s price is at or below its stop. Stops are not enforced during the grace period."

The note states a stored fact and suggests nothing. It uses the existing "Added by the app" line. The briefing and chat share one function for the breach and grace wording. The AI Compliance & Governance Officer confirms the text in-story.

## 3. Drafts from "Improve with AI"

If a section describes the entry as a breakout, support or resistance level, or adds a closing-price rule to the stop, the server asks once more. A section that still fails is returned as `null` and named in `withheld_fields`. The form keeps that field's text and says so: "The AI's text for {sections} didn't pass its check, so that part of the form was not changed." Why not withhold the whole draft: the other sections are still useful and passed.

## 4. Pre-approval checks (design gate STEP 2.2)

**Data sources**

| Field shown | View and population | Endpoint | Contract | Whole population? | How closed |
|---|---|---|---|---|---|
| `stop_breach` note | Chat widget (Positions, Signals) and briefing chat; every open position | `POST /ai/chat` | `response_notes[{kind, text}]` | Kind is new | **Gap, in ST-79's scope:** kind added to `ai_endpoints.md` and `openapi.yaml` |
| `withheld_fields` | Trade Plan form | `POST /trade-plans/generate-plan` | absent today | No | **Gap, in ST-81's scope:** field, contract and `openapi.yaml` in one commit |

**Writers**

| Claim | Writers found | Holds? | How closed |
|---|---|---|---|
| "Only code writes notes" | `ai_service.py:249` (`_app_note`) and its callers | Yes | — |
| "The draft reaches the form only through this endpoint" | `gemini_service.py:267` ← `routers/trade_plans.py:728` | Yes | — |

**Worked examples**

| Position | Answer | Note |
|---|---|---|
| price 99, stop 100, day 12 | says it is below its stop | none |
| same | names it, no breach mentioned | after-grace note |
| price 100, stop 100, day 12 | no mention | after-grace note ("at or below") |
| price 99, stop 100, day 9 of holding | no mention | in-grace note |
| same position, day 10 of holding | no mention | after-grace note |
| price 101, stop 100 | any | none |
| split pending | any | none: the stop is paused |
| breached, but not named in the answer | — | none |
| answer withheld | — | withheld note only |

| Draft | Form |
|---|---|
| all sections pass | every section filled |
| thesis fails, second try passes | filled from the second reply |
| thesis fails twice | thesis unchanged; message names it |
| two sections fail twice | message names both, in form order |
| every section fails twice | "AI drafting is unavailable right now. The form was not changed." |
| second call errors | the failing sections are withheld, the rest filled |

Time boundary: grace uses live calendar days (UTC), days 0 to 9. The price is the stored one, so on a weekend it is Friday's, as in the chat's data.

**Dependent states**

| Rule | Depends on | State | Result |
|---|---|---|---|
| Note | answer | withheld / kept | none / as above |
| Form message | next click of the button | any | cleared |

**Callers**

| Changed | Callers | Covered |
|---|---|---|
| `ai_chat` | `routers/ai.py:251` | Yes |
| `response_notes` | `AiChatWidget.js`, `AiDailyBriefing.js` through `AppNote.js` | Yes: a new kind renders the same way |
| Breach text in the briefing | `ai_service.py:1150–1156` | Yes: moves to the shared function |
| `generate_full_plan` | `routers/trade_plans.py:728`; form reader in `TradePlan.js` | Yes |
| Cost | a second model call per failed draft | The audit log records both calls; the rate limit counts one request |

## Approval

Head of UX & Design: approved (agent-mediated, Design Gate Engine), 2026-12-29. AI Compliance & Governance Officer: final wording in-story. Product Owner: with the gate's artefacts.
