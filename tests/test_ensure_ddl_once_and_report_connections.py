"""ST-47 (BLG-BE-200) and ST-49 (BLG-BE-202), v9.22: the last three ensure_* call
sites run their DDL once per process, and GET /reports/monthly-pnl opens at most
two database connections."""
import importlib.util
import os
import subprocess
import sys
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import MagicMock

import psycopg2
import pytest

import db_pool
from tests._real_database import load_real_database

ROOT = Path(__file__).resolve().parent.parent
URL = os.environ.get("DATABASE_URL", "")


def _reachable():
    try:
        psycopg2.connect(URL, connect_timeout=2).close()
        return True
    except Exception:
        return False


def _snapshots_table():
    database = load_real_database("database_real_for_ensure_ddl_once")
    return database, database.ensure_monthly_pnl_snapshots_table


def _alerts_tables():
    # Its own copy: the once flag belongs to the module.
    spec = importlib.util.spec_from_file_location("alerts_service_for_ensure_ddl_once", ROOT / "backend/services/alerts_service.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module, module.ensure_alerts_tables


@pytest.mark.parametrize("load", [_snapshots_table, _alerts_tables])
def test_ddl_runs_once_and_a_rolled_back_run_is_tried_again(load, monkeypatch):
    module, ensure = load()
    statements, commit_fails = [], [True, False]
    cursor = MagicMock()
    cursor.execute.side_effect = lambda sql, *a: statements.append(sql)

    @contextmanager
    def get_db():
        yield MagicMock(**{"cursor.return_value.__enter__.return_value": cursor})
        if commit_fails.pop(0):
            raise RuntimeError("commit failed")

    monkeypatch.setattr(module, "get_db", get_db)
    with pytest.raises(RuntimeError):
        ensure()
    first = len(statements)
    ensure()
    assert len(statements) == 2 * first > 0
    ensure()
    assert len(statements) == 2 * first


REPORT = """
import sys, json, contextlib, io
sys.path.insert(0, "backend")
import database, db_pool
from services import reports_service
database.ensure_position_split_adjustments_table()
with database.get_db() as c, c.cursor() as cur:
    cur.execute("INSERT INTO portfolios DEFAULT VALUES RETURNING id")
    pid = cur.fetchone()["id"]
    for month in (1, 2, 3):
        cur.execute("INSERT INTO trade_history (portfolio_id, exit_date, exit_reason, pnl, entry_fees, exit_fees)"
                    " VALUES (%s, make_date(EXTRACT(YEAR FROM NOW())::int - 1, %s, 5), 'Manual Exit', 10, 1, 1)", (pid, month))
opened = []
connect = database._open_connection
database._open_connection = lambda: opened.append(1) or connect()
counts, reports = [], []
for year in (None, None):
    db_pool.close_all(); opened.clear()
    reports.append(reports_service.get_monthly_pnl_report(year)); counts.append(len(opened))
print(json.dumps({"counts": counts, "months": reports[1]["months"]}))
"""


@pytest.mark.skipif(not _reachable(), reason="needs a real Postgres (CI Phase B)")
def test_the_monthly_report_opens_at_most_two_connections():
    """Counts every connection database.py opens, whichever function asks for it.
    A separate process, so the services use the real database module."""
    import json
    schema = "monthly_report_connections"
    admin = psycopg2.connect(URL)
    admin.autocommit = True
    cur = admin.cursor()
    cur.execute(f"DROP SCHEMA IF EXISTS {schema} CASCADE; CREATE SCHEMA {schema}; SET search_path TO {schema};"
                "CREATE TABLE portfolios (id UUID PRIMARY KEY DEFAULT gen_random_uuid());"
                "CREATE TABLE positions (id UUID PRIMARY KEY, portfolio_id UUID, status TEXT, entry_date DATE);"
                "CREATE TABLE trade_history (id UUID PRIMARY KEY DEFAULT gen_random_uuid(), portfolio_id UUID,"
                " exit_date DATE, exit_reason TEXT, pnl NUMERIC, entry_fees NUMERIC, exit_fees NUMERIC)")
    try:
        done = subprocess.run([sys.executable, "-c", REPORT], cwd=ROOT, capture_output=True, text=True, timeout=120,
                              env={**os.environ, "PGOPTIONS": f"-c search_path={schema}"})
        assert done.returncode == 0, done.stderr[-2000:]
        out = json.loads(done.stdout.splitlines()[-1])
        assert max(out["counts"]) <= 2, out["counts"]
        assert len(out["months"]) == 3
        for month in out["months"]:
            assert month["snapshotted"] is True and month["restated"] is False
            assert sum(c["trade_count"] for c in _groups(month["by_exit_condition"])) == month["trade_count"]
    finally:
        db_pool.close_all()
        cur.execute(f"DROP SCHEMA {schema} CASCADE")


def _groups(breakdown):
    return breakdown.values() if isinstance(breakdown, dict) else breakdown
