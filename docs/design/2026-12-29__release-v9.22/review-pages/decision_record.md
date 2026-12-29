**Owner:** Head of UX & Design
**Class:** Design Decision Record
**Status:** Approved
**Cycle:** 2026-12-29__release-v9.22
**Stories:** ST-26 (BLG-FE-276), ST-28 (BLG-FE-272), ST-29 (BLG-FE-274), ST-30 (BLG-FE-275), ST-32 (BLG-SPEC-246) — EPIC-02

# Decision Record — Trade History, Monthly Summary, Section Link and Charts

Spec impact: `pages/trade_history.md` v1.29; `pages/reports.md` v0.36; `pages/analytics.md` v2.6 (§19.1); `pages/strategy_benchmark.md` v0.15.

## 1. Trade History calendar and `?ticker=`

The calendar's endpoint takes only a year and month, so it always shows every ticker. In Calendar view the banner says: "Calendar shows all tickers. {TICKER} filters the table only."

## 2. A failed Regenerate (the user, in session, 2026-12-29)

The stored AI summary is kept when the figures are the same (same input hash) and it still passes today's checks. The answer carries `kept_previous: true` and the page adds: "A new summary couldn't be checked against your figures, so your previous one is still shown." Otherwise the standard summary replaces it, as today.

## 3. Charts (the user, in session, 2026-12-29)

- **Portfolio value returns:** a line on the Dashboard (`BLG-FE-380`) and a chart on Performance (`BLG-FE-381`). Both are later items; nothing is built in this release.
- **The allocation chart does not return.** The Risk Dashboard shows sector concentration.
- **The yearly profit bar chart is retired.** It was never built and repeats the yearly table. The trade list gets filters, sorting and paging instead (`BLG-FE-382`).

## 4. Section link

The old Analytics page and its scroll hook went at v9.18. The Compliance link now lands on Performance, whose section index waits for the page to finish loading. Two gaps remain:

- It treats one idle moment as finished, so a query that starts just after another ends can still move the target. Idle must hold for 150 ms.
- It jumps even if the user has already scrolled. The page merge dropped that rule, and its test (SC-SEC-07) now exists only as a line in the spec file's header. Both come back.

## 5. Pre-approval checks (design gate STEP 2.2)

**Data sources**

| Field shown | View and population | Endpoint | Contract | Whole population? | How closed |
|---|---|---|---|---|---|
| Daily profit | Calendar; every ticker | `GET /reports/daily-pnl` | parameters `year`, `month` only | Yes, all tickers | Copy says so |
| `kept_previous` | AI Summary card | `POST /reports/monthly-pnl/narrative` | absent today | No | **Gap, in ST-28's scope:** field, contract and `openapi.yaml` in one commit |
| Portfolio history | no screen | `GET /portfolio/history` | total, cash and positions value | Yes | Used by the later items |

**Writers**

| Claim | Writers found | Holds? | How closed |
|---|---|---|---|
| "Only Generate writes the summary" | `monthly_pnl_narrative_service.py:552` → `database.py:4349` | Yes | The keep path writes nothing except the audit rows |
| "The bar chart was never built" | `StrategyBenchmark.js`: no such chart | Yes | Spec section retired |

**Worked examples**

| Regenerate outcome | Stored summary | Shown |
|---|---|---|
| passes first or second time | any | the new AI summary |
| fails twice | AI, same figures, passes today | stored summary and the note |
| fails once, second call errors | AI, same figures, passes today | stored summary and the note |
| fails twice | AI, same figures, fails today's checks | standard summary |
| fails twice | AI, figures have changed | standard summary |
| fails twice | standard summary, or none | standard summary |
| first call errors | any | the existing error; nothing changes |
| page reloaded after a kept summary | — | stored summary, no note |

| Section link | Result |
|---|---|
| a section above answers last | jump after it, heading focused |
| queries A then B, 50 ms apart | one jump, after B |
| a section fails | counts as settled; jump |
| user scrolls while loading | no jump |
| unknown section | top of page |

Time boundary: the input hash changes with any closed trade or price restatement in the year. The tax year does not turn the key by itself.

**Dependent states**

| Rule | Depends on | State | Result |
|---|---|---|---|
| Ticker banner | view | Table / Calendar | "Showing trades for…" / all-tickers text |
| Section jump | page | loading / idle under 150 ms / settled | none / none / once |

**Callers**

| Changed | Callers | Covered |
|---|---|---|
| `generate_narrative` | `main.py:1373` only | Yes |
| `check_output` | `monthly_pnl_narrative_service.py:533` | Yes: also run on the stored text |
| `SectionIndex` | `Performance.js:221`, `TradePlan.js:1009` | The idle rule is in `Performance.js`; the scroll guard is shared, and Trade Plan's own tests must still pass |
| Ticker banner | `TradeHistory.js:339–351` | Yes |


ST-28 lands with ST-48 and ST-80, which edit the same service.

## Approval

Head of UX & Design: approved (agent-mediated, Design Gate Engine), 2026-12-29. Product Owner: §2 and §3 (the user, in session, 2026-12-29).
