"""
ST-28 (BLG-SPEC-206, EPIC-05, v9.20): real-Postgres test for
database.ensure_exit_reason_checks() (data_model.md DS-47).

Starts from DS-34's six-value CHECKs on positions and trade_history, runs the
real startup step, then:
  - both CHECKs are re-created and accept 'Rebalance Exit'
  - an unlisted value (the short label 'Rebalance') is still rejected, and NULL is accepted
  - a second run changes nothing (no constraint re-created)
  - a table with no exit_reason CHECK is left without one
  - with another transaction holding a lock on positions, the step gives up
    after its lock_timeout instead of queueing (code review, ST-28)

Phase B only: skipped when DATABASE_URL is a stub. Runs in a dedicated schema
(search_path through PGOPTIONS), dropped before and after. Never point this at
a shared database.
"""
import os
import sys
from pathlib import Path

import pytest

psycopg2 = pytest.importorskip("psycopg2")

ROOT = Path(__file__).parent.parent
_DATABASE_URL = os.getenv("DATABASE_URL", "")
pytestmark = pytest.mark.skipif(
    "stub" in _DATABASE_URL.lower() or not _DATABASE_URL,
    reason="Phase A — DATABASE_URL is a stub; the exit_reason CHECK test needs real Postgres (Phase B)",
)

SCHEMA = "st28_exit_reason_checks_it"
PGOPTIONS = f"-c search_path={SCHEMA}"

from tests._real_database import load_real_database  # noqa: E402

sys.path.insert(0, str(ROOT / "backend"))
database = load_real_database("database_real_for_st28_exit_reason")

DS34_VALUES = ("'Stop Loss Hit', 'Trailing Stop', 'Risk-Off Signal', "
               "'Manual Exit', 'Target Reached', 'Partial Profit Taking'")
DS34_SCHEMA = f"""
CREATE TABLE positions (id SERIAL PRIMARY KEY, exit_reason VARCHAR(50),
    CONSTRAINT chk_positions_exit_reason CHECK (exit_reason IS NULL OR exit_reason IN ({DS34_VALUES})));
CREATE TABLE trade_history (id SERIAL PRIMARY KEY, exit_reason VARCHAR(100),
    CONSTRAINT chk_trade_history_exit_reason CHECK (exit_reason IS NULL OR exit_reason IN ({DS34_VALUES})));
"""


def _connect():
    return psycopg2.connect(database._clean_db_url(_DATABASE_URL), options=PGOPTIONS)


def _drop_schema():
    conn = psycopg2.connect(database._clean_db_url(_DATABASE_URL))
    try:
        with conn.cursor() as cur:
            cur.execute(f"DROP SCHEMA IF EXISTS {SCHEMA} CASCADE")
        conn.commit()
    finally:
        conn.close()


def _make_schema(ddl):
    _drop_schema()
    conn = _connect()
    with conn.cursor() as cur:
        cur.execute(f"CREATE SCHEMA {SCHEMA}")
        cur.execute(f"SET search_path TO {SCHEMA}")
        cur.execute(ddl)
    conn.commit()
    conn.close()


@pytest.fixture
def ds34_schema(monkeypatch):
    _make_schema(DS34_SCHEMA)
    monkeypatch.setenv("PGOPTIONS", PGOPTIONS)
    yield
    _drop_schema()


def _insert(table, value):
    conn = _connect()
    try:
        with conn.cursor() as cur:
            cur.execute(f"INSERT INTO {table} (exit_reason) VALUES (%s)", (value,))
        conn.commit()
    finally:
        conn.close()


def _constraint_oids():
    conn = _connect()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT conname, oid FROM pg_constraint WHERE conname IN "
                        "('chk_positions_exit_reason', 'chk_trade_history_exit_reason')")
            return dict(cur.fetchall())
    finally:
        conn.close()


@pytest.mark.parametrize("table", ["positions", "trade_history"])
def test_ds34_check_rejects_rebalance_exit_before_the_step(ds34_schema, table):
    with pytest.raises(psycopg2.errors.CheckViolation):
        _insert(table, "Rebalance Exit")


def test_step_recreates_both_checks_and_they_accept_rebalance_exit(ds34_schema):
    updated = database.ensure_exit_reason_checks()
    assert sorted(updated) == ["chk_positions_exit_reason", "chk_trade_history_exit_reason"]
    for table in ("positions", "trade_history"):
        _insert(table, "Rebalance Exit")
        _insert(table, None)
        with pytest.raises(psycopg2.errors.CheckViolation):
            _insert(table, "Rebalance")


def test_second_run_changes_nothing(ds34_schema):
    database.ensure_exit_reason_checks()
    before = _constraint_oids()
    assert database.ensure_exit_reason_checks() == []
    assert _constraint_oids() == before


def test_table_without_a_check_is_left_without_one(monkeypatch):
    _make_schema("CREATE TABLE positions (id SERIAL PRIMARY KEY, exit_reason VARCHAR(50));"
                 "CREATE TABLE trade_history (id SERIAL PRIMARY KEY, exit_reason VARCHAR(100));")
    monkeypatch.setenv("PGOPTIONS", PGOPTIONS)
    try:
        assert database.ensure_exit_reason_checks() == []
        assert _constraint_oids() == {}
    finally:
        _drop_schema()


def test_step_fails_fast_when_another_transaction_holds_the_table(ds34_schema):
    import time
    holder = _connect()
    try:
        with holder.cursor() as cur:
            cur.execute("LOCK TABLE positions IN ROW EXCLUSIVE MODE")  # an in-flight write
        started = time.monotonic()
        with pytest.raises(psycopg2.errors.LockNotAvailable):
            database.ensure_exit_reason_checks()
        assert time.monotonic() - started < 15
    finally:
        holder.rollback()
        holder.close()
    # Nothing was changed: the old CHECK still rejects the new value.
    with pytest.raises(psycopg2.errors.CheckViolation):
        _insert("positions", "Rebalance Exit")
