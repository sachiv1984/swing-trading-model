"""
App-written notes reach the client through the routes' response models (ST-08,
BLG-UX-07, EPIC-01, v9.21; ai_endpoints.md §App-written notes). The service
tests call the functions directly, so only these see the response_model filter.
"""
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from tests._real_database import real_database_imports  # noqa: E402

with real_database_imports():
    from fastapi.testclient import TestClient  # noqa: E402

    import main  # noqa: E402

CLIENT = TestClient(main.app, raise_server_exceptions=False)
STOP = {"kind": "stop_time", "text": "NVDA stop last recalculated 2026-12-21 22:30 UTC."}
OUTSIDE = {"kind": "ticker_outside_context", "text": "ZZZ is not one of your open positions or today's top signals."}
WITHHELD = {"kind": "withheld", "text": "The answer was withheld."}


@pytest.mark.parametrize("answer, notes", [("NVDA is close to its stop.", [STOP]), ("", [WITHHELD]), ("Fine.", [])])
def test_chat_route_returns_response_notes(answer, notes):
    with patch("services.ai_service.ai_chat",
               return_value={"response": answer, "response_notes": notes, "advisory": True}):
        body = CLIENT.post("/ai/chat", json={"question": "How close is my stop?"}).json()
    assert (body["response"], body["response_notes"]) == (answer, notes)


def test_briefing_route_returns_summary_and_description_notes():
    action = {"type": "EXIT", "ticker": "NVDA", "description": "", "description_notes": [WITHHELD]}
    with patch("services.ai_service.generate_daily_briefing", return_value={
            "summary": "ZZZ rallied.", "summary_notes": [STOP, OUTSIDE], "actions": [action],
            "generated_at": "2026-12-22T08:30:00Z", "advisory": True}):
        body = CLIENT.post("/ai/daily-briefing").json()
    assert body["summary_notes"] == [STOP, OUTSIDE]
    assert body["actions"] == [action]
