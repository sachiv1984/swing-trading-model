"""The migration runner and the scheduled jobs' login on a real Postgres (BLG-OPS-256).

Phase B only, in a database of its own, which is dropped afterwards."""
import os
import shutil
import sys
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

import pytest

psycopg2 = pytest.importorskip("psycopg2")

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import db_migration as m  # noqa: E402

URL = os.getenv("DATABASE_URL", "")
pytestmark = pytest.mark.skipif("stub" in URL.lower() or not URL, reason="Phase A: needs a real Postgres")

NAME = "20270101_001_add_note.sql"
HEADER = ("-- Migration: 20270101_001_add_note.sql\n-- Description: d\n-- Author: a\n-- Date: 2027-01-01\n"
          "-- Reversible: Yes\n-- Risk assessment: Low\n")


def execute(url, sql, fetch=False):
    conn = psycopg2.connect(url)
    conn.autocommit = True
    try:
        with conn.cursor() as cur:
            cur.execute(sql)
            return cur.fetchall() if fetch else None
    finally:
        conn.close()


@pytest.fixture
def database(monkeypatch):
    made = []

    def make(variable):
        name = f"mig_{uuid.uuid4().hex[:12]}"
        execute(URL, f"CREATE DATABASE {name}")
        made.append(name)
        url = urlunsplit(urlsplit(URL)._replace(path=f"/{name}"))
        monkeypatch.setenv(variable, url)
        return url
    yield make
    for name in made:
        execute(URL, f"DROP DATABASE {name} WITH (FORCE)")


@pytest.fixture
def write(tmp_path, monkeypatch):
    monkeypatch.setattr(m, "DIRECTORY", tmp_path)

    def _write(up="ALTER TABLE t ADD COLUMN note TEXT;", down="ALTER TABLE t DROP COLUMN note;"):
        (tmp_path / NAME).write_text(HEADER + up)
        (tmp_path / NAME.replace(".sql", ".down.sql")).write_text(down)
        return NAME
    return _write


def columns(url):
    return [r[0] for r in execute(url, "SELECT column_name FROM information_schema.columns WHERE table_schema='public' AND table_name='t' ORDER BY 1", True)]


def test_apply_then_rollback_and_neither_twice(database, write):
    url = database("TARGET")
    execute(url, "CREATE TABLE t (id INT)")
    name = write()
    assert m.run(name, "rollback", "TARGET") == "nothing to do: not applied here"
    assert m.run(name, "apply", "TARGET", m.load(name)[2], "7") == "applied"
    assert columns(url) == ["id", "note"]
    assert execute(url, "SELECT filename, run_id FROM migration_log.applied", True) == [(name, "7")]
    assert m.run(name, "apply", "TARGET") == "nothing to do: already applied"
    assert m.run(name, "rollback", "TARGET") == "rolled back"
    assert columns(url) == ["id"]
    assert execute(url, "SELECT * FROM migration_log.applied", True) == []


def test_a_failure_part_way_changes_nothing(database, write):
    url = database("TARGET")
    execute(url, "CREATE TABLE t (id INT)")
    with pytest.raises(psycopg2.Error):
        m.run(write("ALTER TABLE t ADD COLUMN note TEXT; ALTER TABLE missing ADD COLUMN x INT;"), "apply", "TARGET")
    assert columns(url) == ["id"]
    assert execute(url, "SELECT to_regclass('migration_log.applied')", True) == [(None,)]


def test_a_changed_file_is_refused(database, write):
    url = database("TARGET")
    execute(url, "CREATE TABLE t (id INT)")
    checked = m.load(write())[2]
    with pytest.raises(m.Refused, match="not the one"):
        m.run(write("ALTER TABLE t ADD COLUMN other TEXT;"), "apply", "TARGET", checked)
    m.run(write(), "apply", "TARGET")
    with pytest.raises(m.Refused, match="different version"):
        m.run(write("ALTER TABLE t ADD COLUMN other TEXT;"), "apply", "TARGET")


def test_a_locked_table_gives_up_instead_of_blocking_the_app(database, write):
    url = database("TARGET")
    execute(url, "CREATE TABLE t (id INT)")
    holder = psycopg2.connect(url)
    with holder.cursor() as cur:
        cur.execute("LOCK TABLE t IN ACCESS SHARE MODE")
        with pytest.raises(psycopg2.errors.LockNotAvailable):
            m.run(write(), "apply", "TARGET")
    holder.close()
    assert columns(url) == ["id"]


def test_the_backup_must_be_newer_than_the_last_migration(database, write):
    url = database("TARGET")
    execute(url, "CREATE TABLE t (id INT)")
    now = datetime.now(timezone.utc)
    m.check_backup((now - timedelta(hours=1)).isoformat(), "TARGET")
    m.run(write(), "apply", "TARGET")
    with pytest.raises(m.Refused, match="older than the last migration"):
        m.check_backup((now - timedelta(hours=1)).isoformat(), "TARGET")
    m.check_backup((now + timedelta(minutes=5)).isoformat(), "TARGET")


needs_dump = pytest.mark.skipif(not shutil.which("pg_dump"), reason="needs pg_dump")


@pytest.fixture
def source(database):
    url = database("SOURCE")
    try:
        m.dump_schema("SOURCE")
    except m.Refused:
        pytest.skip("pg_dump here is older than the server")
    execute(url, "CREATE TABLE t (id INT, name TEXT); INSERT INTO t VALUES (1, 'private')")
    return url


@needs_dump
def test_the_trial_copies_definitions_not_rows_and_leaves_the_source_alone(source, database, write):
    scratch = database("SCRATCH")
    assert "all matched" in m.trial(write(), "apply", "SOURCE", "SCRATCH")
    assert columns(scratch) == ["id", "name", "note"] and columns(source) == ["id", "name"]
    assert execute(scratch, "SELECT count(*) FROM t", True) == [(0,)]
    with pytest.raises(m.Refused, match="not empty"):
        m.trial(write(), "apply", "SOURCE", "SCRATCH")


@needs_dump
def test_the_trial_refuses_a_rollback_that_does_not_undo_it(source, database, write):
    database("SCRATCH")
    with pytest.raises(m.Refused, match="does not give back"):
        m.trial(write(down="SELECT 1;"), "apply", "SOURCE", "SCRATCH")


@needs_dump
def test_the_trial_of_a_rollback_starts_from_the_applied_schema(source, database, write):
    scratch = database("SCRATCH")
    m.run(write(), "apply", "SOURCE")
    assert "all matched" in m.trial(write(), "rollback", "SOURCE", "SCRATCH")
    assert columns(scratch) == ["id", "name"]


LOGIN_SQL = (ROOT / "scripts" / "sql" / "create_scheduled_jobs_login.sql").read_text()


def test_the_login_script_refuses_the_placeholder(database):
    with pytest.raises(psycopg2.errors.RaiseException):
        execute(database("TARGET"), LOGIN_SQL)
    assert execute(URL, "SELECT 1 FROM pg_roles WHERE rolname = 'scheduled_jobs'", True) == []


def test_the_jobs_login_reads_everything_writes_one_table_and_cannot_change_the_schema(database):
    url = database("TARGET")
    execute(url, """CREATE TABLE portfolios (id INT); INSERT INTO portfolios VALUES (1);
        ALTER TABLE portfolios ENABLE ROW LEVEL SECURITY;
        CREATE TABLE us_earnings_calendar (id INT PRIMARY KEY, dates TEXT);
        ALTER TABLE us_earnings_calendar ENABLE ROW LEVEL SECURITY;""")
    password = "a1" * 20
    try:
        rows = execute(url, LOGIN_SQL.replace("PUT_A_LONG_RANDOM_PASSWORD_HERE", password), True)
        assert len(rows) == 6 and {r[1] for r in rows} == {"ready"}, rows
        parts = urlsplit(url)
        jobs = urlunsplit(parts._replace(netloc=f"scheduled_jobs:{password}@{parts.hostname}:{parts.port or 5432}"))
        assert execute(jobs, "SELECT count(*) FROM portfolios", True) == [(1,)]
        execute(jobs, "INSERT INTO us_earnings_calendar VALUES (1, 'a') ON CONFLICT (id) DO UPDATE SET dates = EXCLUDED.dates")
        execute(jobs, "INSERT INTO us_earnings_calendar VALUES (1, 'b') ON CONFLICT (id) DO UPDATE SET dates = EXCLUDED.dates")
        for sql in ("INSERT INTO portfolios VALUES (2)", "DELETE FROM portfolios", "DELETE FROM us_earnings_calendar",
                    "ALTER TABLE portfolios ADD COLUMN x INT", "CREATE TABLE x (id INT)", "DROP TABLE portfolios",
                    "CREATE SCHEMA x", "CREATE ROLE x"):
            with pytest.raises(psycopg2.errors.InsufficientPrivilege):
                execute(jobs, sql)
    finally:
        execute(url, "DROP OWNED BY scheduled_jobs; DROP ROLE scheduled_jobs")
