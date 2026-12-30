**Owner:** Strategy Rules & System Intent Owner
**Class:** Operational Record (Class 3)
**Status:** Active
**Last Updated:** 2026-12-30 (initial review, ruling `DEL-20261230-03`)
**Cycle:** 2026-12-29__release-v9.22
**Story:** ST-82 (EPIC-06, BLG-AI-54)

---

# §13 Boundary Review: AI Trade Plan Drafts

**Feature:** `POST /trade-plans/generate-plan`, used by "Improve with AI" on the Trade Plan form. A model (Claude Haiku, prompt v3.3) drafts the plan's text sections from the plan's own values.
**Why now:** the feature shipped in v4.0 with a compliance note in its contract and no review of its own. It joined the §13.5 roster on that note.
**Governance reference:** `claude/strategy/strategy_rules.md` §13 as at v1.33, read on 2026-12-30.
**Citation rule:** every §13 clause whose text names the feature's subject is cited.

---

## 1. Determination

**CONDITIONAL.** The feature is within §13.1, §13.2 and §13.3 under the eight conditions in §4.

**Does the reply need the output check the other AI features use? Yes.** Built in this story: each drafted section passes the shared §13.2 trading-change check.

Ruled by the Strategy Rules & System Intent Owner and the AI Compliance & Governance Officer (the user, in session, 2026-12-30). The question first said that no figure comes from the drafted text. That was corrected the same day (§2, "Who reads it"), and the determination was confirmed again.

## 2. What the Feature Does

- **Input:** ticker, market, setup type, signal data if any, the planned entry, stop and shares, and the R target. All come from the form.
- **Output:** up to five text sections: Regime at Entry (only when the request gives a regime, which the page does not), Setup Thesis, Entry Rationale, Confirmation Criteria and Early Exit Conditions.
- **What it cannot set:** no price, stop, share count or R target. The R target in the reply is copied from the request by code.
- **Checks:** a section fails if it calls the planned entry a breakout, support or resistance level, adds a closing-price rule to the stop (ST-81), or suggests changing stops, sizing or setups (ST-82). The model is asked once more; a section that fails again is withheld and the form says so.
- **Where it goes:** into the form, with an "AI draft" badge beside Setup Thesis. The endpoint stores no plan. The user edits and saves, or discards it.
- **Who reads it after it is saved:** the plan's screens show it. One calculation reads it: after a trade closes, Plan vs Reality (`backend/services/plan_vs_reality_service.py`, `_compute_plan_adherence_flag`) looks for words such as "stop" and "early" in Early Exit Conditions, and this can decide between "on plan" and "early exit". The label describes a closed trade. No signal, stop, size, exit or order reads the text.

## 3. Clauses

| Clause | Text | Reading for plan drafts | Holds? |
|--------|------|--------------------------|--------|
| §13.1 | "a deterministic decision-support engine" | Signals, stops, sizing and exits stay deterministic and do not read the draft. The one reader is a label on a closed trade (§2). | Yes, with Condition 6 |
| §13.1 | "a single, explicit, human-designed strategy" | The draft describes one plan and changes no rule. | Yes |
| §13.1 | "human-in-the-loop by design" | The user asks for the draft, reviews it and saves it. | Yes |
| §13.2 | "not … an automated trading bot", "not … a broker execution engine" | It places no order and opens no position. | Yes |
| §13.2 | "not … a discretionary or adaptive rule system", and the AI-text sentence | The sentence lists five features and not this one. Its reason applies equally: text that tells the user to widen a stop or resize a position invites a change outside §12. | Yes, with Condition 3 |
| §13.2 | "not … a machine-learning or AI-driven prediction system" | The prompt allows only the values given, and no claim about what the price will do. No code checks for a forecast. | Yes, with Condition 2 |
| §13.3 | "Human-in-the-loop execution is a design principle" | As §13.1. | Yes |
| §13.3 | gap risk | The draft gives no gap-risk figure and runs only on request. | Does not apply |
| §13.3 | "A strategy builder, adaptive rules engine, or machine learning-based signal generation" | It generates no signal and builds no rule. The setup type is the user's own. | Yes |

§13.4 (compliance recheck) and §13.6 (SI-02) do not name the subject. §13.5 is answered in §5.

## 4. Conditions

1. The draft goes only into the form. The endpoint writes no plan, position, stop, order or setting.
2. The model supplies no price, stop, share count, R target or regime that the request did not give. Code enforces this for the R target and the regime; for the rest it is an instruction in the prompt.
3. Every section passes the shared §13.2 trading-change check and the entry and stop wording check before it is returned. One that fails twice is withheld, never shown.
4. The form says what the AI wrote: the "AI draft" badge beside Setup Thesis, or, when a section is withheld, the message naming the part that is not the AI's. The user saves the plan by their own action.
5. Every model call is recorded in `claude_audit_log` with its check result.
6. No signal, stop, sizing, exit or order logic reads drafted text. A new calculation that reads it needs a new §13 review. The Plan vs Reality label in §2 is the only one covered here.
7. It runs only when the user asks, never on a schedule or in the background.
8. The plan's values reach the model as data, apart from the instructions, as now.

## 5. Outcome

- `strategy_rules.md` v1.34: the §13.5 roster row cites this record.
- §13.2's AI-text sentence is not changed here: that write was not authorised for this story. At its next edit, the owner may add plan drafts to the features it lists. Condition 3 applies either way.
- The next re-attestation (first date 2027-02-06) should confirm Conditions 3 and 6.

**Sign-off:** Strategy Rules & System Intent Owner and AI Compliance & Governance Officer: the user, in session, 2026-12-30 (`DEL-20261230-03`). Drafted by the Sprint Execution Engine.
