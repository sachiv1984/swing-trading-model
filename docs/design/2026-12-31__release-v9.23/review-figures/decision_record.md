**Owner:** Head of UX & Design
**Class:** Design Decision Record
**Status:** Approved
**Cycle:** 2026-12-31__release-v9.23
**Stories:** ST-23 (BLG-FE-307), ST-24 (BLG-FE-305), ST-25 (BLG-FE-331), ST-26 (BLG-FE-338), ST-27 (BLG-FE-340), ST-31 (BLG-UX-22), ST-32 (BLG-BE-238) — EPIC-02

# Decision Record — Review Figures

Spec impact: `pages/analytics.md` v2.8 (§4); `pages/trade_history.md` v1.31 (§Rules Filter, §Calendar View, §CSV Export Columns); `pages/weekly_digest.md` v0.7; `pages/navigation.md` v2.12; `pages/notifications.md` v0.20; `pages/performance.md` v1.8 (§3).

## 1. Product Owner decisions (the user, in session, 2026-12-31)

- **ST-31:** the page is renamed "Weekly review" in the sidebar, heading, palette and links. The route stays. "Weekly Digest" stays as a palette alias. The Telegram weekly digest keeps its name.
- **ST-32:** the Weekly review and Performance "Last 7 Days" both cover exactly 7 dates, `exit_date > today − 7` in UTC. A trade closed exactly 7 dates ago drops out.

## 2. Monthly heatmap, dark theme

*Covers ST-23.*

No pair of fills can show two strengths: a tile must be 3:1 against the card and leave white text at 4.5:1, and only a narrow band does both. So the dark theme shows strength with an outline.

| Range | Light (unchanged) | Dark fill | Dark outline | White text | Fill on card | Outline on fill |
|---|---|---|---|---|---|---|
| above £500 | emerald-800 | emerald-700 | 2 px emerald-200 | 5.48 | 3.24 | 4.28 |
| above £100, to £500 | emerald-700 | emerald-700 | none | 5.48 | 3.24 | — |
| above −£100, to £100 | slate-600 | slate-500 | none | 4.76 | 3.74 | — |
| above −£500, to −£100 | rose-700 | rose-600 | none | 4.70 | 3.79 | — |
| −£500 and below | rose-800 | rose-600 | 2 px rose-200 | 4.70 | 3.79 | 3.33 |

The outline is an inset border, so the focus ring and the selected ring stay distinct. The legend uses the same classes as the tiles; today it uses different, lighter colours.

## 3. Calendar

*Covers ST-24, ST-25.*

- Outside-month days: `text-slate-500 dark:text-slate-400` (4.76:1 on white, 6.94:1 on the dark card).
- Under the unrealised banner: "⚠ {n} position price(s) stale" when the count is above 0, from the shared `UnrealisedStaleNotice`.

## 4. Rules line and CSV

*Covers ST-26, ST-27.*

- The expanded row reads **"Not known"** in every unclassified case. The API does not say why, and "no entry check recorded" is untrue when evidence failed to load.
- The trade CSV gains `price_effect_gbp` and `fx_effect_gbp` as its last two columns, blank for non-US trades and for trades the split leaves out. Existing columns do not move.

## 5. Pre-approval checks (design gate STEP 2.2)

**Data sources**

| Field shown | View and population | Endpoint | Contract | Whole population? | How closed |
|---|---|---|---|---|---|
| Stale count | calendar banner | `GET /reports/daily-pnl` | "`unrealised_price_stale_count` … `0` when there is no portfolio yet" | Yes | — |
| Effects | CSV; US trades | `GET /trades/export/csv` | not in the 14 columns | **Gap** | ST-27 |
| Realised P&L, 7 dates | Weekly review; Performance | `GET /digest/weekly`; `GET /analytics/metrics?period=last_7_days` | both cover 8 dates | **Gap** | ST-32 |

**Writers**

| Claim | Writers found | Holds? | How closed |
|---|---|---|---|
| "There are two trade CSV exports" (slice) | one: `trade_service.py:203`; `src/utils/csvExport.js` serves the Screener and Watchlist | **No** | Addendum |

**Worked examples** — today is Thu 31 Dec 2026 (server UTC date)

| Trade closed | Weekly review | Performance, Last 7 Days | "A week ago" journal rate |
|---|---|---|---|
| Thu 31 Dec | in | in | out |
| Fri 25 Dec (6 dates ago) | in | in | out |
| Thu 24 Dec (exactly 7) | out | out | in |
| Wed 23 Dec (8) | out | out | in |

At 00:00 UTC the window moves by one date on both pages. A quiet week shows "£0.00". Alerts and red flags keep their rolling 7 × 24 hours, and their links already use it. The open P&L comparison keeps the latest snapshot on or before today − 7.

| Monthly result | Range |
|---|---|
| £500.00 / £500.01 | above £100 / above £500 |
| £100.00 / £100.01 | middle / above £100 |
| −£100.00 / −£99.99 | loss / middle |
| −£500.00 / −£499.99 | large loss / loss |

| `rules_followed` | Filter | Expanded row |
|---|---|---|
| true / false | Followed / Broken | Followed / Broken: reasons |
| null, missing, or evidence failed | Not known | Not known |

**Dependent states:** calendar notice: count 0 or missing gives no line; 1 gives "1 position price stale"; 2 gives "2 position prices stale". Tile outline: dark theme only.

**Callers**

| Changed | Callers | Covered |
|---|---|---|
| `getColor` | `MonthlyHeatmap.js:73`, `:120`, legend | Yes |
| `rulesLine` | `TradeHistoryTable.js:369` | Yes |
| `PAGE_LABELS.WeeklyDigest` | `Layout.js:99`, `WeeklyDigest.js:202`, `CommandPalette.js`; fixed text at `NotificationPreferences.js:50` | Yes |
| 7-day cutoff | `database.py:6709`, `analytics_service.py:29`, `routers/analytics.py:72`, `Performance.js:64` | Yes; ST-61 edits the same functions |

## Approval

Head of UX & Design: approved (agent-mediated, Design Gate Engine), 2026-12-31. Product Owner: approved (the user, in session, 2026-12-31).
