"""
GET /positions open_r (ST-02, BLG-FEAT-106, EPIC-01, v9.21): the row's native
prices before rounding, (price - entry) / (entry - initial stop).
metrics_definitions.md §Open R. src/lib/openR.test.js runs Trade History's R on
the same four priced cases, so a closed trade's R equals its last Open R.
Also stop_distance_r, the distance to the trailing stop on the same basis.
"""
import pytest

import services.position_service as position_service
from tests.test_display_status_native_basis import _positions_row, _us_row


def _open_r(price, **row):
    return _positions_row(_us_row(**row), price)["open_r"]


@pytest.mark.parametrize("market, entry, stop, price, expected", [
    ("UK", 1000.0, 900.0, 1085.0, 0.85),
    ("US", 200.0, 180.0, 178.0, -1.1),
    ("US", 123.45, 111.11, 130.0, 0.530794),
    # A sub-£1 share: from the row's 2 dp prices this would read 1.25.
    ("UK", 0.5549, 0.5051, 0.6049, 1.004016),
])
def test_open_r_uses_unrounded_native_prices(market, entry, stop, price, expected):
    assert _open_r(price, market=market, entry_price=entry, fill_price=entry, initial_stop=stop) == expected


@pytest.mark.parametrize("entry_fx_rate", [None, 1.31])
def test_entry_fx_rate_does_not_change_it(entry_fx_rate):
    assert _open_r(178.0, fill_price=200.0, initial_stop=180.0, entry_fx_rate=entry_fx_rate) == -1.1


def test_failed_live_price_uses_the_stored_price():
    assert _open_r(None, fill_price=200.0, initial_stop=180.0, current_price=178.0) == -1.1


@pytest.mark.parametrize("stop", [None, 0, 100.0, 110.0])
def test_no_usable_initial_stop_is_null(stop):
    assert _open_r(101.0, initial_stop=stop) is None


def test_pending_split_is_null(monkeypatch):
    monkeypatch.setattr(position_service, "is_split_pending", lambda pos: True)
    monkeypatch.setattr(position_service, "split_preview", lambda pos, fx: {"ratio_label": "2:1"})
    monkeypatch.setattr(position_service, "valuation_price", lambda pos, price: price)
    assert _open_r(101.0) is None


def _stop_distance_r(price=0.6049, **row):
    fields = {"market": "UK", "entry_price": 0.5549, "fill_price": 0.5549, "initial_stop": 0.5051, "current_stop": 0.5251}
    return _positions_row(_us_row(**{**fields, **row}), price)["stop_distance_r"]


@pytest.mark.parametrize("row, expected", [
    ({}, 1.60241),   # a sub-£1 share: from the row's 2 dp prices this would read 1.75
    ({"price": 0.5151}, -0.200803),   # below the stop
    ({"market": "US", "entry_price": 95.0, "fill_price": 120.0, "initial_stop": 110.0, "current_stop": 117.0, "price": 130.0}, 1.3),
    ({"current_stop": 0}, 2.004016),   # none stored: measured to the initial stop
    ({"current_stop": None}, 2.004016),
    ({"initial_stop": None}, None),
    ({"initial_stop": 0.5549}, None),
])
def test_stop_distance_r_uses_unrounded_native_prices(row, expected):
    assert _stop_distance_r(**row) == expected


def test_stop_distance_r_is_null_while_a_split_is_pending(monkeypatch):
    monkeypatch.setattr(position_service, "is_split_pending", lambda pos: True)
    monkeypatch.setattr(position_service, "split_preview", lambda pos, fx: {"ratio_label": "2:1"})
    monkeypatch.setattr(position_service, "valuation_price", lambda pos, price: price)
    assert _stop_distance_r() is None


def _stop_distance_pct(price, **row):
    return _positions_row(_us_row(**row), price)["stop_distance_pct"]


@pytest.mark.parametrize("row, price, expected", [
    ({"current_stop": 95.0}, 100.0, 5.0),
    ({"current_stop": 94.99}, 100.0, 5.01),
    ({"current_stop": 100.0}, 100.0, 0.0),
    ({"current_stop": 100.0}, 98.0, -2.04),
    # A sub-GBP 1 share: from the row's 2 dp prices this would read 13.33.
    ({"market": "UK", "current_stop": 0.5251}, 0.6049, 13.19),
    ({"current_stop": None, "initial_stop": 92.0}, 100.0, 8.0),
    ({"current_stop": None, "initial_stop": None}, 100.0, None),
])
def test_stop_distance_pct_is_the_native_figure(row, price, expected):
    """ST-06 (BLG-SPEC-232, v9.22): from unrounded native prices, to 2 dp."""
    assert _stop_distance_pct(price, **row) == expected


@pytest.mark.parametrize("entry_fx_rate", [1.05, 1.25, 1.60])
def test_stop_distance_pct_equals_get_portfolios_whatever_the_entry_fx(entry_fx_rate):
    from tests.test_portfolio_price_integrity import _summary, _us_position

    fields = {"fx_rate": entry_fx_rate, "current_stop": 92.37}
    portfolio_row = _summary([_us_position(**fields)], live_price=101.13)["positions"][0]
    assert _stop_distance_pct(101.13, **fields) == portfolio_row["stop_distance_pct"] == 8.66


def test_stop_distance_pct_is_null_while_a_split_is_pending(monkeypatch):
    monkeypatch.setattr(position_service, "is_split_pending", lambda pos: True)
    monkeypatch.setattr(position_service, "split_preview", lambda pos, fx: {"ratio_label": "2:1"})
    monkeypatch.setattr(position_service, "valuation_price", lambda pos, price: price)
    assert _stop_distance_pct(101.0) is None


def test_a_null_trailing_stop_shows_the_initial_stop():
    """A NULL current_stop used to raise, so no position was returned. Every stop
    field uses the fallback, so the page can mark the stop as reached."""
    row = _positions_row(_us_row(current_stop=None, initial_stop=90.0), 85.0)
    assert (row["stop_price_native"], row["current_trailing_stop_native"]) == (90.0, 90.0)
    assert row["current_trailing_stop"] == row["stop_price"] > row["current_price"]
