"""ST-24 (BLG-FE-328, EPIC-03, v9.19): the Dashboard briefing card's
"Ask the AI" request body, sent to the real POST /ai/chat route and its real
ChatRequest model (only services.ai_service.ai_chat, which calls the model, is replaced).

The body comes from tests/fixtures/dashboard_ask_ai_request.json, which the
Playwright scenario SC-PD-06 asserts the card actually posts. Before v9.19 the
card sent the briefing summary string as `context`; ChatRequest.context is
Optional[dict] ({ticker, position_id}), so every question got a 422.
"""
import json
import os
import sys
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from fastapi import FastAPI  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

import routers.ai as ai_router  # noqa: E402
import services.ai_service as ai_service  # noqa: E402

FIXTURE = json.loads((Path(__file__).parent / "fixtures" / "dashboard_ask_ai_request.json").read_text())
ANSWER = {"response": "NVDA is closest to its stop.", "advisory": True, "model": "m", "answer_id": None}


def _client():
    app = FastAPI()
    app.include_router(ai_router.router)
    return TestClient(app)


def _post(body):
    with patch.object(ai_service, "ai_chat", return_value=dict(ANSWER)) as chat:
        response = _client().post("/ai/chat", json=body)
    return response, chat


def test_the_cards_request_body_is_accepted_by_the_real_chat_route():
    response, chat = _post(FIXTURE["body"])
    assert response.status_code == 200, response.text
    assert response.json()["response"] == ANSWER["response"]
    chat.assert_called_once_with(question=FIXTURE["question"], context_opts=None)


def test_the_pre_v9_19_body_with_the_summary_string_is_rejected():
    old_body = {"question": FIXTURE["question"],
                "context": "Your portfolio has 2 open positions. NVDA is near its trailing stop."}
    response, chat = _post(old_body)
    assert response.status_code == 422
    chat.assert_not_called()
