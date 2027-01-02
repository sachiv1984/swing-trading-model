"""
ST-30 (BLG-BE-215, EPIC-05, v9.20): GET /positions/grace-period-alerts?all=true
returns every open position in grace, so the Positions grace view shows the
trade plan line for every row (positions.md §Grace Period View; closes
DEV-EPIC01-ST04-01). Without the option the <= 2 days rule is unchanged.

In grace = GRACE state, or fewer than 10 calendar days since entry (the
GET /positions grace_period rule), so a lagging stored state drops no row.
"""
import sys
from contextlib import contextmanager
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))
import main  # noqa: E402

CLIENT = TestClient(main.app, raise_server_exceptions=False)
NOW = datetime.now(timezone.utc)


def _row(ticker, days_since_entry, state="GRACE", plan=False):
    row = {
        "id": f"pos-{ticker}", "ticker": ticker, "market": "US", "position_state": state,
        "state_entered_at": NOW,
        "entry_date": date.today() - timedelta(days=days_since_entry),
        "entry_price": 100.0, "atr": 2.0, "initial_stop": 90.0,
        "trade_plan_id": None, "setup_thesis": None, "entry_rationale": None, "planned_stop_price": None, "plan_created_at": None, "r_target": None,
    }
    if plan:
        row.update(trade_plan_id="plan-" + ticker, setup_thesis="Breakout above the 50-day high",
                   entry_rationale="Volume confirmed", planned_stop_price=92.5, r_target=2.0)
    return row


def _get(rows, query=""):
    cur = MagicMock()
    cur.fetchall.return_value = rows

    @contextmanager
    def fake_db():
        conn = MagicMock()
        conn.cursor.return_value.__enter__.return_value = cur
        yield conn

    # apply_split_adjustments is a bare MagicMock under conftest; pass rows through
    # so this file does not depend on collection order (code review, ST-30).
    with patch.object(main, "get_portfolio", return_value={"id": "pf-1"}), \
         patch.object(main, "apply_split_adjustments", side_effect=lambda cur, rows: rows), \
         patch("database.get_db", fake_db):
        resp = CLIENT.get("/positions/grace-period-alerts" + query)
    assert resp.status_code == 200, resp.text
    sql, params = cur.execute.call_args.args
    return {a["ticker"]: a for a in resp.json()["data"]}, sql, params


def test_all_returns_a_six_days_left_position_with_its_plan_summary():
    alerts, _, _ = _get([_row("NVDA", 4, plan=True)], "?all=true")
    a = alerts["NVDA"]
    assert a["grace_days_remaining"] == 6
    assert a["trade_plan_id"] == "plan-NVDA"
    assert a["trade_plan_summary"] == {
        "setup_thesis": "Breakout above the 50-day high", "entry_rationale": "Volume confirmed",
        "stop_level": 92.5, "r_target": 2.0,
    }


def test_all_returns_a_position_with_no_plan_as_null_plan():
    alerts, _, _ = _get([_row("AMD", 1)], "?all=true")
    assert alerts["AMD"]["trade_plan_id"] is None
    assert alerts["AMD"]["trade_plan_summary"] is None


def test_all_keeps_a_position_in_grace_by_days_whose_state_lags():
    alerts, sql, params = _get([_row("LAG", 3, state="PROFITABLE")], "?all=true")
    assert "LAG" in alerts
    assert "(p.position_state = %s OR %s)" in sql
    assert params[-1] is True


def test_all_drops_a_non_grace_state_past_ten_days():
    alerts, _, _ = _get([_row("OLD", 12, state="PROFITABLE")], "?all=true")
    assert alerts == {}


def test_all_keeps_an_ended_grace_still_in_grace_state():
    # Day 10 or later but the state has not moved yet: shown as before ("has ended").
    alerts, _, _ = _get([_row("END", 10)], "?all=true")
    assert alerts["END"]["grace_days_remaining"] == 0


def test_default_is_unchanged_two_days_or_fewer_in_grace_state_only():
    rows = [_row("FAR", 4, plan=True), _row("NEAR", 8)]
    alerts, sql, params = _get(rows)
    assert set(alerts) == {"NEAR"}
    assert params[-1] is False  # the state filter applies
