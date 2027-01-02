"""
ST-55 (BLG-BE-262), ST-57 (BLG-BE-230) and ST-58 (BLG-BE-232), EPIC-04, v9.23: a plan's
prices in the same units as a position whose stock split (strategy_rules.md §9.1), and
the split read path's internal keys and lifecycle reason.
"""
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

import main  # noqa: E402
import services.position_lifecycle_service as lifecycle  # noqa: E402
import services.position_service as position_service  # noqa: E402
import services.trade_r_basis as basis  # noqa: E402
from services.debrief_service import derive_trade_figures  # noqa: E402
from services.plan_vs_reality_service import compute_plan_vs_reality  # noqa: E402
from tests.test_grace_alert_calendar_days import _alerts, _row  # noqa: E402
from utils.split_adjustments import adjust_position_for_splits  # noqa: E402

PLAN = {"id": "plan", "status": "closed", "created_at": datetime(2026, 9, 1, 9, 0), "r_target": 2.0,
        "planned_entry_price": 100.0, "planned_stop_price": 90.0}
STORED = {"id": "p", "status": "closed", "initial_stop": 80.0, "current_stop": 60.0, "shares": 10}


def _split(day="2026-09-15", ratio=2.0):
    return {"ratio": ratio, "effective_date": day, "confirmed_at": "2026-09-16", "shares_before": None, "shares_after": None}


def _trade(units=1.0, **change):
    """Bought at 100, sold at 130, in units `units` times smaller."""
    return {"entry_price": 100.0 / units, "exit_price": 130.0 / units, "planned_entry_price": 100.0 / units,
            "exit_reason": "Manual Exit", "exit_date": "2026-09-30", "holding_days": 20, "market": "US", **change}


def _figures(trade, splits, edits=None, plan=PLAN, **position):
    stored = {**STORED, "current_stop": 60.0 if splits else 120.0, **position}
    with patch.object(basis, "get_trade_plan_price_edit_dates", return_value=edits or {}):
        adjusted = adjust_position_for_splits(stored, splits)
        plan_out, position_out = basis.in_trade_units(trade, plan, adjusted)
        return derive_trade_figures(trade, plan_out, position_out), compute_plan_vs_reality(trade, adjusted, plan)


def test_a_split_trade_reads_the_same_as_one_with_no_split():
    plain, plain_panel = _figures(_trade(), [])
    split, split_panel = _figures(_trade(2), [_split()])
    assert plain["entry_slippage_pct"] == split["entry_slippage_pct"] == 0
    assert plain["r_achieved"] == split["r_achieved"] == plain_panel["r_achieved"] == split_panel["r_achieved"] == 3.0
    assert split["r_basis"] == split_panel["r_basis"] == "planned_stop"
    assert split_panel["stop_discipline"] == plain_panel["stop_discipline"]
    assert split_panel["r_stop"] == 45.0


def test_a_plan_written_or_repriced_after_the_split_is_not_divided():
    after = {**PLAN, "created_at": datetime(2026, 9, 20), "planned_entry_price": 50.0, "planned_stop_price": 45.0}
    figures, _ = _figures(_trade(2), [_split()], plan=after)
    assert (figures["entry_slippage_pct"], figures["r_achieved"]) == (0, 3.0)
    # Only the stop was edited after the split: the entry is still as first written.
    edited = {**PLAN, "planned_stop_price": 45.0}
    when = {"planned_stop_price": datetime(2026, 9, 20, tzinfo=timezone.utc)}
    figures, panel = _figures(_trade(2), [_split()], edits=when, plan=edited)
    assert (figures["entry_slippage_pct"], figures["r_achieved"], panel["r_achieved"]) == (0, 3.0, 3.0)


def test_a_partial_exit_before_the_split_keeps_its_own_units():
    trade = _trade(exit_date="2026-09-10")
    figures, panel = _figures(trade, [_split()])
    assert (figures["entry_slippage_pct"], figures["r_achieved"], panel["r_achieved"]) == (0, 3.0, 3.0)
    figures, panel = _figures(trade, [_split()], plan={**PLAN, "r_target": None})
    assert figures["initial_stop"] == 80.0 and figures["r_achieved"] == panel["r_achieved"] == 1.5


def test_an_exit_entered_after_a_split_was_confirmed_is_in_the_new_units():
    """Sold before the split, entered after it: exit_position() records the divided entry."""
    trade = _trade(2, exit_date="2026-09-10", created_at=datetime(2026, 9, 18, 9, 0))
    figures, panel = _figures(trade, [_split()])
    assert (figures["entry_slippage_pct"], figures["r_achieved"], panel["r_achieved"]) == (0, 3.0, 3.0)
    assert figures["initial_stop"] == 40.0


def test_a_partial_exit_before_the_split_with_a_plan_repriced_after_it():
    trade = _trade(exit_date="2026-09-10", created_at=datetime(2026, 9, 10, 15, 0))
    when = {"planned_stop_price": datetime(2026, 9, 20, tzinfo=timezone.utc)}
    figures, panel = _figures(trade, [_split()], edits=when, plan={**PLAN, "planned_stop_price": 45.0})
    assert (figures["entry_slippage_pct"], figures["r_achieved"], panel["r_achieved"]) == (0, 3.0, 3.0)


def test_converted_prices_are_rounded():
    _, panel = _figures(_trade(3), [_split(ratio=3.0)], plan={**PLAN, "planned_stop_price": 92.5})
    assert panel["r_stop"] == 30.8333


def test_no_split_reads_no_edit_log():
    with patch.object(basis, "get_trade_plan_price_edit_dates") as edits:
        position = adjust_position_for_splits(STORED, [])
        assert basis.in_trade_units(_trade(), PLAN, position) == (PLAN, position)
        assert basis.in_trade_units(_trade(), None, None) == (None, None)
    edits.assert_not_called()


@pytest.mark.parametrize("splits, expected", [([], 90.0), ([_split(day=str(date.today()))], 45.0)])
def test_grace_alert_stop_level(splits, expected):
    row = {**_row("SNDK", 9, datetime.now(timezone.utc)), "trade_plan_id": "plan",
           "planned_stop_price": 90.0, "plan_created_at": datetime.now(timezone.utc) - timedelta(days=12)}
    with patch.object(basis, "get_trade_plan_price_edit_dates", return_value={}):
        alert = _alerts([adjust_position_for_splits(row, splits)])["SNDK"]
    assert alert["trade_plan_summary"]["stop_level"] == expected


def test_tag_search_has_no_internal_split_keys():
    row = adjust_position_for_splits({**STORED, "tags": ["x"]}, [_split()])
    assert "split_original" in row and "split_factors" in row
    with patch.object(main, "get_portfolio_id", return_value="pf"), \
         patch.object(main, "filter_by_tags", position_service.filter_by_tags), \
         patch.object(position_service, "search_positions_by_tags", return_value=[row]):
        found = main.search_positions_by_tags_endpoint("x")["data"][0]
    assert found["initial_stop"] == 40.0
    assert not [k for k in found if k.startswith("split_")]


@pytest.mark.parametrize("stored, reason", [("UNKNOWN", "missing_data"), (None, "missing_data"), ("PROFITABLE", None)])
def test_lifecycle_reason_while_a_split_is_pending(stored, reason):
    fields = lifecycle.get_lifecycle_fields_for_position(
        {"id": "p", "position_state": stored, "split_pending": {"ratio": 2.0}})
    assert fields["position_state"] == (stored or "UNKNOWN")
    assert fields["lifecycle_reason"] == reason
