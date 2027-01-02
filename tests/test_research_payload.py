"""
GET /research/{ticker} payload (EPIC-04, v9.23): the signal's ATR in the ticker's own
currency (ST-51, BLG-BE-220), a failed earnings lookup told apart and held briefly
(ST-63, BLG-BE-233), and the sector's provider named (ST-64, BLG-SPEC-250). Also the
pre-entry check's wording for a failed earnings lookup (ST-63).
"""
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

import routers.pre_entry_validation as pre_entry_validation  # noqa: E402
import routers.research as research  # noqa: E402
import services.sector_service as sector_service  # noqa: E402

# As generate_momentum_signals() writes it: USD ATR 4.00, FX 1.27, atr_value in GBP.
US_SIGNAL = {"id": "s1", "ticker": "AAPL", "market": "US", "signal_date": "2026-12-31", "status": "new",
             "rank": 1, "current_price": 200.0, "initial_stop": 180.0, "atr_value": 3.1496}
OK = {"next_earnings_date": "2027-02-01", "days_until_earnings": 30, "fiscal_quarter": "Q4 2026",
      "data_source": "alpha_vantage", "data_status": "ok"}
FAILED = {"next_earnings_date": None, "days_until_earnings": None, "fiscal_quarter": None,
          "data_source": "yahoo_finance", "data_status": "unavailable"}


@pytest.mark.parametrize("change, expected", [
    ({}, 4.0),
    ({"initial_stop": None}, None),          # never the pounds figure
    ({"initial_stop": 200.0}, None),
    ({"market": "UK", "ticker": "VOD.L"}, 4.0),
    ({"market": "UK", "initial_stop": None}, 3.1496),
])
def test_signal_atr_is_native(change, expected):
    with patch.object(research, "get_signals_for_ticker", return_value=[{**US_SIGNAL, **change}]):
        signal = research._get_signal({**US_SIGNAL, **change}["ticker"], "pf")
    assert signal["atr"] == (None if expected is None else pytest.approx(expected))
    if expected == 4.0:
        assert signal["atr"] == pytest.approx((signal["entry_price"] - signal["stop_price"]) / 5)


def _get(monkeypatch, lookups, clock):
    """GET /research/AAPL with get_earnings() answering from `lookups` in turn."""
    def earnings(_ticker, _market):
        answer = lookups.pop(0)
        if isinstance(answer, Exception):
            raise answer
        return answer

    monkeypatch.setattr("services.earnings_service.get_earnings", earnings)
    monkeypatch.setattr(research.time, "monotonic", lambda: clock[0])
    for name, value in (("_get_price_data", {"price": 1.0, "price_change_pct": 0.0}), ("_get_regime", None),
                        ("_get_signal", None), ("_get_screener", None), ("_get_market_cap", None),
                        ("_get_news", []), ("_log_research_call", None),
                        ("get_sector_industry_source", ("Technology", "Software", "yahoo_search"))):
        monkeypatch.setattr(research, name, lambda *a, _v=value, **k: _v)
    monkeypatch.setattr(research, "get_portfolio", lambda: {"id": "pf"})
    return research.get_research("AAPL")["data"]


@pytest.mark.parametrize("failure", [FAILED, RuntimeError("down")])
def test_a_failed_earnings_lookup_is_named_and_not_held_for_15_minutes(monkeypatch, failure):
    research._research_cache.clear()
    clock, lookups = [1000.0], [failure, OK]
    assert _get(monkeypatch, lookups, clock)["earnings"]["data_status"] == "unavailable"
    clock[0] += 61
    assert _get(monkeypatch, lookups, clock)["earnings"]["data_status"] == "ok"
    clock[0] += 899                     # a good answer keeps the full 15 minutes
    assert _get(monkeypatch, lookups, clock)["earnings"]["next_earnings_date"] == "2027-02-01"
    assert lookups == []
    research._research_cache.clear()


def test_the_payload_names_both_providers(monkeypatch):
    research._research_cache.clear()
    data = _get(monkeypatch, [OK], [1000.0])
    assert data["sector"] == {"sector": "Technology", "industry": "Software", "data_source": "yahoo_search"}
    assert data["earnings"]["data_source"] == "alpha_vantage"
    research._research_cache.clear()


@pytest.mark.parametrize("info, search, expected", [
    ({"sector": "Technology", "industry": "Software"}, None, ("Technology", "Software", "yahoo_finance")),
    (RuntimeError("refused"), ("Energy", "Oil"), ("Energy", "Oil", "yahoo_search")),
    (RuntimeError("refused"), (None, None), (None, None, None)),
    (RuntimeError("refused"), RuntimeError("down"), (None, None, None)),
])
def test_sector_source_per_provider(info, search, expected):
    with patch.object(sector_service.yahoo_info, "get_info", side_effect=[info]), \
         patch.object(sector_service.yf, "Ticker"), \
         patch.object(sector_service.yahoo_search, "classification", side_effect=[search]):
        assert sector_service.get_sector_industry_source("AAPL", "US") == expected


@pytest.mark.parametrize("answer, detail", [
    (FAILED, "Earnings lookup failed; try again"),
    ({**FAILED, "data_status": "ok"}, "Earnings date not available"),
])
def test_pre_entry_tells_a_failed_lookup_from_no_date(monkeypatch, answer, detail):
    monkeypatch.setattr("services.earnings_service.get_earnings", lambda *a: answer)
    result = pre_entry_validation._check_earnings_proximity("AAPL", "US")
    assert (result["status"], result["detail"]) == ("skipped", detail)
