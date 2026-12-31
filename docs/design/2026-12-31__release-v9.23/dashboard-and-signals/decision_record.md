**Owner:** Head of UX & Design
**Class:** Design Decision Record
**Status:** Approved
**Cycle:** 2026-12-31__release-v9.23
**Stories:** ST-02 (BLG-FE-386), ST-05 (BLG-FE-380), ST-08 (BLG-FE-389) — EPIC-01; ST-39 (BLG-FE-348), ST-40 (BLG-FE-306) — EPIC-03

# Decision Record — Dashboard Value Line and Signals

Spec impact: `pages/dashboard.md` v4.26 (§1A Cards, §1C Portfolio Value Line, §2, §3); `pages/signals.md` v0.15 (§Signals Header, §Resolved Card States, §Controls).

## 1. Product Owner decision (the user, in session, 2026-12-31)

Resolved Signal cards are muted: a flat, plain surface with no rank colour and no opacity. The order stays by rank. Month-end exit cards stay prominent.

## 2. New signals card

*Covers ST-02.*

- The card counts signals with status `new` among **today's** signals. One shared function, `selectTodaySignals`, picks today's signals for the card and the Today list.
- It counts signals, not Screener hits, so its title becomes "New Signals" and it opens Signals. Its place and fold key stay.
- Second line: "new signals today". When some of today's signals are no longer new: "{n} new of {m} signals today".

## 3. Portfolio value line

*Covers ST-05.*

One line under the Today list, above the quiet-day line and the briefing. The whole line links to `/Performance?section=summary`:

"Portfolio £12,345.67 · +£123.45 since Wed 30 Dec · Cash £2,345.67"

- **Change** = today's `total_pnl` − the `total_pnl` of the latest snapshot dated before today and at most 7 days back. This is the Daily Portfolio Summary's rule (Product Owner, 2026-12-17). `total_pnl` already leaves out deposits and withdrawals.
- The date is always named, because the snapshot is taken at 16:00 UTC on weekdays and "today's change" would be untrue on a Sunday.
- With no such snapshot the middle part is left out.
- Loading: a one-line skeleton of the same height, so nothing moves. Failure: "Couldn't load your portfolio value." with Retry. Stale prices: "⚠ {n} position price(s) stale" after the line.
- No allocation figure and no advice.

## 4. Signals header

*Covers ST-08.*

- "Signals for {MMMM yyyy}" uses the latest signal date, not today's month. "Last updated" uses the same date, without a time: the stored value has none.
- When the latest signal date is **more than 4 calendar days old**, an amber badge reads "Old signals: latest from {d MMM yyyy}" (`data-testid="signals-stale-badge"`).
- Signals are generated each weekday, so 4 days covers a long weekend. In a risk-off market a run saves no signals, so the badge states the date and does not claim a failure.

## 5. Signal cards

*Covers ST-39, ST-40.*

- **Resolved** = Entered, Already Held, Dismissed, Cannot Size: `bg-app-raised`, `border-app-line`, no gradient, no shadow, neutral rank badge. Text colours and the labelled status badge stay.
- New, Watchlisted and Month-End Exit cards keep today's look.
- The market filter uses `min-w-32` and sizes to its content.

## 6. Pre-approval checks (design gate STEP 2.2)

**Data sources**

| Field shown | View and population | Endpoint | Contract | Whole population? | How closed |
|---|---|---|---|---|---|
| Today's signals | card, Today list | `GET /signals` | `signal_date`, `status` | Yes | — |
| Value, cash | value line | `GET /portfolio` | "`total_value` is cash plus open positions value" | Yes | — |
| Change and its date | value line | `GET /portfolio` | not returned | **Gap** | ST-05 adds `change_since_snapshot_gbp` and `change_since_date` (both null together) |
| Latest signal date | Signals header | `GET /signals` | `signal_date` | Yes | — |

**Writers**

| Claim | Writers found | Holds? | How closed |
|---|---|---|---|
| "`total_pnl` leaves out deposits" | `portfolio_service.py` (populated branch) | Yes | — |
| "`total_pnl` is right with no open positions" | `portfolio_service.py`, empty branch returns `0`; snapshots copy it (`portfolio_service.py:420`) | **No** | ST-05 returns cash − net deposits there. Snapshots already stored with 0 are skipped: a zero `total_pnl` with `position_count` 0 is not a usable snapshot |
| "Signals run each weekday" | `daily-snapshot.yml:48` | Yes | — |

**Worked examples**

| Today's signals | Card | Today list |
|---|---|---|
| 2 new | 2, "new signals today" | 2 |
| 2 new, 1 watchlisted | 2, "2 new of 3 signals today" | 3 |
| 1 entered | empty, folds | 1 |
| only older `new` signals | empty, folds | none |

| When | Latest usable snapshot | Middle part |
|---|---|---|
| Thu, before 16:00 UTC | Wed 30 Dec | "+£123.45 since Wed 30 Dec" |
| Thu, after today's snapshot | Wed 30 Dec | the same |
| Sunday | Fri | "… since Fri …" |
| just after UTC midnight into Friday | Thu | "… since Thu …" |
| £1,000 paid in today, prices flat | Wed | "£0.00 since Wed 30 Dec", neutral |
| last snapshot 7 days ago / 8 days ago | that date / none | shown / left out |
| the last position closed today | Wed | realised result counted, not reset to 0 |

| Latest signal date | Header | Badge |
|---|---|---|
| today, or 4 days ago | its month | none |
| 5 days ago | its month | "Old signals: latest from …" |
| April, viewed in December | April 2026 | shown |
| no signals | "No signals yet" | none |

**Dependent states**

| Rule | Depends on | State | Result |
|---|---|---|---|
| Value line | `GET /portfolio` | loading / failed / ready | skeleton / Retry line / line |
| Muted card | status | 4 resolved / new, watchlisted, month-end exit | muted / unchanged |

**Callers**

| Changed | Callers | Covered |
|---|---|---|
| `selectTodaySignals` | `TodayList.js:216` | Moves to a shared module |
| `get_portfolio_summary` | `main.py:785`, `portfolio_service.py:346`, `:402`, `alerts_service.py:1081` | All gain the corrected `total_pnl`; the Telegram summary uses the same change helper |
| `rankColors` | `SignalCard.js:40`, `:108` | Yes |
| `currentMonth`, `latestSignalDate` | `Signals.js:197–220`, `:421` | Yes |

## Approval

Head of UX & Design: approved (agent-mediated, Design Gate Engine), 2026-12-31. Product Owner: approved (the user, in session, 2026-12-31).
