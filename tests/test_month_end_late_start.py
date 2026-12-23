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
        self.evaluated = set()
        self.saved = []

    def run(self, _pid, start, before):
        hits = [c for c in self.runs if start <= c.replace(tzinfo=timezone.utc) < before]
        latest = max(self.runs).strftime("%Y-%m-%d") if self.runs else None
        return {"id": 1, "tickers_ranked": ["MRNA"], "latest_run_date": latest} if hits else None

    def save(self, _pid, _run_id, month_end, signals):
        self.evaluated.add(month_end)
        self.saved += [(s["ticker"], s["signal_date"]) for s in signals]
        return signals


def _job(store, now, positions=(HELD,)):
    with patch.object(ss, "get_portfolio", return_value={"id": "p-1"}), \
         patch.object(ss, "get_positions", return_value=[dict(p) for p in positions]), \
         patch.object(ss, "get_live_fx_rate", return_value=1.3), \
         patch.object(ss, "get_momentum_signal_run", side_effect=store.run), \
         patch.object(ss, "is_month_end_evaluated", side_effect=lambda _p, d: d in store.evaluated), \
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
    due = ss._month_end_to_evaluate(now)
    assert (due and due.strftime("%Y-%m-%d")) == expected


@pytest.mark.parametrize("month_end, start, end", [
    (datetime(2026, 11, 30, 22, 45), datetime(2026, 11, 30, 16), datetime(2026, 12, 2)),
    (datetime(2027, 1, 29, 22, 45), datetime(2027, 1, 29, 16), datetime(2027, 2, 2)),  # Friday
    # New Year's Day is a holiday, so runs up to Monday 4 January still count.
    (datetime(2026, 12, 31, 22, 45), datetime(2026, 12, 31, 16), datetime(2027, 1, 5)),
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
