"""
Price and currency effect of a closed US trade — ST-18 (EPIC-02, v9.19, BLG-FEAT-102).

metrics_definitions.md §Price and Currency Effect (US Trades) v1.39.0:
    price effect  = round(shares × exit_price ÷ entry_fx_rate − (total_cost − entry_fees), 2)
    fees          = entry_fees + exit_fees
    fx effect     = pnl + fees − price effect   (owner ruling ESC-EXEC-20261211-01)

AC 1: for the worked example, price effect + FX effect − fees reconcile to the
stored GBP P&L. Rows are also built with the writers' own formulas
(add_position() entry cost, calculate_exit_proceeds(), exit_position()'s 2 dp
rounding) so the reconciliation is checked on real-shaped rows, not only on the
hand-typed example.
"""

import os
import random
import sys
from decimal import Decimal
from unittest.mock import patch

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from utils.fx_split import price_fx_split, trade_fees_gbp, us_split_totals  # noqa: E402
from utils.calculations import calculate_exit_proceeds, calculate_us_entry_fees  # noqa: E402

D = Decimal


def _worked_example(**overrides):
    """metrics_definitions.md §Price and Currency Effect, Worked Example."""
    row = {
        "market": "US", "shares": 10, "exit_price": 120.00, "entry_fx_rate": 1.25,
        "total_cost": 804.00, "gross_proceeds": 923.08, "entry_fees": 4.00,
        "exit_fees": 5.00, "net_proceeds": 918.08, "pnl": 114.08,
    }
    row.update(overrides)
    return row


def _reconciles(split, pnl):
    return D(str(split["price_effect_gbp"])) + D(str(split["fx_effect_gbp"])) - D(str(split["fees_gbp"])) \
        == D(str(pnl)).quantize(D("0.01"))


# ---------------------------------------------------------------------------
# Worked examples
# ---------------------------------------------------------------------------

def test_worked_example_reconciles_to_stored_pnl():
    split = price_fx_split(_worked_example())
    assert split == {"price_effect_gbp": 160.00, "fx_effect_gbp": -36.92, "fees_gbp": 9.00}
    assert _reconciles(split, 114.08)


def test_worked_example_currency_effect_equals_gross_minus_exit_value_at_entry_rate():
    # G − V = 923.08 − 960.00; the remainder agrees on this example to the penny.
    assert price_fx_split(_worked_example())["fx_effect_gbp"] == round(923.08 - 960.00, 2)


def test_price_fell_currency_rose():
    # £1 = $1.30 → $1.20, $100 → $95, 10 shares, no fees.
    row = {"market": "US", "shares": 10, "exit_price": 95.0, "entry_fx_rate": 1.30,
           "total_cost": 769.23, "entry_fees": 0, "exit_fees": 0, "pnl": 22.44}
    split = price_fx_split(row)
    assert split["price_effect_gbp"] == -38.46
    assert split["fx_effect_gbp"] == 60.90
    assert _reconciles(split, 22.44)


def test_same_rate_at_entry_and_exit_has_no_currency_effect():
    # 10 × $120 ÷ 1.25 = £960.00 gross; exit fees £5.00; pnl = 955.00 − 804.00.
    split = price_fx_split(_worked_example(gross_proceeds=960.00, net_proceeds=955.00, pnl=151.00))
    assert split == {"price_effect_gbp": 160.00, "fx_effect_gbp": 0.0, "fees_gbp": 9.00}


def test_unchanged_price_and_rate_is_zero_with_the_positions_full_precision_rate():
    # Review scenario: live rate 1.267893 on the position, 1.2679 on the trade row;
    # 400 shares at $125 in and out at the same rate, no fees.
    rate = 1.267893
    cost = round(400 * 125 / rate, 2)
    row = {"market": "US", "shares": 400, "exit_price": 125.0, "entry_fx_rate": 1.2679,
           "position_fx_rate": rate, "total_cost": cost, "entry_fees": 0, "exit_fees": 0,
           "gross_proceeds": cost, "pnl": 0.0}
    assert price_fx_split(row) == {"price_effect_gbp": 0.0, "fx_effect_gbp": 0.0, "fees_gbp": 0.0}
    # Without a linked position the 4 dp rate is used and the gap shows (still reconciles).
    unlinked = price_fx_split(dict(row, position_fx_rate=None))
    assert unlinked["price_effect_gbp"] == -0.21 and unlinked["fx_effect_gbp"] == 0.21


@pytest.mark.parametrize("bad", ["NaN", float("nan"), float("inf")])
@pytest.mark.parametrize("column", ["entry_fx_rate", "shares", "pnl", "position_fx_rate"])
def test_non_finite_input_is_not_available_or_ignored(bad, column):
    split = price_fx_split(_worked_example(**{column: bad}))
    if column == "position_fx_rate":
        assert split["price_effect_gbp"] == 160.00  # falls back to entry_fx_rate
    else:
        assert split is None


def test_database_decimal_columns_are_accepted():
    row = {k: (D(str(v)) if isinstance(v, float) else v) for k, v in _worked_example().items()}
    assert price_fx_split(row) == {"price_effect_gbp": 160.00, "fx_effect_gbp": -36.92, "fees_gbp": 9.00}


# ---------------------------------------------------------------------------
# Not available
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("rate", [None, 0, -1.25])
def test_missing_or_non_positive_entry_rate_is_not_available(rate):
    assert price_fx_split(_worked_example(entry_fx_rate=rate)) is None


@pytest.mark.parametrize("column", ["shares", "exit_price", "total_cost", "entry_fees", "exit_fees", "pnl"])
def test_missing_input_column_is_not_available(column):
    assert price_fx_split(_worked_example(**{column: None})) is None


def test_uk_trade_has_no_split():
    assert price_fx_split(_worked_example(market="UK", entry_fx_rate=1.0)) is None


def test_zero_fees_are_a_value_not_missing():
    split = price_fx_split(_worked_example(entry_fees=0, exit_fees=0, total_cost=800.00, pnl=123.08))
    assert split["fees_gbp"] == 0.0
    assert _reconciles(split, 123.08)


# ---------------------------------------------------------------------------
# Real-shaped rows: the writers' formulas and their 2 dp storage
# ---------------------------------------------------------------------------

def _r2(x):
    return float(D(str(x)).quantize(D("0.01")))


def _closed_us_row(shares, entry_price, entry_rate, exit_price, exit_rate, exit_shares=None, settings=None):
    """A trade_history row as add_position() then exit_position() would write it."""
    settings = settings or {"fx_fee_rate": 0.0015, "us_commission": 0.0}
    exit_shares = shares if exit_shares is None else exit_shares
    # add_position(): native cost + fees, converted at the entry rate; NUMERIC(12,2).
    gross_native = entry_price * shares
    fees_native = calculate_us_entry_fees(gross_native, settings)["total"]
    pos_total_cost = _r2((gross_native + fees_native) / entry_rate)
    pos_fees_paid = _r2(fees_native / entry_rate)
    # exit_position(): proceeds at the exit rate; proportional cost rounded to 2 dp.
    proceeds = calculate_exit_proceeds(exit_price, exit_shares, "US", exit_rate, settings)
    exit_total_cost = round(pos_total_cost / shares * exit_shares, 2)
    pnl = proceeds["net_proceeds_gbp"] - pos_total_cost / shares * exit_shares
    return {
        # positions.fx_rate is DECIMAL(10,6); trade_history.entry_fx_rate NUMERIC(10,4).
        "market": "US", "shares": exit_shares, "exit_price": exit_price,
        "position_fx_rate": entry_rate, "entry_fx_rate": round(entry_rate, 4),
        "total_cost": exit_total_cost, "entry_fees": round(pos_fees_paid / shares * exit_shares, 2),
        "gross_proceeds": _r2(proceeds["gross_proceeds_gbp"]), "exit_fees": _r2(proceeds["exit_fees_gbp"]),
        "pnl": _r2(pnl),
    }


def test_writer_shaped_rows_reconcile_to_the_penny():
    rng = random.Random(1819)
    for _ in range(2000):
        shares = rng.choice([1, 3, 7, 10, 25, 33.5, 120])
        row = _closed_us_row(
            shares=shares,
            entry_price=round(rng.uniform(5, 900), 2),
            entry_rate=round(rng.uniform(1.05, 1.45), 6),
            exit_price=round(rng.uniform(5, 900), 2),
            exit_rate=round(rng.uniform(1.05, 1.45), 4),
            exit_shares=rng.choice([shares, shares / 2]),
        )
        split = price_fx_split(row)
        assert _reconciles(split, row["pnl"]), row
        # The remainder stays within 3p of G − V (each stored column rounds on its own).
        g_minus_v = D(str(row["gross_proceeds"])) - D(row["shares"]) * D(str(row["exit_price"])) / D(str(row["position_fx_rate"]))
        assert abs(D(str(split["fx_effect_gbp"])) - g_minus_v) <= D("0.03") + D("0.005"), row


def test_partial_exits_are_split_per_row():
    first = _closed_us_row(10, 100.0, 1.25, 120.0, 1.30, exit_shares=4)
    second = _closed_us_row(10, 100.0, 1.25, 110.0, 1.20, exit_shares=6)
    totals = us_split_totals([first, second])
    assert totals["us_split_trade_count"] == 2
    assert D(str(totals["us_price_effect_gbp"])) + D(str(totals["us_fx_effect_gbp"])) - D(str(totals["us_fees_gbp"])) \
        == D(str(first["pnl"])) + D(str(second["pnl"]))


# ---------------------------------------------------------------------------
# Period totals
# ---------------------------------------------------------------------------

def test_totals_sum_available_rows_and_count_the_rest():
    rows = [
        _worked_example(),
        _worked_example(entry_fx_rate=None),
        {"market": "UK", "pnl": 50.0},
    ]
    assert us_split_totals(rows) == {
        "us_price_effect_gbp": 160.00, "us_fx_effect_gbp": -36.92, "us_fees_gbp": 9.00,
        "us_split_trade_count": 1, "us_split_excluded_count": 1,
    }


def test_totals_with_only_unavailable_us_rows_have_no_figures():
    assert us_split_totals([_worked_example(entry_fx_rate=None)]) == {
        "us_price_effect_gbp": None, "us_fx_effect_gbp": None, "us_fees_gbp": None,
        "us_split_trade_count": 0, "us_split_excluded_count": 1,
    }


def test_totals_with_no_us_rows():
    assert us_split_totals([{"market": "UK", "pnl": 1.0}])["us_split_trade_count"] == 0
    assert us_split_totals([])["us_split_excluded_count"] == 0


def test_totals_use_a_precomputed_split_when_given():
    # The analytics router precomputes from the raw row (its own dict coerces NULL pnl to 0).
    trade = {"market": "US", "pnl": 0, "fx_split": None}
    assert us_split_totals([trade])["us_split_excluded_count"] == 1


# ---------------------------------------------------------------------------
# Endpoints' services
# ---------------------------------------------------------------------------

def test_get_trades_rows_carry_the_split():
    import services.trade_service as trade_service
    us = dict(_worked_example(), id="t1", ticker="AAPL", entry_date="2026-11-01", exit_date="2026-11-20",
              entry_price=100.0, pnl_pct=14.19, holding_days=19, exit_reason="Target", tags=[])
    uk = dict(us, id="t2", ticker="LGEN.L", market="UK", entry_fx_rate=1.0)
    with (
        patch.object(trade_service, "get_portfolio", return_value={"id": "p"}),
        patch.object(trade_service, "get_trade_history_with_stops", return_value=[us, uk]),
        patch.object(trade_service, "get_rules_followed_evidence", return_value=None),
    ):
        trades = trade_service.get_trade_history_with_stats()["trades"]
    assert (trades[0]["price_effect_gbp"], trades[0]["fx_effect_gbp"]) == (160.00, -36.92)
    assert (trades[1]["price_effect_gbp"], trades[1]["fx_effect_gbp"]) == (None, None)
    assert trades[0]["fees_gbp"] == 9.00
    assert trades[1]["fees_gbp"] == 9.00  # UK trades have fees too


def test_trade_fees_gbp():
    assert trade_fees_gbp({"entry_fees": 11.95, "exit_fees": 0}) == 11.95
    assert trade_fees_gbp({"entry_fees": None, "exit_fees": 5.0}) is None


@pytest.mark.parametrize("min_trades", [1, 10])
def test_analytics_summary_carries_the_period_totals(min_trades):
    from services.analytics_service import AnalyticsService
    svc = AnalyticsService.__new__(AnalyticsService)
    from datetime import date, timedelta
    recent = (date.today() - timedelta(days=30)).isoformat()
    trade = {"ticker": "AAPL", "pnl": 114.08, "pnl_percent": 14.19, "exit_date": recent,
             "entry_date": "2020-01-01", "market": "US", "exit_reason": "Target", "holding_days": 19,
             "shares": 10, "entry_price": 100.0, "exit_price": 120.0,
             "fx_split": price_fx_split(_worked_example())}
    old = dict(trade, exit_date="2020-01-01", fx_split=None)
    summary = svc.calculate_metrics_from_data([trade, old], [], period="last_year", min_trades=min_trades)["summary"]
    assert summary["us_price_effect_gbp"] == 160.00
    assert summary["us_fx_effect_gbp"] == -36.92
    assert summary["us_fees_gbp"] == 9.00
    assert summary["us_split_trade_count"] == 1
    # The 2020 trade is outside last_year, the same filter as total_pnl.
    assert summary["us_split_excluded_count"] == 0
    assert summary["total_pnl"] == 114.08
