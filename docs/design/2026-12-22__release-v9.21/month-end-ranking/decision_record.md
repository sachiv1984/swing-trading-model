**Owner:** Head of UX & Design
**Class:** Design Decision Record
**Status:** Approved
**Cycle:** 2026-12-22__release-v9.21
**Stories:** ST-01 (BLG-FEAT-105) — EPIC-01

# Decision Record — Month-End Ranking on Positions and the Dashboard

## 1. Scope of this record

ST-01 shows, before month end, which open positions are outside the momentum ranking that the month-end rebalance rule (`strategy_rules.md` §8.4) tests. It adds a marker and an expanded-row line on Positions, a header line with the next evaluation date, and a Dashboard Today list group in the last three trading days of a month.

Spec impact: `pages/positions.md` v2.36 → v2.37 (§Month-End Ranking); `pages/dashboard.md` v4.15 → v4.16 (§1B group order and TL-35 to TL-40). Sprint Execution updates `position_endpoints.md` and `openapi.yaml` in-story (slice scope).

## 2. Product Owner decisions (the user, in session, 2026-12-22)

1. **No rank number.** The slice's "Outside top 5 — rank N" cannot be filled in. The DS-39 run marker (`momentum_signal_runs.tickers_ranked`) stores only the tickers that qualified, and a holding can be outside the ranking while ranked by momentum, because it is below its 200-day average or its market is risk-off (§8.4's three conditions). The marker reads **"Outside ranking"**. No migration.
2. `momentum_rank` is the holding's place (1–5) in the stored ranking. The run writes `tickers_ranked` in rank order (`signal_service.py:375`, sorted by `rank`). It is `null` when the holding is not in the ranking. It is returned and not displayed. The Today list's New signals group also does not show rank numbers (`dashboard.md` §1B).

## 3. Data

### 3.1 New fields on each `GET /positions` row

| Field | Type | Value |
|-------|------|-------|
| `in_top_ranking` | bool or null | `true` if the ticker is in the latest completed run's `tickers_ranked`, otherwise `false`. `null` only when no run has ever completed for the portfolio |
| `momentum_rank` | int or null | 1-based place in `tickers_ranked`; `null` when not in it or no run |
| `ranking_run_date` | date or null | That run's `run_date` (`YYYY-MM-DD`); `null` when no run |
| `next_rebalance_date` | date | The first date on or after the server's UTC `today` that the month-end job treats as the last trading day of the month, for the row's market. Today this is `_is_last_trading_day_of_month` (`signal_service.py:418`, weekdays only). When ST-45 (BLG-BE-187) ships, it uses ST-45's per-market exchange calendar. The page never computes it in the browser |
| `trading_days_to_rebalance` | int | The number of trading days `d` with `today < d ≤ next_rebalance_date`, on the same calendar. It is 0 on the day itself |

- **Latest run:** a new read, `get_latest_momentum_signal_run(portfolio_id)`, takes the row with the greatest `run_date` (then `completed_at`) from `momentum_signal_runs`. The month-end job's own read, `get_momentum_signal_run(portfolio_id, run_date)`, is unchanged.
- **Where the fields are added:** in the `GET /positions` endpoint (`main.py:719`), after `get_positions_with_prices()` returns. The shared function's other callers (`reports_service.py:186`, `health_service.py:379`) are left unchanged. The latest run is read once per request.
- **Restated AC note:** AC 1's "a ticker absent from the latest run returns `in_top_ranking: false`" holds whenever a run exists. The `null` case (no run ever) is new (addendum).

### 3.2 Which positions count as "outside"

A position is **outside** when `in_top_ranking === false` and none of these holds:

- `getExitCondition(position)` returns `riskOff` or `stopBreach`: §8.4 precedence says §8.1/§8.2 governs.
- A split is pending (`isSplitPending`): its exit tests are paused (`positions.md` §Split Detected State).

The shared predicate is `isOutsideRanking(position)` in `src/lib/exitCondition.js`, next to `getExitCondition`. It applies in grace: §8.4 applies during the grace period.

## 4. Positions page

- **Marker:** in the Ticker cell, under the ticker, an "Outside ranking" text button (`text-xs font-medium text-app-warning`, `data-testid="outside-ranking-{ticker}"`). It is focusable and opens the same hover/focus/tap tooltip as `StaleMarker`. Tooltip and accessible description: "Not in the latest momentum ranking ({d MMM yyyy} run): the top 5 tickers by 12-month momentum that are above their 200-day average in a risk-on market. If it is still outside on {d MMM yyyy}, it meets the month-end rebalance exit condition." The second date is `next_rebalance_date`. The Grid view card shows the same marker under the ticker.
- **Urgency order:** unchanged. The marker does not change a tier (`positions.md` §Urgency Order).
- **Expanded row:** a new "Momentum ranking" label/value: "In ranking ({d MMM} run)", "Outside ranking ({d MMM} run)" or "Not available". Positions excluded by §3.2 read "Outside ranking — {condition} applies" when `in_top_ranking` is false. {condition} is "risk-off", "stop reached" or "split to confirm".
- **Header line:** the PageHeader description becomes "{n} active positions · Next month-end rebalance: {EEE d MMM yyyy}" (`data-testid="next-rebalance-date"`). If the open positions' markets have different dates: "Next month-end rebalance: US {EEE d MMM} · UK {EEE d MMM}". With no open positions, the line is not shown.
- **§13:** display only. The marker shows the state of an existing strategy test, and nothing is labelled a recommendation before the evaluation day. No new ranking or score is displayed. The copy passes `scripts/check_ui_copy_forbidden_phrases.py`.

## 5. Dashboard Today list

A new group, **Month-end rebalance**, sits at order 4, after Exits due. The later groups move down one place.

- **Shown when:** at least one outside position (§3.2) has `trading_days_to_rebalance ≤ 2` (the last three trading days of its market's month) and a non-null ranking.
- **Header:** "Month-end rebalance". There is no count, as with Market regime, because its single row carries the count.
- **Row:** "Month-end rebalance on {d MMM}: {N} holding{s} outside the ranking". When the counted holdings' dates differ, it reads "on {d MMM} (UK) and {d MMM} (US)". When `ranking_run_date` is before the previous trading day, " (ranking from {d MMM})" is added. The row links to `/Positions` (`data-testid="today-item-rebalance"`, `aria-label="Review holdings outside the ranking"`). One `due_today_action` event is written on click (TL-31 pattern).
- **Quiet day:** this group counts as an item group, so the quiet line is not shown while it is.
- **Source failure:** it is part of the `GET /positions` group set, so a failed request shows its "Couldn't load Month-end rebalance." line.

## 6. Pre-approval checks (design gate STEP 2.2)

### 6.1 Data sources

| Field shown | View and population | Endpoint | Contract line | Whole population? | How the gap is closed |
|-------------|---------------------|----------|---------------|-------------------|-----------------------|
| Marker, expanded-row ranking line | Positions table, grid and expanded row; every open position | `GET /positions` | `position_endpoints.md:94` "Returns all **open positions** with live prices…" | Yes | The new fields are added to every row (§3.1). Contract and `openapi.yaml` in-story |
| Header date | Positions header; one per market held | `GET /positions` `next_rebalance_date` | as above | Yes | **Gap (no source):** the slice has no field for the date, and computing it in the browser would duplicate the job's rule. Closed by this artefact: `next_rebalance_date` (addendum) |
| Today item | Dashboard; outside positions in the window | `GET /positions` `trading_days_to_rebalance` | as above | Yes | **Gap (no source)** for "last three trading days". Closed by this artefact: `trading_days_to_rebalance` (addendum) |
| Rank number | — | — | `tickers_ranked` holds tickers only (`database.py:4390`) | — | **Gap:** "rank N" not stored. Closed by the Product Owner decision (§2.1): no N |

### 6.2 Writers

| Claim | Writers found | Holds? | How closed |
|-------|---------------|--------|------------|
| "The ranking is written only by the momentum signal run" | `record_momentum_signal_run` (`database.py:4403`) is called only by `_record_run_completed` (`signal_service.py:413`), from `signal_service.py:342` (empty run) and `:386`. That runs on `POST /signals/generate` (`main.py:1470`), scheduled by `daily-snapshot.yml:48` (16:00 UTC, weekdays). The client method `base44Client.js:266` has no caller in `src/` | Yes | — |
| "`tickers_ranked` is in rank order" | `signal_service.py:375` sorts by `rank` before `:386` writes | Yes | — |
| "Same last-trading-day rule as the month-end job" | `_is_last_trading_day_of_month` (`signal_service.py:418`) is the only rule, used at `:484`. ST-45 replaces it this cycle | Yes, until ST-45 | `next_rebalance_date` calls the job's helper, so it follows ST-45 when that ships (addendum) |

### 6.3 Worked examples

Run-date source: `GET /positions` `ranking_run_date` (from `momentum_signal_runs.run_date`). "Today" is the server's UTC date. The run is at 16:00 UTC on weekdays; the month-end job is at 22:45 UTC on weekdays (`rebalance-exit.yml:31`).

| Input | Positions marker | Expanded row | Header | Today list |
|-------|------------------|--------------|--------|------------|
| AAPL in ranking, run today | none | "In ranking (22 Dec run)" | "Next month-end rebalance: Thu 31 Dec 2026" | not shown |
| MSFT outside, Tue 22 Dec (`trading_days_to_rebalance` 7) | "Outside ranking" | "Outside ranking (22 Dec run)" | as above | not shown (7 > 2) |
| MSFT outside, Tue 29 Dec (2) | "Outside ranking" | as above | as above | "Month-end rebalance on 31 Dec: 1 holding outside the ranking" |
| MSFT outside, Thu 31 Dec (0), 10:00 UTC, before the run | "Outside ranking" (30 Dec run) | "Outside ranking (30 Dec run)" | "…Thu 31 Dec 2026" | shown; no "(ranking from)", because 30 Dec is the previous trading day |
| Same, 23:00 UTC, after the job | unchanged until UTC midnight; any rebalance signal is on Signals | unchanged | "…Thu 31 Dec 2026" | shown until midnight |
| UTC midnight to Fri 1 Jan | marker stays (the 31 Dec run is still the latest) | — | "…Fri 29 Jan 2027" (weekday rule) | not shown |
| Weekend: Sat 29 Aug 2026, month end Mon 31 Aug (US), today's rule | "Outside ranking" (28 Aug run) | — | "…Mon 31 Aug 2026" | shown (1 ≤ 2) |
| Same after ST-45: UK 31 Aug is a bank holiday, UK last session Fri 28 Aug | — | — | "US Mon 31 Aug · UK Fri 28 Aug" | UK holding counted on Fri 28 (0), not on Sat 29 (the UK date has passed; next is 30 Sep) |
| Stale: last run Mon 21 Dec, today Tue 29 Dec | "Outside ranking" (tooltip "21 Dec 2026 run") | "(21 Dec run)" | — | "…: 1 holding outside the ranking (ranking from 21 Dec)" |
| No run ever | none | "Not available" | header still shows the date | not shown |
| Outside and risk-off | none (risk-off governs) | "Outside ranking — risk-off applies" | — | not counted |
| Outside, post-grace stop reached | none | "Outside ranking — stop reached applies" | — | not counted |
| Outside, split pending | none | "Outside ranking — split to confirm applies" | — | not counted |
| Outside, in grace | "Outside ranking" | "Outside ranking (… run)" | — | counted (§8.4 applies in grace) |
| Empty ranking (run completed, `tickers_ranked` []) | every eligible holding marked | — | — | N = every eligible holding |
| Latest outside position closes | gone with the row | — | — | count falls; hidden at 0 |

### 6.4 Dependent states

| Rule | Depends on | State | Result |
|------|------------|-------|--------|
| Marker shown | `getExitCondition` | riskOff / stopBreach / none | hidden / hidden / per `in_top_ranking` |
| Marker shown | split | pending / not | hidden / per `in_top_ranking` |
| Marker shown | ranking | `true` / `false` / `null` | hidden / shown / hidden |
| Today group | window | `trading_days_to_rebalance` 0–2 / > 2 | eligible / hidden |
| Today group | `GET /positions` | loading / failed / ready | skeleton row / error line / per rule |

### 6.5 Callers

| Changed | Callers | Covered |
|---------|---------|---------|
| `GET /positions` (new fields, additive) | `useSharedQueries.js`, `Positions.js`, `DailyMonitor.js`, `PositionCard.js`, `SplitConfirmDialog.js`, `CommandPalette.js`, `PositionNotesSection.js`, `Performance.js`, `RiskDashboard.js`, `Signals.js`, `TradeEntry.js`, and `TodayList.js` via shared queries | Additive; only Positions, PositionCard and TodayList read the new fields |
| `get_positions_with_prices()` | `main.py:719`, `reports_service.py:186`, `health_service.py:379` | Not changed (§3.1) |
| `exitCondition.js` (new `isOutsideRanking`) | new export; `getExitCondition` unchanged | Covered |
| Month-end rule helper | `signal_service.py:484` and the new `next_rebalance_date` | One helper shared with ST-45 (addendum sequencing) |

## 7. Approval

Head of UX & Design: approved (agent-mediated, Design Gate Engine), 2026-12-22. Product Owner: decisions in §2 (the user, in session, 2026-12-22); record approved at the gate (`design_gate.md`).
