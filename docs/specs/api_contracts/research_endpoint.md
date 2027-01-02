**Owner:** API Contracts & Documentation Owner
**Class:** Supporting Document (Class 2)
**Status:** Active
**Version:** 1.4
**Last Updated:** 2027-01-02 (ST-51, ST-63 and ST-64, EPIC-04, v9.23 — `signal.atr` in the ticker's own currency; `earnings.data_status`; `sector.data_source`); prior — 2026-12-23 (ST-12, EPIC-02, v9.21, BLG-OPS-238 — `earnings.data_source` values); prior — 2026-05-16; prior history retained — see prior entries in version control
**Story:** ST-08 (EPIC-03, v3.3) — BLG-SPEC-25
**Cross-reference:** `docs/specs/data_provenance/research_view_provenance.md`
**Regression test anchor:** `docs/qa/acceptance_protocols/research_view_regression_protocol.md`
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md

---

# API Contract — Research Endpoint

## GET /research/{ticker}

Aggregated pre-trade research snapshot for a ticker. Combines live price, signal, market regime, sector, screener presence, earnings proximity, and news into a single response.

**Implementation:** `backend/routers/research.py`

**§13 compliance:** Display-only. No automated recommendation or action generated. Human reviews data and decides independently.

---

## Request

### Path Parameters

| Parameter | Type | Required | Format | Description |
|-----------|------|----------|--------|-------------|
| `ticker` | string | Yes | `AAPL`, `BARC.L` | Ticker symbol. UK tickers end with `.L`. |

### Query Parameters

| Parameter | Type | Default | Allowed values | Description |
|-----------|------|---------|----------------|-------------|
| `market` | string | Auto-detected | `US`, `UK` | Market code. If omitted, inferred from ticker: `.L` suffix → `UK`, otherwise `US`. |

### Market Auto-Detection

If `market` is not provided, the server applies:
```
if ticker.upper().endswith(".L") → market = "UK"
else → market = "US"
```

---

## Response — 200 OK

```json
{
  "status": "ok",
  "data": {
    "ticker": "AAPL",
    "market": "US",
    "price": 178.50,
    "price_change_pct": 0.0142,
    "market_cap": 2800000000000,
    "signal": {
      "signal_id": "uuid-string",
      "direction": "long",
      "signal_date": "2026-05-08",
      "status": "active",
      "rank": 1,
      "atr": 4.20,
      "entry_price": 178.50,
      "stop_price": 157.50,
      "r_target": 2.5
    },
    "regime": {
      "label": "risk_on",
      "spy_risk_on": true,
      "ftse_risk_on": true
    },
    "sector": {
      "sector": "Technology",
      "industry": "Consumer Electronics",
      "data_source": "yahoo_finance"
    },
    "screener": {
      "in_latest_results": true,
      "latest_run_timestamp": "2026-05-09T06:00:00Z",
      "score": 85,
      "atr_pct": 0.023
    },
    "earnings": {
      "next_earnings_date": "2026-07-25",
      "days_until_earnings": 76,
      "fiscal_quarter": "Q3 2026",
      "data_source": "alpha_vantage",
      "data_status": "ok"
    },
    "news_headlines": [
      {
        "title": "Apple reports record iPhone sales",
        "url": "https://example.com/article-1",
        "source": "Reuters",
        "published_at": "2026-05-09T10:30:00Z"
      }
    ]
  }
}
```

### Top-Level Response Fields

| Field | Type | Nullable | Source | Description |
|-------|------|----------|--------|-------------|
| `status` | string | No | internal | Always `"ok"` on success |
| `data.ticker` | string | No | path param | Normalised uppercase ticker |
| `data.market` | string | No | query param / auto | `"US"` or `"UK"` |
| `data.price` | number | Yes | Yahoo Finance | Current market price in native currency. UK: GBP (pence converted). Null if YF unavailable. |
| `data.price_change_pct` | number | Yes | Yahoo Finance | 1-day price change as decimal (0.0142 = +1.42%). Null if unavailable. |
| `data.market_cap` | number | Yes | yfinance.Ticker.info | Market cap in USD. Null for many UK tickers. |
| `data.signal` | object | Yes | Internal signals DB | Latest screener signal for the ticker (current portfolio). Null if no signal on file. |
| `data.regime` | object | Yes | SPY/FTSE 200-day MA check | Market regime classification. Null if market data unavailable. |
| `data.sector` | object | No | Yahoo Finance sector info | Always returned; fields may be null. |
| `data.screener` | object | Yes | Internal screener results cache | Null if ticker not in latest screener run. |
| `data.earnings` | object | Yes | Alpha Vantage (US), Yahoo Finance | Its date fields are null when no date is set; `data_status` tells that from a failed lookup. |
| `data.news_headlines` | array | No | News service | Empty array if no headlines. Never null. |

### `signal` Object Fields

| Field | Type | Nullable | Description |
|-------|------|----------|-------------|
| `signal_id` | string (UUID) | No | Internal signal ID |
| `direction` | string | Yes | `"long"` (only supported direction) |
| `signal_date` | string (date) | No | ISO date the signal was generated |
| `status` | string | No | `"active"`, `"watch"`, `"entered"`, `"dismissed"`, `"expired"`, `"already_held"` |
| `rank` | integer | Yes | Screener rank (1 = highest) |
| `atr` | number | Yes | 14-day ATR at signal date, in the ticker's own currency *(v1.4)*: `(entry_price − stop_price) ÷ 5`. With no usable stop, the stored ATR (pounds) for UK and null for US |
| `entry_price` | number | Yes | Suggested entry price |
| `stop_price` | number | Yes | Suggested initial stop price |
| `r_target` | number | Yes | Target R-multiple for the trade |

### `regime` Object Fields

| Field | Type | Nullable | Description |
|-------|------|----------|-------------|
| `label` | string | No | `"risk_on"`, `"risk_off"`, `"mixed"` |
| `spy_risk_on` | boolean | Yes | SPY above 200-day MA |
| `ftse_risk_on` | boolean | Yes | FTSE 100 index above 200-day MA |

### `sector` Object Fields

| Field | Type | Nullable | Description |
|-------|------|----------|-------------|
| `sector` | string | Yes | Yahoo Finance sector (e.g. `"Technology"`) |
| `industry` | string | Yes | Yahoo Finance industry (e.g. `"Consumer Electronics"`) |
| `data_source` | string | Yes | *(v1.4)* `"yahoo_finance"` (company info) or `"yahoo_search"` (used when company info cannot be read). Null when neither classifies the ticker |

### `screener` Object Fields

| Field | Type | Nullable | Description |
|-------|------|----------|-------------|
| `in_latest_results` | boolean | No | Always `true` when screener object is present |
| `latest_run_timestamp` | string (ISO datetime) | Yes | Timestamp of the screener run |
| `score` | number | Yes | Screener score (0–100) |
| `atr_pct` | number | Yes | ATR as percentage of price |

### `earnings` Object Fields

| Field | Type | Nullable | Description |
|-------|------|----------|-------------|
| `next_earnings_date` | string (date) | Yes | ISO date of next scheduled earnings |
| `days_until_earnings` | integer | Yes | Calendar days from today |
| `fiscal_quarter` | string | Yes | e.g. `"Q3 2026"` |
| `data_source` | string | Yes | *(v1.3)* Passed through from `GET /earnings/{ticker}`: `"alpha_vantage"` or `"yahoo_finance"` |
| `data_status` | string | No | *(v1.4)* `"ok"` (the lookup worked; `next_earnings_date` is null when no date is set) or `"unavailable"` (the lookup failed, so the date is unknown) |

### `news_headlines` Array Items

| Field | Type | Nullable | Description |
|-------|------|----------|-------------|
| `title` | string | No | Headline text |
| `url` | string | Yes | Article URL (may be null if source doesn't provide) |
| `source` | string | Yes | Publisher name |
| `published_at` | string (ISO datetime) | Yes | Publication timestamp |

---

## Best-Effort Sourcing

Sub-source failures return null fields in a 200 response. Each field group is independent:
- If the signal DB query fails: `signal` returns `null`
- If the regime check times out: `regime` returns `null`
- If the screener cache is empty: `screener` returns `null`
- If the earnings lookup fails: `earnings.data_status` is `unavailable` and its other fields are null *(v1.4)*. That response is cached for 60 seconds instead of 15 minutes
- If the news service fails: `news_headlines` returns `[]`

Yahoo Finance (price) is treated as a **critical source**: total unavailability returns 503; unknown ticker returns 404.

---

## Error Responses

| HTTP Status | Condition |
|-------------|-----------|
| 200 | Success, or partial sub-source failure (null fields for failed sources) |
| 404 | Ticker not found — Yahoo Finance returned no result for the given ticker symbol |
| 503 | Yahoo Finance entirely unavailable — connection error or HTTP error response |
| 500 | Unhandled exception in the aggregation handler itself |

**Resolved Deviation — DEV-v33-02** *(resolved v3.6 ST-07)*

| Field | Detail |
|-------|--------|
| Description | Was: 404 and 503 not surfaced as distinct HTTP codes; endpoint returned 200 with null fields for all sub-source failures |
| Resolution | ST-07 (EPIC-03, v3.6): 404 returned when YF reports ticker not found; 503 returned when YF is entirely unavailable. Partial failures (non-price sources) remain 200 with null. |
| Backlog reference | BLG-SPEC-27 — closed |

---

## Rate Limiting

| Source | Limit | Behaviour on breach |
|--------|-------|---------------------|
| Yahoo Finance (price) | Informal — no documented limit | 0.3s sleep injected before each call; `null` returned on error |
| Yahoo Finance (yfinance.info) | Informal | `null` returned on error |
| Internal DB (signals, screener) | No rate limit | N/A |

---

## Changelog

| Version | Date | Change |
|---------|------|--------|
| 1.4 | 2027-01-02 | EPIC-04, v9.23. ST-51 (BLG-BE-220): `signal.atr` is in the ticker's own currency; a US signal's ATR was sent in pounds. ST-63 (BLG-BE-233): `earnings.data_status` added, and a response with a failed earnings lookup is cached for 60 seconds. ST-64 (BLG-SPEC-250): `sector.data_source` added. |
| 1.3 | 2026-12-23 | ST-12, EPIC-02, v9.21, BLG-OPS-238: `earnings.data_source` is `"alpha_vantage"` or `"yahoo_finance"`. It was documented as `"yfinance"`, which the endpoint never returned. |
| 1.2 | 2026-05-16 | ST-07 (EPIC-03, v3.6): §Error Responses updated — 404 (ticker not found) and 503 (YF unavailable) added; DEV-v33-02 marked resolved; §Best-Effort Sourcing clarified. Closes BLG-SPEC-27. |
| 1.1 | 2026-05-15 | ST-10 (EPIC-03, v3.5) — Added regression test anchor cross-reference to `research_view_regression_protocol.md`. |
| 1.0 | 2026-05-10 | Initial creation — ST-08 (EPIC-03, v3.3). Full response schema, source attribution, error codes, rate limit policy. |
