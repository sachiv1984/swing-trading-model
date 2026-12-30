"""ST-39 (BLG-BE-255, v9.22): the nightly job stores P&L with every price it writes,
the same figures GET /positions shows at that price."""
import importlib.util
from datetime import date, timedelta
from pathlib import Path
from unittest.mock import patch

import pytest

import services.position_service as position_service

_spec = importlib.util.spec_from_file_location(
    "_real_calculations_st39", Path(__file__).parent.parent / "backend" / "utils" / "calculations.py"
)
real_calcs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(real_calcs)

FX = 1.25


def _position(market, days_held):
    us = market == "US"
    return {
        "id": "pos-1", "ticker": "AAPL" if us else "VOD.L", "market": market,
        "entry_date": date.today() - timedelta(days=days_held),
        # US: filled at $100, stored entry_price in GBP.
        "entry_price": 80.0 if us else 100.0, "fill_price": 100.0 if us else None,
        "fx_rate": 1.25 if us else 1.0, "shares": 10.0, "total_cost": 1000.0,
        "current_stop": 80.0, "initial_stop": 75.0, "atr": 5.0, "atr_source": "fetched",
        "current_price": 100.0, "pnl": 0, "pnl_pct": 0, "status": "open", "tags": [],
        "position_state": None, "state_history": [], "state_entered_at": None,
    }


@pytest.fixture
def service():
    fakes = {
        "get_portfolio": {"id": "portfolio-1", "cash": 0},
        "get_live_fx_rate": FX, "calculate_atr": 5.0,
        "get_sector_and_industry": (None, None), "stop_move_columns_ready": False,
    }
    patches = [patch.object(position_service, name, return_value=value) for name, value in fakes.items()]
    patches += [patch.object(position_service, name, getattr(real_calcs, name))
                for name in ("calculate_position_pnl", "calculate_trailing_stop", "calculate_holding_days")]
    for p in patches:
        p.start()
    yield position_service
    for p in patches:
        p.stop()


@pytest.mark.parametrize("days_held", [3, 30], ids=["in grace", "after grace"])
@pytest.mark.parametrize("market, pnl_gbp", [("UK", 200.0), ("US", 160.0)])  # $200 / 1.25
@pytest.mark.parametrize("price, sign", [(120.0, 1), (80.0, -1)])
def test_stored_pnl_matches_the_stored_price_and_the_positions_page(
        service, market, pnl_gbp, days_held, price, sign):
    position = _position(market, days_held)
    with patch.object(service, "get_positions", return_value=[position]), \
         patch.object(service, "get_current_price", return_value=price), \
         patch.object(service, "update_position") as update:
        service.run_nightly_trailing_stop_update()
        stored = update.call_args.args[1]
        page = service.get_positions_with_prices()[0]

    assert stored["current_price"] == price
    assert stored["pnl"] == pytest.approx(sign * pnl_gbp)
    assert stored["pnl_pct"] == pytest.approx(sign * 20.0)
    assert (stored["pnl"], stored["pnl_pct"]) == (page["pnl"], page["pnl_percent"])


def test_no_price_writes_no_pnl(service):
    with patch.object(service, "get_positions", return_value=[_position("US", 30)]), \
         patch.object(service, "get_current_price", return_value=None), \
         patch.object(service, "update_position") as update:
        service.run_nightly_trailing_stop_update()
    update.assert_not_called()
