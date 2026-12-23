**Owner:** Head of Specs Team
**Class:** Specification (Class 2)
**Status:** Active
**Version:** 0.5
**Last Updated:** 2026-12-23 (ST-12, EPIC-02, v9.21, BLG-OPS-238 — a scheduled job also fetches the US calendar; no contract change); prior — 2026-12-23 (ST-12, EPIC-02, v9.21, BLG-OPS-238 — US dates come from Alpha Vantage first; `data_source` can be `alpha_vantage`); prior — 2026-12-22 (ST-20, EPIC-04, v9.20, BLG-OPS-226 — for up to 24 hours after Yahoo refuses its session token, a lookup returns `unavailable` without calling Yahoo); prior history retained — see prior entries in version control
**Cycle:** 2026-04-29__release-v3.1 (ST-07)

---

# Earnings Calendar API Contract

## Purpose

Documents the Earnings Calendar endpoints. Provides next earnings date for tickers: for US tickers from Alpha Vantage's daily earnings calendar, then Yahoo Finance; for UK tickers from Yahoo Finance. Used to display upcoming earnings proximity on screener, watchlist, and positions pages.

**Data freshness note:** Yahoo Finance earnings dates are generally reliable 2–4 weeks out. Dates further in the future may shift. Null is returned gracefully when no date is available.

---

## Endpoints

## GET /earnings/{ticker}

Returns the next scheduled earnings date for a given ticker.

### Path Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| ticker | string | Yes | Ticker symbol (e.g. `AAPL`, `TSCO` for UK) |

### Query Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| market | string | `US` | Market: `US` or `UK`. UK tickers are resolved with `.L` suffix for Yahoo Finance. |

### Response

**200 OK**

```json
{
  "ticker": "AAPL",
  "next_earnings_date": "2026-07-29",
  "days_until_earnings": 90,
  "fiscal_quarter": null,
  "data_source": "yahoo_finance",
  "data_status": "ok"
}
```

**Response when Yahoo has no upcoming date** (`data_status: "ok"`):

```json
{
  "ticker": "TSCO",
  "next_earnings_date": null,
  "days_until_earnings": null,
  "fiscal_quarter": null,
  "data_source": "yahoo_finance",
  "data_status": "ok"
}
```

**Response when the lookup failed** (`data_status: "unavailable"`, v0.4):

```json
{
  "ticker": "AAPL",
  "next_earnings_date": null,
  "days_until_earnings": null,
  "fiscal_quarter": null,
  "data_source": "yahoo_finance",
  "data_status": "unavailable"
}
```

### Response Schema

| Field | Type | Description |
|-------|------|-------------|
| ticker | string | The requested ticker symbol (as supplied, without `.L`) |
| next_earnings_date | string \| null | ISO 8601 date string (`YYYY-MM-DD`) or null if unavailable. A timestamp from the data source is dated in America/New_York, so an after-close release (e.g. 21:00 ET) is that ET day (v0.2, ST-22, BLG-BE-174). It is the earliest of Yahoo's `earningsDate`, `earningsTimestampStart`, `earningsTimestampEnd` and `earningsTimestamp` that is on or after the current US market date; a release today is kept (`days_until_earnings` 0). When every date Yahoo gives is in the past, it is null (v0.3, ST-15, BLG-OPS-217: after a report, `earningsTimestamp` keeps the past date while `earningsTimestampStart` holds the next one, e.g. AAPL on 2026-11-13: 2026-11-02 and 2027-01-28; before v0.3 the past date was returned with a negative `days_until_earnings`). Only when Yahoo gives no date at all is `Ticker.calendar` read, and not for funds and indices (`quoteType` ETF, MUTUALFUND, INDEX and similar), which have no earnings. |
| days_until_earnings | integer \| null | Calendar days from the current US market date (America/New_York) to `next_earnings_date`, or null. `0` throughout ET day D for a release on D, whatever the UTC date (v0.2, BLG-BE-204; was counted from the server date) |
| fiscal_quarter | string \| null | Fiscal quarter identifier if available from Yahoo Finance, otherwise null |
| data_source | string | *(v0.5)* `"alpha_vantage"` when the date came from the daily US calendar, otherwise `"yahoo_finance"` |
| data_status | string | *(v0.4, ST-33, BLG-FE-294)* `"ok"` when Yahoo answered: a usable `Ticker.info` (one carrying `quoteType`), a cached answer, or a calendar date. `next_earnings_date` may still be null (no upcoming date, a fund, only past dates). `"unavailable"` when the lookup failed: an exception, no free lookup slot within 30 seconds, a throttled answer with no `quoteType` and no date, or a Yahoo session-token refusal in the last 24 hours, when no lookup is sent (v0.4.2, Known Limitations, Caching). The frontend shows "Unknown" for `unavailable`, holds it for 60 seconds and never caches it for the session, so the first render after that retries (Product Owner ruling 2026-11-24, DEV-EPIC06-ST33-01); `GET /positions/{position_id}/gap-risk` passes it on as its own `data_status`. An `unavailable` answer is never cached here either (Known Limitations, Caching). |

### Known Limitations

- **US dates from Alpha Vantage (v0.5, ST-12, BLG-OPS-238).** With `ALPHA_VANTAGE_API_KEY` set, the US earnings calendar is fetched by a scheduled job twice a day, or by the app when the stored one is a day old. It is stored (`data_model.md` DS-50) and serves every US symbol: `next_earnings_date` is its first report date on or after the US market date, and `fiscal_quarter` is null. A symbol the calendar does not list is looked up on Yahoo as described below. The calendar is incomplete (on 2026-12-23 it had WDC, AAPL and INTC but not NVDA), so a missing symbol is never read as "no report": while Yahoo also fails, the answer is `unavailable`. A failed refresh is retried after 2 hours and the last calendar is used for up to 3 days. Without the key, US tickers use Yahoo alone, as before v0.5.

- Yahoo Finance does not provide a reliable `fiscal_quarter` field via `yfinance.Ticker.info`; this field will typically be null.
- Earnings dates beyond ~4 weeks are subject to revision.
- Some tickers (especially smaller UK stocks) may have no earnings date data; null is returned gracefully with `data_status: "ok"`.
- Yahoo often keeps only the last report date for UK tickers until it publishes the next one, so a UK ticker shortly after its report returns null (v0.3).
- **Caching (v0.3, ST-15, BLG-OPS-217).** Results are cached per Yahoo symbol for 12 hours after a usable Yahoo answer (one that carries `quoteType`), so a new or rescheduled date can take up to 12 hours to appear. A failed or throttled lookup is not cached, and an equity whose calendar fallback came back empty is cached for 30 minutes only (yfinance returns `{}` both on failure and when there are no events; v0.4.1, BLG-BE-235): it reads as no date (`ok`). The frontend keeps an `ok` answer for the browser session, so a page already open picks up a later date only after a reload. `days_until_earnings` is counted on every call, and a cached date that has passed is looked up again. The `Ticker.info` answer is shared with the sector lookup and the research market cap (`backend/utils/yahoo_info.py`), and at most 4 Yahoo lookups run at once across the server; a request that waits more than 30 seconds for a slot returns the null response with `data_status: "unavailable"` (v0.4). Production evidence: on 2026-11-09 15:37–15:38 a page firing one lookup per row made 471 Yahoo calls in two minutes and 418 failed. **Token back-off (v0.4.2, ST-20, BLG-OPS-226):** once Yahoo has refused its session token ("getcrumb") on two lookups 60 seconds to 6 hours apart with no token issued in between, no `Ticker.info` or `Ticker.calendar` lookup is sent until 24 hours after the latest refusal, and an uncached symbol returns the null response with `data_status: "unavailable"` at once; a cached answer is still returned. A token issued to a caller outside the back-off (the weekday screener run, the watchlist or the ticker universe) ends it early. The latest refusal is also read from `api_call_log`, so the back-off survives a restart. Production evidence: from 2026-12-02 04:51 UTC Yahoo refused every token request from production, and each page load re-sent about 7 failing calls (317 Yahoo failures in the week to 2026-12-21; `docs/ops/data_pipeline_cost_baseline.md` §4).

---

## Changelog

| Version | Date | Summary |
|---------|------|---------|
| 0.5 | 2026-12-23 | ST-12 (EPIC-02, v9.21, BLG-OPS-238): US dates come from Alpha Vantage's daily calendar first, so they show while Yahoo refuses its session token; `data_source` is then `"alpha_vantage"` (Known Limitations). UK tickers are unchanged. No shape change. |
| 0.4.2 | 2026-12-22 | ST-20 (EPIC-04, v9.20, BLG-OPS-226): for up to 24 hours after a confirmed Yahoo session-token refusal, a lookup returns `data_status: "unavailable"` without calling Yahoo (Known Limitations, Caching). Production has shown `unavailable` for every uncached symbol since 2026-12-02 for this reason; the back-off only stops the repeated failing calls. No shape change. |
| 0.4.1 | 2026-11-24 | BLG-BE-235 (EPIC-06, v9.18, pre-PR review follow-up): an equity whose calendar fallback came back empty is cached 30 minutes instead of 12 hours (Known Limitations, Caching). No shape change. |
| 0.4 | 2026-11-24 | ST-33 (EPIC-06, v9.18, BLG-FE-294): new `data_status` (`ok` \| `unavailable`), so a failed lookup is distinguishable from a successful lookup with no upcoming date (both return a null date). Additive. The Screener makes no lookup for UK rows (`screener_results.md` v1.12). Also fixed: the `Ticker.calendar` fallback read only the old DataFrame shape, but the pinned yfinance 1.7.0 returns a dict of dates, so the fallback never found a date; both shapes are read now, so an equity whose `Ticker.info` has no earnings fields can now get a date from its calendar (and, for a US position, a gap-risk flag). |
| 0.3 | 2026-11-13 | ST-15 (EPIC-06, v9.17, BLG-OPS-217): results cached 12 hours per symbol after a usable answer, and at most 4 Yahoo lookups at once (Known Limitations). `next_earnings_date` is the earliest upcoming of `earningsDate`, `earningsTimestampStart`, `earningsTimestampEnd` and `earningsTimestamp`, or null when all are past. Before v0.3 it was `earningsTimestamp`, which keeps the past report after it happens, so the badge (which hides negative days) and the `strategy_rules.md` §4.2.3 pre-entry check missed the next report. Funds skip the calendar fallback, whose two 404 calls counted as provider failures. No shape change. |
| 0.2 | 2026-11-04 | ST-22 (EPIC-03, v9.15, BLG-BE-174) and BLG-BE-204 (PR #2190 review): `next_earnings_date` from a timestamp is its America/New_York date, and `days_until_earnings` counts from the US market date, so both share one basis. The server-date count gave `-1` on the evening of an ET-evening release before it happened, which turned the `strategy_rules.md` §4.2.3 pre-entry earnings check from WARN to PASS. No shape change. |
| 0.1 | 2026-04-30 | Initial contract — ST-07 DS-04 |
