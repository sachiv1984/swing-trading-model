"""
ST-07: Fee Drag Backend Unit Tests — trade_service.get_trade_history_with_stats()

Covers SC-FEE-05 and SC-FEE-06 from docs/testing/fee-drag-scenarios.md v1.0.

SC-FEE-05: fee_drag_pct formula: exit_fees / gross_proceeds * 100 (or None when inputs invalid)
SC-FEE-06: avg_fee_drag_pct aggregation (mean of non-null values, or None)

All DB calls are stubbed at import time — no live database required.
Database stub registered by tests/conftest.py (BLG-QA-20).
"""

import sys
import unittest
from unittest.mock import MagicMock, patch

import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

# Database stub is registered by tests/conftest.py (BLG-QA-20).

# ST-46 (BLG-QA-209, EPIC-06, v9.12): no utils.* stubs. This file used to
# install module-level stubs for utils.pricing/calculations/formatting that
# stayed in sys.modules for the rest of the session. They were guarded
# ("if not in sys.modules"), so in the default order the real modules were
# usually already loaded and the stubs never went in. The tests patch only
# the two database reads below, and the real decimal_to_float passes floats
# through. Tests patch the imported module object (patch.object).
import services.trade_service as trade_service  # noqa: E402
get_trade_history_with_stats = trade_service.get_trade_history_with_stats

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

PORTFOLIO = {"id": "port-1"}


def _make_trade(**kwargs):
    """Return a minimal raw trade dict. Keyword args override defaults."""
    base = {
        "id": "t1",
        "ticker": "LGEN",
        "market": "UK",
        "entry_date": "2026-03-01",
        "exit_date": "2026-03-15",
        "shares": 100,
        "entry_price": 200.00,
        "exit_price": 220.00,
        "pnl": 1990.05,
        "pnl_pct": 9.95,
        "holding_days": 14,
        "exit_reason": "Target Reached",
        "entry_note": None,
        "exit_note": None,
        "tags": [],
        "fill_price": None,
        "exit_fees": None,
        "gross_proceeds": None,
    }
    base.update(kwargs)
    return base


# ---------------------------------------------------------------------------
# SC-FEE-05 — fee_drag_pct formula correctness
# ---------------------------------------------------------------------------

class TestFeeDragFormula(unittest.TestCase):
    """SC-FEE-05: fee_drag_pct = round(exit_fees / gross_proceeds * 100, 2)"""

    def _get_fee_drag(self, exit_fees, gross_proceeds):
        """Call get_trade_history_with_stats with one trade and return its fee_drag_pct."""
        trade = _make_trade(exit_fees=exit_fees, gross_proceeds=gross_proceeds)
        with (
            patch.object(trade_service, 'get_portfolio', return_value=PORTFOLIO),
            patch.object(trade_service, 'get_trade_history_with_stops', return_value=[trade]),
        ):
            result = get_trade_history_with_stats()
        return result["trades"][0]["fee_drag_pct"]

    def test_standard_case(self):
        """exit_fees=9.95, gross_proceeds=2200.00 → fee_drag_pct = 0.45"""
        val = self._get_fee_drag(exit_fees=9.95, gross_proceeds=2200.00)
        self.assertEqual(val, 0.45)

    def test_zero_exit_fees(self):
        """exit_fees=0, gross_proceeds=1000 → fee_drag_pct = 0.0"""
        val = self._get_fee_drag(exit_fees=0, gross_proceeds=1000.00)
        self.assertEqual(val, 0.0)

    def test_exit_fees_none(self):
        """exit_fees=None → fee_drag_pct = None"""
        val = self._get_fee_drag(exit_fees=None, gross_proceeds=1000.00)
        self.assertIsNone(val)

    def test_gross_proceeds_none(self):
        """gross_proceeds=None → fee_drag_pct = None"""
        val = self._get_fee_drag(exit_fees=9.95, gross_proceeds=None)
        self.assertIsNone(val)

    def test_gross_proceeds_zero(self):
        """gross_proceeds=0 → fee_drag_pct = None (division guard)"""
        val = self._get_fee_drag(exit_fees=9.95, gross_proceeds=0)
        self.assertIsNone(val)

    def test_both_none(self):
        """Both None → fee_drag_pct = None"""
        val = self._get_fee_drag(exit_fees=None, gross_proceeds=None)
        self.assertIsNone(val)

    def test_rounding_to_2dp(self):
        """Result is rounded to exactly 2 decimal places."""
        # exit_fees=1.00, gross_proceeds=300.00 → 0.3333... → rounds to 0.33
        val = self._get_fee_drag(exit_fees=1.00, gross_proceeds=300.00)
        self.assertEqual(val, round(val, 2))
        self.assertAlmostEqual(val, 0.33, places=2)

    def test_return_type_float_when_calculable(self):
        """fee_drag_pct is float (not Decimal/str) when calculable."""
        val = self._get_fee_drag(exit_fees=9.95, gross_proceeds=2200.00)
        self.assertIsInstance(val, float)

    def test_return_type_none_when_not_calculable(self):
        """fee_drag_pct is exactly None when inputs are missing."""
        val = self._get_fee_drag(exit_fees=None, gross_proceeds=None)
        self.assertIsNone(val)


# ---------------------------------------------------------------------------
# SC-FEE-06 — avg_fee_drag_pct aggregation
# ---------------------------------------------------------------------------

class TestAvgFeeDragAggregation(unittest.TestCase):
    """SC-FEE-06: avg_fee_drag_pct = round(mean of non-null fee_drag_pct values, 2)"""

    def _run(self, trades_raw):
        with (
            patch.object(trade_service, 'get_portfolio', return_value=PORTFOLIO),
            patch.object(trade_service, 'get_trade_history_with_stops', return_value=trades_raw),
        ):
            return get_trade_history_with_stats()

    def test_two_trades_with_fee_drag(self):
        """avg of 0.45 and 0.25 = 0.35"""
        trades = [
            _make_trade(id="t1", ticker="LGEN", exit_fees=9.95, gross_proceeds=2200.00),
            _make_trade(id="t2", ticker="VOD",  exit_fees=4.25, gross_proceeds=1700.00),
        ]
        result = self._run(trades)
        # 9.95/2200*100 = 0.45; 4.25/1700*100 = 0.25; avg = 0.35
        self.assertEqual(result["avg_fee_drag_pct"], 0.35)

    def test_all_null_fee_drag(self):
        """All trades have null fee_drag_pct → avg_fee_drag_pct = None"""
        trades = [
            _make_trade(id="t1", exit_fees=None, gross_proceeds=None),
            _make_trade(id="t2", exit_fees=None, gross_proceeds=None),
        ]
        result = self._run(trades)
        self.assertIsNone(result["avg_fee_drag_pct"])

    def test_empty_trade_list(self):
        """No trades at all → avg_fee_drag_pct = None"""
        with (
            patch.object(trade_service, 'get_portfolio', return_value=PORTFOLIO),
            patch.object(trade_service, 'get_trade_history_with_stops', return_value=[]),
        ):
            result = get_trade_history_with_stats()
        self.assertIsNone(result["avg_fee_drag_pct"])

    def test_mixed_null_and_non_null(self):
        """Only non-null values contribute to the average."""
        trades = [
            _make_trade(id="t1", ticker="LGEN", exit_fees=9.95, gross_proceeds=2200.00),  # 0.45
            _make_trade(id="t2", ticker="BARC", exit_fees=None, gross_proceeds=None),      # null
        ]
        result = self._run(trades)
        # avg is 0.45 only (BARC excluded)
        self.assertEqual(result["avg_fee_drag_pct"], 0.45)

    def test_single_trade_non_null(self):
        """Single trade with valid fee drag → avg equals that trade's value."""
        trades = [_make_trade(exit_fees=9.95, gross_proceeds=2200.00)]
        result = self._run(trades)
        self.assertEqual(result["avg_fee_drag_pct"], 0.45)

    def test_avg_rounded_to_2dp(self):
        """avg_fee_drag_pct is rounded to 2 decimal places."""
        trades = [
            _make_trade(id="t1", exit_fees=1.00, gross_proceeds=300.00),   # 0.3333...
            _make_trade(id="t2", exit_fees=2.00, gross_proceeds=300.00),   # 0.6666...
        ]
        result = self._run(trades)
        val = result["avg_fee_drag_pct"]
        self.assertIsNotNone(val)
        self.assertEqual(round(val, 2), val)

    def test_avg_field_always_present_in_result(self):
        """avg_fee_drag_pct key is always present in the return dict."""
        trades = [_make_trade(exit_fees=9.95, gross_proceeds=2200.00)]
        result = self._run(trades)
        self.assertIn("avg_fee_drag_pct", result)

    def test_avg_field_present_when_null(self):
        """avg_fee_drag_pct key present (value None) even when no fee data."""
        trades = [_make_trade(exit_fees=None, gross_proceeds=None)]
        result = self._run(trades)
        self.assertIn("avg_fee_drag_pct", result)
        self.assertIsNone(result["avg_fee_drag_pct"])


# ---------------------------------------------------------------------------
# BLG-BE-242 (v9.19 EPIC-02 PR #2361 follow-up): trade_history.pnl and pnl_pct
# are nullable (data_model.md). A row with no P&L must not break GET /trades.
# ---------------------------------------------------------------------------

class TestNullPnl(unittest.TestCase):
    """A null pnl is returned as null, adds nothing to total_pnl and is not a win
    (metrics_definitions.md §Win Rate: wins / every closed trade)."""

    def _run(self, trades_raw):
        with (
            patch.object(trade_service, 'get_portfolio', return_value=PORTFOLIO),
            patch.object(trade_service, 'get_trade_history_with_stops', return_value=trades_raw),
        ):
            return get_trade_history_with_stats()

    def _null_row(self, **kwargs):
        # Costs and a stop are present, so net R would be computed if pnl were known.
        row = dict(id="t-null", pnl=None, pnl_pct=None, commission_gbp=5.0,
                   spread_cost_gbp=2.0, stop_price_at_entry=190.0)
        row.update(kwargs)
        return _make_trade(**row)

    def test_worked_example(self):
        # pnl 100, -40, null -> total 60.00, win rate 1 win of 3 trades = 33.3.
        result = self._run([
            _make_trade(id="t-win", pnl=100.0, pnl_pct=5.0),
            _make_trade(id="t-loss", pnl=-40.0, pnl_pct=-2.0),
            self._null_row(),
        ])
        self.assertEqual(result["total_trades"], 3)
        self.assertEqual(result["total_pnl"], 60.0)
        self.assertEqual(result["win_rate"], 33.3)

    def test_null_row_fields_are_null(self):
        row = self._run([self._null_row()])["trades"][0]
        self.assertIsNone(row["pnl"])
        self.assertIsNone(row["pnl_pct"])
        self.assertIsNone(row["pnl_percent"])
        self.assertIsNone(row["net_r_multiple"])

    def test_all_null_matches_empty_stats(self):
        result = self._run([self._null_row(), self._null_row(id="t-null-2")])
        self.assertEqual(result["total_trades"], 2)
        self.assertEqual(result["total_pnl"], 0)
        self.assertEqual(result["win_rate"], 0)

    def test_known_pnl_unchanged(self):
        row = self._run([_make_trade(pnl=1990.054, pnl_pct=9.951)])["trades"][0]
        self.assertEqual(row["pnl"], 1990.05)
        self.assertEqual(row["pnl_pct"], 9.95)
        self.assertEqual(row["pnl_percent"], 9.95)

    def test_us_null_pnl_has_no_split(self):
        row = self._run([self._null_row(market="US", entry_fx_rate=1.25, total_cost=16000.0,
                                        entry_fees=5.0, exit_fees=5.0)])["trades"][0]
        self.assertIsNone(row["price_effect_gbp"])
        self.assertIsNone(row["fx_effect_gbp"])


# ---------------------------------------------------------------------------

if __name__ == '__main__':
    unittest.main()
