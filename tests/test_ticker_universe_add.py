"""
ST-65 (BLG-BE-259, EPIC-04, v9.23): adding a ticker fills in a blank sector and industry,
a saved ticker can be switched back on while Yahoo refuses requests, and "Yahoo did not
answer" (503) is never reported as "not found" (422).

The table is a dictionary that follows the INSERT ... ON CONFLICT statement's COALESCE
rule; tests/test_ticker_universe_add_postgres.py runs the statement itself.
"""
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))
import routers.ticker_universe as router  # noqa: E402
import services.sector_service as sector_service  # noqa: E402
import services.ticker_universe_service as service  # noqa: E402
from utils import yahoo_info, yahoo_search  # noqa: E402

app = FastAPI()
app.include_router(router.router)
CLIENT = TestClient(app)

INFO = {
    "NFLX": {"quoteType": "EQUITY", "sector": "Communication Services", "industry": "Entertainment"},
    "BARC.L": {"quoteType": "EQUITY", "sector": "Financial Services", "industry": "Banks - Diversified"},
    "VUSA.L": {"quoteType": "ETF"},
}


class _Table:
    def __init__(self):
        self.rows = {}
        self.cur = MagicMock()
        self.cur.execute.side_effect = self._execute

    def _execute(self, sql, params):
        if sql.lstrip().startswith("SELECT"):
            typed, market, symbol, _ = params
            bare = self.rows.get(typed)
            found = bare if bare and bare["market"] == market else self.rows.get(symbol)
        else:
            ticker, market, sector, industry, name = params
            old = self.rows.get(ticker, {})
            found = self.rows[ticker] = {
                "ticker": ticker, "market": market, "active": True, "sector": sector or old.get("sector"),
                "industry": industry or old.get("industry"), "company_name": name or old.get("company_name"),
            }
        self.cur.fetchone.return_value = found


@pytest.fixture
def table(monkeypatch):
    monkeypatch.delenv("SKIP_TICKER_VALIDATION", raising=False)
    table = _Table()
    db = MagicMock()
    db.return_value.__enter__.return_value.cursor.return_value.__enter__.return_value = table.cur
    with patch.object(service, "get_db", db), patch.object(service, "_load_company_names", return_value={}), \
         patch.object(service, "_yfinance_company_name", return_value=None):
        yield table


@pytest.fixture
def yahoo():
    """Yahoo answers from INFO; search finds nothing unless the test says so."""
    def ticker(symbol):
        return MagicMock(info=INFO.get(symbol, {}))
    yahoo_info.clear_caches()
    with patch.object(router.yf, "Ticker", side_effect=ticker), \
         patch.object(sector_service.yf, "Ticker", side_effect=ticker), \
         patch.object(yahoo_info, "call_with_slot", side_effect=lambda load: load()) as slot, \
         patch.object(yahoo_search, "find", return_value={}) as find:
        yield MagicMock(slot=slot, find=find)
    yahoo_info.clear_caches()


def _refuse(yahoo):
    yahoo.slot.side_effect = yahoo_info.YahooTokenBackoff("refused")


def _add(ticker, market="US", **fields):
    return CLIENT.post("/ticker-universe", json={"ticker": ticker, "market": market, **fields})


@pytest.mark.parametrize("ticker, market, stored, sector, industry", [
    ("NFLX", "US", "NFLX", "Communication Services", "Entertainment"),
    ("BARC.L", "UK", "BARC.L", "Financial Services", "Banks - Diversified"),
    ("barc", "UK", "BARC.L", "Financial Services", "Banks - Diversified"),
])
def test_blank_fields_are_filled_in(table, yahoo, ticker, market, stored, sector, industry):
    response = _add(ticker, market, sector=None, industry="  ")
    assert response.status_code == 201, response.text
    row = response.json()["data"]
    assert (row["ticker"], row["sector"], row["industry"]) == (stored, sector, industry)


def test_a_typed_value_is_kept(table, yahoo):
    row = _add("NFLX", sector="Energy").json()["data"]
    assert (row["sector"], row["industry"]) == ("Energy", "Entertainment")


def test_a_blank_field_never_clears_a_saved_one(table, yahoo):
    table.rows["NFLX"] = {"ticker": "NFLX", "market": "US", "sector": "Technology", "industry": "Streaming", "active": False}
    row = _add("NFLX").json()["data"]
    assert (row["sector"], row["industry"], row["active"]) == ("Technology", "Streaming", True)
    row = _add("NFLX", industry="Films").json()["data"]
    assert (row["sector"], row["industry"]) == ("Technology", "Films")
    yahoo.slot.assert_not_called()


def test_added_with_empty_fields_when_no_sector_is_found(table, yahoo):
    response = _add("VUSA.L", "UK")
    assert response.status_code == 201
    assert response.json()["data"]["sector"] is None and response.json()["data"]["industry"] is None


def test_one_name_per_sector(table, yahoo):
    starter = {t["ticker"]: t["sector"] for t in service.DEFAULT_TICKERS}
    looked_up = _add("BARC.L", "UK").json()["data"]["sector"]
    assert starter["HSBA.L"] == looked_up == "Financial Services"
    assert all(sector_service.shared_sector_name(s) == s for s in starter.values())
    assert _add("LLOY.L", "UK", sector="financials").status_code == 422      # Yahoo does not list it here
    assert _add("NFLX", sector="Consumer Discretionary").json()["data"]["sector"] == "Consumer Cyclical"


def test_a_switched_off_ticker_is_reactivated_while_yahoo_refuses(table, yahoo):
    table.rows["NFLX"] = {"ticker": "NFLX", "market": "US", "sector": None, "industry": None, "active": False}
    _refuse(yahoo)
    yahoo.find.side_effect = ConnectionError("down")
    response = _add("NFLX")
    assert response.status_code == 201 and response.json()["data"]["active"] is True


def test_a_refusal_is_not_reported_as_not_found(table, yahoo):
    _refuse(yahoo)
    yahoo.find.side_effect = ConnectionError("down")
    response = _add("NFLX")
    assert response.status_code == 503
    assert response.json()["message"] == (
        "Yahoo Finance isn't responding, so NFLX couldn't be checked. Try again in a few minutes.")
    assert table.rows == {}


def test_search_answers_when_company_info_is_refused(table, yahoo):
    _refuse(yahoo)
    yahoo.find.return_value = {"symbol": "NFLX", "sector": "Communication Services", "industry": "Entertainment"}
    assert _add("NFLX").json()["data"]["sector"] == "Communication Services"


def test_a_slow_answer_does_not_hold_the_request(table, yahoo):
    import time
    yahoo.slot.side_effect = lambda load: time.sleep(1)
    yahoo.find.return_value = {"symbol": "NFLX", "sector": "Communication Services", "industry": "Entertainment"}
    started = time.monotonic()
    with patch.object(router, "LOOKUP_TIMEOUT_SECONDS", 0.05), patch.object(service, "LOOKUP_TIMEOUT_SECONDS", 0.05):
        response = _add("NFLX")
    assert time.monotonic() - started < 0.8
    assert response.json()["data"]["sector"] == "Communication Services"


def test_a_uk_row_saved_without_its_suffix_is_the_one_reactivated(table, yahoo):
    table.rows["BP"] = {"ticker": "BP", "market": "UK", "sector": "Energy", "industry": "Oil & Gas", "active": False}
    row = _add("BP", "UK").json()["data"]
    assert (row["ticker"], row["active"]) == ("BP", True) and list(table.rows) == ["BP"]


def test_an_unlisted_ticker_is_not_found(table, yahoo):
    response = _add("ZZZZ")
    assert response.status_code == 422
    assert response.json()["message"] == "ZZZZ wasn't found on Yahoo Finance. Check the symbol and market."


@pytest.mark.parametrize("ticker, market", [("  ", "US"), ("AAPL", "DE")])
def test_a_bad_request_is_400_without_asking_yahoo(table, yahoo, ticker, market):
    assert _add(ticker, market).status_code == 400
    yahoo.slot.assert_not_called()
