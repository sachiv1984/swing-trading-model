**Owner:** Head of UX & Design
**Class:** Design Decision Record
**Status:** Approved
**Cycle:** 2026-12-29__release-v9.22
**Stories:** ST-21 (BLG-FE-283), ST-22 (BLG-FE-284), ST-23 (BLG-UX-09) — EPIC-02

# Decision Record — From Research and Signals to a Plan, and from a Plan to a Trade

Spec impact: `pages/research_view.md` v1.6 (§4.7); `pages/trade_plan.md` v1.42 (§10.1); `pages/signals.md` v0.14 (§"Plan this" Action).

## 1. Research View

"Create Trade Plan" is built with the shared `planThisUrl`. For a signal with status `new` or `watchlisted` it carries the entry price and signal ID. Otherwise it carries ticker and market, as today.

## 2. After saving a new plan

"Start Trade from Plan" shows as soon as the new plan is saved and loaded, under the edit page's rules. It uses the **saved** values. Unsaved edits are not carried, as on the edit page today.

## 3. Watchlisted signal card (Head of UX & Design, 2026-12-29)

"Plan this" sits at the right of the "Added to Watchlist" banner. Today it hangs alone on a line below. Under `sm` it is full width beneath the banner. The "§4.1" wording half of this item shipped at v9.19.

## 4. Pre-approval checks (design gate STEP 2.2)

**Data sources**

| Field shown | View and population | Endpoint | Contract | Whole population? | How closed |
|---|---|---|---|---|---|
| Entry price, signal ID and status | Research View; one ticker | `GET /research/{ticker}` | `pre_trade_research_endpoints.md:41–51`, `:92`: `signal_id`, `entry_price`, `status` "(e.g. `active`, `pending`, `closed`)" | Yes | **Gap:** those status values are out of date; the API returns the stored signal status (`research.py:183`). ST-21 corrects the line (addendum) |
| Planned entry, stop, shares | Trade Plan after create | `GET /trade-plans/{id}` | returned and already used by the edit page (`TradePlan.js:904`), but `trade_plan_endpoints.md` does not list them | Yes | **Gap:** ST-22 adds the three fields to the contract (addendum) |

**Writers**

| Claim | Writers found | Holds? | How closed |
|---|---|---|---|
| "Opening a plan link writes nothing" | `planThisUrl` builds a URL; plans are written by `database.py:1904`, `:2012` on save | Yes | — |

**Worked examples**

| Case | Result |
|---|---|
| signal `new`, price 200.00 | entry price filled, Signal Context shown |
| signal `watchlisted`, price null | signal carried, no entry price |
| signal `entered` or `dismissed` | ticker and market only |
| no signal | ticker and market only |
| new plan saved, status eligible | button shows after the plan loads |
| new plan saved, not eligible | no button |
| saved, then shares edited but not saved | button carries the saved shares |
| plan load fails | no button; the save message stays |

No date rule.

**Dependent states**

| Rule | Depends on | State | Result |
|---|---|---|---|
| Start Trade button | plan status | eligible / other | shown / hidden |
| "Plan this" on a signal card | signal status | new / watchlisted / other | action row / beside the banner / hidden |

**Callers**

| Changed | Callers | Covered |
|---|---|---|
| `planThisUrl` | `Screener.js:555`, `TodayList.js:458`, `SignalCard.js:21`; new: `Research.js:380` | Unchanged function, one new caller |
| Start Trade handler | `TradePlan.js:892–916` | Yes: one shared handler for both cases |
| `PlanThisButton` | `SignalCard.js` (new and watchlisted) | Yes |

## Approval

Head of UX & Design: approved (agent-mediated, Design Gate Engine), 2026-12-29. ST-23: Head of UX & Design, 2026-12-29. Product Owner: with the gate's artefacts.
