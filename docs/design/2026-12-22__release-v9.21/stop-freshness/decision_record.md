**Owner:** Head of UX & Design
**Class:** Design Decision Record
**Status:** Approved
**Cycle:** 2026-12-22__release-v9.21
**Stories:** ST-04 (BLG-FE-233), ST-05 (BLG-FEAT-100) — EPIC-01

# Decision Record — Stop Freshness Panel: Formats, Refresh, States and Threshold

## 1. Scope of this record

This record covers the System Status Stop Freshness panel (`system_status.md` v1.4 §Stop Freshness Panel; design source `docs/design/2026-10-16__release-v9.13/stop-freshness-status/decision_record.md`). It fixes the age format, makes the panel follow the page's refresh controls, adds a retry and a hint, and records the ST-05 threshold decision.

Spec impact: `pages/system_status.md` v1.4 → v1.5. Sprint Execution adds the rejection rationale to `metrics_definitions.md` §Stop Freshness's "Threshold: none" line in-story (ST-05 AC).

## 2. Product Owner decision (ST-05; the user, in session, 2026-12-22)

**No threshold.** The panel stays a neutral reading with no status colour. Rationale for the "Threshold: none" line: "Weekend and holiday gaps are expected, so age alone does not show a fault; a missed nightly stop run is alerted by the nightly-stop staleness check (ST-13, BLG-OPS-239), not by this panel. Decided 2026-12-22 (Product Owner)." ST-05 then needs no Playwright case, and ST-04 applies no threshold.

## 3. Age format (ST-04)

`formatStopAge(hours)`:

1. `null` or not a number → "—".
2. `h = max(0, hours)`: a negative age, from server clock skew, is clamped.
3. `r = round(h, 1)`. If `r < 48` → "{r with one decimal} h".
4. Otherwise `t = round(h)` (whole hours) → "{floor(t / 24)} d {t mod 24} h".

Rounding happens before the branch is chosen, so 47.96 h, which rounds to 48.0, is shown in days.

## 4. Refresh

- The header's **Refresh Health** button also refetches `GET /positions/stop-freshness`. Its label is unchanged.
- **Auto-refresh** on: the panel uses the same `refetchInterval` as the health query (5 s). Off: no interval.
- "As of {local time}" always comes from the response's `as_of`, so each refetch updates it.

## 5. States

| State | Display |
|-------|---------|
| Loading (first load) | single-line `Skeleton` (unchanged) |
| Refetching with data shown | figures stay; no skeleton |
| Unavailable | "Stop freshness unavailable." then a "Retry" text button (`data-testid="stop-freshness-retry"`, `text-sm font-medium text-app-accent underline-offset-2 hover:underline`) that refetches the panel only. Same pattern as the Today list's per-group Retry |
| No open positions | "No open positions." (unchanged) |
| `never_recalculated > 0` | the existing "{m} never recalculated" line, plus a muted hint under it (`text-xs text-slate-600 dark:text-slate-400`, `data-testid="stop-freshness-never-hint"`): "A stop is first recalculated after the position's grace period ends, by the nightly job or when Positions loads." |
| `never_recalculated = 0` | neither line |

## 6. Pre-approval checks (design gate STEP 2.2)

**Data sources:** none new. The panel keeps reading `GET /positions/stop-freshness` (`position_endpoints.md` v2.17.0, all open positions).

**Writers**

| Claim (hint copy) | Writers found | Holds? | How closed |
|-------------------|---------------|--------|------------|
| "A stop is first recalculated after grace, by the nightly job or when Positions loads" | `metrics_definitions.md` §Stop Freshness Source: `stop_calculated_at` is written by `GET /positions/analyze` on a post-grace recompute and by `POST /positions/nightly-stop-update`. In-grace positions are not recomputed (§6.3) | Yes | ST-04 greps the writers of `stop_calculated_at` again before the build (first-time-right #7) |
| "Refresh re-requests the panel" | `SystemStatus.js:383` calls `refetchHealth()` only, and `:206` puts the interval on the health query only | No (today) | The defect ST-04 fixes (§4) |

**Worked examples:** age format. One surface (System Status); `system_status.md` is the only spec that shows it.

| `hours` | Shown |
|---------|-------|
| null | "—" |
| −0.4 | "0.0 h" |
| 0 | "0.0 h" |
| 18.44 | "18.4 h" |
| 47.94 | "47.9 h" |
| 47.96 | "2 d 0 h" |
| 48.0 | "2 d 0 h" |
| 71.6 | "3 d 0 h" |
| 77.4 | "3 d 5 h" |
| 150.2 (stale: no run for a week) | "6 d 6 h" |

Time boundaries: `as_of` is the server's UTC time and is shown in local time. Ages are server-computed, so UTC midnight, weekends and quiet days change no format rule. A position that closes drops out of the next response. No threshold, so no boundary rows for one.

**Dependent states**

| Rule | Depends on | State | Result |
|------|------------|-------|--------|
| Auto refetch | Auto-refresh switch | on / off | 5 s / none |
| Hint shown | `never_recalculated` | 0 / > 0 | hidden / shown |
| Retry shown | query | error / ok | shown / hidden |

**Callers**

| Changed | Callers | Covered |
|---------|---------|---------|
| `formatStopAge` (exported) | `SystemStatus.js:76`, `:86`; tests in `tests/e2e/system-status.spec.js` (SC-SS-09a–09c) | SC-SS-09b's "48.0 h" expectation for 47.96 becomes "2 d 0 h" and its comment is corrected (slice scope) |

## 7. Approval

Head of UX & Design: approved (agent-mediated, Design Gate Engine), 2026-12-22. Product Owner: decision in §2 (the user, in session, 2026-12-22).
