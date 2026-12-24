"""
Red flag events and the trade they belong to, on real Postgres.

- ST-44 (BLG-BE-186, v9.21): a plan's override events gain the position when
  the plan is linked, and a debrief reads only the trade's own events inside
  the trade's window.
- ST-46 (BLG-BE-189, v9.21): one checklist_skipped event per plan.

Phase B only: skipped when DATABASE_URL is a stub. Runs in a dedicated schema,
dropped before and after. Never point this at a shared database.
"""
import os
import sys
import threading
from pathlib import Path
from unittest.mock import patch

import pytest

psycopg2 = pytest.importorskip("psycopg2")

_DATABASE_URL = os.getenv("DATABASE_URL", "")
pytestmark = pytest.mark.skipif(
    "stub" in _DATABASE_URL.lower() or not _DATABASE_URL,
    reason="Phase A — DATABASE_URL is a stub; this test needs real Postgres (Phase B)",
)

from tests._real_database import load_real_database  # noqa: E402

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))
database = load_real_database("database_real_for_st44")
from routers import trade_plans  # noqa: E402

SCHEMA = "st44_red_flags_it"
PF = "00000000-0000-0000-0000-000000000001"
POS = "00000000-0000-0000-0000-0000000000a1"
PLAN = "00000000-0000-0000-0000-0000000000b1"
OTHER_PLAN = "00000000-0000-0000-0000-0000000000b2"


def _sql(statement, params=None, fetch=False):
    conn = psycopg2.connect(database._clean_db_url(_DATABASE_URL))
    try:
        with conn.cursor() as cur:
            cur.execute(statement, params)
            rows = cur.fetchall() if fetch else None
        conn.commit()
        return rows
    finally:
        conn.close()


@pytest.fixture(autouse=True)
def schema(monkeypatch):
    _sql(f"DROP SCHEMA IF EXISTS {SCHEMA} CASCADE; CREATE SCHEMA {SCHEMA}")
    monkeypatch.setenv("PGOPTIONS", f"-c search_path={SCHEMA}")
    _sql("CREATE TABLE positions (id UUID PRIMARY KEY, created_at TIMESTAMP)")
    _sql("""CREATE TABLE trade_plans (
        id UUID PRIMARY KEY, portfolio_id UUID, position_id UUID, created_at TIMESTAMPTZ, updated_at TIMESTAMPTZ,
        ticker TEXT, checklist_items JSONB, pre_entry_override_acknowledged BOOLEAN,
        pre_entry_validation_snapshot JSONB)""")
    _sql("INSERT INTO positions VALUES (%s, '2026-07-02 15:00')", (POS,))
    _sql("""INSERT INTO trade_plans (id, portfolio_id, position_id, created_at, ticker, pre_entry_override_acknowledged)
            VALUES (%s, %s, %s, '2026-06-30 10:00Z', 'INTC', TRUE)""", (PLAN, PF, POS))
    database.reset_ensure_once()
    database.ensure_red_flag_events_table()
    database.ensure_red_flag_events_severity_column()
    yield
    database.reset_ensure_once()
    monkeypatch.delenv("PGOPTIONS")
    _sql(f"DROP SCHEMA IF EXISTS {SCHEMA} CASCADE")


def _event(event_type="pre_entry_override", plan=PLAN, position=None, at=None, **kwargs):
    row = database.create_red_flag_event(
        event_type, "INTC", position_id=position, context={"plan_id": plan, "n": kwargs.pop("n", 0)}, **kwargs)
    if at:
        _sql("UPDATE red_flag_events SET created_at = %s WHERE id = %s", (at, str(row["id"])))
    return row


def _positions(event_type):
    return [p and str(p) for (p,) in _sql(
        "SELECT position_id FROM red_flag_events WHERE event_type = %s ORDER BY context->>'plan_id'",
        (event_type,), fetch=True)]


def test_linking_a_plan_puts_the_position_on_its_override_events_only():
    _event()
    _event(plan=OTHER_PLAN)
    _event("checklist_skipped")
    database.link_override_events_to_position(PLAN, POS)
    assert _positions("pre_entry_override") == [POS, None]
    assert _positions("checklist_skipped") == [None]


def _plan(**fields):
    for column, value in fields.items():
        _sql(f"UPDATE trade_plans SET {column} = %s WHERE id = %s", (value, PLAN))


def _broken():
    return database.get_rules_followed_evidence(PF, [POS]).get(POS, {}).get("events", set())


def test_saving_an_acknowledged_plan_then_linking_it_marks_the_event():
    """Through the router's writer and update_trade_plan, as POST then PUT do."""
    _plan(position_id=None)
    with patch.object(trade_plans, "create_red_flag_event", database.create_red_flag_event), \
         patch.object(trade_plans, "ensure_red_flag_events_table"):
        trade_plans._maybe_write_override_event("INTC", None, PLAN)
    assert _positions("pre_entry_override") == [None]
    database.update_trade_plan(PLAN, PF, {"position_id": POS})
    assert _positions("pre_entry_override") == [POS]
    assert _broken() == {"pre_entry_override"}


def test_an_override_withdrawn_before_entry_does_not_follow_the_plan():
    _plan(position_id=None)
    _event(at="2026-07-01 12:00Z")
    database.update_trade_plan(PLAN, PF, {"pre_entry_override_acknowledged": False})
    database.update_trade_plan(PLAN, PF, {"position_id": POS})
    assert _positions("pre_entry_override") == [None]
    assert _broken() == set() and _read() == []


def _read(entry="2026-07-02", exit_="2026-07-20", recorded=None):
    return [r["created_at"].strftime("%Y-%m-%d")
            for r in database.get_red_flag_events_for_trade({
                "portfolio_id": PF, "position_id": POS, "entry_date": entry, "exit_date": exit_,
                "created_at": recorded})]


def test_the_debrief_reads_no_flag_outside_the_trades_window():
    for day in ("2026-05-26", "2026-06-29", "2026-06-30", "2026-07-02", "2026-07-20", "2026-07-21"):
        _event(position=POS, at=f"{day} 12:00Z")
    # The plan was created on 30 June, two days before the entry.
    assert _read() == ["2026-07-20", "2026-07-02", "2026-06-30"]


def test_the_debrief_reads_a_linked_plans_event_but_not_the_tickers_others():
    _event(at="2026-07-01 12:00Z")                    # names the linked plan, no position
    _event(plan=OTHER_PLAN, at="2026-07-03 12:00Z")   # same ticker, another plan
    _event(plan=None, at="2026-07-04 12:00Z")         # same ticker, names nothing
    assert _read() == ["2026-07-01"]


def test_a_trade_without_a_plan_starts_at_its_entry():
    _sql("DELETE FROM trade_plans")
    for day in ("2026-07-01", "2026-07-02"):
        _event(plan=None, position=POS, at=f"{day} 12:00Z")
    assert _read() == ["2026-07-02"]


def test_a_trade_recorded_after_the_fact_keeps_its_own_override():
    """Entered 2 July and closed 9 July, both typed in on 10 July."""
    _sql("DELETE FROM trade_plans")
    _sql("UPDATE positions SET created_at = '2026-07-10 09:00'")
    _event(plan=None, position=POS, at="2026-07-10 09:00Z")
    assert _read("2026-07-02", "2026-07-09", recorded="2026-07-10 09:05") == ["2026-07-10"]


def test_a_checklist_completed_before_entry_is_not_a_flag():
    item = '[{"id": "thesis_written", "checked": %s}]'
    _event("checklist_skipped", at="2026-07-01 12:00Z")
    _plan(checklist_items=item % "false")
    assert _read() == ["2026-07-01"]
    _plan(checklist_items=item % "true")
    assert _read() == []


def test_one_checklist_event_per_plan_keeps_the_first_count():
    first = _event("checklist_skipped", once_per_plan=True, n=3)
    again = _event("checklist_skipped", once_per_plan=True, n=1)
    _event("checklist_skipped", plan=OTHER_PLAN, once_per_plan=True, n=2)
    assert again["id"] == first["id"] and again["context"]["n"] == 3
    assert len(_positions("checklist_skipped")) == 2


def test_a_later_save_adds_the_position_to_the_plans_event():
    _event("checklist_skipped", once_per_plan=True)
    _event("checklist_skipped", once_per_plan=True, position=POS)
    _event("checklist_skipped", once_per_plan=True)
    assert _positions("checklist_skipped") == [POS]


def test_saves_at_the_same_moment_write_one_event():
    barrier = threading.Barrier(6)

    def save():
        barrier.wait()
        _event("checklist_skipped", once_per_plan=True)

    threads = [threading.Thread(target=save) for _ in range(6)]
    [t.start() for t in threads]
    [t.join() for t in threads]
    assert len(_positions("checklist_skipped")) == 1
