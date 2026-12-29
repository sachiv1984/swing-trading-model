**Owner:** Head of UX & Design
**Class:** Design Decision Record
**Status:** Approved
**Cycle:** 2026-12-29__release-v9.22
**Stories:** ST-06 (BLG-SPEC-232), ST-07 (BLG-SPEC-233), ST-14 (BLG-FE-270), ST-16 (BLG-SPEC-239) — EPIC-01

# Decision Record — Stop Distance, Grace Order, Trail Footnote and Exit Zone on Positions

Spec impact: `pages/positions.md` v2.45 (§Urgency Order, §Stop Distance, §Trail Stop Action, §Position Lifecycle State Badge).

## 1. Stop distance basis

`GET /positions` gains `stop_distance_pct`: native, from unrounded prices, 2 dp, or `null`. It uses the same calculation as `GET /portfolio` (`portfolio_service.py:167–174`); one shared helper serves both. `stopDistancePct()` returns this field instead of working the figure out from penny-rounded GBP values.

Finding: the item's premise, a difference caused by FX moving since entry, does not hold. `GET /positions` divides the native price and stop by the same live rate, so FX cancels. The two pages differ only by the rounding of the GBP values. One server figure removes that too.

The breach test (`isPostGraceStopBreach`) is not changed. It decides exits, and the item covers the displayed distance only.

## 2. In-grace positions below their stop

They sort first in tier 4, by grace days left, then ticker. The Action needed cell reads "In grace: stop not enforced" (the Monitor's ruled wording), or "Grace ends today: price at or below stop" on the last day. Why: when grace ends, these positions move straight to "Stop reached". Order and wording only; no exit is suggested (§13).

## 3. Trail footnote

"ATR trail stop = current price − (ATR multiplier × 14-day ATR). The multiplier depends on whether the position is in profit or at a loss. In profit, the stop is never below your entry price."

The old text says the stop is for a profitable position. The button shows for a stored PROFITABLE or EXIT ZONE state, and the price can have fallen below entry since.

## 4. Exit Zone threshold

Fixed at 2R (the user, in session, 2026-12-29). The literal at `position_lifecycle_service.py:216` becomes a named constant with a comment giving the reason: the strategy sets no profit target, so the badge must mean the same on every position. `position_lifecycle_states_registry.md` is updated in-story. `strategy_rules.md` is not changed.

## 5. Pre-approval checks (design gate STEP 2.2)

**Data sources**

| Field shown | View and population | Endpoint | Contract | Whole population? | How closed |
|---|---|---|---|---|---|
| To stop % | Positions table, cards and grid; every open position | `GET /positions` | `position_endpoints.md`: field absent today | No | **Gap, in ST-06's scope:** the story adds the field, contract line and `openapi.yaml` entry in one commit |
| Distance to stop % | Risk Dashboard; every open position | `GET /portfolio` | `portfolio_endpoints.md:150`: "`(current price − current stop) / current price`…" | Yes | — |
| Grace days left, price, stop | Positions; every open position | `GET /positions` | `grace_days_remaining`, `current_price`, `current_trailing_stop` | Yes | — |
| Trail values | Trail modal; one position | `GET /positions/{id}/stop-trail` | unchanged | Yes | — |

**Writers**

| Claim | Writers found | Holds? | How closed |
|---|---|---|---|
| "The % is computed only on the server" | `portfolio_service.py:172`; `positionUrgency.js:82–90` computes its own today | No, today | ST-06 removes the browser calculation |
| "The Exit Zone test exists only in the lifecycle service" | `position_lifecycle_service.py:216`; no other `2 *` R test in `backend/` | Yes | — |
| "Stops are written only by the recompute paths" | `position_service.py:700` (analyze), `:886` (nightly), `split_service.py:305` (confirmed split) | Yes, with the split adjustment | No claim in the spec depends on it |

**Worked examples**

| Input (native) | Positions | Risk Dashboard | Order |
|---|---|---|---|
| price 100.00, stop 95.00, post-grace | 5.0%, tier 3 (exactly 5.0 is near stop) | 5.0% | tier 3 |
| price 100.00, stop 94.99 | 5.0% shown, 5.01 tested: not near stop | 5.0%, outside the ≤ 5 band | tier 4 |
| price 100.00, stop 100.00, post-grace | STOP REACHED, 0.0% | 0.0% | tier 2 |
| price 98.00, stop 100.00, post-grace | STOP REACHED, −2.0% | −2.0% | tier 2 |
| price 98.00, stop 100.00, 5 grace days left | "In grace: stop not enforced" | not enforced (grace) | first in tier 4 |
| same, 1 grace day left | "Grace ends today: price at or below stop" | not enforced (grace) | before the 5-day row |
| price 105.00, stop 100.00, 1 grace day left | "Grace ends today" | not enforced (grace) | tier 4, after rows with a distance |
| no stop | "—" | "—" | last in its tier |
| split pending | "Paused: split to confirm" | as shipped | tier 0 |
| price at entry + 2R exactly | EXIT ZONE | n/a | by tier test |
| entry + 1.99R, plan target 1.5R | PROFITABLE (the plan target is not used) | n/a | by tier test |

Time boundaries: prices and stops are as stored on both pages, so a weekend or a stale price gives the same figure on both. Grace days turn at UTC midnight on the server.

**Dependent states**

| Rule | Depends on | State | Result |
|---|---|---|---|
| To stop % shown | grace / split / stop | in grace · pending · none | "Not enforced (grace)" · "Paused: split to confirm" · "—" |
| Grace-breach order | split state | pending | tier 0 wins |
| Grace-breach order | market regime | risk-off exit flagged | tier 1 wins |
| Trail button | `position_state` | PROFITABLE, EXIT ZONE / others | shown / hidden |

**Callers**

| Changed | Callers | Covered |
|---|---|---|
| `stopDistancePct` | `positionUrgency.js:104`, `:113`, `:151`; `Positions.js:783` | Yes |
| `sortByUrgency` | `Positions.js:1354` (all three layouts) | Yes |
| Action needed cell | `Positions.js:763–773` | Yes |
| `GET /positions` (additive) | existing readers ignore the new field | Yes |
| Risk Dashboard's own `stopDistancePct` | `PositionRiskTable.js:28`, `:35`: already reads the server field | No change |
| 2R constant | `position_lifecycle_service.py:216` only | Yes |
| Tests | SC-POSDF-01, SC-POSDC-01 (order); mocks that omit the new field | Updated in-story |

## Approval

Head of UX & Design: approved (agent-mediated, Design Gate Engine), 2026-12-29. ST-16: the user, in session, 2026-12-29.
