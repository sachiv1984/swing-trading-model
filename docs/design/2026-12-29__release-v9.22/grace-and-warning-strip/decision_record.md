**Owner:** Head of UX & Design
**Class:** Design Decision Record
**Status:** Approved
**Cycle:** 2026-12-29__release-v9.22
**Stories:** ST-08 (BLG-SPEC-234), ST-09 (BLG-SPEC-235), ST-10 (BLG-SPEC-236), ST-11 (BLG-SPEC-244) — EPIC-01

# Decision Record — Grace View and Positions Warning Strip

Spec impact: `pages/positions.md` v2.45 (§Warning Strip, §Grace Period View, §Grace Days Remaining Column); `pages/risk_dashboard.md` v0.1.19 (§5.2).

## 1. Product Owner decision (the user, in session, 2026-12-29)

The strip shows only real warnings. The data-age line appears at 4 hours or older. A failed drawdown or concentration check says so and offers Retry.

## 2. What the strip shows

- Data under 4 hours old: nothing. With no other entry, no strip.
- A failed drawdown or concentration request: "Couldn't check the drawdown limit." or "Couldn't check the concentration limits.", with Retry. Today neither query checks `res.ok`, so an error reads as "no warning".
- A failed last-sync request: nothing, because there is no age to state.

## 3. Which positions the grace view lists

Only positions in grace now (`isInGrace`). A position whose grace has ended leaves the list, whatever its stored state. The strip, the Risk Dashboard panel and Dashboard Card 3 then count the same rows. Alerts stand in only while `GET /positions` is loading or has failed, and only those with 1 or more days left.

## 4. One day convention

`grace_days_remaining` = n, and n = 1 is the last day. The day label is "Day {min(11 − n, 10)} of 10" everywhere on Positions. An end in the future is n − 1 days away. The grace view's sentence says n days today, one more than the Risk panel says for the same position; it moves to n − 1. The row's test ID uses the position ID.

## 5. Pre-approval checks (design gate STEP 2.2)

**Data sources**

| Field shown | View and population | Endpoint | Contract | Whole population? | How closed |
|---|---|---|---|---|---|
| Grace rows and count | Strip, grace view; every in-grace position | `GET /positions` | `position_endpoints.md`: `grace_period`, `grace_days_remaining` | Yes | — |
| Trade plan line | Grace view rows | `GET /positions/grace-period-alerts?all=true` | "every open position in grace" | Yes; it also returns rows whose stored state is still GRACE after day 10 | Rows join on `GET /positions`, so extra alerts are dropped |
| Drawdown, concentration | Strip; the portfolio | `GET /portfolio/drawdown-status`, `/concentration-status` | unchanged | Yes | — |
| Data age | Strip | `GET /analytics/metrics` `last_sync_at` | unchanged | Yes | — |

**Writers**

| Claim | Writers found | Holds? | How closed |
|---|---|---|---|
| "`isInGrace` and the stored GRACE state can differ" | stored state: `position_lifecycle_service.py:334`, `:346`; `grace_period`: `position_service.py:420` (live days) | Yes | The view uses the live flag |
| "`last_sync_at` says when metrics were computed" | `routers/analytics.py:167` only | Yes | — |

**Worked examples**

| `grace_days_remaining` | Row day label | Grace view sentence | Risk panel and Card 3 |
|---|---|---|---|
| 10 | Day 1 of 10 | ends in 9 days | Next ends in 9 days |
| 3 | Day 8 of 10 | ends in 2 days | Next ends in 2 days |
| 2 | Day 9 of 10 | ends in 1 day | Next ends in 1 day |
| 1 | Day 10 of 10 | ends today | Ends today |
| 0 or `null` after grace | not listed | not listed | not counted |
| `null` in grace | no day label | "is ending" | count only, no next-ends line |

| Data age | Strip entry |
|---|---|
| 3 h 59 min | none |
| 4 h exactly | "Data as of 4 hours ago — may be outdated" |
| 3 days (weekend) | shown, stale |
| request failed | none |

Time boundary: grace days are calendar days counted on the server and turn at UTC midnight. A position that closes leaves every count at the next refetch.

**Dependent states**

| Rule | Depends on | State | Result |
|---|---|---|---|
| Strip shown | its entries | none / any warning / any failed check | no strip / strip / strip |
| Failed entry | drawdown dismissed this session | dismissed, then refetch fails | the failed entry shows |
| Stand-in rows | `GET /positions` | loading or failed / loaded | alerts with n ≥ 1 / positions only |
| `?grace=open` | grace rows | none | no entry to open; the parameter does nothing |

**Callers**

| Changed | Callers | Covered |
|---|---|---|
| `graceRows()` | `Positions.js:477` only | Yes |
| `nextEndsText` | `GracePeriodCard.js:16`, `GracePeriodPanel.js:14` | Unchanged; its 0-day branch is no longer reached |
| `["drawdown-status"]` query | `Positions.js:443` **and** `:1140`, two functions under one key | Both change together; `drawdownActive` (`:1148`) must stay false on a failure |
| `isMetricsStale`, `useMetricsLastSyncAt` | `Positions.js:460`, `:515`; `MetricsStalenessIndicator.js:95–99` (Performance) | Positions only; Performance keeps its line |
| Tests | SC-STALE-04, SC-POSWS-06, SC-POSGV-01/02, `epic01-v34-lifecycle.spec.js:180–232`, `lifecycle-badge-grace-calendar-days.spec.js:123` ("in 2 days" becomes "in 1 day") | Updated in-story |

## Approval

Head of UX & Design: approved (agent-mediated, Design Gate Engine), 2026-12-29. Product Owner: §1 (the user, in session, 2026-12-29).
