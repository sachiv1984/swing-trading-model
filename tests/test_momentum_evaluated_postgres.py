"""
BLG-BE-251: the month-end evaluation on real Postgres (data_model.md DS-39,
momentum_signal_runs.evaluated_month_end).

Phase B only: skipped when DATABASE_URL is a stub. Runs in a dedicated schema,
dropped before and after. Never point this at a shared database.
"""
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import pytest

psycopg2 = pytest.importorskip("psycopg2")

ROOT = Path(__file__).parent.parent
_DATABASE_URL = os.getenv("DATABASE_URL", "")
pytestmark = pytest.mark.skipif(
    "stub" in _DATABASE_URL.lower() or not _DATABASE_URL,
    reason="Phase A — DATABASE_URL is a stub; this test needs real Postgres (Phase B)",
)

SCHEMA = "blg_be_251_it"
PORTFOLIO = "00000000-0000-0000-0000-000000000001"

from tests._real_database import load_real_database  # noqa: E402

sys.path.insert(0, str(ROOT / "backend"))
database = load_real_database("database_real_for_blg_be_251")


def _sql(statement):
    conn = psycopg2.connect(database._clean_db_url(_DATABASE_URL))
    try:
        with conn.cursor() as cur:
            cur.execute(statement)
        conn.commit()
    finally:
        conn.close()


@pytest.fixture
def old_table(monkeypatch):
    """The table as v9.15 created it (no evaluated_month_end), with two runs,
    and the columns of signals that the writes use."""
    _sql(f"DROP SCHEMA IF EXISTS {SCHEMA} CASCADE; CREATE SCHEMA {SCHEMA}")
    monkeypatch.setenv("PGOPTIONS", f"-c search_path={SCHEMA}")
    _sql(f"""
        CREATE TABLE momentum_signal_runs (
            id SERIAL PRIMARY KEY, portfolio_id UUID NOT NULL, run_date DATE NOT NULL,
            completed_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            tickers_ranked JSONB NOT NULL DEFAULT '[]', ranked_count INTEGER NOT NULL DEFAULT 0);
        INSERT INTO momentum_signal_runs (portfolio_id, run_date, completed_at, tickers_ranked, ranked_count)
        VALUES ('{PORTFOLIO}', '2026-12-31', '2026-12-31 20:05Z', '["AAA"]', 1),
               ('{PORTFOLIO}', '2027-01-01', '2027-01-01 20:05Z', '["BBB"]', 1);
        CREATE TABLE signals (
            id UUID PRIMARY KEY DEFAULT gen_random_uuid(), portfolio_id UUID, ticker VARCHAR(20),
            market VARCHAR(10), signal_date DATE, rank INTEGER, momentum_percent NUMERIC,
            current_price NUMERIC, price_gbp NUMERIC, atr_value NUMERIC, volatility NUMERIC,
            initial_stop NUMERIC, suggested_shares INTEGER, allocation_gbp NUMERIC,
            total_cost NUMERIC, status VARCHAR(30), reason TEXT,
            updated_at TIMESTAMPTZ, UNIQUE (portfolio_id, ticker, signal_date))
    """)
    database.reset_ensure_once()
    yield
    database.reset_ensure_once()
    monkeypatch.delenv("PGOPTIONS")
    _sql(f"DROP SCHEMA IF EXISTS {SCHEMA} CASCADE")


def _utc(*args):
    return datetime(*args, tzinfo=timezone.utc)


def _signal(ticker, **extra):
    return {"ticker": ticker, "market": "US", "current_price": 10, "price_gbp": 8,
            "signal_date": "2027-01-01", "reason": "Month-end rebalance", **extra}


def test_latest_run_in_the_window_is_read(old_table):
    start = _utc(2026, 12, 31, 16)
    first = database.get_momentum_signal_run(PORTFOLIO, start, _utc(2027, 1, 1, 12))
    assert (first["tickers_ranked"], first["latest_run_date"]) == (["AAA"], "2027-01-01")
    assert database.get_momentum_signal_run(PORTFOLIO, start, _utc(2027, 1, 2))["tickers_ranked"] == ["BBB"]
    assert database.get_momentum_signal_run(PORTFOLIO, _utc(2027, 1, 2), _utc(2027, 1, 3)) is None


def test_latest_run_date_counts_a_run_that_wrote_no_marker(old_table):
    """BLG-BE-207: a run with other settings saves signals but no marker. Exits must
    not be dated before it, or the Signals page's newest-date view hides them."""
    _sql(f"INSERT INTO signals (portfolio_id, ticker, signal_date) VALUES ('{PORTFOLIO}', 'TOP10', '2027-01-04')")
    run = database.get_momentum_signal_run(PORTFOLIO, _utc(2026, 12, 31, 16), _utc(2027, 1, 1, 12))
    assert (run["tickers_ranked"], run["latest_run_date"]) == (["AAA"], "2027-01-04")


def test_evaluation_is_saved_once(old_table):
    assert database.is_month_end_evaluated(PORTFOLIO, "2026-12-31") is False
    rows = database.save_month_end_evaluation(PORTFOLIO, 1, "2026-12-31", [_signal("WDC")])
    assert [r["status"] for r in rows] == ["exit_rebalance"]
    assert database.is_month_end_evaluated(PORTFOLIO, "2026-12-31") is True
    with pytest.raises(psycopg2.errors.UniqueViolation):
        database.save_month_end_evaluation(PORTFOLIO, 2, "2026-12-31", [_signal("NEW")])


def test_one_run_can_supply_two_month_ends(old_table):
    """ST-45 (v9.21): the UK's and the US's, when their last sessions differ."""
    database.save_month_end_evaluation(PORTFOLIO, 1, "2026-12-30", [_signal("GSK.L")])
    database.save_month_end_evaluation(PORTFOLIO, 1, "2026-12-31", [_signal("WDC")])
    assert database.is_month_end_evaluated(PORTFOLIO, "2026-12-30") is True
    assert database.is_month_end_evaluated(PORTFOLIO, "2026-12-31") is True
    run = database.get_momentum_signal_run(PORTFOLIO, _utc(2026, 12, 31, 16), _utc(2027, 1, 1, 12))
    assert (run["run_date"], run["tickers_ranked"], run["ranked_count"]) == ("2026-12-31", ["AAA"], 1)


def test_failure_part_way_saves_neither_signals_nor_mark(old_table):
    with pytest.raises(Exception):
        database.save_month_end_evaluation(
            PORTFOLIO, 1, "2026-12-31", [_signal("WDC"), _signal("BAD", current_price="not a number")])
    assert database.is_month_end_evaluated(PORTFOLIO, "2026-12-31") is False
    assert database.get_signals(PORTFOLIO) == []


def test_momentum_run_the_same_day_keeps_the_exit_signal(old_table):
    database.save_month_end_evaluation(PORTFOLIO, 1, "2026-12-31", [_signal("WDC")])
    data = {**_signal("WDC", reason=None), "rank": 3, "momentum_percent": 50, "atr_value": 1,
            "volatility": 1, "initial_stop": 5, "suggested_shares": 0, "allocation_gbp": 0,
            "total_cost": 0, "status": "already_held"}
    database.create_signal(PORTFOLIO, data)
    (row,) = database.get_signals(PORTFOLIO)
    assert (row["status"], row["reason"]) == ("exit_rebalance", "Month-end rebalance")
    # Sold since: the ticker is a new entry signal again and replaces the exit.
    database.create_signal(PORTFOLIO, {**data, "status": "new"})
    (row,) = database.get_signals(PORTFOLIO)
    assert (row["status"], row["reason"], row["rank"]) == ("new", None, 3)
    # An ordinary re-run still keeps the user's status.
    database.update_signal(str(row["id"]), {"status": "dismissed"})
    database.create_signal(PORTFOLIO, {**data, "status": "new", "rank": 2})
    (row,) = database.get_signals(PORTFOLIO)
    assert (row["status"], row["rank"]) == ("dismissed", 2)
    database.create_signal(PORTFOLIO, {**data, "ticker": "AAA"})
    database.create_signal(PORTFOLIO, {**data, "ticker": "AAA", "rank": 1})
    assert [r["rank"] for r in database.get_signals(PORTFOLIO, "already_held")] == [1]


def test_latest_run_is_the_newest_date_then_the_last_completed(old_table):
    # ST-01 (BLG-FEAT-105, v9.21): GET /positions' ranking fields.
    assert database.get_latest_momentum_signal_run(PORTFOLIO) == {
        "run_date": "2027-01-01", "tickers_ranked": ["BBB"]}
    _sql(f"""INSERT INTO {SCHEMA}.momentum_signal_runs (portfolio_id, run_date, completed_at, tickers_ranked)
             VALUES ('{PORTFOLIO}', '2027-01-01', '2027-01-01 21:00Z', '["CCC", "BBB"]'),
                    ('{PORTFOLIO}', '2026-12-30', '2027-01-02 09:00Z', '["OLD"]')""")
    assert database.get_latest_momentum_signal_run(PORTFOLIO)["tickers_ranked"] == ["CCC", "BBB"]
    assert database.get_latest_momentum_signal_run("00000000-0000-0000-0000-000000000002") is None
