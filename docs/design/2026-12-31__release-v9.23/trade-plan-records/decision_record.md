**Owner:** Head of UX & Design
**Class:** Design Decision Record
**Status:** Approved
**Cycle:** 2026-12-31__release-v9.23
**Stories:** ST-28 (BLG-FE-297), ST-29 (BLG-FE-343), ST-30 (BLG-BE-237) — EPIC-02

# Decision Record — Trade Plan Records

Spec impact: `pages/trade_plan.md` v1.47 (§5f, §6.5, §Regime at Entry Display).

## 1. Product Owner decisions (the user, in session, 2026-12-31)

- **ST-29:** an edit may fill an empty regime only before entry. Once the plan is linked to a position, closed or abandoned, it stays empty and shows a dash.
- **ST-30:** the checklist locks at entry. It is read-only once the plan is linked, and the server refuses changed ticks. The rest of the plan stays editable.

## 2. Stored-stop line

*Covers ST-28.*

"§5" was removed in v9.19. The last sentence now names where the stop came from:

| Planned Stop Price | Last sentence |
|---|---|
| pre-filled from the signal, not edited | "The suggested size above uses the signal's stop of {stop}." |
| typed or changed in this session | "The suggested size above uses your stop of {stop}." |
| loaded from a saved plan or a copy, not edited | "The suggested size above uses this plan's stop of {stop}." |

## 3. Locked checklist

*Covers ST-30.*

- The judgement ticks are disabled, with "Locked when the position was opened." under the header (`data-testid="checklist-locked"`).
- Save leaves the checklist out. If a request carries one, the server keeps the stored checklist when the judgement ticks match, and returns 400 "The checklist is locked once a position is linked." when they differ.
- The two system items keep the values stored at entry.
- Linking the plan at entry is itself the last allowed write.

## 4. Pre-approval checks (design gate STEP 2.2)

**Data sources:** `regime_context_at_entry`, `checklist_items`, `position_id` and `status` from `GET /trade-plans/{id}`, for every plan. No gap. **Gap in the contract:** the new 400; ST-30 adds it to `trade_plan_endpoints.md` and `openapi.yaml`.

**Writers**

| Claim | Writers found | Holds? | How closed |
|---|---|---|---|
| "Only `update_trade_plan` changes a saved checklist" | `database.py:2047`; create at `database.py:1946` | Yes | The lock sits in the update route |
| "Checklist edits after entry are logged" | `database.py` audit loop skips `checklist_items` | **No** | The lock removes the need |

**Worked examples**

| Plan | Empty regime shows | Save writes |
|---|---|---|
| draft or ready, not linked, today risk-on, US | Risk-on (US) | `risk_on` |
| not linked, market status failed | — | empty |
| linked to an open position | — | empty |
| closed or abandoned | — | empty |
| any plan with a stored regime | the stored one | unchanged |

| Linked plan, request carries | Result |
|---|---|
| no checklist | saved |
| the same judgement ticks, different system values | saved; stored checklist kept |
| one judgement tick changed | 400, nothing saved |

No date window. The regime is today's at save, and only before entry.

**Dependent states**

| Rule | Depends on | State | Result |
|---|---|---|---|
| Checklist editable | `position_id` | null / set | editable / locked |
| Regime filled | `position_id`, `status` | unlinked and not closed or abandoned / otherwise | filled / dash |

**Callers**

| Changed | Callers | Covered |
|---|---|---|
| `regimeShownFor` and the save value | `TradePlan.js:419–444`, `:476`, `:844` | One shared helper for both |
| `checklist_items` readers | `TradePlan.js:461`, `:836`, `:1504`; `Research.js:426`; `routers/trade_plans.py:202–244`; `database.py:2903`, `:3189` (rules followed) | Yes |
| AI draft fill | `TradePlan.js:1328–1340` updates the checklist and regime | Must follow both locks |
| `PlanStoredStopNote` | `TradePlan.js:1215` | Yes |

## Approval

Head of UX & Design: approved (agent-mediated, Design Gate Engine), 2026-12-31. Product Owner: approved (the user, in session, 2026-12-31).
