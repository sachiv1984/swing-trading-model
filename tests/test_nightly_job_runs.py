"""
ST-13 (BLG-OPS-239, EPIC-02, v9.21): a nightly job's last run survives a
restart (data_model.md DS-48, GET /health/scheduler).

The service tests fake the two database functions with the row shape
get_nightly_job_runs() returns. The restart tests at the end need real Postgres
(Phase B) and run in a dedicated schema, dropped before and after.
"""
import math
import os
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

import pytest

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "backend"))

from services import health_service  # noqa: E402

NEVER_RUN = {"last_run_utc": None, "last_status": "never_run", "last_error": None, "detail": None}


def _restart():
    """What a new process starts with."""
    for state in health_service._nightly_job_status.values():
        state.update(NEVER_RUN)


@pytest.fixture(autouse=True)
def fresh_process():
    _restart()
    yield
    _restart()


def _health(rows):
    with patch.object(health_service, "get_nightly_job_runs", return_value=rows):
        return health_service.get_scheduler_health()


def _row(when, status="ok", job="trailing_stop", error=None, detail=None):
    return {"job_name": job, "last_run_utc": when, "last_status": status, "last_error": error, "detail": detail}


RAN_AT = datetime(2026, 12, 23, 2, 39, 4, tzinfo=timezone.utc)


def test_stored_run_is_reported_after_a_restart():
    health = _health([_row(RAN_AT, detail={"updated": 1})])
    assert health["jobs"]["trailing_stop"] == {
        "last_run_utc": "2026-12-23T02:39:04+00:00", "last_status": "ok", "last_error": None, "detail": {"updated": 1},
    }
    assert health["jobs"]["risk_off_alerts"] == NEVER_RUN
    assert health["status_source"] == "database"
    assert health["overall_status"] == "ok"


def test_stored_failure_keeps_the_scheduler_degraded_after_a_restart():
    health = _health([_row(RAN_AT, "error", error="no portfolio")])
    assert health["overall_status"] == "degraded"
    assert health["jobs"]["trailing_stop"]["last_error"] == "no portfolio"


def test_a_job_name_no_longer_tracked_is_ignored():
    assert "retired_job" not in _health([_row(RAN_AT, job="retired_job")])["jobs"]


def test_unreadable_table_falls_back_to_this_process_and_says_so():
    with patch.object(health_service, "save_nightly_job_run"):
        health_service.record_nightly_job("trailing_stop", "ok", detail={"updated": 2})
    with patch.object(health_service, "get_nightly_job_runs", side_effect=RuntimeError("down")):
        health = health_service.get_scheduler_health()
    assert health["status_source"] == "memory"
    assert health["jobs"]["trailing_stop"]["last_status"] == "ok"
    assert "could not be read" in health["note"]


def test_a_failed_write_neither_raises_nor_hides_the_run(caplog):
    with patch.object(health_service, "save_nightly_job_run", side_effect=RuntimeError("down")):
        health_service.record_nightly_job("trailing_stop", "error", error="boom")
    assert "not stored (trailing_stop, error)" in caplog.text
    # The table still holds the previous night: the newer run in memory wins.
    job = _health([_row(datetime.now(timezone.utc) - timedelta(days=1))])["jobs"]["trailing_stop"]
    assert (job["last_status"], job["last_error"]) == ("error", "boom")


def test_an_unknown_job_is_not_stored():
    with patch.object(health_service, "save_nightly_job_run") as save:
        health_service.record_nightly_job("not_a_job", "ok")
    save.assert_not_called()


@pytest.mark.parametrize("detail, stored", [
    (None, None),
    ({}, "{}"),
    ({"updated": 3}, '{"updated": 3}'),
    ({"on": date(2026, 12, 23)}, '{"on": "2026-12-23"}'),
    ({"atr": math.nan}, None),
    ({"atr": math.inf}, None),
])
def test_detail_is_stored_as_valid_json_or_not_at_all(detail, stored):
    assert health_service._detail_json(detail) == stored


# --- Real Postgres (Phase B) -------------------------------------------------

_DATABASE_URL = os.getenv("DATABASE_URL", "")
needs_postgres = pytest.mark.skipif(
    "stub" in _DATABASE_URL.lower() or not _DATABASE_URL,
    reason="Phase A — DATABASE_URL is a stub; this test needs real Postgres (Phase B)",
)
SCHEMA = "st_13_nightly_jobs_it"


@pytest.fixture
def stored(monkeypatch):
    psycopg2 = pytest.importorskip("psycopg2")
    from tests._real_database import load_real_database
    database = load_real_database("database_real_for_st_13")

    def sql(statement):
        conn = psycopg2.connect(database._clean_db_url(_DATABASE_URL))
        try:
            with conn.cursor() as cur:
                cur.execute(statement)
            conn.commit()
        finally:
            conn.close()

    sql(f"DROP SCHEMA IF EXISTS {SCHEMA} CASCADE; CREATE SCHEMA {SCHEMA}")
    monkeypatch.setenv("PGOPTIONS", f"-c search_path={SCHEMA}")
    monkeypatch.setattr(health_service, "save_nightly_job_run", database.save_nightly_job_run)
    monkeypatch.setattr(health_service, "get_nightly_job_runs", database.get_nightly_job_runs)
    database.reset_ensure_once()
    yield database
    database.reset_ensure_once()
    monkeypatch.delenv("PGOPTIONS")
    sql(f"DROP SCHEMA IF EXISTS {SCHEMA} CASCADE")


@needs_postgres
def test_restart_reports_the_real_last_run(stored):
    """AC 1: what one process recorded, the next one reports."""
    before = health_service.get_scheduler_health()  # creates the table
    assert before["status_source"] == "database"
    assert before["jobs"]["trailing_stop"] == NEVER_RUN

    health_service.record_nightly_job("trailing_stop", "ok", detail={"updated": 1, "splits": {"checked": 1}})
    recorded = health_service.get_scheduler_health()["jobs"]["trailing_stop"]
    _restart()
    stored.reset_ensure_once()
    after = health_service.get_scheduler_health()
    assert after["jobs"]["trailing_stop"] == recorded
    assert after["jobs"]["trailing_stop"]["detail"] == {"updated": 1, "splits": {"checked": 1}}

    health_service.record_nightly_job("trailing_stop", "error", error="no portfolio")
    _restart()
    job = health_service.get_scheduler_health()["jobs"]["trailing_stop"]
    assert (job["last_status"], job["last_error"], job["detail"]) == ("error", "no portfolio", None)


@needs_postgres
def test_schema_setup_runs_once_per_process(stored):
    for ensure in (stored.ensure_nightly_job_runs_table, stored.ensure_momentum_signal_runs_table):
        assert hasattr(ensure, "__wrapped__") and not hasattr(ensure.__wrapped__, "__wrapped__")


@needs_postgres
def test_an_older_run_never_replaces_a_newer_one(stored):
    stored.save_nightly_job_run("trailing_stop", RAN_AT, "ok", None, None)
    stored.save_nightly_job_run("trailing_stop", RAN_AT - timedelta(hours=1), "error", "late write", None)
    (row,) = stored.get_nightly_job_runs()
    assert (row["last_run_utc"], row["last_status"]) == (RAN_AT, "ok")
