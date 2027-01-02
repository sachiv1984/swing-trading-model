"""
ST-49 (BLG-BE-217) and ST-50 (BLG-BE-218), EPIC-04, v9.23: UK prices and ATRs are
converted from the quote's own currency. Most London listings are quoted in pence
("GBp"), some in pounds ("GBP", e.g. VUSA.L). The old rules guessed: every `.L`
value divided by 100, and the nightly job divided an ATR above 100 a second time.
"""
import sys
from datetime import datetime
from pathlib import Path
from unittest.mock import MagicMock, patch

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from tests._real_database import load_real_database  # noqa: E402

database = load_real_database("database_real_for_test_uk_quote_currency")
import services.alerts_service as alerts_service  # noqa: E402
import services.position_service as position_service  # noqa: E402
import services.screener_data_service as screener_data_service  # noqa: E402
from tests.test_momentum_signal_run_marker import _frame, _run  # noqa: E402
from utils import pricing  # noqa: E402


def _chart(currency, atr):
    """A Yahoo chart response whose 14-day ATR is `atr` in the quote's units."""
    n = 20
    quote = {"high": [500 + atr / 2] * n, "low": [500 - atr / 2] * n, "close": [500] * n}
    meta = {} if currency is None else {"currency": currency}
    response = MagicMock(status_code=200)
    response.json.return_value = {"chart": {"result": [{"meta": meta, "indicators": {"quote": [quote]}}]}}
    return response


@pytest.mark.parametrize("currency, quoted, expected", [
    ("GBp", 8.5, 0.085),
    ("GBp", 250, 2.50),
    ("GBX", 250, 2.50),
    ("GBP", 1.25, 1.25),
    ("GBP", 150, 150),
    (None, 250, None),      # units unknown: no ATR, so the stored stop is kept
])
def test_calculate_atr_uses_the_quote_currency(currency, quoted, expected):
    with patch.object(pricing.requests, "get", return_value=_chart(currency, quoted)):
        atr = pricing.calculate_atr("VOD.L")
    assert atr == (None if expected is None else pytest.approx(expected))


def _nightly_stop_atr(ticker, currency, quoted):
    """The ATR that run_nightly_trailing_stop_update() passes to the stop calculation."""
    position = {
        "id": "p1", "ticker": ticker, "market": "UK", "status": "open", "entry_date": "2026-01-05",
        "entry_price": 500.0, "fill_price": 500.0, "fx_rate": 1.0, "shares": 10, "initial_stop": 400.0,
        "current_stop": 400.0, "atr": 2.0, "total_cost": 5000.0, "position_state": "PROFITABLE",
    }
    with patch.object(position_service, "get_portfolio", return_value={"id": "pf"}), \
         patch.object(position_service, "get_positions", return_value=[position]), \
         patch.object(position_service, "get_settings", return_value=[]), \
         patch.object(position_service, "get_live_fx_rate", return_value=1.27), \
         patch.object(position_service, "get_current_price", return_value=510.0), \
         patch.object(position_service, "update_position"), \
         patch.object(position_service, "calculate_atr", pricing.calculate_atr), \
         patch.object(position_service, "market_symbol", pricing.market_symbol), \
         patch.object(position_service, "calculate_trailing_stop", return_value=(450.0, "r", 2.0)) as stop, \
         patch.object(pricing.requests, "get", return_value=_chart(currency, quoted)) as get:
        position_service.run_nightly_trailing_stop_update()
    assert get.call_args.args[0].endswith("/VOD.L")
    call = stop.call_args
    return call.kwargs["atr"] if "atr" in call.kwargs else call.args[1]


@pytest.mark.parametrize("ticker, currency, quoted, expected", [
    ("VOD.L", "GBp", 8.5, 0.085),
    ("VOD.L", "GBp", 250, 2.50),
    ("VOD.L", "GBP", 150, 150),     # the old rule divided any UK ATR above 100
    ("VOD", "GBp", 250, 2.50),      # a UK row stored without `.L`
])
def test_the_stop_calculation_gets_pounds(ticker, currency, quoted, expected):
    assert _nightly_stop_atr(ticker, currency, quoted) == pytest.approx(expected)


def _uk_frame(currency):
    frame = _frame(100, 0.5)
    frame.attrs["currency"] = currency
    return frame


def test_signal_generation_uses_the_quote_currency():
    pence, _, _ = _run({"VOD.L": _uk_frame("GBp")}, _frame(100, 0.1))
    pounds, _, _ = _run({"VUSA.L": _uk_frame("GBP")}, _frame(100, 0.1))
    last = 100 + 0.5 * 599
    assert pence["signals"][0]["current_price"] == round(last / 100, 2)
    assert pence["signals"][0]["atr_value"] == 0.005
    assert pounds["signals"][0]["current_price"] == pounds["signals"][0]["price_gbp"] == last
    assert pounds["signals"][0]["atr_value"] == 0.5
    assert pounds["signals"][0]["initial_stop"] == last - 2.5


def test_no_signal_without_a_quote_currency():
    result, record, _ = _run({"VOD.L": _uk_frame(None), "AAPL": _frame(100, 0.5)}, _frame(100, 0.1))
    assert [s["ticker"] for s in result["signals"]] == ["AAPL"]
    # It stays in the recorded ranking, so a held VOD.L gets no month-end exit signal.
    assert record.call_args.args[2] == ["AAPL", "VOD.L"]


def test_download_ticker_data_carries_the_quote_currency():
    day = int(datetime(2026, 1, 5).timestamp())
    n = 60
    response = MagicMock(status_code=200)
    response.json.return_value = {"chart": {"result": [{
        "meta": {"currency": "GBP"}, "timestamp": [day + 86400 * i for i in range(n)],
        "indicators": {"quote": [{"close": [100.0] * n, "high": [101.0] * n, "low": [99.0] * n, "volume": [1] * n}]},
    }]}}
    with patch.object(database.requests, "get", return_value=response), patch.object(database.time, "sleep"):
        frame = database.download_ticker_data("VUSA.L", "2026-01-01", "2026-04-01")
    assert frame.attrs["currency"] == "GBP"
    assert isinstance(frame, pd.DataFrame) and frame["close"].iloc[-1] == 100.0


def test_the_screener_uses_the_same_pence_codes():
    assert screener_data_service.PENCE_CURRENCIES == {"GBp", "GBX"}


# ── Price alerts without `.L` ────────────────────────────────────────────────

def _cursor(*fetchalls):
    cur = MagicMock()
    cur.fetchall.side_effect = list(fetchalls)
    return cur


@pytest.mark.parametrize("listed, expected", [
    ([{"ticker": "BARC.L", "market": "UK"}], {"BARC"}),
    ([{"ticker": "BARC", "market": "UK"}], {"BARC"}),                 # a position stored without `.L`
    ([{"ticker": "BARC.L", "market": "UK"}, {"ticker": "BARC", "market": "US"}], set()),   # listed in both
    ([{"ticker": "BARC", "market": "US"}], set()),
    ([], set()),
])
def test_uk_only_tickers(listed, expected):
    assert alerts_service._uk_only_tickers(_cursor(listed), "pf", ["BARC", "VOD.L"]) == expected


def test_a_failed_market_lookup_does_not_stop_the_alerts():
    cur = MagicMock()
    cur.execute.side_effect = lambda sql, *a: (_ for _ in ()).throw(
        alerts_service.psycopg2.Error("no table")) if "ticker_universe" in sql else None
    assert alerts_service._uk_only_tickers(cur, "pf", ["BARC"]) == set()
    assert cur.execute.call_args.args[0] == "ROLLBACK TO SAVEPOINT alert_market"


def test_a_uk_alert_without_suffix_is_priced_from_london():
    alert = {"id": "a1", "ticker": "BARC", "condition": "above", "threshold_price": 2}
    cur = _cursor([alert], [{"ticker": "BARC.L", "market": "UK"}])
    with patch.object(alerts_service, "get_current_price", pricing.get_current_price), \
         patch.object(pricing, "_yahoo_get_current_price", return_value=2.5) as yahoo, \
         patch.object(alerts_service, "_insert_notification", return_value="n1") as notify, \
         patch.dict(sys.modules, {"services.health_service": MagicMock()}):
        summary = alerts_service._evaluate_price_alerts(cur, "pf", lambda _id: None)
    yahoo.assert_called_once_with("BARC.L")
    assert (summary["errors"], summary["triggered"]) == (0, 1)
    title, context = notify.call_args.args[3], notify.call_args.args[5]
    assert title.startswith("Price Alert — BARC.L ") and context["ticker"] == "BARC.L"


def test_a_new_uk_alert_is_stored_with_the_suffix():
    row = {"id": "a1", "ticker": "BARC.L", "condition": "above", "threshold_price": 2.5, "active": True,
           "triggered_at": None, "created_at": datetime(2027, 1, 2), "updated_at": datetime(2027, 1, 2)}
    cur = _cursor([{"ticker": "BARC.L", "market": "UK"}])
    cur.fetchone.return_value = row
    db = MagicMock()
    db.return_value.__enter__.return_value.cursor.return_value.__enter__.return_value = cur
    with patch.object(alerts_service, "get_db", db):
        alerts_service.create_price_alert("pf", {"ticker": "barc", "condition": "above", "threshold_price": 2.5})
    dedup = next(c for c in cur.execute.call_args_list if "FROM price_alerts" in c.args[0])
    assert dedup.args[1][1] == ["BARC.L", "BARC"]   # an older alert stored without `.L` is the same alert
