"""
ST-75 (EPIC-05, v9.22, BLG-OPS-247): the daily clean-up, POST /ops/purge-audit-logs,
deletes AI output samples older than 90 days and keeps newer ones, against a real
Postgres.

Phase B only: skipped when DATABASE_URL is a stub or unreachable (Phase A), like
tests/test_weekly_digest_postgres.py. Each test uses its own schema, dropped
afterwards. Never point this at a shared database.
"""
import os
import sys
import uuid
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import patch

import pytest

psycopg2 = pytest.importorskip("psycopg2")
from psycopg2.extras import RealDictCursor  # noqa: E402

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "backend"))
from tests._real_database import load_real_database  # noqa: E402
from routers.cost_monitoring import purge_audit_logs  # noqa: E402

DB_URL = os.environ.get("DATABASE_URL", "")
NAMES = [f"{kind}_{table}" for kind in ("purge", "count") for table in (
    "gemini_audit_log_older_than_90_days", "claude_audit_log_older_than_730_days",
    "api_call_log_older_than_90_days", "ai_output_boundary_samples_older_than_90_days")]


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


@pytest.fixture
def clean_up():
    """(run the clean-up, run SQL) in a schema of the test's own."""
    name = f"st75_{uuid.uuid4().hex[:8]}"
    admin = _connect()
    admin.autocommit = True
    cur = admin.cursor()
    cur.execute(f"CREATE SCHEMA {name}")
    cur.execute(f"SET search_path TO {name}")
    database = load_real_database(f"database_real_{name}")

    @contextmanager
    def get_db():
        conn = _connect()
        try:
            with conn.cursor() as c:
                c.execute(f"SET search_path TO {name}")
            conn.commit()
            yield conn
        finally:
            conn.close()

    def run():
        with patch.object(database, "get_db", get_db), patch.multiple(
                "database", create=True, **{n: getattr(database, n) for n in NAMES}):
            return purge_audit_logs()["data"]

    def sql(text):
        cur.execute(text)
        return cur.fetchall() if cur.description else None

    def add_samples():
        with patch.object(database, "get_db", get_db):
            database.ensure_ai_output_boundary_samples_table()
        for age in ("200 days", "90 days 1 hour", "89 days 23 hours", "1 hour"):
            sql("INSERT INTO ai_output_boundary_samples (feature, output_text, sampled_at) "
                f"VALUES ('chat', '{age}', NOW() - INTERVAL '{age}')")

    try:
        yield run, sql, add_samples
    finally:
        cur.execute(f"DROP SCHEMA {name} CASCADE")
        admin.close()


def test_samples_older_than_90_days_go_and_newer_ones_stay(clean_up):
    run, sql, add_samples = clean_up
    add_samples()
    data = run()
    assert data["ai_output_boundary_samples_rows_deleted"] == 2
    assert data["possible_silent_failure"] == []
    left = sql("SELECT output_text FROM ai_output_boundary_samples")
    assert {row["output_text"] for row in left} == {"89 days 23 hours", "1 hour"}
    assert run()["ai_output_boundary_samples_rows_deleted"] == 0


def test_a_purge_that_cannot_delete_is_reported(clean_up):
    run, sql, add_samples = clean_up
    add_samples()
    sql("CREATE RULE no_delete AS ON DELETE TO ai_output_boundary_samples DO INSTEAD NOTHING")
    data = run()
    assert data["ai_output_boundary_samples_rows_deleted"] == 0
    assert data["possible_silent_failure"] == ["ai_output_boundary_samples"]


def test_before_the_first_sample_the_missing_table_is_not_a_failure(clean_up):
    run, _, _ = clean_up
    data = run()
    assert data["ai_output_boundary_samples_rows_deleted"] == 0
    assert "ai_output_boundary_samples" not in data["possible_silent_failure"]
