"""
ST-55 (EPIC-06, v9.21, BLG-QA-291): assertions the mutation run on the P&L, FX
and exit-fee functions showed were missing. Each case kills at least one mutant
that every other test let through; see
docs/testing/mutation_testing_pilot_sizing_and_stop_ratchet.md.
"""
import sys
from datetime import datetime, timezone
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

import utils.pricing as pricing  # noqa: E402
from services.trade_service import _compute_net_r  # noqa: E402
from utils.calculations import (  # noqa: E402
    calculate_exit_proceeds, calculate_portfolio_pnl, calculate_position_pnl,
    calculate_realized_pnl, calculate_uk_exit_fees, calculate_us_exit_fees,
)
from utils.fx_split import price_fx_split, us_split_totals  # noqa: E402


class TestOpenPositionPnl:
    @pytest.mark.parametrize("market, fx, gbp", [("UK", 1.25, 100.0), ("US", 1.25, 80.0)])
    def test_native_gbp_and_percent(self, market, fx, gbp):
        assert calculate_position_pnl(50.0, 60.0, 10, market, fx) == pytest.approx((100.0, gbp, 20.0))

    def test_a_price_under_one_pound_still_has_a_percentage(self):
        assert calculate_position_pnl(0.5, 0.6, 100, "UK", 1.0) == pytest.approx((10.0, 10.0, 20.0))

    def test_zero_entry_price_gives_zero_percent(self):
        assert calculate_position_pnl(0.0, 5.0, 2, "UK", 1.0) == (10.0, 10.0, 0)


class TestRealisedPnl:
    def test_full_exit(self):
        assert calculate_realized_pnl(1100.0, 1000.0, 10, 10) == pytest.approx((100.0, 10.0))

    def test_partial_exit_uses_its_share_of_the_cost(self):
        assert calculate_realized_pnl(550.0, 1000.0, 5, 10) == pytest.approx((50.0, 10.0))

    def test_a_cost_under_one_pound_still_has_a_percentage(self):
        assert calculate_realized_pnl(0.6, 0.5, 1, 1) == pytest.approx((0.1, 20.0))

    def test_zero_cost_gives_zero_percent(self):
        assert calculate_realized_pnl(5.0, 0.0, 1, 1) == (5.0, 0)

    def test_portfolio_pnl_nets_off_cash_flows(self):
        assert calculate_portfolio_pnl(5500.0, 5000.0, 200.0) == 700.0


class TestExitFees:
    def test_uk_setting_and_default(self):
        assert calculate_uk_exit_fees(1000.0, {"uk_commission": 5.0}) == {
            "commission": 5.0, "stamp_duty": 0, "fx_fee": 0, "total": 5.0}
        assert calculate_uk_exit_fees(1000.0, {})["total"] == 9.95

    def test_us_settings_and_defaults(self):
        assert calculate_us_exit_fees(1000.0, {"us_commission": 2.0, "fx_fee_rate": 0.01}) == {
            "commission": 2.0, "stamp_duty": 0, "fx_fee": 10.0, "total": 12.0}
        assert calculate_us_exit_fees(1000.0, {}) == {
            "commission": 0.0, "stamp_duty": 0, "fx_fee": 1.5, "total": 1.5}

    def test_us_proceeds_in_both_currencies(self):
        out = calculate_exit_proceeds(100.0, 10, "US", 1.25, {"us_commission": 2.0, "fx_fee_rate": 0.01})
        assert {k: v for k, v in out.items() if k != "fee_breakdown"} == pytest.approx({
            "gross_proceeds_native": 1000.0, "gross_proceeds_gbp": 800.0,
            "exit_fees_native": 12.0, "exit_fees_gbp": 9.6,
            "net_proceeds_native": 988.0, "net_proceeds_gbp": 790.4})


class TestNetR:
    ARGS = dict(pnl=100.0, commission_gbp=4.0, spread_cost_gbp=6.0, entry_price=20.0,
                stop_price_at_entry=18.0, shares=10, market="UK", entry_fx_rate=None)

    @pytest.mark.parametrize("change, expected", [
        ({}, 4.5),                                              # (100 - 10) / 20
        ({"commission_gbp": None}, 4.7),
        ({"spread_cost_gbp": None}, 4.8),
        ({"commission_gbp": 0.5, "spread_cost_gbp": 0.5}, 4.95),  # costs of exactly 1.00
        ({"market": "US", "entry_fx_rate": 1.25}, 5.625),       # risk 20 USD = 16 GBP
        ({"market": "US", "entry_fx_rate": 0.8}, 3.6),
        ({"entry_price": 1.0, "stop_price_at_entry": 0.95}, 180.0),  # stop and risk below 1.00
        ({"shares": 7}, 6.429),                                 # 3 dp
    ])
    def test_value(self, change, expected):
        assert _compute_net_r(**{**self.ARGS, **change}) == expected

    @pytest.mark.parametrize("change", [
        {"commission_gbp": None, "spread_cost_gbp": None},
        {"stop_price_at_entry": None},
        {"stop_price_at_entry": 0},
        {"stop_price_at_entry": 20.0},
        {"shares": 0},
    ])
    def test_not_available(self, change):
        assert _compute_net_r(**{**self.ARGS, **change}) is None


def _chart(meta=None, closes=None):
    result = {}
    if meta is not None:
        result["meta"] = meta
    if closes is not None:
        result["indicators"] = {"quote": [{"close": closes}]}
    return {"chart": {"result": [result]}}


class TestParseFxRate:
    @pytest.mark.parametrize("payload, expected", [
        (_chart({"regularMarketPrice": 1.31}, [1.2]), 1.31),
        (_chart({"regularMarketPrice": 0.98}, [1.2]), 0.98),
        (_chart({"regularMarketPrice": 0}, [1.25, 1.27, None]), 1.27),   # latest close that has a value
        (_chart({}, [1.25, 1.27]), 1.27),
        (_chart(None, [0.97]), 0.97),
        (_chart(None, [None]), None),
        (_chart(None, [1.2, 0]), None),
        (_chart(None, []), None),
        (_chart({}), None),
        ({"chart": {"result": [{"indicators": {}}]}}, None),
        ({"chart": {"result": [{"indicators": {"quote": []}}]}}, None),
        ({"chart": {"result": [{"indicators": {"quote": [{}]}}]}}, None),
        ({"chart": {"result": []}}, None),
        ({"chart": {}}, None),
        ({}, None),
    ])
    def test_every_shape_yahoo_can_send(self, payload, expected):
        assert pricing._parse_fx_rate(payload) == expected


class TestLiveFxCache:
    @pytest.fixture(autouse=True)
    def _fresh(self, monkeypatch):
        import database
        self.stored = []
        monkeypatch.setattr(database, "upsert_last_good_fx_rate", lambda *a: self.stored.append(a), raising=False)
        monkeypatch.setattr(database, "get_last_good_fx_rate", lambda pair: None, raising=False)
        monkeypatch.setattr(pricing, "_fx_cache", {"rate": None, "expires_at": 0.0})
        monkeypatch.setattr(pricing, "_fx_last_good", {"rate": None, "as_of": None})
        monkeypatch.setattr(pricing, "_fx_state", {"rate": None, "source": None, "as_of": None})
        self.now = 1000.0
        monkeypatch.setattr(pricing.time, "monotonic", lambda: self.now)
        self.rate, self.fetches = 1.31, 0

        def fetch():
            self.fetches += 1
            if self.rate is None:
                raise ConnectionError("down")
            return _chart({"regularMarketPrice": self.rate})
        monkeypatch.setattr(pricing, "_yahoo_fetch_fx_rate", fetch)

    def test_a_rate_is_reused_until_it_expires(self):
        assert pricing.get_live_fx_rate() == 1.31
        self.rate = 1.40
        self.now += pricing._FX_CACHE_TTL_SECONDS - 1
        assert (pricing.get_live_fx_rate(), self.fetches) == (1.31, 1)
        self.now += 1
        assert (pricing.get_live_fx_rate(), self.fetches) == (1.40, 2)

    def test_a_fetched_rate_is_kept_for_when_yahoo_fails(self):
        pricing.get_live_fx_rate()
        pair, rate, as_of = self.stored[0]
        assert (pair, rate) == ("GBPUSD", 1.31) and as_of.tzinfo is timezone.utc
        self.rate = None
        self.now += pricing._FX_CACHE_TTL_SECONDS
        assert pricing.get_live_fx_rate() == 1.31
        info = pricing.get_fx_rate_info(1.31)
        assert (info["fx_rate_source"], info["fx_rate_as_of"]) == (pricing.FX_SOURCE_LAST_KNOWN, as_of.isoformat())

    @pytest.mark.parametrize("row, expected", [
        ({"rate": 0.97, "fetched_at": datetime(2026, 12, 1, tzinfo=timezone.utc)}, 0.97),
        ({"rate": 0, "fetched_at": None}, pricing.DEFAULT_FX_RATE),
        ({"rate": "1.3", "fetched_at": None}, pricing.DEFAULT_FX_RATE),
    ])
    def test_the_stored_row_is_used_only_when_valid(self, monkeypatch, row, expected):
        import database
        monkeypatch.setattr(database, "get_last_good_fx_rate", lambda pair: row, raising=False)
        self.rate = None
        assert pricing.get_live_fx_rate() == expected

    def test_the_constant_is_labelled_as_such(self):
        self.rate = None
        assert pricing.get_fx_rate_info()["fx_rate_source"] == pricing.FX_SOURCE_CONSTANT

    def test_a_cached_rate_the_state_moved_on_from_is_live_without_a_time(self):
        pricing.get_live_fx_rate()
        pricing._fx_state.update(rate=1.5, source=pricing.FX_SOURCE_LAST_KNOWN)
        info = pricing.get_fx_rate_info(1.31)
        assert (info["fx_rate_source"], info["fx_rate_as_of"]) == (pricing.FX_SOURCE_LIVE, None)

    def test_an_unknown_rate_has_no_time(self):
        pricing.get_live_fx_rate()
        info = pricing.get_fx_rate_info(1.11)
        assert (info["fx_rate_source"], info["fx_rate_as_of"]) == (pricing.FX_SOURCE_LAST_KNOWN, None)


def test_pence_become_pounds():
    assert pricing.to_major_currency_units(116.0, "GBp") == 1.16
    assert pricing.to_major_currency_units(116.0, "GBP") == 116.0


class TestFxSplit:
    ROW = dict(market="US", shares=10, exit_price=10.0, entry_fx_rate=0.8, total_cost=100.0,
               entry_fees=0.0, exit_fees=0.0, pnl=30.0)

    def test_a_rate_below_one_is_used(self):
        assert price_fx_split(self.ROW)["price_effect_gbp"] == 25.0
        assert price_fx_split({**self.ROW, "position_fx_rate": 0.5})["price_effect_gbp"] == 100.0

    def test_a_zero_position_rate_falls_back(self):
        assert price_fx_split({**self.ROW, "position_fx_rate": 0})["price_effect_gbp"] == 25.0

    def test_half_a_penny_rounds_up(self):
        assert price_fx_split({**self.ROW, "entry_fx_rate": 1, "exit_price": 10.0005, "total_cost": 100.0})[
            "price_effect_gbp"] == 0.01

    def test_rows_after_a_skipped_one_still_count(self):
        bad = {**self.ROW, "entry_fx_rate": None}
        totals = us_split_totals([{"market": "UK"}, bad, bad, self.ROW])
        assert (totals["us_split_trade_count"], totals["us_split_excluded_count"]) == (1, 2)
