**Owner:** Head of UX & Design
**Class:** Design Decision Record
**Status:** Approved
**Cycle:** 2026-12-31__release-v9.23
**Stories:** ST-06 (BLG-BE-241), ST-07 (BLG-FE-333), ST-14 (BLG-FE-329), ST-15 (BLG-FE-330), ST-16 (BLG-FE-334) — EPIC-01; ST-63 (BLG-BE-233) — EPIC-04

# Decision Record — Splits and Earnings

Spec impact: `pages/positions.md` v2.49 (§Split Detected State, §Earnings Unknown); `pages/trade_history.md` v1.31 (§Stock Split Line); `pages/reports.md` v0.38 (§Trades Table); `pages/watchlist.md` v0.12 (§Earnings Cell); `pages/screener_results.md` v1.14 (§4); `pages/dashboard.md` v4.26 (§1A); `pages/research_view.md` v1.7 (§4.5).

## 1. Product Owner decision (the user, in session, 2026-12-31)

The Screener, Watchlist, Positions and Dashboard Earnings card make no UK earnings lookup. UK rows show a dash with the note "US shares only".

## 2. UK rows and failed lookups

*Covers ST-07, ST-16, ST-63.*

- On the three lists a UK row shows "—" (`text-app-muted`), with "US shares only" as its tooltip and accessible description. The Positions expanded row prints "— US shares only".
- Dashboard Earnings card: failed lookups beside dated results add " · {n} unknown" to the second line. When nothing is dated and a lookup failed, the card keeps its error state.
- A failed lookup is retried after 60 seconds, and the labelled expanded row reads "Unknown". Both were accepted on 2026-11-24; the specs now say so and the two deviations close.
- Pre-entry check: a failed lookup reads "Earnings lookup failed; try again." The status stays `skipped`. "Earnings date not available" stays for a lookup that worked and found no date.

## 3. Confirmed splits

*Covers ST-14.*

- **Positions expanded row**, one line per confirmed split, oldest first: "{ratio} split on {d MMM yyyy} applied: {before} → {after} shares, entry {before} → {after}" (`data-testid="split-applied-{ticker}"`).
- **Trade History expanded row:** the same line. **Tax-year report:** a muted second line under the trade, "Figures adjusted for a {ratio} split on {d MMM yyyy}", on the page and in the PDF. The CSV layout does not change.
- A trade with no position link shows no line.

## 4. Cost line in the split dialog

*Covers ST-15.*

| Entered count against the exact result | Line |
|---|---|
| below | "Cost: {before} → {after} (cash in lieu: {difference})" |
| equal | "Cost unchanged: {cost}" |
| above | "Cost: {before} → {after} (up {difference}: your count is above the exact {exact})" |

The server rule is unchanged: a count one share or more from the exact result is refused.

## 5. Pre-approval checks (design gate STEP 2.2)

**Data sources**

| Field shown | View and population | Endpoint | Contract | Whole population? | How closed |
|---|---|---|---|---|---|
| Split line, shares | Positions; open positions | `GET /positions` | "`split_adjustments`: Confirmed splits, oldest first: `ratio`, `effective_date`, … `shares_before`, `shares_after`" | Yes | — |
| Split line, entry prices | same | same | not returned | **Gap** | ST-14 adds `entry_price_before`, `entry_price_after`, worked out by the server |
| Split on a closed trade | Trade History; tax-year report | `GET /trades`; `GET /reports/tax-year` | not returned | **Gap** | ST-14 adds `split_adjustments` to both rows |
| `data_status` | Dashboard card; lists | `GET /earnings` (new batch), `GET /earnings/{ticker}` | `"data_status": "ok"` | US rows only, by decision | ST-06 |
| `earnings.data_status` | Research | `GET /research/{ticker}` | dropped today | **Gap** | ST-63 |

**Writers**

| Claim | Writers found | Holds? | How closed |
|---|---|---|---|
| "Only a confirmation writes `shares_after`" | `split_service.py` (confirm) | Yes | — |
| "The Research page shows earnings" (`research_view.md` §4.5) | none: `Research.js` renders no earnings | **No** | Spec records the deviation; the panel is an observation for filing |

**Worked examples**

| Open positions | Dashboard Earnings card |
|---|---|
| US ok in 0 or 7 days | counted, ticker shown |
| US ok in 8 days, or ok with no date | not counted |
| one dated, one failed | "1", "AAPL · 1 unknown" |
| four dated, one failed | "4", "AAPL, NVDA +2 more · 1 unknown" |
| none dated, one failed | error state |
| UK only | empty; folds into the quiet-day line |

| Row | Screener | Watchlist | Positions row |
|---|---|---|---|
| US, dated | date badge | date badge | date |
| US, no date | blank | — | blank |
| US, failed | Unknown | Unknown | Unknown |
| UK | — (US shares only) | — (US shares only) | — US shares only |

| 15 shares, 3:2 split, exact 22.5, cost £1,500.00 | Cost line |
|---|---|
| 22 | £1,500.00 → £1,466.67 (cash in lieu: £33.33) |
| 22.5 | Cost unchanged: £1,500.00 |
| 23 | £1,500.00 → £1,533.33 (up £33.33: your count is above the exact 22.5) |

Time boundaries: days to earnings are counted from the server's UTC date, so a date turns at UTC midnight. A weekend changes nothing. When a position closes, its split line moves to Trade History.

**Dependent states**

| Rule | Depends on | State | Result |
|---|---|---|---|
| Split applied line | the split | pending / confirmed / none | paused line instead / shown / none |
| "{n} unknown" | dated results | some / none | shown / error state |
| Gap-risk "Earnings: unknown" | market | US / UK | shown / nothing (unchanged) |

**Callers**

| Changed | Callers | Covered |
|---|---|---|
| `useEarnings` | `Screener.js:240`, `WatchlistBadges.js:49`, `PositionCells.js:89`; sort helper `getCachedEarningsDays` in `Screener.js`, `WatchlistRow.js:8` | Yes; a UK row sorts as no date |
| Per-ticker request | `EarningsAlertCard.js:19` | ST-06 replaces it |
| `get_earnings` | `gap_risk_service.py:190`, `routers/pre_entry_validation.py:190`, `routers/research.py:224`, `routers/earnings.py:21` | Unchanged; ST-63 changes how two of them read it |
| `SplitConfirmDialog` | `Positions.js:443` | Yes |

## Approval

Head of UX & Design: approved (agent-mediated, Design Gate Engine), 2026-12-31. Product Owner: approved (the user, in session, 2026-12-31).
