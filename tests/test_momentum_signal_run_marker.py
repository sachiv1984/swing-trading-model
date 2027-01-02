"""
Momentum signal run completion marker (DS-39).

ST-30 / ST-32 (EPIC-05, v9.15, BLG-OPS-190 / BLG-OPS-192). generate_momentum_signals
writes one marker per completed run, after its signals are saved, with the
tickers it ranked. A run in which no ticker qualifies still writes a marker
(an empty ranking); a run that fails before finishing writes none. The
month-end rebalance job reads the marker (tests/test_nightly_computations.py
RX-06, RX-08, RX-11, RX-12).

No live database: the module-level `database` names in services.signal_service
are patched per test, and the real DS-39 functions run against a mocked get_db().
"""

import sys
from datetime import datetime
from pathlib import Path
from unittest.mock import MagicMock, patch

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from tests._real_database import load_real_database  # noqa: E402

database = load_real_database("database_real_for_test_momentum_signal_run_marker")
import services.signal_service as signal_service  # noqa: E402

RUN_DAY = datetime(2026, 6, 30, 16, 0)


def _frame(start, step, n=600, currency="GBp"):
    """Daily closes rising (step > 0) or falling (step < 0) in a straight line."""
    idx = pd.bdate_range(end="2026-06-30", periods=n)
    close = pd.Series(start + step * np.arange(n), index=idx, dtype=float)
    frame = pd.DataFrame({"close": close, "high": close * 1.01, "low": close * 0.99, "volume": 1_000_000})
    frame.attrs["currency"] = currency  # as download_ticker_data() sets it
    return frame


_SAME = object()


def _run(prices_by_ticker, index_frame, spy_frame=_SAME, **settings):
    """Run generate_momentum_signals with every external read patched. Returns
    (result, record mock, create_signal mock). spy_frame replaces the S&P 500
    data only; None means it is unavailable."""
    def download(ticker, start, end):
        if ticker == "SPY" and spy_frame is not _SAME:
            return spy_frame
        if ticker in ("SPY", "^FTSE"):
            return index_frame
        return prices_by_ticker.get(ticker)

    record = MagicMock()
    create = MagicMock()
    with patch.object(signal_service, "get_portfolio", return_value={"id": "portfolio-001", "cash": 10000}), \
         patch.object(signal_service, "get_positions", return_value=[]), \
         patch.object(signal_service, "get_settings", return_value=[]), \
         patch.object(signal_service, "get_all_tickers",
                      return_value=[{"ticker": t} for t in prices_by_ticker]), \
         patch.object(signal_service, "download_ticker_data", side_effect=download), \
         patch.object(signal_service, "get_live_fx_rate", return_value=1.27), \
         patch.object(signal_service, "compute_atr_simple",
                      side_effect=lambda close, period: close.diff().abs().rolling(period).mean()), \
         patch.object(signal_service, "create_signal", create), \
         patch.object(signal_service, "record_momentum_signal_run", record), \
         patch("services.signal_service.datetime") as mock_dt:
        mock_dt.now.return_value = RUN_DAY
        result = signal_service.generate_momentum_signals(**settings)
    return result, record, create


def _run_with(prices_by_ticker, record):
    """Like _run, but leaves create_signal and record_momentum_signal_run as the
    caller patched them."""
    def download(ticker, start, end):
        if ticker in ("SPY", "^FTSE"):
            return _frame(100, 0.1)
        return prices_by_ticker.get(ticker)

    with patch.object(signal_service, "get_portfolio", return_value={"id": "portfolio-001", "cash": 10000}), \
         patch.object(signal_service, "get_positions", return_value=[]), \
         patch.object(signal_service, "get_settings", return_value=[]), \
         patch.object(signal_service, "get_all_tickers",
                      return_value=[{"ticker": t} for t in prices_by_ticker]), \
         patch.object(signal_service, "download_ticker_data", side_effect=download), \
         patch.object(signal_service, "get_live_fx_rate", return_value=1.27), \
         patch.object(signal_service, "compute_atr_simple",
                      side_effect=lambda close, period: close.diff().abs().rolling(period).mean()), \
         patch("services.signal_service.datetime") as mock_dt:
        mock_dt.now.return_value = RUN_DAY
        return signal_service.generate_momentum_signals()


def test_unknown_us_market_gives_no_us_signals_and_leaves_uk_alone():
    """ST-61 (BLG-QA-239), strategy_rules.md §4.2.1: with SPY data unavailable the
    US regime is unknown, not risk-on, so a rising US stock gets no signal."""
    prices = {"AAPL": _frame(100, 0.5), "VOD.L": _frame(100, 0.4)}
    known, _, _ = _run(prices, _frame(100, 0.1))
    assert {s["ticker"] for s in known["signals"]} == {"AAPL", "VOD.L"}

    unknown, record, create = _run(prices, _frame(100, 0.1), spy_frame=None)
    assert [s["ticker"] for s in unknown["signals"]] == ["VOD.L"]
    assert unknown["market_regime"] == {"spy_risk_on": None, "ftse_risk_on": True}
    assert [call.args[1]["ticker"] for call in create.call_args_list] == ["VOD.L"]
    record.assert_called_once_with("portfolio-001", "2026-06-30", ["VOD.L"], ["UK"])


def test_a_measured_risk_off_market_is_recorded_as_measured():
    """ST-41 (BLG-BE-261): risk-off is a measurement; only missing data is not."""
    _, record, _ = _run({"AAPL": _frame(100, 0.5)}, _frame(500, -0.5))
    record.assert_called_once_with("portfolio-001", "2026-06-30", [], ["US", "UK"])


def test_zero_qualifier_run_records_an_empty_marker():
    """Every ticker is below its 200-day MA, so none qualifies: the run still
    completes and records a marker with no tickers (BLG-OPS-192)."""
    falling = {"AAA": _frame(500, -0.5), "BBB": _frame(400, -0.4)}
    result, record, create = _run(falling, index_frame=_frame(100, 0.1))
    assert result["signals_generated"] == 0
    create.assert_not_called()
    record.assert_called_once_with("portfolio-001", "2026-06-30", [], ["US", "UK"])


def test_qualifying_run_records_the_ranked_tickers_after_saving_them():
    """Rising tickers in a risk-on market qualify: the marker lists exactly the
    tickers whose signals were saved."""
    rising = {"AAA": _frame(100, 0.5), "BBB": _frame(100, 0.3)}
    result, record, create = _run(rising, index_frame=_frame(100, 0.1))
    saved = sorted(c.args[1]["ticker"] for c in create.call_args_list)
    assert saved == ["AAA", "BBB"]
    assert result["signals_generated"] == 2
    record.assert_called_once()
    portfolio_id, run_date, tickers, _ = record.call_args.args
    assert (portfolio_id, run_date, sorted(tickers)) == ("portfolio-001", "2026-06-30", ["AAA", "BBB"])


@pytest.mark.parametrize("step", [0.5, -0.5])   # with qualifying tickers, and with none
@pytest.mark.parametrize("settings, recorded", [
    ({"top_n": 5, "lookback_days": 252}, True),
    ({"top_n": 10}, False),
    ({"lookback_days": 126}, False),
    ({"ma_period": 100}, False),
])
def test_only_a_run_with_the_strategy_settings_sets_the_ranking(step, settings, recorded):
    """BLG-BE-207: a run with other settings leaves the stored ranking as it was.
    With no other run that day, the month-end job finds none and returns 503."""
    _, record, _ = _run({"AAA": _frame(500, step)}, index_frame=_frame(100, 0.1), **settings)
    assert record.called is recorded


def test_failed_run_records_no_marker():
    """No price data at all: the run raises before finishing and leaves no
    marker, so the month-end job reports the run as missing (BLG-OPS-190)."""
    with pytest.raises(ValueError):
        _run({"AAA": None}, index_frame=_frame(100, 0.1))
    # _run raises before returning its mocks; check via a fresh patch instead.
    record = MagicMock()
    with patch.object(signal_service, "get_portfolio", return_value={"id": "portfolio-001", "cash": 10000}), \
         patch.object(signal_service, "get_positions", return_value=[]), \
         patch.object(signal_service, "get_settings", return_value=[]), \
         patch.object(signal_service, "get_all_tickers", return_value=[{"ticker": "AAA"}]), \
         patch.object(signal_service, "download_ticker_data", return_value=None), \
         patch.object(signal_service, "record_momentum_signal_run", record), \
         pytest.raises(ValueError):
        signal_service.generate_momentum_signals()
    record.assert_not_called()


def test_run_that_fails_while_saving_signals_records_no_marker():
    """create_signal raises on the second signal: the run stops part way through
    saving and writes no marker, so the month-end job will not rank on the
    partial set of rows it left (BLG-OPS-190; DoQ review, EPIC-05)."""
    rising = {"AAA": _frame(100, 0.5), "BBB": _frame(100, 0.3)}
    calls = {"n": 0}

    def flaky_create(portfolio_id, data):
        calls["n"] += 1
        if calls["n"] == 2:
            raise RuntimeError("db write failed")
        return data

    record = MagicMock()
    with patch.object(signal_service, "create_signal", side_effect=flaky_create), \
         patch.object(signal_service, "record_momentum_signal_run", record), \
         pytest.raises(RuntimeError):
        _run_with(rising, record)
    assert calls["n"] == 2
    record.assert_not_called()


def test_marker_write_failure_is_logged_not_raised(capsys):
    """If the marker cannot be written, the run (whose signals are already saved)
    still returns; the month-end job will then report the run as missing."""
    with patch.object(signal_service, "record_momentum_signal_run", side_effect=RuntimeError("db down")):
        signal_service._record_run_completed("portfolio-001", "2026-06-30", ["AAA"], ["US"])
    assert "Could not record momentum run completion for 2026-06-30" in capsys.readouterr().out


def _mock_conn(fetchone=None):
    cur = MagicMock()
    cur.fetchone.return_value = fetchone
    cur.__enter__ = MagicMock(return_value=cur)
    cur.__exit__ = MagicMock(return_value=False)
    conn = MagicMock()
    conn.cursor.return_value = cur
    conn.__enter__ = MagicMock(return_value=conn)
    conn.__exit__ = MagicMock(return_value=False)
    return conn, cur


def test_record_writes_tickers_as_json_with_their_count():
    conn, cur = _mock_conn()
    with patch.object(database, "get_db", return_value=conn), \
         patch.object(database, "ensure_momentum_signal_runs_table"):
        database.record_momentum_signal_run("p-1", "2026-06-30", ["AAA", "BBB"], ["US"])
    sql, params = cur.execute.call_args.args
    assert "INSERT INTO momentum_signal_runs" in sql
    assert params == ("p-1", "2026-06-30", '["AAA", "BBB"]', 2, ["US"])


def test_get_returns_none_when_no_run_completed_that_day():
    conn, cur = _mock_conn(fetchone=None)
    with patch.object(database, "get_db", return_value=conn), \
         patch.object(database, "ensure_momentum_signal_runs_table"):
        assert database.get_momentum_signal_run("p-1", "FROM", "BEFORE", "US") is None
    sql, params = cur.execute.call_args.args
    assert "ORDER BY completed_at DESC" in sql and params == ("p-1", "FROM", "BEFORE", "US")


def test_get_returns_the_latest_marker_with_an_empty_ranking_intact():
    row = {"id": 7, "run_date": "2026-06-30", "completed_at": "2026-06-30T16:05:00Z",
           "tickers_ranked": [], "ranked_count": 0, "latest_run_date": "2026-06-30"}
    conn, _ = _mock_conn(fetchone=row)
    with patch.object(database, "get_db", return_value=conn), \
         patch.object(database, "ensure_momentum_signal_runs_table"):
        run = database.get_momentum_signal_run("p-1", "FROM", "BEFORE", "US")
    assert run == {"id": 7, "run_date": "2026-06-30", "completed_at": "2026-06-30T16:05:00Z",
                   "tickers_ranked": [], "ranked_count": 0, "latest_run_date": "2026-06-30"}
