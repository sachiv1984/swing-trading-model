**Owner:** API Contracts & Documentation Owner
**Class:** Class 2 Canonical Specification
**Status:** Active
**Version:** 1.4
**Last Updated:** 2027-01-02 (ST-65, EPIC-04, v9.23, BLG-BE-259 — blank sector and industry are filled in; `503` when Yahoo does not answer; one set of sector names); prior — 2026-09-29 (ST-20, EPIC-05, v9.8, BLG-API-04 — added Idempotency subsections to POST /ticker-universe and DELETE /ticker-universe/{ticker}); prior — 2026-05-24; prior history retained — see prior entries in version control
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md
**Implementation:** `backend/routers/ticker_universe.py`, `backend/services/ticker_universe_service.py`

---

# Ticker Universe API Contract

**Purpose:** Defines the canonical API contract for the ticker universe management endpoints (DS-01 / ST-01). These endpoints manage the set of tickers eligible for screener runs.

---

## GET /ticker-universe

Returns the list of active tickers in the screener universe.

**Authentication:** Standard API key authentication (per `docs/specs/api_contracts/conventions.md`).

### Request

| Parameter | Location | Type | Required | Description |
|-----------|----------|------|----------|-------------|
| `market` | query | enum(`"UK"`, `"US"`) | NO | Filter by market. Omit for all markets |
| `active_only` | query | boolean | NO | Return only active tickers. Default: `true` |

### Response (HTTP 200)

```json
{
  "status": "ok",
  "data": [
    {
      "ticker": "AAPL",
      "market": "US",
      "active": true,
      "sector": "Technology",
      "industry": "Consumer Electronics",
      "company_name": "Apple Inc.",
      "created_at": "2026-04-25T00:00:00Z"
    }
  ]
}
```

### Error Responses

| HTTP status | Description |
|------------|-------------|
| 400 | Invalid `market` value (must be `UK` or `US`) |

---

## POST /ticker-universe

Adds a ticker to the screener universe. Re-activates soft-deleted tickers on conflict.

**Authentication:** Standard API key authentication.

**Idempotency**

- Idempotent in effect — a repeated `POST` for an already-active ticker returns the same active record; a repeated `POST` for a soft-deleted ticker re-activates it (see above) rather than erroring or creating a duplicate row.

### Request Body

```json
{
  "ticker": "AAPL",
  "market": "US",
  "sector": "Technology",
  "industry": "Consumer Electronics"
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `ticker` | string | YES | Exchange ticker symbol (e.g. `AAPL`, `HSBA.L`). Normalised to uppercase. *(v1.4)* A UK ticker sent without `.L` is stored with it |
| `market` | enum(`"UK"`, `"US"`) | YES | Market classification |
| `sector` | string | NO | Sector classification. Blank: see Blank fields. Stored under the app's name for it (Sector Names) |
| `industry` | string | NO | Industry sub-classification. Blank: see Blank fields |

**Blank fields** *(v1.4, ST-65, BLG-BE-259)*: a blank or missing `sector` or `industry` keeps the saved value. When none is saved it is looked up on Yahoo Finance. When nothing is found the ticker is added with the field `null`. A sent value always replaces the saved one.

**Yahoo check** *(v1.4)*: only a ticker not yet saved is checked. Company info is asked first, for at most 5 seconds, then Yahoo's search, which works while company info is refused. A saved ticker, switched off or not, is not checked. The sector, industry and company name lookups share one 5-second limit; when it passes, search gives the sector and industry. A UK row saved without `.L` keeps its ticker when it is switched back on.

### Response (HTTP 201)

```json
{
  "status": "ok",
  "data": {
    "ticker": "AAPL",
    "market": "US",
    "active": true,
    "sector": "Technology",
    "industry": "Consumer Electronics",
    "company_name": "Apple Inc.",
    "created_at": "2026-04-25T00:00:00Z"
  }
}
```

### Error Responses

| HTTP status | Description |
|------------|-------------|
| 400 | Invalid `market` (must be `UK` or `US`) or blank `ticker` |
| 422 | Yahoo Finance answered and does not list the ticker: "{TICKER} wasn't found on Yahoo Finance. Check the symbol and market." |
| 503 | *(v1.4)* Yahoo Finance refused, timed out or could not be reached, so the ticker was not checked or added: "Yahoo Finance isn't responding, so {TICKER} couldn't be checked. Try again in a few minutes." |

---

## DELETE /ticker-universe/{ticker}

Soft-deletes a ticker from the screener universe (sets `active=FALSE`). The ticker remains in the database and can be re-activated via `POST /ticker-universe`.

**Authentication:** Standard API key authentication.

**Idempotency**

- Not strictly idempotent by response code: the first call returns `200`; a repeated call on an already-inactive ticker returns `404` ("Ticker not found or already inactive") rather than a second `200`. The underlying state (`active=FALSE`) is unchanged either way — no double-delete side effect.

### Path Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `ticker` | string | Ticker symbol to deactivate (e.g. `AAPL`, `HSBA.L`) |

### Response (HTTP 200)

```json
{
  "status": "ok"
}
```

### Error Responses

| HTTP status | Description |
|------------|-------------|
| 404 | Ticker not found or already inactive |

---

## Sector Names

*(v1.4, ST-65, BLG-BE-259)* The app uses Yahoo Finance's sector names: Basic Materials, Communication Services, Consumer Cyclical, Consumer Defensive, Energy, Financial Services, Healthcare, Industrials, Real Estate, Technology, Utilities. Other common names for these are stored as Yahoo's (`sector_service.py::shared_sector_name()`): Consumer Discretionary, Consumer Staples, Financials, Health Care, Information Technology and Materials, and the industries Aerospace & Defense (Industrials) and Cloud Computing Services (Technology), which older rows held as sectors. `GET /portfolio/sector-regime-trend` reads older snapshots under the same names. Any other typed name is kept as it is.

---

## Known Deviations

### DEV-EPIC04-ST09-01 — createPageUrl map missing TickerUniverse entry at merge time (Resolved)

- **Description:** `src/utils/index.js` `createPageUrl` map did not include `TickerUniverse: '/TickerUniverse'` at the time EPIC-04 PR #452 merged. Clicking the sidebar "Ticker Universe" nav link resolved to `/` (dashboard) instead of `/TickerUniverse`.
- **Canonical requirement:** "Universe Management page accessible from nav" (ST-09 AC)
- **Priority:** P3 (UX bug; workaround: navigate directly to `/#/TickerUniverse`)
- **Status:** Resolved — fix committed 75b7eda4 on EPIC-01 branch; merged with PR #456 (2026-05-20)
- **Target resolution release:** v3.8 (resolved in same release)
- **Owner:** Head of UX & Design
- **Backlog reference:** No separate item — fix was in pipeline and merged before delivery verification

---

## Changelog

| Version | Date | Change |
|---------|------|--------|
| 1.4 | 2027-01-02 | ST-65 (EPIC-04, v9.23, BLG-BE-259): `POST /ticker-universe` fills in a blank sector and industry and never clears a saved one; a saved ticker is not checked on Yahoo; `503` when Yahoo does not answer, separate from `422`; one set of sector names. |

---

## DoQ Sign-Off

- [x] All three endpoints documented at `##` heading level
- [x] Request/response schemas defined with field names and types
- [x] Error codes documented
- [x] Authentication requirements referenced
- [x] Corresponding OpenAPI entries present in `docs/reference/openapi.yaml`
- Signed off by: Sprint Execution Engine (autonomous class)
- Date: 2026-04-25
- Comments: Autonomous class sign-off — all four qualifying criteria met.
