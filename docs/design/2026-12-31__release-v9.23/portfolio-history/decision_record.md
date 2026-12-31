**Owner:** Head of UX & Design
**Class:** Design Decision Record
**Status:** Approved
**Cycle:** 2026-12-31__release-v9.23
**Stories:** ST-17 (BLG-FE-390), ST-18 (BLG-FE-381) — EPIC-02

# Decision Record — Portfolio History

Spec impact: `pages/performance.md` v1.8 (§4.2 Portfolio Value Chart, §5.1, §6); `pages/risk_dashboard.md` v0.1.21 (§4); `pages/analytics.md` v2.8 (§1).

## 1. No history is not zero

*Covers ST-17.*

- The API returns `null` for the current drawdown and the peak when no snapshot exists, and for the maximum drawdown and recovery factor when the period has fewer than 2 snapshots. A real zero stays 0.
- Both pages show **"Not enough history yet"** (`text-app-muted`) in place of the figure.
- With no snapshots, Time Underwater shows its day count and never "At Peak". It is worked out from trades, so the count itself is still true.
- The Risk page no longer uses today's value as the peak.
- With history and no fall, today's display stays.

## 2. Portfolio value chart

*Covers ST-18.*

- **Place:** Performance, Summary, under the cards and above the closed-trades chart. Title "Portfolio value".
- It does not depend on trades, so it also shows when the period has too few trades or none.
- **Points:** one per stored snapshot from `GET /portfolio/history`, on a true date axis, for the page's period.
- **Joining rule:** snapshots up to 4 calendar days apart are joined by a straight line, which covers weekends and bank holidays. A longer gap breaks the line. A missing day is never drawn as zero.
- **Deposits and withdrawals:** a dashed vertical line on the transaction's own date, labelled "Deposit" or "Withdrawal"; the amount is in the tooltip and the data table. Several on one day are added up by type.
- **Text:** "Portfolio value from {start} to {end}: {first} to {last}. Deposits {£x}, withdrawals {£y}." The last clause is left out when both are zero.
- **Show data:** Date, Portfolio value, Cash in or out. A transaction on a day with no snapshot has its own row with "—" as the value.
- **States:** 0 snapshots "No portfolio snapshots in this period."; 1 snapshot "One snapshot so far: {£x} on {date}. The chart starts with the second."; failure: the section's error line with Retry. If only the cash request fails, the chart shows with "Deposits and withdrawals couldn't be loaded."
- The existing chart's title becomes **"Closed-trade profit over time"**.

## 3. Pre-approval checks (design gate STEP 2.2)

**Data sources**

| Field shown | View and population | Endpoint | Contract | Whole population? | How closed |
|---|---|---|---|---|---|
| Drawdown, peak | Risk page | `GET /portfolio` | "Defaults to `0.0` when no `portfolio_history` exists" | **Gap:** no-history looks like zero | ST-17: `null` |
| Maximum drawdown, recovery factor | Performance, print report | `GET /analytics/metrics` | always a number | **Gap** | ST-17: `null` |
| Value by date | value chart | `GET /portfolio/history` | names the field `snapshot_date` with an `id`; the code returns `date` and no `id` | **Gap:** contract is wrong | ST-18 corrects the contract |
| Deposits | value chart | `GET /cash/transactions` | "List all recorded cash transactions" | Yes; the page keeps those in the period | — |

**Writers**

| Claim | Writers found | Holds? | How closed |
|---|---|---|---|
| "One snapshot per weekday" | `database.py:1215` via `portfolio_service.py:420`; `daily-snapshot.yml:6`; `POST /portfolio/snapshot` by hand | Yes, plus manual ones on any day | The chart draws whatever dates exist |

**Worked examples**

| Snapshots | Risk: current drawdown | Performance: max drawdown | Time Underwater at 0 days |
|---|---|---|---|
| none | Not enough history yet | Not enough history yet | 0 days |
| 1, value unchanged | At Peak | Not enough history yet | At Peak |
| 2, no fall | At Peak | 0.0% | At Peak |
| 2, a 5% fall | −5.0% | −5.0% | unchanged rule |
| history exists, none in the period | real figure | Not enough history yet | unchanged rule |

| Case | Chart |
|---|---|
| Friday to Monday; Friday to Tuesday (4 days) | joined |
| Thursday to Tuesday (5 days) | gap |
| Deposit on a Saturday | line on Saturday; table row with "—" |
| Today before 16:00 UTC | last point is the previous snapshot |
| No snapshot for a week | the line ends at the last snapshot; nothing is extended |

The last date is the last `date` in `GET /portfolio/history`. Snapshot dates are UTC.

**Dependent states**

| Rule | Depends on | State | Result |
|---|---|---|---|
| Value chart shown | trades in the period | none / too few / enough | shown in all three |
| Closed-trade chart shown | same | enough only | unchanged |

**Callers**

| Changed | Callers | Covered |
|---|---|---|
| `get_drawdown_fields` | `portfolio_service.py:78`, `:276` | Yes |
| Drawdown and peak | `RiskDashboard.js:52–53`, `DrawdownSummary.js:42` | Yes |
| `max_drawdown`, `recovery_factor` | `performanceMetrics.js:17–34`, `ExecutiveSummaryCards.js:31–49`, `AnalyticsSection.js:74–79` (print report), `validation_service.py:158`, `:178` | Yes; the validation check must accept `null` |
| `getHistory` | `base44Client.js:283`, unused today | First use |
| Warning strip drawdown | `GET /portfolio/drawdown-status` (`portfolio_risk.py:178`) | Separate calculation, unchanged |

## Approval

Head of UX & Design: approved (agent-mediated, Design Gate Engine), 2026-12-31. Product Owner: approved (the user, in session, 2026-12-31).
