"""
ST-27 (BLG-BE-185, EPIC-05, v9.20): a failed red_flag_events write from a
trade plan stays non-blocking, but is logged at WARNING with the ticker and
event type and counted on GET /health (red_flag_write_failures).

Covers the three non-blocking writers: routers/trade_plans.py
_maybe_write_override_event (pre_entry_override, source trade_plan) and
_maybe_write_checklist_skipped_event (checklist_skipped), and main.py
_write_trade_entry_override_event (pre_entry_override, source trade_entry). No live database:
the event writer is mocked to raise.
"""
import logging
import os
import sys
from unittest.mock import patch

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from routers import trade_plans  # noqa: E402
from services import health_service  # noqa: E402


@pytest.fixture(autouse=True)
def _reset_count():
    health_service._health_state["red_flag_write_failures"] = 0
    yield
    health_service._health_state["red_flag_write_failures"] = 0


def _health_count():
    with patch.object(health_service, "get_portfolio", return_value={}), \
         patch.object(health_service, "get_ai_journal_health", return_value={"status": "unavailable"}):
        return health_service.get_operational_health()["red_flag_write_failures"]


def test_failed_override_write_logs_warning_and_increments_count(caplog):
    with patch.object(trade_plans, "ensure_red_flag_events_table"), \
         patch.object(trade_plans, "create_red_flag_event", side_effect=RuntimeError("insert failed")):
        with caplog.at_level(logging.WARNING, logger="red_flag_events"):
            trade_plans._maybe_write_override_event("AAPL", position_id=None)  # does not raise

    warnings = [r for r in caplog.records if r.levelno == logging.WARNING]
    assert len(warnings) == 1
    assert "event_type=pre_entry_override" in warnings[0].getMessage()
    assert "ticker=AAPL" in warnings[0].getMessage()
    assert "insert failed" in warnings[0].getMessage()
    assert _health_count() == 1


def test_failed_table_ensure_is_counted_too(caplog):
    with patch.object(trade_plans, "ensure_red_flag_events_table", side_effect=RuntimeError("db down")), \
         patch.object(trade_plans, "create_red_flag_event") as create:
        with caplog.at_level(logging.WARNING, logger="red_flag_events"):
            trade_plans._maybe_write_override_event("VOD.L")
    create.assert_not_called()
    assert "ticker=VOD.L" in caplog.text
    assert _health_count() == 1


def test_failed_checklist_skipped_write_logs_and_counts(caplog):
    plan = {"id": "plan-1", "ticker": "MSFT", "position_id": None}
    items = [{"id": "thesis_written", "checked": False}]
    with patch.object(trade_plans, "_unchecked_count", return_value=(1, 1)), \
         patch.object(trade_plans, "ensure_red_flag_events_table"), \
         patch.object(trade_plans, "create_red_flag_event", side_effect=RuntimeError("insert failed")):
        with caplog.at_level(logging.WARNING, logger="red_flag_events"):
            trade_plans._maybe_write_checklist_skipped_event(plan, items)
    assert "event_type=checklist_skipped" in caplog.text
    assert "ticker=MSFT" in caplog.text
    assert _health_count() == 1


def test_failures_accumulate_and_success_does_not_count():
    with patch.object(trade_plans, "ensure_red_flag_events_table"), \
         patch.object(trade_plans, "create_red_flag_event", side_effect=RuntimeError("x")):
        trade_plans._maybe_write_override_event("AAPL")
        trade_plans._maybe_write_override_event("AAPL")
    with patch.object(trade_plans, "ensure_red_flag_events_table"), \
         patch.object(trade_plans, "create_red_flag_event"):
        trade_plans._maybe_write_override_event("AAPL")
    assert _health_count() == 2


def test_health_reports_zero_before_any_failure():
    assert _health_count() == 0


def test_failed_trade_entry_override_write_logs_and_counts(caplog):
    import database
    import main
    with patch.object(database, "ensure_red_flag_events_table"), \
         patch.object(database, "create_red_flag_event", side_effect=RuntimeError("insert failed")):
        with caplog.at_level(logging.WARNING, logger="red_flag_events"):
            main._write_trade_entry_override_event("NVDA", position_id="pos-1")
    assert "event_type=pre_entry_override" in caplog.text
    assert "ticker=NVDA" in caplog.text
    assert _health_count() == 1
