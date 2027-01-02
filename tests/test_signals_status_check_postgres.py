"""
ST-66 (BLG-BE-221, EPIC-04, v9.23): the three functions that extend signals_status_check
run in startup order against rows in every status, in a real Postgres. Before, the older
two re-created the CHECK without the newer statuses and failed at every startup.

Phase B only: skipped when DATABASE_URL is a stub or unreachable.
"""
import re
import uuid
from pathlib import Path

import pytest

from tests._real_database import load_real_database
from tests.test_exit_idempotency_postgres import DB_URL, _connect, _db_available

pytestmark = pytest.mark.skipif(not _db_available(), reason="needs a reachable Postgres (CI Phase B)")

OLD_CHECK = "CHECK (status IN ('new', 'entered', 'dismissed', 'expired', 'already_held'))"


@pytest.fixture
def scratch():
    schema = f"st66_{uuid.uuid4().hex[:8]}"
    conn = _connect()
    conn.autocommit = True
    with conn.cursor() as cur:
        cur.execute(f"CREATE SCHEMA {schema}")
        cur.execute(f"SET search_path TO {schema}")
    database = load_real_database(f"database_real_{schema}")
    database.DATABASE_URL = f"{DB_URL}{'&' if '?' in DB_URL else '?'}options=-csearch_path%3D{schema}"
    try:
        yield database, conn
    finally:
        with conn.cursor() as cur:
            cur.execute(f"DROP SCHEMA {schema} CASCADE")
        conn.close()


def _run_in_startup_order(database):
    source = (Path(__file__).parent.parent / "backend" / "main.py").read_text()
    steps = source[source.index("def on_startup"):].split("for step in (")[1].split("run_startup_schema_step")[0]
    names = re.findall(r"ensure_signals_\w+_status\b", steps)
    assert len(names) == 3
    for name in names:
        getattr(database, name)()


def _definition(cur):
    cur.execute("SELECT oid, pg_get_constraintdef(oid) AS def FROM pg_constraint WHERE conname = 'signals_status_check' "
                "AND conrelid = to_regclass('signals')")
    return cur.fetchone()


def test_the_three_functions_keep_every_status(scratch):
    database, conn = scratch
    with conn.cursor() as cur:
        cur.execute(f"CREATE TABLE signals (status TEXT CONSTRAINT signals_status_check {OLD_CHECK})")
        _run_in_startup_order(database)
        for status in database.SIGNAL_STATUSES:
            cur.execute("INSERT INTO signals VALUES (%s)", (status,))
        before = _definition(cur)
        _run_in_startup_order(database)      # the next startup, with a row in every status
        assert _definition(cur) == before    # unchanged: nothing dropped, no lock taken
        assert all(f"'{s}'" in before["def"] for s in database.SIGNAL_STATUSES)
        with pytest.raises(Exception, match="signals_status_check"):
            cur.execute("INSERT INTO signals VALUES ('no-such-status')")
