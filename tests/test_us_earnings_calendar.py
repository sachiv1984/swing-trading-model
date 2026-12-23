"""US earnings dates from Alpha Vantage, and sectors from Yahoo's search
endpoint (ST-12, BLG-OPS-238, EPIC-02, v9.21)."""
import logging
import os
import sys
import threading
from datetime import date, datetime, timedelta, timezone
from unittest.mock import MagicMock, patch

import pytest
import requests

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

import services.earnings_service as earnings_service  # noqa: E402
import services.sector_service as sector_service  # noqa: E402
import services.us_earnings_calendar as calendar  # noqa: E402
from utils import yahoo_info, yahoo_search  # noqa: E402

TODAY = date(2026, 12, 23)
KEY = "TESTKEY-not-real"
# Header and rows as the live endpoint returned them on 2026-12-23.
HEADER = "symbol,name,reportDate,fiscalDateEnding,estimate,currency,timeOfTheDay"
ROWS = ["WDC,WESTERN DIGITAL CORP,2027-02-04,2026-12-31,1.93,USD,post-market",
        "MOG.A,MOOG INC,2027-01-29,2026-12-31,,USD,",
        "PAST,PAST INC,2026-12-22,2026-09-30,,USD,"]
REFUSAL = '{"Information": "Our standard API rate limit is 25 requests per day."}'


def csv_text(rows=ROWS, filler=calendar.MIN_SYMBOLS):
    return "\r\n".join([HEADER, *rows, *(f"X{i},X,2027-01-05,2026-12-31,,USD," for i in range(filler))]) + "\r\n"


class Store:
    """The one-row us_earnings_calendar table."""

    def __init__(self, fetched_at=None, dates=None, attempt_age=None):
        self.row = {"fetched_at": fetched_at, "dates": dates or {}} if fetched_at or attempt_age is not None else None
        self.attempt_age = attempt_age
        self.saved = 0

    def get(self):
        return dict(self.row) if self.row else None

    def claim(self, min_seconds):
        if self.attempt_age is not None and self.attempt_age < min_seconds:
            return False
        self.attempt_age = 0
        self.row = self.row or {"fetched_at": None, "dates": {}}
        return True

    def save(self, dates):
        self.saved += 1
        self.row = {"fetched_at": datetime.now(timezone.utc), "dates": dates}


@pytest.fixture
def av(monkeypatch):
    """Install a store and an HTTP answer; returns (install, get mock)."""
    calendar.clear()
    yahoo_info.clear_caches()
    monkeypatch.setenv("ALPHA_VANTAGE_API_KEY", KEY)
    get = MagicMock()
    monkeypatch.setattr(calendar.requests, "get", get)

    def install(store, body=None, status=200, error=None):
        get.side_effect = error
        get.return_value = MagicMock(status_code=status, text=body if body is not None else csv_text())
        monkeypatch.setattr(calendar, "get_us_earnings_calendar", store.get)
        monkeypatch.setattr(calendar, "claim_us_earnings_calendar_attempt", store.claim)
        monkeypatch.setattr(calendar, "save_us_earnings_calendar", store.save)
        return store

    yield install, get
    calendar.clear()


def ago(**kw):
    return datetime.now(timezone.utc) - timedelta(**kw)


def test_one_call_serves_every_symbol_and_is_stored(av):
    install, get = av
    store = install(Store())
    assert calendar.next_report_date("WDC", TODAY) == date(2027, 2, 4)
    assert calendar.next_report_date("MOG-A", TODAY) == date(2027, 1, 29)
    assert calendar.next_report_date("PAST", TODAY) is None
    assert calendar.next_report_date("NVDA", TODAY) is None
    assert get.call_count == 1 and store.saved == 1
    assert get.call_args.kwargs["params"]["function"] == "EARNINGS_CALENDAR"


def test_a_restart_uses_the_stored_calendar(av):
    install, get = av
    install(Store(ago(hours=23), {"WDC": ["2027-02-04"]}, attempt_age=23 * 3600))
    assert calendar.next_report_date("WDC", TODAY) == date(2027, 2, 4)
    get.assert_not_called()


@pytest.mark.parametrize("answer", [
    {"body": REFUSAL}, {"body": HEADER + "\r\n"}, {"body": csv_text(filler=5)}, {"body": ""},
    {"status": 503}, {"error": requests.Timeout("timed out")},
])
@pytest.mark.parametrize("age, expected", [
    (timedelta(hours=25), date(2027, 2, 4)), (timedelta(days=3, hours=1), None), (None, None),
])
def test_a_failed_refresh_keeps_the_last_calendar_for_three_days(av, answer, age, expected):
    install, get = av
    fetched = datetime.now(timezone.utc) - age if age else None
    store = install(Store(fetched, {"WDC": ["2027-02-04"]} if age else None), **answer)
    assert calendar.next_report_date("WDC", TODAY) == expected
    assert get.call_count == 1 and store.saved == 0


def test_a_failed_call_is_not_repeated_within_two_hours_even_after_a_restart(av):
    install, get = av
    install(Store(), body=REFUSAL)
    for _ in range(5):
        assert calendar.next_report_date("WDC", TODAY) is None
        calendar.clear()
    assert get.call_count == 1


def test_the_retry_gap_stays_under_the_free_daily_allowance():
    assert 24 * 3600 / calendar.RETRY_SECONDS < 25


def test_storage_failure_reads_as_not_known_and_sends_nothing(av, monkeypatch):
    install, get = av
    install(Store())
    monkeypatch.setattr(calendar, "get_us_earnings_calendar", MagicMock(side_effect=RuntimeError("down")))
    assert calendar.next_report_date("WDC", TODAY) is None
    get.assert_not_called()


def test_a_calendar_that_cannot_be_stored_is_still_used(av, monkeypatch):
    install, get = av
    install(Store())
    monkeypatch.setattr(calendar, "save_us_earnings_calendar", MagicMock(side_effect=RuntimeError("dropped")))
    for _ in range(3):
        assert calendar.next_report_date("WDC", TODAY) == date(2027, 2, 4)
        calendar._state["checked"] -= calendar.RECHECK_SECONDS  # the next lookup reads the empty row again
    assert get.call_count == 1


@pytest.mark.parametrize("have_copy", [True, False])
def test_a_slow_refresh_does_not_hold_up_other_lookups(av, monkeypatch, have_copy):
    install, get = av
    install(Store())
    if have_copy:
        assert calendar.next_report_date("WDC", TODAY) == date(2027, 2, 4)
        calendar._state["checked"] = -calendar.RECHECK_SECONDS * 1000
    monkeypatch.setattr(calendar, "FIRST_COPY_WAIT_SECONDS", 0.05)
    started, finish = threading.Event(), threading.Event()

    def slow(key, now):
        started.set()
        finish.wait(10)
        return now, {"WDC": ["2027-02-04"]}

    monkeypatch.setattr(calendar, "_load", slow)
    worker = threading.Thread(target=calendar.next_report_date, args=("WDC", TODAY))
    worker.start()
    try:
        assert started.wait(5)
        assert calendar.next_report_date("WDC", TODAY) == (date(2027, 2, 4) if have_copy else None)
        assert not finish.is_set()
    finally:
        finish.set()
        worker.join(5)
    assert calendar.next_report_date("WDC", TODAY) == date(2027, 2, 4)


def test_the_key_is_never_logged(av, caplog):
    install, _ = av
    install(Store(), error=requests.ConnectionError(f"Max retries: /query?apikey={KEY}"))
    with caplog.at_level(logging.DEBUG):
        calendar.next_report_date("WDC", TODAY)
    assert "ConnectionError" in caplog.text and KEY not in caplog.text


def _earnings(ticker, market="US", yahoo=None):
    """get_earnings() while Yahoo refuses its token, unless `yahoo` is given."""
    ticker_mock = MagicMock()
    ticker_mock.info = yahoo or {}
    with patch.object(earnings_service.yf, "Ticker", return_value=ticker_mock) as yf_ticker, \
         patch.object(earnings_service, "us_market_date", return_value=TODAY):
        if yahoo is None:
            yf_ticker.side_effect = RuntimeError("401 Invalid Crumb")
        return earnings_service.get_earnings(ticker, market), yf_ticker


def test_a_listed_us_stock_has_its_date_while_yahoo_refuses(av):
    install, _ = av
    install(Store())
    result, yf_ticker = _earnings("WDC")
    assert result == {
        "ticker": "WDC", "next_earnings_date": "2027-02-04", "days_until_earnings": 43,
        "fiscal_quarter": None, "data_source": "alpha_vantage", "data_status": "ok",
    }
    yf_ticker.assert_not_called()


def test_a_symbol_the_calendar_lacks_is_unknown_not_no_report(av):
    install, _ = av
    install(Store())
    result, _ = _earnings("NVDA")
    assert (result["next_earnings_date"], result["data_status"]) == (None, "unavailable")


def test_yahoo_still_answers_for_a_symbol_the_calendar_lacks(av):
    install, _ = av
    install(Store())
    start = int(datetime(2027, 2, 24, 21, tzinfo=timezone.utc).timestamp())
    result, _ = _earnings("NVDA", yahoo={"quoteType": "EQUITY", "earningsTimestampStart": start})
    assert (result["next_earnings_date"], result["data_source"]) == ("2027-02-24", "yahoo_finance")


def test_uk_stocks_and_a_missing_key_never_call_alpha_vantage(av, monkeypatch):
    install, get = av
    install(Store())
    assert _earnings("BARC", "UK")[0]["data_status"] == "unavailable"
    monkeypatch.delenv("ALPHA_VANTAGE_API_KEY")
    assert _earnings("WDC")[0]["data_status"] == "unavailable"
    get.assert_not_called()


# Quotes as the search endpoint returned them on 2026-12-23.
QUOTES = {
    "WDC": [{"symbol": "WDC", "quoteType": "EQUITY", "sector": "Technology", "industry": "Computer Hardware"},
            {"symbol": "WDCX", "quoteType": "ETF"}],
    "BARC.L": [{"symbol": "BARC.L", "quoteType": "EQUITY", "sector": "Financial Services",
                "industry": "Banks—Diversified"}],
    "SPY": [{"symbol": "SPY", "quoteType": "ETF"}],
    "GONE": [{"symbol": "GONER", "quoteType": "EQUITY", "sector": "Energy", "industry": "Oil"}],
}


def _search(monkeypatch, error=None):
    yahoo_info.clear_caches()
    web = MagicMock()
    web.get.side_effect = error or (lambda url, params, **kw: MagicMock(json=lambda: {"quotes": QUOTES[params["q"]]}))
    monkeypatch.setattr(yahoo_search, "requests", web)
    return web


def _sectors(*tickers, market="US", info=None):
    """Sectors for `tickers` while Yahoo refuses its token, unless `info` is given."""
    yf_ticker = MagicMock(side_effect=None if info else RuntimeError("401 Invalid Crumb"))
    yf_ticker.return_value.info = info
    with patch.object(sector_service.yf, "Ticker", yf_ticker):
        return [sector_service.get_sector_and_industry(t, market) for t in tickers]


@pytest.mark.parametrize("ticker, market, expected", [
    ("WDC", "US", ("Technology", "Computer Hardware")),
    ("BARC", "UK", ("Financial Services", "Banks - Diversified")),
    ("SPY", "US", (None, None)),
    ("GONE", "US", (None, None)),  # a near match is not used
])
def test_sector_comes_from_one_search_while_yahoo_refuses(monkeypatch, ticker, market, expected):
    web = _search(monkeypatch)
    assert _sectors(ticker, ticker, market=market) == [expected, expected]
    assert web.get.call_count == 1


def test_ticker_info_stays_first_and_search_is_not_sent(monkeypatch):
    web = _search(monkeypatch)
    info = {"quoteType": "EQUITY", "sector": "Utilities", "industry": "Water"}
    assert _sectors("WDC", info=info) == [("Utilities", "Water")]
    assert _sectors("SPY", info={"quoteType": "ETF"}) == [(None, None)]
    web.get.assert_not_called()


def test_a_failing_search_costs_a_page_one_attempt(monkeypatch):
    web = _search(monkeypatch, error=requests.Timeout("slow"))
    assert _sectors("WDC", "SPY", "GONE", "WDC") == [(None, None)] * 4
    assert web.get.call_count == 1


# --- Real Postgres (Phase B) -------------------------------------------------

_DATABASE_URL = os.getenv("DATABASE_URL", "")
SCHEMA = "st_12_earnings_calendar_it"


@pytest.fixture
def stored(monkeypatch):
    """The real calendar functions, in a schema of their own."""
    psycopg2 = pytest.importorskip("psycopg2")
    from tests._real_database import load_real_database
    database = load_real_database("database_real_for_st_12")

    def ddl(sql):
        conn = psycopg2.connect(database._clean_db_url(_DATABASE_URL))
        try:
            with conn, conn.cursor() as cur:
                cur.execute(sql)
        finally:
            conn.close()

    ddl(f"DROP SCHEMA IF EXISTS {SCHEMA} CASCADE; CREATE SCHEMA {SCHEMA}")
    monkeypatch.setenv("PGOPTIONS", f"-c search_path={SCHEMA}")
    database.reset_ensure_once()
    yield database
    database.reset_ensure_once()
    monkeypatch.delenv("PGOPTIONS")
    ddl(f"DROP SCHEMA IF EXISTS {SCHEMA} CASCADE")


@pytest.mark.skipif("stub" in _DATABASE_URL.lower() or not _DATABASE_URL,
                    reason="Phase A — DATABASE_URL is a stub; this test needs real Postgres (Phase B)")
def test_postgres_lets_one_caller_try_and_keeps_the_calendar(stored):
    assert stored.get_us_earnings_calendar() is None
    assert [stored.claim_us_earnings_calendar_attempt(7200) for _ in range(2)] == [True, False]
    assert stored.get_us_earnings_calendar() == {"fetched_at": None, "dates": {}}
    stored.save_us_earnings_calendar({"WDC": ["2027-02-04"]})
    row = stored.get_us_earnings_calendar()
    assert row["dates"] == {"WDC": ["2027-02-04"]}
    assert abs(datetime.now(timezone.utc) - row["fetched_at"]) < timedelta(minutes=1)
    assert stored.claim_us_earnings_calendar_attempt(0) is True
