"""
ST-67 (BLG-BE-249, EPIC-04, v9.23): the outcome of each startup schema step is shown on
GET /health.
"""
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))
import services.health_service as health  # noqa: E402


class _SqlError(Exception):
    def __init__(self, message, pgcode=None):
        super().__init__(message)
        self.pgcode = pgcode


def _step(name, **mock):
    step = MagicMock(**mock)
    step.__name__ = name
    return step


@pytest.fixture(autouse=True)
def _no_steps():
    with patch.dict(health._schema_steps, clear=True):
        yield


def _startup_schema():
    with patch.object(health, "get_portfolio", return_value={}):
        result = health.get_operational_health()
    assert result["status"] == "ok"      # a failed step does not change the overall status
    return result["startup_schema"]


def test_before_any_step_has_run():
    assert _startup_schema() == {"status": "not_run", "steps": {}}


def test_a_successful_step_reports_ok():
    health.run_startup_schema_step(_step("ensure_things", return_value=None))
    assert _startup_schema() == {"status": "ok", "steps": {"ensure_things": {"status": "ok", "error": None}}}


def test_a_failed_step_shows_its_name_and_error():
    health.run_startup_schema_step(_step("ensure_exit_reason_checks", side_effect=_SqlError(
        'check constraint "chk_positions_exit_reason" is violated by some row\nDETAIL: row 7', "23514")))
    health.run_startup_schema_step(_step("ensure_things"))
    section = _startup_schema()
    assert section["status"] == "failed"
    assert section["steps"]["ensure_exit_reason_checks"] == {
        "status": "failed",
        "error": '_SqlError: check constraint "chk_positions_exit_reason" is violated by some row',
    }
    assert section["steps"]["ensure_things"]["status"] == "ok"


def test_a_connection_error_does_not_show_the_host(caplog):
    """GET /health needs no key."""
    health.run_startup_schema_step(_step("ensure_things", side_effect=_SqlError("connection to db.example.com failed")))
    assert _startup_schema()["steps"]["ensure_things"]["error"] == "_SqlError"
    assert "db.example.com" in caplog.text     # the log has it


def test_a_lock_timeout_is_tried_once_more():
    timeout = _SqlError("canceling statement due to lock timeout", "55P03")
    recovered = _step("ensure_a", side_effect=[timeout, None])
    still_locked = _step("ensure_b", side_effect=[timeout, timeout])
    health.run_startup_schema_step(recovered)
    health.run_startup_schema_step(still_locked)
    steps = _startup_schema()["steps"]
    assert recovered.call_count == still_locked.call_count == 2
    assert steps["ensure_a"]["status"] == "ok" and steps["ensure_b"]["status"] == "failed"


def test_every_startup_step_runs_and_is_recorded():
    import main
    with patch.object(main, "run_startup_schema_step") as run, patch.object(main.api_attribution, "set_feature"):
        main.on_startup()
    assert len(run.call_args_list) == 35
