"""
GET /positions open_r (ST-02, BLG-FEAT-106, EPIC-01, v9.21): the row's native
prices before rounding, (price - entry) / (entry - initial stop).
metrics_definitions.md §Open R. src/lib/openR.test.js runs Trade History's R on
the same four priced cases, so a closed trade's R equals its last Open R.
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
