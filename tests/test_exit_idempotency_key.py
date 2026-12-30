"""
ST-21 (BLG-BE-228, EPIC-03, v9.19): POST /positions/{position_id}/exit's
request key and the errors and replay it adds (position_endpoints.md v2.24.0).

Route level, Phase A: exit_position is mocked, so these check the route's
contract (idempotency_key validation and pass-through, the 409 for a position
changed mid-exit, no second paper-account sync for a replay). The write path
itself is tested against Postgres in tests/test_exit_idempotency_postgres.py.
"""
import uuid
from unittest.mock import MagicMock, patch

import pytest

from utils.exit_idempotency import EXIT_KEY_REUSED_ERROR, EXIT_POSITION_CHANGED_ERROR

BODY = {"shares": 15, "exit_price": 105.5, "exit_date": "2026-09-08", "exit_fx_rate": 1.3534}
RESULT = {"ticker": "INTC", "market": "US", "is_partial_exit": False}


def _client():
    from tests._real_database import real_database_imports
    with real_database_imports():
        from fastapi.testclient import TestClient
        import main
    return TestClient(main.app, raise_server_exceptions=False), main


def test_idempotency_key_is_passed_to_the_service_as_a_string():
    client, main = _client()
    key = str(uuid.uuid4())
    with patch.object(main, "exit_position", return_value=dict(RESULT, is_partial_exit=True)) as exit_position:
        response = client.post("/positions/00000000-0000-4000-8000-000000000001/exit", json={**BODY, "idempotency_key": key})
    assert response.status_code == 200, response.text
    assert exit_position.call_args.kwargs["idempotency_key"] == key


def test_idempotency_key_is_optional():
    client, main = _client()
    with patch.object(main, "exit_position", return_value=dict(RESULT, is_partial_exit=True)) as exit_position:
        response = client.post("/positions/00000000-0000-4000-8000-000000000001/exit", json=BODY)
    assert response.status_code == 200, response.text
    assert exit_position.call_args.kwargs["idempotency_key"] is None


def test_a_idempotency_key_that_is_not_a_uuid_is_rejected():
    client, main = _client()
    with patch.object(main, "exit_position") as exit_position:
        response = client.post("/positions/00000000-0000-4000-8000-000000000001/exit", json={**BODY, "idempotency_key": "double-click"})
    assert response.status_code == 422
    exit_position.assert_not_called()


@pytest.mark.parametrize("message", [EXIT_POSITION_CHANGED_ERROR, EXIT_KEY_REUSED_ERROR])
def test_a_changed_position_or_a_reused_key_returns_409(message):
    client, main = _client()
    with patch.object(main, "exit_position", side_effect=ValueError(message)):
        response = client.post("/positions/00000000-0000-4000-8000-000000000001/exit", json=BODY)
    assert response.status_code == 409
    assert response.json()["detail"] == message


def test_a_replayed_full_us_exit_does_not_sync_the_paper_account_again():
    client, main = _client()
    sync = MagicMock()
    with patch.object(main, "exit_position", return_value=dict(RESULT, already_recorded=True)), \
         patch("services.alpaca_paper_sync_service.sync_close_paper_position", sync):
        response = client.post("/positions/00000000-0000-4000-8000-000000000001/exit", json=BODY)
    assert response.status_code == 200
    assert response.json()["data"]["already_recorded"] is True
    sync.assert_not_called()


def test_a_first_full_us_exit_still_syncs_the_paper_account():
    client, main = _client()
    sync = MagicMock()
    with patch.object(main, "exit_position", return_value=dict(RESULT)), \
         patch("services.alpaca_paper_sync_service.sync_close_paper_position", sync):
        client.post("/positions/00000000-0000-4000-8000-000000000001/exit", json=BODY)
    sync.assert_called_once_with("INTC")
