"""
ST-20 (BLG-OPS-226, EPIC-04, v9.20): `get_yahoo_token_results` against a real
Postgres. It returns the latest refused and the latest successful Yahoo
session-token request ("getcrumb") inside the window, which utils/yahoo_info
reads so its token back-off survives a restart.

Rows either side of the 24 h boundary, other Yahoo paths and other services
must not count.

Phase B only: skipped when DATABASE_URL is a stub or unreachable (Phase A),
like tests/test_settings_change_log_postgres.py. Each test uses its own
schema, dropped afterwards. Never point this at a shared database.
"""
import os
import sys
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

psycopg2 = pytest.importorskip("psycopg2")
from psycopg2.extras import RealDictCursor  # noqa: E402

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "backend"))
from tests._real_database import load_real_database  # noqa: E402

DB_URL = os.environ.get("DATABASE_URL", "")


def _connect():
    return psycopg2.connect(DB_URL, cursor_factory=RealDictCursor, connect_timeout=3)


def _db_available():
    if not DB_URL or "stub" in DB_URL:
        return False
    try:
        _connect().close()
        return True
    except Exception:
        return False


pytestmark = pytest.mark.skipif(not _db_available(), reason="needs a reachable Postgres (CI Phase B)")

# Columns per data_model.md api_call_log (DS-36).
TABLE = """
CREATE TABLE api_call_log (
    id SERIAL PRIMARY KEY,
    service TEXT NOT NULL,
    endpoint TEXT NOT NULL,
    session_id TEXT,
    called_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    success BOOLEAN NOT NULL,
    feature TEXT
);
"""
CRUMB = "/v1/test/getcrumb"


@pytest.fixture
def scratch():
    name = f"st20_{uuid.uuid4().hex[:8]}"
    admin = _connect()
    admin.autocommit = True
    with admin.cursor() as cur:
        cur.execute(f"CREATE SCHEMA {name}")
        cur.execute(f"SET search_path TO {name}")
        cur.execute(TABLE)
    conn = _connect()
    with conn.cursor() as cur:
        cur.execute(f"SET search_path TO {name}")
    conn.commit()
    database = load_real_database(f"database_real_{name}")
    try:
        yield database, conn
    finally:
        conn.close()
        with admin.cursor() as cur:
            cur.execute(f"DROP SCHEMA {name} CASCADE")
        admin.close()


def _insert(conn, rows):
    """rows: (service, endpoint, success, age)."""
    with conn.cursor() as cur:
        cur.executemany(
            "INSERT INTO api_call_log (service, endpoint, success, called_at) "
            "VALUES (%s, %s, %s, NOW() - %s::interval)",
            rows,
        )
    conn.commit()


def _ages(times):
    now = datetime.now(timezone.utc)
    return [round((now - t).total_seconds() / 3600, 2) for t in times]


def _read(database, conn, hours=30):
    return database.get_yahoo_token_results(hours, conn=conn)


def test_empty_log_returns_no_success_and_no_refusals(scratch):
    database, conn = scratch
    assert _read(database, conn) == {"last_ok": None, "refusals": []}


def test_refusals_after_the_latest_success_inside_the_window(scratch):
    database, conn = scratch
    _insert(conn, [
        ("yahoo", CRUMB, False, "22 hours"),       # before the latest success: dropped
        ("yahoo", CRUMB, True, "20 hours"),        # latest success
        ("yahoo", CRUMB, False, "10 hours"),
        ("yahoo", CRUMB, False, "2 hours"),
        ("yahoo", CRUMB, True, "31 hours"),        # outside the window
        ("yahoo", CRUMB, False, "30 hours 1 minute"),
        ("yahoo", "/v10/finance/quoteSummary/WDC", False, "1 minute"),  # not the token request
        ("yahoo", "/v1/test/getcrumb/extra", True, "1 minute"),         # not the exact path
        ("alpaca_data", CRUMB, True, "1 minute"),                        # not Yahoo
    ])
    result = _read(database, conn)
    assert _ages([result["last_ok"]]) == [20.0]
    assert _ages(result["refusals"]) == [10.0, 2.0]          # oldest first
    assert all(t.tzinfo is not None for t in result["refusals"])


def test_no_success_in_the_window_returns_every_refusal(scratch):
    database, conn = scratch
    _insert(conn, [("yahoo", CRUMB, False, "29 hours"), ("yahoo", CRUMB, False, "1 hour")])
    result = _read(database, conn)
    assert result["last_ok"] is None
    assert _ages(result["refusals"]) == [29.0, 1.0]


def test_a_success_after_every_refusal_leaves_none(scratch):
    database, conn = scratch
    _insert(conn, [("yahoo", CRUMB, False, "5 hours"), ("yahoo", CRUMB, True, "1 hour")])
    assert _read(database, conn)["refusals"] == []


def test_at_most_the_latest_500_refusals(scratch):
    database, conn = scratch
    _insert(conn, [("yahoo", CRUMB, False, f"{i} minutes") for i in range(1, 521)])
    refusals = _read(database, conn)["refusals"]
    assert len(refusals) == 500
    assert refusals == sorted(refusals)
    assert _ages([refusals[-1]]) == [round(1 / 60, 2)]       # the newest is kept


def test_window_length_is_the_argument(scratch):
    database, conn = scratch
    _insert(conn, [("yahoo", CRUMB, False, "3 hours")])
    assert _read(database, conn, hours=2)["refusals"] == []
    assert len(_read(database, conn, hours=4)["refusals"]) == 1


def test_its_own_connection_reads_with_the_timeout_parameters(scratch, monkeypatch):
    """With no conn it opens its own connection (connect, TCP and keepalive
    limits libpq must accept) and leaves no transaction or setting behind."""
    database, conn = scratch
    _insert(conn, [("yahoo", CRUMB, False, "1 hour")])
    with conn.cursor() as cur:
        cur.execute("SHOW search_path")
        schema = cur.fetchone()["search_path"]
    conn.commit()
    sep = "&" if "?" in DB_URL else "?"
    monkeypatch.setattr(database, "DATABASE_URL", f"{DB_URL}{sep}options=-csearch_path%3D{schema}")
    assert _ages(database.get_yahoo_token_results(30)["refusals"]) == [1.0]


def test_statement_timeout_does_not_outlive_the_read(scratch):
    database, conn = scratch
    _read(database, conn)
    assert conn.get_transaction_status() == psycopg2.extensions.TRANSACTION_STATUS_IDLE
    with conn.cursor() as cur:
        cur.execute("SHOW statement_timeout")
        assert cur.fetchone()["statement_timeout"] == "0"
