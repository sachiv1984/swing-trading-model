"""
Month-end rebalance exit when the scheduled jobs start late (BLG-BE-251).

GitHub started the 2026-11-30 momentum run at 06:12 UTC and the month-end job at
11:14 UTC on 2026-12-01. Both used the clock date, so the month-end was never
evaluated and the job reported success. An in-memory store stands in for the
database; the SQL is covered by test_momentum_evaluated_postgres.py.
"""
import sys
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

import services.signal_service as ss  # noqa: E402

HELD = {"ticker": "WDC", "market": "US", "current_price": 100.0, "current_stop": 80.0,
        "entry_date": "2026-11-02"}


class Store:
    """momentum_signal_runs (completion times) and saved exit signals."""

    def __init__(self, *completed):
        self.runs = list(completed)
        self.measured = {}      # completion time -> markets measured (default: both)
        self.ranked = ["MRNA"]
        self.evaluated = set()
        self.saved = []

    def run(self, _pid, start, before, market):
        hits = [c for c in self.runs if start <= c.replace(tzinfo=timezone.utc) < before
                and market in self.measured.get(c, ss.MARKETS)]
        latest = max(self.runs).strftime("%Y-%m-%d") if self.runs else None
        return {"id": 1, "tickers_ranked": self.ranked, "latest_run_date": latest} if hits else None

    def save(self, _pid, _run_id, month_end, market, signals):
        self.evaluated.add((month_end, market))
        self.saved += [(s["ticker"], s["signal_date"]) for s in signals]
        return signals


def _job(store, now, positions=(HELD,)):
    with patch.object(ss, "get_portfolio", return_value={"id": "p-1"}), \
         patch.object(ss, "get_positions", return_value=[dict(p) for p in positions]), \
         patch.object(ss, "get_live_fx_rate", return_value=1.3), \
         patch.object(ss, "get_momentum_signal_run", side_effect=store.run), \
         patch.object(ss, "is_month_end_evaluated", side_effect=lambda _p, d, m: (d, m) in store.evaluated), \
         patch.object(ss, "save_month_end_evaluation", side_effect=store.save), \
         patch("services.signal_service.datetime") as dt:
        dt.now.return_value = now
        return ss.generate_rebalance_exit_signals()


@pytest.mark.parametrize("now, expected", [
    (datetime(2026, 11, 30, 17, 52), None),            # an earlier day's job, very late
    (datetime(2026, 11, 30, 22, 44), None),
    (datetime(2026, 11, 30, 22, 45), "2026-11-30"),    # on schedule
    (datetime(2026, 12, 1, 11, 14), "2026-11-30"),     # the real late run
    (datetime(2026, 12, 1, 23, 0), "2026-11-30"),
    (datetime(2026, 12, 7, 23, 59), "2026-11-30"),     # last run inside the window
    (datetime(2026, 12, 8, 0, 0), None),
    (datetime(2027, 1, 1, 3, 0), "2026-12-31"),        # next month-end, year change
    (datetime(2026, 5, 31, 23, 0), "2026-05-29"),      # month ends on a Sunday
])
def test_month_end_to_evaluate(now, expected):
    due = ss._month_ends_to_evaluate(now)
    assert [(d.strftime("%Y-%m-%d"), m) for d, m in due] == (
        [(expected, ["US", "UK"])] if expected else [])


@pytest.mark.parametrize("month_end, start, end", [
    (datetime(2026, 11, 30, 22, 45), datetime(2026, 11, 30, 16), datetime(2026, 12, 2)),
    (datetime(2027, 1, 29, 22, 45), datetime(2027, 1, 29, 16), datetime(2027, 2, 2)),  # Friday
    # New Year's Day is a holiday, so runs up to Monday 4 January still count.
    (datetime(2026, 12, 31, 22, 45), datetime(2026, 12, 31, 16), datetime(2027, 1, 5)),
    # UK month-end: Monday's run (the US one) still ranks on Friday's closes (ST-45).
    (datetime(2026, 8, 28, 22, 45), datetime(2026, 8, 28, 16), datetime(2026, 9, 1)),
    (datetime(2026, 8, 31, 22, 45), datetime(2026, 8, 31, 16), datetime(2026, 9, 2)),
])
def test_ranking_window(month_end, start, end):
    assert ss._ranking_window(month_end) == (
        start.replace(tzinfo=timezone.utc), end.replace(tzinfo=timezone.utc))


def test_the_november_timings_evaluate_the_month_end():
    store = Store(datetime(2026, 12, 1, 6, 17))
    result = _job(store, datetime(2026, 12, 1, 11, 14))
    assert result["run_date"] == "2026-11-30"
    assert "as of 2026-11-30" in result["exit_rebalance_signals"][0]["reason"]
    # Dated with the newest momentum run: the Signals page shows only that date.
    assert store.saved == [("WDC", "2026-12-01")]


def test_second_run_does_nothing():
    store = Store(datetime(2026, 11, 30, 20, 0))
    _job(store, datetime(2026, 11, 30, 22, 45))
    result = _job(store, datetime(2026, 12, 2, 1, 0))
    assert result["already_evaluated"] is True and result["signals_created"] == 0
    assert len(store.saved) == 1


def test_job_that_beats_the_late_momentum_run_alerts_then_catches_up():
    store = Store()
    assert _job(store, datetime(2026, 12, 1, 3, 30))["screener_run_missing"] is True
    store.runs.append(datetime(2026, 12, 1, 6, 17))
    assert _job(store, datetime(2026, 12, 2, 3, 30))["signals_created"] == 1


@pytest.mark.parametrize("completed", [
    datetime(2026, 11, 30, 7, 0),    # the previous day's run, late
    datetime(2026, 12, 2, 7, 0),     # ranks on 1 December closes
])
def test_runs_outside_the_window_do_not_count_and_keep_alerting(completed):
    store = Store(completed)
    for now in (datetime(2026, 12, 3, 1, 0), datetime(2026, 12, 7, 1, 0)):
        assert _job(store, now)["screener_run_missing"] is True
    assert store.saved == []


def test_position_opened_after_the_month_end_is_skipped():
    store = Store(datetime(2026, 11, 30, 20, 0))
    new = {**HELD, "ticker": "NEW", "entry_date": "2026-12-01"}
    _job(store, datetime(2026, 12, 2, 3, 0), positions=(HELD, new))
    assert store.saved == [("WDC", "2026-11-30")]


def test_exits_join_the_newest_momentum_run_not_the_job_date():
    """A job after midnight must not create a newer date that hides that run's entry signals."""
    store = Store(datetime(2026, 12, 31, 20, 0))
    _job(store, datetime(2027, 1, 1, 2, 0))
    assert store.saved == [("WDC", "2026-12-31")]


def test_grace_is_judged_when_the_job_runs():
    """Entered 22 December: in grace on 31 December, not on 1 January, when the
    stop is active and governs (section 8.1)."""
    pos = {**HELD, "entry_date": "2026-12-22", "current_price": 70.0}
    late = Store(datetime(2026, 12, 31, 20, 0))
    _job(late, datetime(2027, 1, 1, 2, 0), positions=(pos,))
    assert late.saved == []
    on_time = Store(datetime(2026, 12, 31, 20, 0))
    _job(on_time, datetime(2026, 12, 31, 22, 45), positions=(pos,))
    assert on_time.saved == [("WDC", "2026-12-31")]


# --- ST-45 (BLG-BE-187, v9.21): exchange holidays -----------------------------

US_POS = {**HELD, "entry_date": "2026-06-01"}
UK_POS = {**US_POS, "ticker": "GSK.L", "market": "UK"}


@pytest.mark.parametrize("year, month, us, uk", [
    (2024, 3, "2024-03-28", "2024-03-28"),   # 29 March was Good Friday
    (2027, 5, "2027-05-28", "2027-05-28"),   # 31 May: Memorial Day and the Spring holiday
    (2026, 8, "2026-08-31", "2026-08-28"),   # 31 August: UK Summer holiday only
    (2026, 12, "2026-12-31", "2026-12-31"),
])
def test_last_session_of_a_month_per_market(year, month, us, uk):
    found = {m: [f"{year}-{month:02d}-{d:02d}" for d in range(1, 32)
                 if ss._is_last_trading_day_of_month(datetime(year, month, d), m)] for m in ss.MARKETS}
    assert found == {"US": [us], "UK": [uk]}


def test_a_month_ending_on_a_holiday_is_evaluated_on_its_last_session():
    """28 May 2027 is the last session: the old weekday rule waited for 31 May,
    a holiday, with no fresh ranking."""
    pos = {**HELD, "entry_date": "2027-03-01"}
    store = Store(datetime(2027, 5, 28, 20, 0))
    assert _job(store, datetime(2027, 5, 28, 22, 45), positions=(pos,))["run_date"] == "2027-05-28"
    assert store.saved == [("WDC", "2027-05-28")]
    assert _job(store, datetime(2027, 5, 31, 22, 45), positions=(pos,))["already_evaluated"] is True


def test_each_market_is_evaluated_on_its_own_month_end():
    store = Store(datetime(2026, 8, 28, 20, 0))
    _job(store, datetime(2026, 8, 28, 22, 45), positions=(US_POS, UK_POS))
    assert store.saved == [("GSK.L", "2026-08-28")]
    store.runs.append(datetime(2026, 8, 31, 20, 0))
    _job(store, datetime(2026, 8, 31, 22, 45), positions=(US_POS, UK_POS))
    assert store.saved == [("GSK.L", "2026-08-28"), ("WDC", "2026-08-31")]
    assert store.evaluated == {("2026-08-28", "UK"), ("2026-08-31", "US")}


def test_two_missed_month_ends_are_both_caught_up():
    store = Store(datetime(2026, 8, 28, 20, 0), datetime(2026, 8, 31, 20, 0))
    result = _job(store, datetime(2026, 9, 1, 23, 0), positions=(US_POS, UK_POS))
    assert result["run_date"] == "2026-08-31" and result["signals_created"] == 2
    assert {s["ticker"] for s in result["exit_rebalance_signals"]} == {"WDC", "GSK.L"}
    assert "as of 2026-08-28" in result["exit_rebalance_signals"][0]["reason"]


def test_one_missing_run_of_two_still_alerts():
    store = Store(datetime(2026, 8, 28, 20, 0))
    result = _job(store, datetime(2026, 9, 1, 23, 0), positions=(US_POS, UK_POS))
    assert result["screener_run_missing"] is True and "2026-08-31" in result["message"]
    assert result["signals_created"] == 1 and store.evaluated == {("2026-08-28", "UK")}


def test_mondays_run_supplies_both_month_ends_when_fridays_failed():
    store = Store()
    assert _job(store, datetime(2026, 8, 28, 22, 45), positions=(US_POS, UK_POS))["screener_run_missing"] is True
    store.runs.append(datetime(2026, 8, 31, 20, 0))
    result = _job(store, datetime(2026, 8, 31, 22, 45), positions=(US_POS, UK_POS))
    assert "screener_run_missing" not in result and result["signals_created"] == 2
    assert store.evaluated == {("2026-08-28", "UK"), ("2026-08-31", "US")}


# --- ST-41 (BLG-BE-261, v9.22): a market whose index download failed -----------

@pytest.mark.parametrize("measured, missing, evaluated_ticker", [
    ("UK", "US", "GSK.L"),   # SPY unavailable
    ("US", "UK", "WDC"),     # FTSE unavailable
])
def test_an_unmeasured_market_gets_no_exits_alerts_and_is_tried_again(measured, missing, evaluated_ticker):
    run = datetime(2026, 11, 30, 20, 0)
    store = Store(run)
    store.measured[run] = [measured]
    first = _job(store, datetime(2026, 11, 30, 22, 45), positions=(US_POS, UK_POS))
    assert [t for t, _ in store.saved] == [evaluated_ticker]
    assert first["screener_run_missing"] is True and f"{missing} regime" in first["message"]
    assert store.evaluated == {("2026-11-30", measured)}

    store.runs.append(datetime(2026, 12, 1, 20, 0))   # measures both
    second = _job(store, datetime(2026, 12, 1, 22, 45), positions=(US_POS, UK_POS))
    assert "screener_run_missing" not in second and second["signals_created"] == 1
    assert len(store.saved) == 2 and store.evaluated == {("2026-11-30", "US"), ("2026-11-30", "UK")}


def test_a_measured_market_with_an_empty_ranking_exits_every_holding():
    store = Store(datetime(2026, 11, 30, 20, 0))
    store.ranked = []
    result = _job(store, datetime(2026, 11, 30, 22, 45), positions=(US_POS, UK_POS))
    assert "screener_run_missing" not in result and result["signals_created"] == 2


def test_an_unmeasured_market_with_nothing_held_is_not_a_failure():
    run = datetime(2026, 11, 30, 20, 0)
    store = Store(run)
    store.measured[run] = ["US"]
    result = _job(store, datetime(2026, 11, 30, 22, 45), positions=(US_POS,))
    assert "screener_run_missing" not in result and result["signals_created"] == 1


def test_no_finished_run_is_a_failure_even_with_nothing_held():
    result = _job(Store(), datetime(2026, 11, 30, 22, 45), positions=())
    assert result["screener_run_missing"] is True
