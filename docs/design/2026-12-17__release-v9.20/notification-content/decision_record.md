**Owner:** Head of UX & Design
**Class:** Design Decision Record
**Status:** Approved
**Cycle:** 2026-12-17__release-v9.20
**Stories:** ST-25 (BLG-BE-183), ST-26 (BLG-BE-184) — EPIC-05

# Decision Record — Grace-Period Day Numbering and Daily Portfolio Summary Figures

## 1. Scope of this record

ST-25 makes the grace-period warning number days as Positions does (entry day is Day 1). ST-26 gives the Daily Portfolio Summary the figures the preferences page promises.

Spec impact: `pages/notifications.md` v0.18 → v0.19 (§Notification Preferences rows, §Alert Rules row, §Alert History values for both types, §Daily Portfolio Summary Message). `alerts_endpoints.md` is updated in-story (outside this gate's write scope).

## 2. Grace-period day numbering (ST-25)

### 2.1 Rule

`grace_day = holding_days + 1`, where `holding_days` is `live_holding_days()` (calendar days since entry, 0 on the entry day; `utils/calculations.py:499`). This is Positions' "Day {holding_days + 1} of 10" (`Positions.js:913`) and the grace view's `min(11 − grace_days_remaining, 10)` (`GracePeriodView.js:75`). The firing rule is unchanged: `holding_days` 8 and 9 (`alerts_service.py:834`).

### 2.2 Message

| `days_remaining` | Message |
|------------------|---------|
| 2 | "{TICKER}: grace period ends tomorrow (day 9 of 10)." |
| 1 | "{TICKER}: grace period ends today (day 10 of 10)." |

"9", "10" are built from `grace_day` and `GRACE_PERIOD_DAYS`. Title unchanged ("Grace Period Warning — {TICKER}").

### 2.3 Context and Alert History

- `context` and the evaluation `values` gain `grace_day`. `holding_days` stays as stored (a fact: days since entry), so older rows still read correctly.
- Alert History (`alertHistoryValues.js:42`) shows "Day {holding_days + 1} of {min_hold_days} · {days_remaining} day(s) left". It uses `holding_days + 1`, not `grace_day`, so rows written before this change show the right day too.

### 2.4 Preference copy

`NotificationPreferences.js:21`: "Notify on the last 2 days of the grace period". The "2" is the warning window (a named constant, `GRACE_WARNING_DAYS = 2`, beside `GRACE_PERIOD_DAYS` in `constants/strategy.js`), not a day number. `notifications.md` §Alert Rules row: "Fixed (last 2 days)".

### 2.5 Worked examples (run-date source: server `date.today()` in UTC on Render, shared by `live_holding_days()`, `GET /positions` and `GET /positions/grace-period-alerts`)

| `holding_days` | Alert feed / Telegram / email | Alert History | Positions badge | Grace view | Grace-period-alerts list |
|----------------|-------------------------------|---------------|-----------------|------------|--------------------------|
| 0 (entry day) | none | none | Day 1 of 10 | Day 1 of 10 | not listed (`> 2` left) |
| 7 | none | none | Day 8 of 10 | Day 8 of 10 | not listed |
| 8 | "ends tomorrow (day 9 of 10)" | Day 9 of 10 · 2 day(s) left | Day 9 of 10 | Day 9 of 10 | listed, 2 left |
| 9 | "ends today (day 10 of 10)" | Day 10 of 10 · 1 day(s) left | Day 10 of 10, "Grace ends today" | Day 10 of 10 | listed, 1 left |
| 10 | none (out of grace) | none | not in grace | "Grace period has ended" | listed, 0 left |
| null entry date | falls back to stored `holding_days` (`calculations.py:520`) | as stored + 1 | as GET /positions | as alerts list | as `days_in_state` rule |
| **Time boundaries** | | | | | |
| Alert written Mon 21:30 UTC at day 9, read Tue | feed still reads "day 9 of 10" with Mon's timestamp | Day 9 | Day 10 | Day 10 | 1 left |
| Weekend | alerts do not run (cron Mon–Fri); a day-9 Saturday gets no warning | — | counts calendar days | same | same |
| Across UTC midnight | all surfaces move to the next day together (one clock) | | | | |
| Stale (no run for a week) | no new warning; the old row keeps its day | old day | current day | current day | current |
| Position closed after the alert | alert row stays | stays | position gone | gone | gone |

A feed row describes the day it was written, and shows its timestamp, so the Monday/Tuesday row is not a disagreement. Positions and the alert agree on the day each alert is written, which is the slice AC.

## 3. Daily Portfolio Summary figures (ST-26)

### 3.1 Product Owner decision, 2026-12-17

**The day's change is the change in deposit-adjusted total P&L since the latest snapshot dated before today** (the user, in session). Deposits and withdrawals do not distort it. It is labelled with that snapshot's date.

### 3.2 Fields (all numeric; no narrative text)

| Field (context key) | Source | Null case |
|---------------------|--------|-----------|
| Open positions (`open_positions`) | open positions loaded by `evaluate_alerts()` (`alerts_service.py:738`) — unchanged | never null |
| Unrealised P&L, GBP (`unrealised_pnl_gbp`) | sum of `positions[].pnl` from `get_portfolio_summary()` (`portfolio_service.py:237`, GBP) | summary fails → null |
| Change since {date} (`pnl_change_gbp`, `pnl_change_since`) | `get_portfolio_summary().total_pnl` − `total_pnl` of the latest `portfolio_snapshots` row with `snapshot_date` < today and ≥ today − 7 days (`get_portfolio_snapshots`, `database.py:1209`) | no such snapshot, or summary fails → null |
| Near their stop (`near_stop_count`, `near_stop_threshold_pct`) | count of positions meeting the `stop_loss_approach` condition, same code and exclusions (`alerts_service.py:776–787`: stop and price present, price > 0, split not pending, gap ≤ threshold), with the rule row's `threshold_percent` read whether or not the rule is enabled (default 5.0 if no row) | never null |
| Grace ending within 2 days (`grace_ending_count`) | count of positions meeting the grace warning condition (§2.1: `holding_days` 8 or 9) | never null |
| Stale prices (`stale_price_count`) | count of `positions[].price_is_stale` | shown only when > 0 |

### 3.3 Message

"Daily summary for {Wed 17 Dec}: {4} open positions · unrealised P&L {+£1,234.56} · change since {Tue 16 Dec} {−£210.00} · {1} near its stop (within {5}%) · {1} grace period ending within 2 days."

- Null money figures show "—" ("unrealised P&L —", "change since last reading —").
- 0 open positions: "Daily summary for {date}: 0 open positions." (other figures omitted; they would all be 0 or "—").
- Stale prices > 0: append " · {n} price(s) not updated today".
- Singular/plural per count. GBP formatted as the app formats GBP (sign, £, two decimals).

### 3.4 Alert History values

"{open_positions} open · {unrealised} unrealised · {change} since {date} · {near_stop} near stop · {grace} grace ending". Expanded labels: Open positions, Unrealised P&L (GBP), Change since, Change (GBP), Near stop, Near-stop threshold, Grace ending ≤2 days, Prices not updated.

### 3.5 Worked examples — change since (run-date source: server `date.today()`; the snapshot workflow runs 16:00 UTC Mon–Fri, `daily-snapshot.yml:6`; alerts run 21:30 UTC Mon–Fri, `alert-evaluation.yml:10`)

| Run | Latest snapshot before today | Shown |
|-----|------------------------------|-------|
| Tue 21:30 UTC | Mon 16:00 | "change since Mon 15 Dec" |
| Mon 21:30 UTC (quiet weekend) | Fri 16:00 | "change since Fri 12 Dec" |
| Manual run Sat | Fri | "change since Fri 12 Dec" |
| Manual run 00:30 UTC Tue (after UTC midnight) | Mon | "change since Mon 15 Dec" (today's snapshot not yet taken) |
| Snapshot job failed for 8 days | none in 7 days | "change since last reading —" |
| First ever day | none | "—" |
| Today's 16:00 snapshot exists | excluded (`< today`) | uses the previous one |
| Summary call fails (price provider down) | n/a | unrealised and change "—"; counts still shown |

### 3.6 Dependent states

| Rule | Depends on | State | Result |
|------|------------|-------|--------|
| Near-stop count | `stop_loss_approach` rule | enabled | uses its threshold |
| | | disabled | still counted with the row's threshold, so the summary does not change meaning when alerts are muted |
| | | no row | 5.0% default |
| Near-stop count | split pending | yes | excluded (as the alert) |
| Summary delivered | `daily_portfolio_summary` preference | on / off | written to the feed either way; sent only when on (unchanged) |

## 4. Pre-approval checks (design gate STEP 2.2)

- **Data sources:** every field comes from code already in the backend (§3.2), the whole population of open positions. `get_portfolio_summary()` covers every open position. The snapshot read is an existing function. No new endpoint; the notification `context` keys are documented in `alerts_endpoints.md` and `notifications.md` in-story. **Gap found and closed by artefact:** no existing computation gives "the day's change"; §3.1 (Product Owner decision) defines it from existing data.
- **Writers:** "grace warnings are written only by `evaluate_alerts()`" holds (`alerts_service.py:829–870`; no other writer of `grace_period_warning` in `backend/`, `scripts/` or workflows). "Snapshots are taken daily at 16:00 UTC" holds (`daily-snapshot.yml:6` → `main.py:941` → `portfolio_service.py:379`).
- **Worked examples:** §2.5 (grace, five surfaces, value and time boundaries) and §3.5 (change since, time boundaries). Run-date source named in each.
- **Dependent states:** §3.6.
- **Callers:** `live_holding_days()` — unchanged. `alertHistoryValues.js` (reader: `NotificationsHistory.js`) — covered (§2.3, §3.4). `_build_email()` and `_send_via_telegram()` send `message` — covered by the message text. `get_portfolio_summary()` gains a caller in `evaluate_alerts()`; existing callers (`main.py:708`, `portfolio_service.py:352`, `:408`) unchanged.

## 5. Approval

Head of UX & Design: approved, 2026-12-17 (agent-mediated, Design Gate Engine). Product Owner: approved, 2026-12-17 (the user, in session), including the §3.1 decision.
