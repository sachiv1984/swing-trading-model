"""ST-38 (BLG-BE-257, v9.22): connection reuse, page lookups and request timing."""
import ast
import os
import sys
import threading
import time
import uuid
from pathlib import Path
from unittest.mock import MagicMock

import psycopg2
import pytest

import db_pool
from tests._real_database import load_real_database
from utils import pricing
from utils.request_timing import timed, track_request

BACKEND = Path(__file__).resolve().parent.parent / "backend"
_URL = os.environ.get("DATABASE_URL", "")


def _reachable():
    try:
        psycopg2.connect(_URL, connect_timeout=2).close()
        return True
    except Exception:
        return False


needs_postgres = pytest.mark.skipif(not _reachable(), reason="needs a real Postgres (CI Phase B)")


# --- no endpoint may block the event loop -----------------------------------

def test_async_endpoints_await_something():
    """An `async def` endpoint that never awaits runs its database calls on the
    event loop, so every other request waits for it. Declare it `def`."""
    blocking = []
    for path in [BACKEND / "main.py", *sorted((BACKEND / "routers").glob("*.py"))]:
        for node in ast.parse(path.read_text()).body:
            if not isinstance(node, ast.AsyncFunctionDef):
                continue
            if any(isinstance(n, (ast.Await, ast.AsyncFor, ast.AsyncWith)) for n in ast.walk(node)):
                continue
            blocking.append(f"{path.name}:{node.name}")
    # Drains an in-memory rate limiter; no I/O.
    assert blocking == ["test.py:rate_limit_scenarios"]


# --- pool --------------------------------------------------------------------

def _database():
    database = load_real_database("database_real_for_test_db_pool")
    database.DATABASE_URL = _URL
    return database


def _pid(database):
    with database.get_db() as conn, conn.cursor() as cur:
        cur.execute("SELECT pg_backend_pid() AS pid")
        return cur.fetchone()["pid"]


@needs_postgres
def test_a_finished_connection_is_used_again():
    database = _database()
    assert _pid(database) == _pid(database)


@needs_postgres
def test_nested_calls_get_different_connections():
    database = _database()
    with database.get_db() as outer:
        with database.get_db() as inner:
            assert outer is not inner


@needs_postgres
def test_an_error_rolls_back_and_the_connection_stays_usable():
    database = _database()
    with database.get_db() as conn, conn.cursor() as cur:
        cur.execute("CREATE TABLE IF NOT EXISTS st38_pool (n INT)")
        cur.execute("DELETE FROM st38_pool")
    try:
        with pytest.raises(ZeroDivisionError):
            with database.get_db() as conn, conn.cursor() as cur:
                cur.execute("INSERT INTO st38_pool VALUES (1)")
                1 / 0
        with database.get_db() as conn, conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) AS n FROM st38_pool")
            assert cur.fetchone()["n"] == 0
    finally:
        with database.get_db() as conn, conn.cursor() as cur:
            cur.execute("DROP TABLE st38_pool")


@needs_postgres
@pytest.mark.parametrize("idle_for", [0, db_pool.CHECK_AFTER_SECONDS + 1])
def test_a_connection_the_server_closed_is_replaced(idle_for, monkeypatch):
    database = _database()
    dead = _pid(database)
    admin = psycopg2.connect(_URL)
    admin.autocommit = True
    admin.cursor().execute("SELECT pg_terminate_backend(%s)", (dead,))
    admin.close()
    time.sleep(0.2)
    now = time.monotonic
    monkeypatch.setattr(db_pool.time, "monotonic", lambda: now() + idle_for)
    assert _pid(database) != dead


@needs_postgres
def test_no_more_than_max_idle_are_kept():
    database = _database()
    held = [database.get_db() for _ in range(db_pool.MAX_IDLE + 3)]
    for ctx in held:
        ctx.__enter__()
    for ctx in held:
        ctx.__exit__(None, None, None)
    assert len(db_pool._idle) == db_pool.MAX_IDLE


@needs_postgres
def test_connections_not_needed_for_ten_minutes_are_closed(monkeypatch):
    database = _database()
    clock = [1000.0]
    monkeypatch.setattr(db_pool.time, "monotonic", lambda: clock[0])
    held = [database.get_db() for _ in range(4)]
    conns = [h.__enter__() for h in held]
    for h in held:
        h.__exit__(None, None, None)
    for _ in range(3):   # light traffic keeps one in use
        clock[0] += db_pool.MAX_IDLE_SECONDS / 2
        with database.get_db():
            pass
    assert len(db_pool._idle) == 1
    assert sum(not c.closed for c in conns) == 1


@needs_postgres
def test_shared_reads_use_one_connection_and_an_error_does_not_poison_it():
    database = _database()
    with db_pool.shared_reads():
        first = _pid(database)
        with pytest.raises(psycopg2.Error):
            with database.get_db() as conn, conn.cursor() as cur:
                cur.execute("SELECT * FROM no_such_table_st38")
        assert _pid(database) == first
    # Handed back in the normal mode: the next user's writes are transactional.
    with database.get_db() as conn:
        assert conn.autocommit is False


@needs_postgres
def test_a_schema_step_inside_shared_reads_keeps_its_own_transaction():
    database = _database()
    with db_pool.shared_reads():
        shared = _pid(database)
        assert db_pool.unshared(lambda: _pid(database))() != shared


@needs_postgres
def test_an_unanswered_connection_cannot_hold_a_request_for_minutes():
    database = _database()
    with database.get_db() as conn:
        settings = conn.info.dsn_parameters
    assert settings["tcp_user_timeout"] == "5000"
    assert settings["keepalives_idle"] == "30"


@needs_postgres
def test_splits_are_applied_inside_shared_reads():
    """Postgres refuses SAVEPOINT on the block's autocommit connection; the lookup
    then failed silently and the page showed pre-split shares."""
    database = _database()
    position, portfolio = str(uuid.uuid4()), str(uuid.uuid4())
    with psycopg2.connect(_URL) as admin, admin.cursor() as cur:
        cur.execute("CREATE TABLE positions (id UUID PRIMARY KEY, portfolio_id UUID, status TEXT, shares NUMERIC,"
                    " entry_price NUMERIC, entry_date DATE)")
        cur.execute("INSERT INTO positions VALUES (%s, %s, 'open', 10, 100, '2026-01-05')", (position, portfolio))
    try:
        database.ensure_position_split_adjustments_table()
        with psycopg2.connect(_URL) as admin, admin.cursor() as cur:
            cur.execute("INSERT INTO position_split_adjustments (position_id, ratio, effective_date, source,"
                        " confirmed_at, shares_before, shares_after) VALUES (%s, 2, '2026-02-02', 'test', NOW(), 10, 20)",
                        (position,))
        alone = database.get_positions(portfolio, "open")
        with db_pool.shared_reads():
            assert database.get_positions(portfolio, "open") == alone
            with database.get_db() as conn:
                assert database.get_pending_split_position_ids(portfolio, conn=conn) == set()
        assert float(alone[0]["shares"]) == 20
        with psycopg2.connect(_URL) as admin, admin.cursor() as cur:
            cur.execute("UPDATE position_split_adjustments SET confirmed_at = NULL")
        with db_pool.shared_reads(), database.get_db() as conn:
            assert database.get_pending_split_position_ids(portfolio, conn=conn) == {position}
    finally:
        db_pool.close_all()
        with psycopg2.connect(_URL) as admin, admin.cursor() as cur:
            cur.execute("DROP TABLE IF EXISTS position_split_adjustments, positions CASCADE")


def test_a_stand_in_connection_is_closed_not_kept():
    conn = MagicMock()
    db_pool.release("dsn", conn)
    conn.close.assert_called_once()
    assert db_pool._idle == []


@needs_postgres
def test_health_reports_ai_journal_figures(monkeypatch):
    """Rows are dicts; reading them by position made the section always unavailable."""
    from services import health_service
    database = _database()
    monkeypatch.setattr(sys.modules["database"], "get_db", database.get_db)
    with db_pool.shared_reads(), database.get_db() as conn, conn.cursor() as cur:
        cur.execute("CREATE TEMP TABLE ai_audit_log (invoked_at TIMESTAMPTZ, summary_produced BOOLEAN, duration_ms INT)")
        try:
            cur.execute("""INSERT INTO ai_audit_log VALUES (NOW(), TRUE, 100), (NOW(), FALSE, 900),
                           (NOW() - INTERVAL '3 days', TRUE, 5000)""")
            assert health_service.get_ai_journal_health() == {
                "usage_rate": round(2 / 7, 4), "error_rate": 0.5, "p95_latency_ms": 900}
        finally:
            cur.execute("DROP TABLE ai_audit_log")


# --- page lookups --------------------------------------------------------------

def test_page_prices_are_fetched_at_the_same_time_and_in_order():
    barrier = threading.Barrier(3, timeout=5)  # passes only if all three overlap

    def fetch(ticker, market):
        barrier.wait()
        return {"A": 1.0, "B": None, "C": 3.0}[ticker]

    rows = [{"ticker": t, "market": "US"} for t in "ABC"]
    assert pricing.get_page_prices(rows, fetch) == [1.0, None, 3.0]


def test_page_prices_are_shared_for_30_seconds(monkeypatch):
    fetch = MagicMock(side_effect=[1.0, 2.0])
    rows = [{"ticker": "A", "market": "US"}] * 2
    assert pricing.get_page_prices(rows, fetch) == [1.0, 1.0]
    assert pricing.get_page_prices(rows, fetch) == [1.0, 1.0]
    now = time.monotonic
    monkeypatch.setattr(pricing.time, "monotonic", lambda: now() + pricing.PAGE_PRICE_TTL_SECONDS + 1)
    assert pricing.get_page_prices(rows, fetch) == [2.0, 2.0]


def test_a_missing_price_is_tried_again_by_the_next_request():
    fetch = MagicMock(side_effect=[None, 2.0])
    rows = [{"ticker": "A", "market": "US"}]
    assert pricing.get_page_prices(rows, fetch) == [None]
    assert pricing.get_page_prices(rows, fetch) == [2.0]


def test_a_failed_lookup_is_raised_and_not_kept():
    fetch = MagicMock(side_effect=[ValueError("down"), 5.0])
    with pytest.raises(ValueError):
        pricing.parallel_lookups(fetch, [("A", "US")])
    assert pricing.parallel_lookups(fetch, [("A", "US")]) == [5.0]


def test_lookups_finish_when_no_thread_can_be_started(monkeypatch):
    """Their results are already in the shared cache, so another request would wait
    for ever for one that never ran."""
    workers = MagicMock()
    workers.submit.side_effect = RuntimeError("can't start new thread")
    monkeypatch.setattr(pricing, "_page_workers", workers)
    rows = [{"ticker": t, "market": "US"} for t in "ABC"]
    fetch = MagicMock(side_effect=lambda ticker, market: ord(ticker))
    assert pricing.get_page_prices(rows, fetch) == [65, 66, 67]
    assert pricing.get_page_prices(rows, fetch) == [65, 66, 67]
    assert fetch.call_count == 3


# --- timing ----------------------------------------------------------------------

def test_server_timing_adds_up_each_part():
    with track_request() as timing:
        for _ in range(2):
            with timed("db"):
                time.sleep(0.01)
    header = timing.header()
    assert header.startswith("total;dur=")
    assert 'connect;dur=0.0;desc="0"' in header
    assert 'desc="2"' in header.split("db;")[1]


def test_timing_outside_a_request_does_nothing():
    with timed("db"):
        pass
