**Owner:** Head of UX & Design
**Class:** Design Decision Record
**Status:** Approved
**Cycle:** 2026-12-29__release-v9.22
**Stories:** ST-18 (BLG-FE-269), ST-19 (BLG-SPEC-228) — EPIC-02

# Decision Record — Pre-Entry Checks: Reset, Open Panel and Different Numbers

Spec impact: `components/position_form.md` v1.19 (§Pre-Entry Checks); `pages/trade_plan.md` v1.42 (§5e).

## 1. The tick resets when the results change

Trade Plan already does this (§5e). Trade Entry uses the same result key and note. While the new result loads, the tick stays; it clears only when a different warn or fail result arrives.

## 2. The panel stays open while it needs an answer

While a warning is not acknowledged, the panel is open with no collapse toggle, in both forms.

## 3. When Trade Entry's numbers differ from the plan (the user, in session, 2026-12-29)

If shares, entry price or stop differs from the plan's by more than 5%, the checks run again on Trade Entry, with one line saying which values differ. Exactly 5% does not count. A value missing on either side is not compared.

## 4. Pre-approval checks (design gate STEP 2.2)

**Data sources**

| Field shown | View and population | Endpoint | Contract | Whole population? | How closed |
|---|---|---|---|---|---|
| Planned values | Trade Entry; the linked plan | `GET /trade-plans/{id}` | `pre_entry_validation_snapshot.inputs`: `quantity`, `entry_price`, `stop_price` | Yes; `null` where the plan had none | `null` is not compared |
| Check results | both forms | `GET /pre-entry-validation` | `advisory_status`, rule results | Yes | — |

**Writers**

| Claim | Writers found | Holds? | How closed |
|---|---|---|---|
| "The snapshot holds what the checks ran on" | built at `PreEntryValidationPanel.js:119`; stored by `database.py:1944`, `:2022`; cleared by `routers/trade_plans.py:612–615` | Yes | — |

**Worked examples**

| Planned → entered | Difference | Panel |
|---|---|---|
| 100 → 105 shares | 5% exactly | hidden; plan's row applies |
| 100 → 106 shares | 6% | shown: "Your shares differ from…" |
| 100 → 94 shares | 6% lower | shown |
| entry 200.00 → 210.01 | 5.005% | shown: "Your entry price differs from…" |
| shares and stop both over | — | "Your shares and stop differ from…" |
| 100 → 106 → 100 | 0% | hidden again |
| stop `null` in the plan | not compared | plan's row applies |
| shares cleared | not compared | plan's row applies |
| snapshot 24 h 01 min old, 10% different | — | shown with the age line |
| snapshot exactly 24 h old | 0% | plan's row applies |

| Result change | Tick |
|---|---|
| warn (rule A) → warn (rules A, B) | cleared, note shown |
| warn → same rules, new detail text | kept |
| warn → pass | not needed |
| warn → loading → same warn | kept |
| warn → request failed | kept; as today, a failed check does not block |

Time boundary: the snapshot's age is judged when the plan is linked, not at midnight.

**Dependent states**

| Rule | Depends on | State | Result |
|---|---|---|---|
| Save blocked | result and tick | warn or fail, not ticked / ticked / pass | blocked with the message / allowed / allowed |
| Collapse toggle | same | needs answer / otherwise | hidden / shown |
| Trade Plan save | same | any | never blocked |

**Callers**

| Changed | Callers | Covered |
|---|---|---|
| `PreEntryValidationPanel` | `TradeEntry.js:951`, `TradePlan.js:1231` | Yes, both |
| `getPlanPreEntryRow` | `TradeEntry.js:238` and its unit test | Yes: gains the entered values |
| `setPreEntryAck` | `TradeEntry.js:229`, `:959` | Yes |
| `ComplianceRecheckModal` | its own acknowledgement | Not changed |


The slice's "re-disables Submit" means the save is blocked with its message. The button itself has stayed enabled since `position_form.md` §Validation Errors.

## Approval

Head of UX & Design: approved (agent-mediated, Design Gate Engine), 2026-12-29. ST-19: the user, in session, 2026-12-29.
