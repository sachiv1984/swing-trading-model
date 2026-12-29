**Owner:** Head of UX & Design
**Class:** Design Decision Record
**Status:** Approved
**Cycle:** 2026-12-29__release-v9.22
**Stories:** ST-12 (BLG-SPEC-238) — EPIC-01

# Decision Record — Stops Moved Rules and Recent Activity Copy

Spec impact: `pages/dashboard.md` v4.23 (§1B, TL-09, §4 Card 5, §4A, Known Deviations).

## 1. Decision

The shipped Stops moved rule is right, so the spec changes to match it. No run date is added to the API: the window already covers the last run, and a date would change nothing the user sees.

Recent Activity's empty text becomes "Trades you close will appear here." `GET /trades` returns closed trades only, and stop moves are in the Today list. The current text promises stop updates that never appear.

## 2. Pre-approval checks (design gate STEP 2.2)

**Data sources**

| Field shown | View and population | Endpoint | Contract | Whole population? | How closed |
|---|---|---|---|---|---|
| Moves | Today list; every open position | `GET /positions` | `stop_last_moved_date`, `previous_stop`, `current_trailing_stop_native` | Yes | — |
| Recent trades | Card 5; last 5 trades | `GET /trades` | `trade_endpoints.md:36`: "all closed trades" | Closed only | **Gap:** closed by the copy change; the spec notes "opened" cannot occur |

**Writers**

| Claim | Writers found | Holds? | How closed |
|---|---|---|---|
| "Stops are moved only by the nightly job" (old spec) | `position_service.py:700` (analyze) and `:886` (nightly), both through `record_stop_move` (`:115`) | No | Spec corrected: both paths |
| "No API sends `stop_updated_date`" | no hit in `backend/` | Yes | "Stop updated" entry removed from the spec |

**Worked examples**

| Now (UTC) | `stop_last_moved_date` | Shown? |
|---|---|---|
| Wednesday 09:00 | Tuesday | Yes |
| Wednesday 17:00 | Wednesday (snapshot run) | Yes, with Tuesday's |
| Thursday 00:01 | Tuesday | No |
| Saturday | Friday | Yes |
| Monday 09:00 | Friday | Yes |
| Tuesday 09:00 | Friday | No |
| any | a week ago | No |
| any | today, `previous_stop` null | No |
| any | today, position closed since | No |

Run-date source: none; the window stands in for it (above). ST-92 tests these clocks.

**Dependent states**

| Rule | Depends on | State | Result |
|---|---|---|---|
| Quiet-day line | Stops moved group | empty / not empty | line can show / line hidden |
| Empty copy | Card 5 | no closed trades | new text |

**Callers**

| Changed | Callers | Covered |
|---|---|---|
| `stopsMovedWindow` | `TodayList.js:195–212` | No change |
| Empty copy | `RecentActivityCard.js:46` | Yes; the test that asserts the old text is updated |

## Approval

Head of UX & Design: approved (agent-mediated, Design Gate Engine), 2026-12-29. Product Owner: with the gate's artefacts.
