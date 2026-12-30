"""
GET /positions month-end ranking fields (ST-01, BLG-FEAT-105, EPIC-01, v9.21).
Design: docs/design/2026-12-22__release-v9.21/month-end-ranking/decision_record.md §3.
"""
import sys
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

import services.signal_service as ss  # noqa: E402
from tests._real_database import load_real_database  # noqa: E402

RUN = {"run_date": "2026-12-22", "tickers_ranked": ["NVDA", "GSK.L", "AAPL"]}


def _rows(*pairs):
    return [{"ticker": t, "market": m} for t, m in pairs]


def _add(rows, run=RUN, now=datetime(2026, 12, 22, 12, tzinfo=timezone.utc), evaluated=True):
    read = {"side_effect": run} if isinstance(run, Exception) else {"return_value": run}
    with patch.object(ss, "get_portfolio", return_value={"id": "p-1"}), \
         patch.object(ss, "get_latest_momentum_signal_run", **read) as latest, \
         patch.object(ss, "is_month_end_evaluated", return_value=evaluated), \
         patch.object(ss, "datetime") as clock:
        clock.now.return_value = now
        ss.add_month_end_ranking_fields(rows)
    return latest


def _ranking(row):
    return row["in_top_ranking"], row["momentum_rank"], row["ranking_run_date"]


def test_ranked_and_outside_holdings():
    rows = _rows(("NVDA", "US"), ("AAPL", "US"), ("MSFT", "US"))
    latest = _add(rows)
    assert [_ranking(r) for r in rows] == [
        (True, 1, "2026-12-22"), (True, 3, "2026-12-22"), (False, None, "2026-12-22")]
    latest.assert_called_once_with("p-1", "US")  # one read per market, whatever the number of rows


def test_uk_ticker_matches_only_the_suffixed_ranking_entry():
    # The rows show "GSK" for GSK.L; a US "GSK" is a different share.
    rows = _rows(("GSK", "UK"), ("GSK", "US"), ("NVDA", "UK"))
    _add(rows)
    assert [r["in_top_ranking"] for r in rows] == [True, False, False]


def test_a_market_no_run_has_measured_shows_no_ranking():
    """ST-41 (BLG-BE-261): not "outside the ranking"."""
    rows = _rows(("MSFT", "US"), ("GSK", "UK"))
    by_market = {"US": None, "UK": RUN}
    with patch.object(ss, "get_portfolio", return_value={"id": "p-1"}), \
         patch.object(ss, "get_latest_momentum_signal_run", side_effect=lambda _p, market: by_market[market]), \
         patch.object(ss, "is_month_end_evaluated", return_value=True):
        ss.add_month_end_ranking_fields(rows)
    assert [_ranking(r) for r in rows] == [(None, None, None), (True, 2, "2026-12-22")]


def test_empty_ranking_is_not_a_missing_run():
    rows = _rows(("NVDA", "US"))
    _add(rows, run={"run_date": "2026-12-22", "tickers_ranked": []})
    assert _ranking(rows[0]) == (False, None, "2026-12-22")


@pytest.mark.parametrize("run", [None, RuntimeError("db down")])
def test_no_run_or_failed_read_gives_nulls_and_keeps_the_date(run):
    rows = _rows(("NVDA", "US"))
    _add(rows, run=run)
    assert _ranking(rows[0]) == (None, None, None)
    assert rows[0]["next_rebalance_date"] == "2026-12-31"


@pytest.mark.parametrize("now, evaluated, date, days", [
    (datetime(2026, 12, 1, 11), False, "2026-11-30", 0),   # the real late job, not run yet
    (datetime(2026, 12, 1, 12), True, "2026-12-31", 21),   # once it has run
    (datetime(2026, 12, 7, 23), False, "2026-11-30", 0),   # last day it can still run
    (datetime(2026, 12, 8, 0), False, "2026-12-31", 16),   # too late: never evaluated
    (datetime(2026, 11, 30, 23), False, "2026-11-30", 0),
])
def test_a_month_end_not_yet_evaluated_stays_the_next_rebalance(now, evaluated, date, days):
    rows = _rows(("NVDA", "US"))
    _add(rows, now=now.replace(tzinfo=timezone.utc), evaluated=evaluated)
    assert (rows[0]["next_rebalance_date"], rows[0]["trading_days_to_rebalance"]) == (date, days)


def test_no_positions_reads_nothing():
    assert _add([]).call_count == 0


@pytest.mark.parametrize("today, date, days", [
    (datetime(2026, 12, 22), "2026-12-31", 6),
    (datetime(2026, 12, 28), "2026-12-31", 3),
    (datetime(2026, 12, 29), "2026-12-31", 2),
    (datetime(2026, 12, 31, 23, 59), "2026-12-31", 0),
    (datetime(2027, 1, 1), "2027-01-29", 19),
    (datetime(2026, 8, 29), "2026-08-31", 1),   # Saturday, month ends on Monday
    (datetime(2026, 5, 29), "2026-05-29", 0),   # Friday, month ends on Sunday
    (datetime(2026, 5, 30), "2026-06-30", 21),  # that weekend: the job never runs on it
    (datetime(2026, 5, 31), "2026-06-30", 21),
])
def test_next_rebalance(today, date, days):
    assert ss.next_rebalance(today, "US") == {
        "next_rebalance_date": date, "trading_days_to_rebalance": days}


@pytest.mark.parametrize("month_end", [datetime(2026, m, 1) for m in range(1, 13)])
def test_next_rebalance_is_the_day_the_job_evaluates(month_end):
    due = datetime.strptime(ss.next_rebalance(month_end, "US")["next_rebalance_date"], "%Y-%m-%d")
    assert [d.date() for d, m in ss._month_ends_to_evaluate(due.replace(hour=23)) if "US" in m] == [due.date()]


@pytest.mark.parametrize("today, market, date, days", [
    (datetime(2026, 8, 27), "UK", "2026-08-28", 1),
    (datetime(2026, 8, 27), "US", "2026-08-31", 2),
    (datetime(2026, 8, 31), "UK", "2026-09-30", 22),   # Summer holiday: UK month-end was Friday
    (datetime(2027, 5, 27), "US", "2027-05-28", 1),
    (datetime(2026, 12, 22), "UK", "2026-12-31", 5),   # 25 and 28 December closed
])
def test_next_rebalance_uses_the_markets_own_calendar(today, market, date, days):
    assert ss.next_rebalance(today, market) == {
        "next_rebalance_date": date, "trading_days_to_rebalance": days}


def test_an_unevaluated_month_end_is_kept_for_its_own_market_only():
    rows = _rows(("NVDA", "US"), ("GSK", "UK"))
    _add(rows, now=datetime(2026, 8, 31, 12, tzinfo=timezone.utc), evaluated=False)
    assert [(r["next_rebalance_date"], r["trading_days_to_rebalance"]) for r in rows] == [
        ("2026-08-31", 0), ("2026-08-28", 0)]


def test_latest_run_query_result_shape():
    from unittest.mock import MagicMock
    database = load_real_database("database_real_for_month_end_ranking")
    conn = MagicMock()
    cur = conn.__enter__.return_value.cursor.return_value.__enter__.return_value
    with patch.object(database, "get_db", return_value=conn), \
         patch.object(database, "ensure_momentum_signal_runs_table"):
        cur.fetchone.return_value = None
        assert database.get_latest_momentum_signal_run("p-1", "US") is None
        cur.fetchone.return_value = {"run_date": datetime(2026, 12, 22).date(), "tickers_ranked": '["NVDA"]'}
        assert database.get_latest_momentum_signal_run("p-1", "US") == {
            "run_date": "2026-12-22", "tickers_ranked": ["NVDA"]}
    assert "ORDER BY run_date DESC, completed_at DESC" in " ".join(cur.execute.call_args[0][0].split())


def test_a_month_end_before_the_position_was_opened_is_not_its_next_rebalance():
    rows = [{"ticker": "NVDA", "market": "US", "entry_date": day} for day in ("2026-11-30", "2026-12-02")]
    _add(rows, now=datetime(2026, 12, 3, 12, tzinfo=timezone.utc), evaluated=False)
    assert [r["next_rebalance_date"] for r in rows] == ["2026-11-30", "2026-12-31"]
