"""
ST-55 (EPIC-06, v9.21, BLG-QA-291): every value exit_position() writes and
returns, worked out by hand. The mutation run on exit_position() showed that the
other fast tests checked only a few of them: a wrong cash balance, cost share or
trade row field passed. The Postgres tests cover the transaction itself.
"""
import sys
from datetime import datetime
from contextlib import nullcontext
from pathlib import Path
from unittest.mock import MagicMock, patch

from decimal import Decimal

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))
sys.path.insert(0, str(Path(__file__).parent))

import services.position_service as ps  # noqa: E402
from utils.split_adjustments import adjust_position_for_splits  # noqa: E402

POSITION = {
    "id": "pos-1", "ticker": "Aapl", "market": "US", "status": "open", "shares": 10,
    "total_cost": 803.0, "fees_paid": 3.0, "entry_price": 80.0, "fx_rate": 1.25, "fill_price": 100.0,
    "user_fill_price": 100.02, "entry_date": "2026-10-01", "entry_note": "breakout", "tags": ["tech"],
    "atr": None, "active_atr_multiplier": None,
}
# 4 of 10 shares at $150.128, 1.25 USD per GBP, 1% FX fee and $2 commission:
# gross $600.512 = £480.4096; fees $2 + $6.01 (rounded to the cent) = $8.01 = £6.408; net £474.0016.
# Cost of 4 shares £321.20, so P&L £152.8016 = 47.57%.
SETTINGS = {"us_commission": 2.0, "fx_fee_rate": 0.01, "uk_commission": 5.0}
EXIT = dict(position_id="pos-1", exit_price=150.128, shares=4, exit_date="2026-11-10",
            exit_reason="Target", exit_fx_rate=1.25, exit_note="half off")


@pytest.fixture
def db(monkeypatch):
    m = MagicMock()
    # The balance is read again under the lock: 500 at the start, 700 by then.
    m.get_portfolio.side_effect = [{"id": "p-1", "cash": 500.0}, {"id": "p-1", "cash": 700.0}]
    m.get_settings.return_value = [SETTINGS]
    m.get_trade_plans_by_position.return_value = []
    m.exit_transaction.side_effect = lambda *a: nullcontext()
    for name in ("get_portfolio", "get_settings", "get_positions", "get_trade_plans_by_position",
                 "exit_transaction", "update_position", "update_portfolio_cash", "create_trade_history",
                 "find_recorded_exit", "ensure_trade_history_idempotency_key_column",
                 "ensure_planned_entry_price_column", "_close_linked_trade_plans"):
        monkeypatch.setattr(ps, name, getattr(m, name))
    m.get_positions.return_value = [dict(POSITION)]
    return m


def test_partial_us_exit_records_and_returns_every_value(db):
    result = ps.exit_position(**EXIT)
    assert result == {
        "ticker": "Aapl", "market": "US", "exit_price": 150.13, "shares": 4.0, "gross_proceeds": 480.41,
        "exit_fees": 6.41, "fee_breakdown": {"commission": 2.0, "stamp_duty": 0, "fx_fee": 6.01, "total": 8.01},
        "net_proceeds": 474.0, "realized_pnl": 152.8, "realized_pnl_pct": 47.57, "new_cash_balance": 1174.0,
        "exit_fx_rate": 1.25, "exit_date": "2026-11-10", "is_partial_exit": True, "remaining_shares": 6.0}

    portfolio_id, trade = db.create_trade_history.call_args.args
    assert portfolio_id == "p-1"
    expected = {
        "position_id": "pos-1", "ticker": "Aapl", "market": "US", "entry_date": "2026-10-01",
        "exit_date": "2026-11-10", "shares": 4.0, "entry_price": 100.0, "exit_price": 150.128,
        "total_cost": 321.2, "gross_proceeds": pytest.approx(480.4096), "net_proceeds": pytest.approx(474.0016),
        "entry_fees": 1.2, "exit_fees": pytest.approx(6.408), "pnl": pytest.approx(152.8016),
        "pnl_pct": pytest.approx(47.5721, abs=1e-4), "holding_days": 40, "exit_reason": "Target",
        "entry_fx_rate": 1.25, "exit_fx_rate": 1.25, "entry_note": "breakout", "exit_note": "half off",
        "tags": ["tech"], "fill_price": 100.02, "planned_entry_price": None}
    assert {k: trade[k] for k in expected} == expected

    db.update_position.assert_called_once_with("pos-1", {
        "shares": 6.0, "total_cost": pytest.approx(481.8), "fees_paid": pytest.approx(1.8)})
    db.update_portfolio_cash.assert_called_once_with("p-1", pytest.approx(1174.0016))
    db.exit_transaction.assert_called_once_with("p-1", "pos-1", {
        "shares": 10, "total_cost": 803.0, "fees_paid": 3.0, "split_confirmed": 0, "split_pending": 0}, None)
    db._close_linked_trade_plans.assert_not_called()


def test_a_price_and_a_rate_below_one_and_fractional_shares(db):
    result = ps.exit_position(**{**EXIT, "exit_price": 0.33333, "exit_fx_rate": 0.8, "shares": 3.33333})
    # 3.33333 x $0.33333 = $1.11110 = £1.38887.
    assert (result["exit_price"], result["gross_proceeds"], result["remaining_shares"]) == (0.33, 1.39, 6.6667)


def test_full_uk_exit_closes_the_position_at_one_to_one(db):
    db.get_positions.return_value = [{**POSITION, "ticker": "VOD", "market": "UK", "fx_rate": None, "fill_price": 1.0}]
    result = ps.exit_position("pos-1", exit_price=90.0, exit_date="2026-11-10", exit_reason="Stop Loss Hit")
    # 10 x £90 = £900, less £5 commission, against £803.
    assert (result["net_proceeds"], result["realized_pnl"], result["exit_fx_rate"], result["remaining_shares"]) == (
        895.0, 92.0, 1.0, 0)
    db.update_position.assert_called_once_with("pos-1", {
        "status": "closed", "exit_date": "2026-11-10", "exit_price": 90.0, "exit_reason": "Stop Loss Hit"})
    db._close_linked_trade_plans.assert_called_once_with("pos-1", "p-1")


def test_the_lock_compares_the_stored_units_after_a_confirmed_split(db):
    db.get_positions.return_value = [{
        **POSITION, "split_adjustments": [{"ratio": 2}],
        "split_original": {"shares": 5, "total_cost": 802.0, "fees_paid": 2.0}}]
    ps.exit_position(**EXIT)
    assert db.exit_transaction.call_args.args[2] == {
        "shares": 5, "total_cost": 802.0, "fees_paid": 2.0, "split_confirmed": 1, "split_pending": 0}


@pytest.mark.parametrize("plans, expected", [
    ([{"id": "plan-1", "status": "active", "planned_entry_price": Decimal("99.5")}], 99.5),
    # The plan traded, not a newer draft: the plan Plan vs Reality compares with.
    ([{"id": "plan-2", "status": "draft", "planned_entry_price": 120},
      {"id": "plan-1", "status": "active", "planned_entry_price": 99.5}], 99.5),
    ([{"id": "plan-1", "status": "active", "planned_entry_price": None}], None),
    ([], None),   # only a signal for the ticker
])
def test_the_planned_entry_is_the_linked_plans(db, plans, expected):
    """ST-54 (BLG-BE-212): never the signal's price at exit."""
    db.get_trade_plans_by_position.return_value = plans
    ps.exit_position(**EXIT)
    assert db.create_trade_history.call_args.args[1]["planned_entry_price"] == expected
    db.get_trade_plans_by_position.assert_called_once_with("pos-1", "p-1")
    db.ensure_planned_entry_price_column.assert_called_once_with()


@pytest.mark.parametrize("position, change, message", [
    ({}, {"position_id": "other"}, "Position not found"),
    ({"status": "closed"}, {}, "Position already closed"),
    ({}, {"exit_price": 0}, "Exit price must be greater than 0"),
    ({}, {"exit_price": -1}, "Exit price must be greater than 0"),
    ({}, {"shares": -1}, "Shares to exit must be greater than 0"),
    ({"shares": 0}, {"shares": None}, "Shares to exit must be greater than 0"),
    ({}, {"shares": 11}, "Insufficient shares. Position has 10.0 shares, exit requested 11.0"),
    ({}, {"exit_fx_rate": None}, "FX rate is required for US stock exits."),
    ({}, {"exit_fx_rate": -1}, "FX rate is required for US stock exits."),
])
def test_a_refused_exit_writes_nothing(db, position, change, message):
    db.get_positions.return_value = [{**POSITION, **position}]
    with pytest.raises(ValueError) as error:
        ps.exit_position(**{**EXIT, **change})
    assert str(error.value).startswith(message)
    db.exit_transaction.assert_not_called()
    db.create_trade_history.assert_not_called()
    db.update_portfolio_cash.assert_not_called()


def test_no_portfolio(db):
    db.get_portfolio.side_effect = [None]
    with pytest.raises(ValueError, match="^Portfolio not found$"):
        ps.exit_position(**EXIT)


class TestIdempotencyKey:
    TRADE = {"market": "US", "shares": 4, "exit_price": 150.128, "exit_date": "2026-11-10", "exit_fx_rate": 1.25,
             "exit_reason": "Target", "exit_note": "half off"}

    def test_a_first_request_stores_its_key(self, db):
        db.find_recorded_exit.return_value = None
        ps.exit_position(**EXIT, idempotency_key="key-1")
        db.find_recorded_exit.assert_called_once_with("p-1", "pos-1", "key-1")
        db.ensure_trade_history_idempotency_key_column.assert_called_once_with()
        assert db.create_trade_history.call_args.args[1]["idempotency_key"] == "key-1"
        assert db.exit_transaction.call_args.args[3] == "key-1"

    @pytest.mark.parametrize("found_under_the_lock", [False, True])
    def test_a_repeat_returns_the_first_result_and_a_different_exit_is_refused(self, db, found_under_the_lock):
        recorded = ps.ExitAlreadyRecorded(self.TRADE, 1174.0, "open", 6)
        if found_under_the_lock:
            db.find_recorded_exit.return_value = None
            db.exit_transaction.side_effect = recorded
        else:
            db.find_recorded_exit.return_value = recorded
        with patch.object(ps, "_replayed_exit_result", return_value={"already_recorded": True}) as replayed:
            assert ps.exit_position(**EXIT, idempotency_key="key-1") == {"already_recorded": True}
        assert replayed.call_args.args[:2] == (recorded, SETTINGS)
        db.get_portfolio.side_effect = [{"id": "p-1", "cash": 500.0}]
        with pytest.raises(ValueError) as error:
            ps.exit_position(**{**EXIT, "shares": 5}, idempotency_key="key-1")
        assert str(error.value) == ps.EXIT_KEY_REUSED_ERROR
        db.create_trade_history.assert_not_called()


@pytest.mark.parametrize("written, planned", [
    (datetime(2026, 9, 30, 9, 0), "200"),    # before the split: pre-split price
    (datetime(2026, 10, 20, 9, 0), "100"),   # on the day it took effect, or later
    (datetime(2026, 10, 25, 9, 0), "100"),
])
def test_the_planned_entry_is_in_the_entry_prices_units_after_a_split(db, written, planned, monkeypatch):
    """ST-54: in different units, an on-plan entry would read as -50% or +100%."""
    monkeypatch.setattr("services.trade_r_basis.get_trade_plan_price_edit_dates", lambda plan_id: {})
    stored = {**POSITION, "entry_price": 200.0, "fill_price": 200.0, "user_fill_price": 200.0, "shares": 5}
    split = {"ratio": 2, "effective_date": "2026-10-20", "confirmed_at": "2026-10-21",
             "shares_before": 5, "shares_after": 10}
    db.get_positions.return_value = [adjust_position_for_splits(stored, [split])]
    db.get_trade_plans_by_position.return_value = [
        {"id": "plan-1", "status": "active", "planned_entry_price": Decimal(planned), "created_at": written}]
    ps.exit_position(**EXIT)
    trade = db.create_trade_history.call_args.args[1]
    assert (trade["entry_price"], trade["planned_entry_price"]) == (100.0, 100.0)
