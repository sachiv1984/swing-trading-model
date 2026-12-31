**Owner:** Head of UX & Design
**Class:** Design Decision Record
**Status:** Approved
**Cycle:** 2026-12-31__release-v9.23
**Stories:** ST-03 (BLG-FE-387), ST-04 (BLG-FE-388) — EPIC-01

# Decision Record — Trade Costs and Price Labels

Spec impact: `components/position_form.md` v1.21 (§Entry Price, §Fee Labels, §Validation Errors); `pages/settings.md` v1.16 (§2 Commission & Fees, §Last Change Line).

## 1. Product Owner decision (the user, in session, 2026-12-31)

Settings takes fee rates as percentages. It accepts 0, or 0.01% to 2%, and refuses anything else. Stored values stay fractions.

## 2. Settings and the API

- Fields: "UK Stamp Duty (%)" and "US FX Fee (%)", step 0.01, helper "Default: 0.5%" and "Default: 0.15%".
- Refused value: "Enter 0, or a rate from 0.01% to 2%."
- The API accepts a fraction of 0, or 0.0001 to 0.02, and refuses the rest with a message giving both forms.
- The last-change line shows these two fields as percentages.
- A rate stored outside the limits still shows, and blocks Save until corrected.

## 3. Cost breakdowns

"Stamp Duty ({rate}%)" and "FX Fee ({rate}%)" on Trade Entry and the Exit dialog, from the rate used in the calculation: up to 3 decimals, trailing zeros dropped. A stored 0 is a real rate. Today `|| 0.0015` and `|| 0.005` replace it with the default.

## 4. The two price fields

*Covers ST-03.*

| Field | Label | Hint |
|---|---|---|
| `entry_price` | "Entry Price ({symbol})" | none |
| `fill_price` | "Broker Fill Price (optional)" | "Only used to measure slippage." |

The error "Enter an entry price above 0." already matches the first label.

## 5. Pre-approval checks (design gate STEP 2.2)

**Data sources:** `stamp_duty_rate` and `fx_fee_rate` from `GET /settings`, "≥ 0 and ≤ 1" (`settings_endpoints.md:199–200`). **Gap:** nothing enforces that line; ST-04 replaces it with the new limits and enforces them.

**Writers:** `PUT /settings` and `POST /settings` only. The staging seed writes 0.5 for both; ST-80 corrects it.

**Worked examples**

| Typed in Settings | Stored | Trade Entry and Exit label | Last-change line |
|---|---|---|---|
| 0 | 0 | (0%), £0.00 | 0% |
| 0.005 | refused | — | — |
| 0.01 | 0.0001 | (0.01%) | 0.01% |
| 0.15 | 0.0015 | (0.15%) | 0.15% |
| 0.2 | 0.002 | (0.2%) | 0.2% |
| 2 | 0.02 | (2%) | 2% |
| 2.01, 15, −1 | refused | — | — |
| empty | "Enter a number." | — | — |

| Sent to the API | Result |
|---|---|
| 0, 0.0001, 0.02 | accepted |
| 0.00005, 0.021, 0.15 | refused |

No date rule.

**Dependent states:** settings still loading: both forms use the defaults, and the label shows the same default. Settings loaded: the stored rate, including 0.

**Callers**

| Changed | Callers | Covered |
|---|---|---|
| Fee rates | `TradeEntry.js:242–243`, `:408`, `:412`, `:921`, `:927`; `ExitModal.js:100–101`, `:151`, `:192`, `:201`, `:539`; `Settings.js:340–358`; `SettingsLastChange.js` | Yes |
| Fee rates, server | `sizing_service.py:424–431`; `calculations.py:57`, `:88`, `:142` | Unchanged: they read fractions |
| "Fill Price" | `TradeEntry.js:633`, `:649`; `position_form.md:371` | Yes |

## Approval

Head of UX & Design: approved (agent-mediated, Design Gate Engine), 2026-12-31. Product Owner: approved (the user, in session, 2026-12-31).
