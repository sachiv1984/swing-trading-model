"""
ST-05 (EPIC-02, v9.16, BLG-FE-271): the Trade Plan form saves a dated
pre-entry snapshot (trade_plan.md v1.22 §5e), and Trade Entry re-runs the
checks for a plan-linked entry whose snapshot is stale or holds an
unacknowledged WARN/FAIL (position_form.md v1.14 §Pre-Entry Checks).

Backend side:
- PUT /trade-plans/{id} stores pre_entry_validation_snapshot as JSONB, so an
  edited plan's snapshot is replaced (database.update_trade_plan).
- A snapshot change is structural, so it is not written to the post-entry
  audit log.
- (ST-29, v9.20) An explicit null clears the stored snapshot (SQL NULL);
  omitted leaves it unchanged.
- Saving the plan-linked entry with the acknowledgement writes one
  pre_entry_override event with source "trade_entry" (ST-05 AC 2).

No live database: get_db() and the event writer are mocked.
"""
import importlib.util
import json
import os
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

_db_path = os.path.join(os.path.dirname(__file__), "..", "backend", "database.py")
_spec = importlib.util.spec_from_file_location("database_real_for_pre_entry_snapshot_test", _db_path)
database = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(database)

_SNAPSHOT = {
    "captured_at": "2026-11-09T10:00:00.000Z",
    "advisory_status": "warn",
    "checks": [{"rule": "earnings_proximity", "status": "warn", "detail": "Earnings in 3 days"}],
    "inputs": {"quantity": 50, "entry_price": 150.0, "stop_price": 142.0},
}


def _mock_conn():
    mock_cursor = MagicMock()
    mock_cursor.__enter__ = MagicMock(return_value=mock_cursor)
    mock_cursor.__exit__ = MagicMock(return_value=False)
    mock_conn = MagicMock()
    mock_conn.cursor.return_value = mock_cursor
    mock_conn.__enter__ = MagicMock(return_value=mock_conn)
    mock_conn.__exit__ = MagicMock(return_value=False)
    return mock_conn, mock_cursor


class TestUpdateStoresSnapshot:
    def test_snapshot_is_written_as_jsonb(self):
        mock_conn, mock_cursor = _mock_conn()
        mock_cursor.fetchone.return_value = {"id": "plan-1", "position_id": None}
        with patch.object(database, "get_db", return_value=mock_conn), \
             patch.object(database, "get_trade_plan_by_id", return_value={"id": "plan-1", "position_id": None}):
            database.update_trade_plan("plan-1", "portfolio-1", {"pre_entry_validation_snapshot": _SNAPSHOT})
        sql, values = mock_cursor.execute.call_args.args
        assert "pre_entry_validation_snapshot = %s::jsonb" in sql
        assert json.loads(values[0]) == _SNAPSHOT

    def test_snapshot_change_is_not_audit_logged_post_entry(self):
        before = {"id": "plan-1", "position_id": "pos-1", "pre_entry_validation_snapshot": None}
        after = {"id": "plan-1", "position_id": "pos-1", "pre_entry_validation_snapshot": _SNAPSHOT}
        mock_conn, mock_cursor = _mock_conn()
        mock_cursor.fetchone.return_value = after
        calls = []
        with patch.object(database, "get_db", return_value=mock_conn), \
             patch.object(database, "get_trade_plan_by_id", return_value=before), \
             patch.object(database, "create_trade_plan_audit_log_entry", side_effect=lambda *a: calls.append(a)):
            database.update_trade_plan("plan-1", "portfolio-1", {"pre_entry_validation_snapshot": _SNAPSHOT})
        assert calls == []


class TestUpdateRouterAcceptsSnapshot:
    def test_put_passes_snapshot_to_update(self):
        from tests._real_database import real_database_imports
        with real_database_imports():
            from fastapi.testclient import TestClient
            import main
            from routers import trade_plans
        client = TestClient(main.app, raise_server_exceptions=False)
        existing = {"id": "11111111-1111-1111-1111-111111111111", "position_id": None, "status": "draft"}
        with patch.object(trade_plans, "ensure_trade_plans_table"), \
             patch.object(trade_plans, "_get_portfolio_id", return_value="portfolio-1"), \
             patch.object(trade_plans, "get_trade_plan_by_id", return_value=existing), \
             patch.object(trade_plans, "update_trade_plan", return_value=existing) as mock_update:
            response = client.put(
                f"/trade-plans/{existing['id']}",
                json={"pre_entry_validation_snapshot": _SNAPSHOT},
            )
        assert response.status_code == 200, response.text
        assert mock_update.call_args.args[2]["pre_entry_validation_snapshot"] == _SNAPSHOT


class TestPutNullClearsSnapshot:
    """ST-29 (BLG-FE-277, EPIC-05, v9.20): trade_plan.md §5e — an edited plan
    saved with no panel result stores no snapshot. An explicit null clears it
    (the named PUT exception, trade_plan_endpoints.md v0.24); omitted leaves it."""

    PLAN = {"id": "11111111-1111-1111-1111-111111111111", "position_id": None, "status": "draft"}
    LINKED = {"id": "11111111-1111-1111-1111-111111111111", "position_id": "pos-1", "status": "active"}

    def _put(self, body, plan=None):
        plan = plan or self.PLAN
        from tests._real_database import real_database_imports
        with real_database_imports():
            from fastapi.testclient import TestClient
            import main
            from routers import trade_plans
        client = TestClient(main.app, raise_server_exceptions=False)
        with patch.object(trade_plans, "ensure_trade_plans_table"), \
             patch.object(trade_plans, "_get_portfolio_id", return_value="portfolio-1"), \
             patch.object(trade_plans, "get_trade_plan_by_id", return_value=plan), \
             patch.object(trade_plans, "update_trade_plan", return_value=plan) as mock_update:
            response = client.put(f"/trade-plans/{plan['id']}", json=body)
        assert response.status_code == 200, response.text
        return mock_update.call_args.args[2]

    def test_explicit_null_is_passed_on_as_a_clear(self):
        data = self._put({"setup_thesis": "x", "pre_entry_validation_snapshot": None})
        assert "pre_entry_validation_snapshot" in data
        assert data["pre_entry_validation_snapshot"] is None

    def test_omitted_snapshot_is_left_unchanged(self):
        data = self._put({"setup_thesis": "x"})
        assert "pre_entry_validation_snapshot" not in data

    def test_other_null_fields_still_leave_their_value_unchanged(self):
        # The exception is this field only (trade_plan_endpoints.md PUT rule).
        data = self._put({"setup_thesis": None, "pre_entry_validation_snapshot": None})
        assert "setup_thesis" not in data

    def test_abandon_put_does_not_touch_the_snapshot(self):
        # TradePlan.js's abandonMutation sends only status and reason.
        data = self._put({"status": "abandoned", "abandonment_reason": "Setup failed"})
        assert "pre_entry_validation_snapshot" not in data

    def test_linked_plan_snapshot_is_never_cleared(self):
        # Ruling 2026-12-22 (§5e v1.37): a linked plan's snapshot is the trade's
        # pre-entry evidence (rules-followed has_snapshot), so null leaves it.
        data = self._put({"setup_thesis": "x", "pre_entry_validation_snapshot": None}, plan=self.LINKED)
        assert "pre_entry_validation_snapshot" not in data

    def test_put_that_links_a_position_does_not_clear(self):
        data = self._put({"position_id": "pos-2", "pre_entry_validation_snapshot": None})
        assert "pre_entry_validation_snapshot" not in data

    def test_linked_plan_snapshot_can_still_be_replaced(self):
        data = self._put({"pre_entry_validation_snapshot": _SNAPSHOT}, plan=self.LINKED)
        assert data["pre_entry_validation_snapshot"] == _SNAPSHOT

    def test_update_writes_sql_null_not_json_null(self):
        mock_conn, mock_cursor = _mock_conn()
        mock_cursor.fetchone.return_value = {"id": "plan-1", "position_id": None}
        with patch.object(database, "get_db", return_value=mock_conn), \
             patch.object(database, "get_trade_plan_by_id", return_value={"id": "plan-1", "position_id": None}):
            database.update_trade_plan("plan-1", "portfolio-1", {"pre_entry_validation_snapshot": None})
        sql, values = mock_cursor.execute.call_args.args
        assert "pre_entry_validation_snapshot = NULL" in sql
        assert "pre_entry_validation_snapshot = %s::jsonb" not in sql
        assert values == ["plan-1", "portfolio-1"]


class TestPlanLinkedEntryOverrideEvent:
    def test_plan_linked_acknowledged_entry_writes_one_trade_entry_event(self):
        from tests._real_database import real_database_imports
        with real_database_imports():
            from fastapi.testclient import TestClient
            import main
        import database as db
        client = TestClient(main.app, raise_server_exceptions=False)
        body = {
            "ticker": "AAPL", "market": "US", "entry_date": "2026-11-09",
            "shares": 10, "entry_price": 100.0, "fx_rate": 1.3,
            "trade_plan_id": "11111111-1111-1111-1111-111111111111",
            "pre_entry_override_acknowledged": True,
        }
        result = {"position_id": "pos-1", "ticker": "AAPL", "initial_stop": 90.0}
        with patch.object(main, "add_position", return_value=result) as mock_add, \
             patch.object(db, "ensure_red_flag_events_table"), \
             patch.object(db, "create_red_flag_event") as mock_event, \
             patch("services.alpaca_paper_sync_service.sync_open_paper_position", create=True):
            response = client.post("/portfolio/position", json=body)
        assert response.status_code == 200, response.text
        assert mock_add.call_args.kwargs["trade_plan_id"] == body["trade_plan_id"]
        mock_event.assert_called_once_with(
            event_type="pre_entry_override",
            ticker="AAPL",
            position_id="pos-1",
            context={"source": "trade_entry", "override_acknowledged": True},
        )


class TestUpdateOverrideEventOnlyOnTransition:
    """PR #2228 review (DoQ finding 1): the edit form re-sends the stored
    acknowledgement on every save, so PUT writes the pre_entry_override event
    only when the stored value goes from not-true to true."""

    PLAN_ID = "11111111-1111-1111-1111-111111111111"

    def _put_twice(self, stored_before_first):
        from tests._real_database import real_database_imports
        with real_database_imports():
            from fastapi.testclient import TestClient
            import main
            from routers import trade_plans
        client = TestClient(main.app, raise_server_exceptions=False)
        stored = {"value": stored_before_first}

        def fake_get(plan_id, portfolio_id):
            return {"id": plan_id, "ticker": "AAPL", "position_id": None, "status": "draft",
                    "pre_entry_override_acknowledged": stored["value"]}

        def fake_update(plan_id, portfolio_id, data):
            if "pre_entry_override_acknowledged" in data:
                stored["value"] = data["pre_entry_override_acknowledged"]
            return fake_get(plan_id, portfolio_id)

        with patch.object(trade_plans, "ensure_trade_plans_table"), \
             patch.object(trade_plans, "_get_portfolio_id", return_value="portfolio-1"), \
             patch.object(trade_plans, "get_trade_plan_by_id", side_effect=fake_get), \
             patch.object(trade_plans, "update_trade_plan", side_effect=fake_update), \
             patch.object(trade_plans, "_maybe_write_override_event") as mock_event:
            for _ in range(2):
                r = client.put(f"/trade-plans/{self.PLAN_ID}", json={"pre_entry_override_acknowledged": True})
                assert r.status_code == 200, r.text
        return mock_event

    def test_two_puts_with_true_from_unacknowledged_write_one_event(self):
        assert self._put_twice(stored_before_first=False).call_count == 1

    def test_resaving_an_already_acknowledged_plan_writes_no_event(self):
        assert self._put_twice(stored_before_first=True).call_count == 0

    def test_put_with_false_writes_no_event(self):
        from tests._real_database import real_database_imports
        with real_database_imports():
            from fastapi.testclient import TestClient
            import main
            from routers import trade_plans
        client = TestClient(main.app, raise_server_exceptions=False)
        plan = {"id": self.PLAN_ID, "ticker": "AAPL", "position_id": None, "status": "draft",
                "pre_entry_override_acknowledged": False}
        with patch.object(trade_plans, "ensure_trade_plans_table"), \
             patch.object(trade_plans, "_get_portfolio_id", return_value="portfolio-1"), \
             patch.object(trade_plans, "get_trade_plan_by_id", return_value=plan), \
             patch.object(trade_plans, "update_trade_plan", return_value=plan), \
             patch.object(trade_plans, "_maybe_write_override_event") as mock_event:
            r = client.put(f"/trade-plans/{self.PLAN_ID}", json={"pre_entry_override_acknowledged": False})
        assert r.status_code == 200, r.text
        mock_event.assert_not_called()
