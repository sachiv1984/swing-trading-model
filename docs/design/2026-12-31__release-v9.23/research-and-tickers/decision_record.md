**Owner:** Head of UX & Design
**Class:** Design Decision Record
**Status:** Approved
**Cycle:** 2026-12-31__release-v9.23
**Stories:** ST-51 (BLG-BE-220), ST-65 (BLG-BE-259) — EPIC-04

# Decision Record — Research ATR and Adding Tickers

Spec impact: `pages/research_view.md` v1.7 (§4.2); `pages/ticker_universe.md` v1.5 (§3, §6–§8).

## 1. Research ATR

*Covers ST-51.*

"ATR (14d)" is in the ticker's own currency: `(entry price − stop price) ÷ 5` from the signal, 2 decimals. With no usable stop, a UK signal shows its stored ATR (already pounds) and a US signal shows "—".

## 2. Adding and reactivating tickers

*Covers ST-65.*

- Sector and Industry hint: "Leave blank to fill in from Yahoo Finance." A typed value always wins, and a blank never clears a saved value.
- When nothing is found the ticker is still added, and the cells show "—".

| Case | Message |
|---|---|
| not recognised | "{TICKER} wasn't found on Yahoo Finance. Check the symbol and market." |
| Yahoo refusing, timed out or unreachable | "Yahoo Finance isn't responding, so {TICKER} couldn't be checked. Try again in a few minutes." |
| Reactivate failed | "Couldn't reactivate {TICKER}. Please try again." |
| Deactivate failed | "Couldn't deactivate {TICKER}. Please try again." |

- Add errors stay in the form. Row errors show under the row's button (`role="alert"`) and clear on the next try.
- Reactivating a saved ticker makes no Yahoo check.

## 3. Pre-approval checks (design gate STEP 2.2)

**Data sources**

| Field shown | View | Endpoint | Contract | How closed |
|---|---|---|---|---|
| ATR | Research signal panel | `GET /research/{ticker}` `signal.atr` | returned in pounds for US: **gap** | ST-51 |
| Yahoo unavailable | Add form | `POST /ticker-universe` | one 422 for every failure: **gap** | ST-65 adds a separate status (503) |

**Writers**

| Claim | Writers found | Holds? | How closed |
|---|---|---|---|
| "`atr_value` is in the ticker's currency" | `signal_service.py` stores pounds for both markets | **No** for US | ST-51 uses the native prices |
| "The toggle calls `PUT /ticker-universe/{ticker}`" (spec §6) | no such route: `POST` reactivates, `DELETE` deactivates (`routers/ticker_universe.py`) | **No** | Spec corrected |

**Worked examples**

| Signal | ATR shown |
|---|---|
| US, entry $100.00, stop $90.00 | $2.00 |
| US, no stop, or stop at or above entry | — |
| UK, entry £10.00, stop £9.00 | £0.20 |
| UK, no stop, stored 0.20 | £0.20 |

| Sector typed | Saved | Yahoo returns | Result |
|---|---|---|---|
| Energy | Technology | anything | Energy |
| blank | Technology | not asked | Technology |
| blank | none | Financial Services | the shared sector name |
| blank | none | nothing, or refused | added with none |

No date rule.

**Dependent states**

| Rule | Depends on | State | Result |
|---|---|---|---|
| Yahoo check | ticker in the list | active or switched off / new | skipped / made, then Yahoo search |
| Row error | last attempt | failed / succeeded | shown / cleared |

**Callers**

| Changed | Callers | Covered |
|---|---|---|
| `signal.atr` | `Research.js:336`; the thesis call already uses the native ATR | Yes |
| `_validate_ticker_yfinance` | `routers/ticker_universe.py`, `create_ticker` only | Yes |
| Sector names | `SectorHeatMap.js`, `SectorRegimeTrend.js`, `Screener.js` filters, `get_sector_and_industry` callers | One set of names, chosen in-story |

## Approval

Head of UX & Design: approved (agent-mediated, Design Gate Engine), 2026-12-31. Product Owner: approved (the user, in session, 2026-12-31).
