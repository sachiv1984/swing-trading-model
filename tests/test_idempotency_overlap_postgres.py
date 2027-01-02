"""
ST-62 (BLG-BE-244, EPIC-04, v9.23): two overlapping requests with one idempotency key
create one resource, against a real Postgres, for both endpoints that use the key
(POST /trade-plans and POST /portfolio/position).

The first request is held inside its create until the second is waiting on the key, which
is the overlap the old check-then-store code let through.

Phase B only: skipped when DATABASE_URL is a stub or unreachable. Each test uses its own
schema, dropped afterwards. Never point this at a shared database.
"""
import threading
import time
import uuid
from unittest.mock import patch

import pytest

from tests.test_exit_idempotency_postgres import DB_URL, _connect, _db_available
from tests._real_database import load_real_database, real_database_imports

with real_database_imports():
    from fastapi.testclient import TestClient
    from main import app
    import routers.trade_plans as trade_plans_router

pytestmark = pytest.mark.skipif(not _db_available(), reason="needs a reachable Postgres (CI Phase B)")

PORTFOLIO = {"id": str(uuid.uuid4()), "cash": 100000.0}
PLAN = {"ticker": "AAPL", "market": "US", "idempotency_key": "key-1"}
POSITION = {"ticker": "AAPL", "market": "US", "entry_date": "2026-12-01", "shares": 1, "entry_price": 100.0,
            "idempotency_key": "key-1"}


@pytest.fixture
def scratch():
    schema = f"st62_{uuid.uuid4().hex[:8]}"
    admin = _connect()
    admin.autocommit = True
    with admin.cursor() as cur:
        cur.execute(f"CREATE SCHEMA {schema}")
    database = load_real_database(f"database_real_{schema}")
    database.DATABASE_URL = f"{DB_URL}{'&' if '?' in DB_URL else '?'}options=-csearch_path%3D{schema}"
    try:
        yield database, schema
    finally:
        with admin.cursor() as cur:
            cur.execute(f"DROP SCHEMA {schema} CASCADE")
        admin.close()


def _waiting_on_a_lock():
    conn = _connect()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) AS n FROM pg_stat_activity WHERE wait_event_type = 'Lock' "
                        "AND query LIKE '%%INSERT INTO idempotency_keys%%' AND pid <> pg_backend_pid()", ())
            return cur.fetchone()["n"] > 0
    finally:
        conn.close()


def _overlap(database, path, body, create, fail_first=False):
    """Two requests at once. Returns their responses and how often create ran."""
    runs, responses, started = [], [None, None], threading.Event()

    def held_create(*args, **kwargs):
        runs.append(1)
        if len(runs) == 1:
            started.set()
            deadline = time.monotonic() + 15
            while not _waiting_on_a_lock():
                assert time.monotonic() < deadline, "the second request never waited for the key"
                time.sleep(0.05)
            if fail_first:
                raise RuntimeError("first request failed")
        return create(len(runs))

    client = TestClient(app, raise_server_exceptions=False)

    def send(i):
        responses[i] = client.post(path, json=body)

    with patch("database.claim_idempotency_key", database.claim_idempotency_key), \
         patch("database.ensure_idempotency_keys_table", database.ensure_idempotency_keys_table), \
         patch("main.get_portfolio", return_value=PORTFOLIO), \
         patch("main.add_position", side_effect=held_create), \
         patch.object(trade_plans_router, "get_portfolio", return_value=PORTFOLIO), \
         patch.object(trade_plans_router, "ensure_trade_plans_table"), \
         patch.object(trade_plans_router, "ensure_si02_trade_plans_columns"), \
         patch.object(trade_plans_router, "ensure_strategy_version_at_entry_columns"), \
         patch.object(trade_plans_router, "ensure_triggered_by_price_alert_id_column"), \
         patch.object(trade_plans_router, "get_latest_snapshot", return_value=None), \
         patch.object(trade_plans_router, "get_settings", return_value=[]), \
         patch.object(trade_plans_router, "create_trade_plan", side_effect=held_create):
        first = threading.Thread(target=send, args=(0,))
        first.start()
        assert started.wait(15)
        second = threading.Thread(target=send, args=(1,))
        second.start()
        first.join(30)
        second.join(30)
        responses.append(client.post(path, json=body))   # a later retry
    return responses, len(runs)


CASES = [
    ("/trade-plans", PLAN, lambda n: {"id": f"new-{n}", "ticker": "AAPL", "market": "US", "checklist_items": []}),
    ("/portfolio/position", POSITION, lambda n: {"position_id": f"new-{n}", "ticker": "AAPL"}),
]


@pytest.mark.parametrize("path, body, create", CASES, ids=[c[0] for c in CASES])
def test_overlapping_requests_create_one_resource(scratch, path, body, create):
    (first, second, retry), runs = _overlap(scratch[0], path, body, create)
    assert runs == 1
    assert first.status_code in (200, 201), first.text
    assert first.json() == second.json() == retry.json()
    assert first.json()["status"] == "ok"


@pytest.mark.parametrize("path, body, create", CASES, ids=[c[0] for c in CASES])
def test_when_the_first_request_fails_the_waiting_one_creates(scratch, path, body, create):
    (first, second, retry), runs = _overlap(scratch[0], path, body, create, fail_first=True)
    assert runs == 2
    assert first.status_code >= 400
    assert second.json()["status"] == "ok" and retry.json() == second.json()
