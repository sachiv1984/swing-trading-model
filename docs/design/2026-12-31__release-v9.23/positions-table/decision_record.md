**Owner:** Head of UX & Design
**Class:** Design Decision Record
**Status:** Approved
**Cycle:** 2026-12-31__release-v9.23
**Stories:** ST-01 (BLG-FE-385), ST-09 (BLG-FE-290), ST-10 (BLG-FE-292), ST-11 (BLG-FE-293), ST-12 (BLG-BE-216), ST-13 (BLG-BE-240) — EPIC-01

# Decision Record — Positions Table

Spec impact: `pages/positions.md` v2.49 (§View Switcher, §Position Deep Link, §Grace Period View, §Stop Direction, §Responsive Behavior, §Strategy Compliance Panel).

## 1. Which view opens

*Covers ST-01.*

- With no stored choice, Positions opens on the **table**, at every width. Below `md` the table already renders decision cards in urgency order, so a phone gets the same information.
- The last choice is stored in this browser (`localStorage` key `positions.viewMode`, `table` or `grid`) and reused. Any other value, or blocked storage, opens the table.
- The Strategy Compliance and paper account panels sit under the table, so they now show by default.
- An in-grace Grid card's stop tile reads "Not enforced (grace)", the table's text, from one shared constant.

## 2. Deep links and the grace entry

*Covers ST-09, ST-10.*

- `?position=` and a confirmed `?split=` highlight the row in either view. They expand it only when the table is showing.
- `?grace=open` opens the grace entry and is then removed from the address (replace), so following the link again opens it again.
- `isGraceEndingToday` is already shared by Home and Positions; only the string-value test (`"1"`) remains.

## 3. Compliance panel

*Covers ST-11, ST-12.*

- The panel body has no fixed height. Its table scrolls sideways inside itself (`overflow-x-auto`, focusable region named "Strategy compliance table"). The open and close height change does not run under reduced motion.
- **Stop Age** = whole UTC days since `stop_last_moved_date`. With no recorded move it stays `holding_days`. In grace it stays "Not set".

## 4. Stop direction

*Covers ST-13.*

Built as approved on 2026-12-10 (`position-cues` §2), with one added rule: the cue is hidden when `stop_distance_run_date` is more than 4 calendar days old. "Since last run" would otherwise describe an old run as the latest. Four days covers a weekend with a Monday holiday.

## 5. Pre-approval checks (design gate STEP 2.2)

**Data sources**

| Field shown | View and population | Endpoint | Contract | Whole population? | How closed |
|---|---|---|---|---|---|
| Stop, grace flag | Grid card; open positions | `GET /positions` | `grace_period`, `grace_days_remaining` | Yes | — |
| Stop Age | Compliance panel; open positions | `GET /positions/compliance` | "`stop_age_days`: Approximate days since the stop was last set. `null` for grace-period positions" (`position_endpoints.md:947`) | Yes | ST-12 rewrites the definition |
| Run distance and date | To stop cell; open positions | `GET /positions` | not returned today | **Gap** | ST-13 adds `stop_distance_pct_at_run`, `stop_distance_run_date` |

**Writers**

| Claim | Writers found | Holds? | How closed |
|---|---|---|---|
| "`stop_last_moved_date` records every raise" | `position_service.py:136` (both recompute paths) | Yes | — |
| "Only the nightly run writes the run distance" | none yet; `run_nightly_trailing_stop_update` (`position_service.py:784`) | n/a | ST-13 adds the one writer |

**Worked examples**

| Stored view | Desktop | Below `md` |
|---|---|---|
| none, unreadable, or storage blocked | table | decision cards |
| `grid` | grid | grid, one column |
| `table` | table | decision cards |

| Last move (UTC today = Thu 31 Dec) | Stop Age |
|---|---|
| today | 0 days |
| Wed 30 Dec, read at 00:01 UTC Thu | 1 day |
| 10 days ago | 10 days |
| none, held 14 days | 14 days |
| in grace | Not set |

| Distance now, at run 6.00% | Cue |
|---|---|
| 5.75% or 6.25% | No change since last run |
| 5.74% | ▼ 0.3 pts closer since last run |
| 6.26% | ▲ 0.3 pts further since last run |
| no run value; in grace; split pending; distance null | none |
| run date 4 days old (Friday run, Tuesday morning) | shown |
| run date 5 days old | none |

The run date comes from `stop_distance_run_date` (UTC). A closed position leaves the table with its cue.

**Dependent states**

| Rule | Depends on | State | Result |
|---|---|---|---|
| Panels under the table | view | table / grid | shown / hidden |
| Row expanded by a link | view on arrival | table / grid, then switched to table | expanded / not expanded |
| Stop direction | grace, split, run value | any of the three blocks it | no cue |

**Callers**

| Changed | Callers | Covered |
|---|---|---|
| `viewMode` | `Positions.js:41`, `:305–329`, `:390`, `:429`, `:434` | Yes |
| `isGraceEndingToday` | `TodayList.js:188`, `PositionCells.js:246`, `:259` | Unchanged |
| `stop_age_days` | `StrategyCompliancePanel.js:183` only | Yes |
| `run_nightly_trailing_stop_update` | nightly job (`nightly-stop-update.yml:21`) | ST-13 |
| Tests that expect the grid first | the Positions Playwright specs | ST-01 updates them |

## Approval

Head of UX & Design: approved (agent-mediated, Design Gate Engine), 2026-12-31. Product Owner: approved (the user, in session, 2026-12-31).
