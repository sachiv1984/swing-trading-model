"""
ST-09 (EPIC-02, v9.20, BLG-SEC-48): backend/main.py edge_secret_middleware.

With EDGE_SHARED_SECRET set, a request without the Worker's X-Edge-Secret
header (a direct call to the public Render URL) is refused with 403, before
the X-API-Key check; GET /health and OPTIONS stay open. Unset, nothing changes
(local dev and staging until the owner switches it on).
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from fastapi.testclient import TestClient  # noqa: E402
from main import app, EDGE_SECRET_HEADER  # noqa: E402

CLIENT = TestClient(app, raise_server_exceptions=False)
SECRET = "edge-test-secret-value"


@pytest.fixture
def locked(monkeypatch):
    monkeypatch.setenv("EDGE_SHARED_SECRET", SECRET)
    monkeypatch.setenv("API_KEY", "api-test-key")


def test_header_name_is_the_one_the_worker_and_workflows_send():
    assert EDGE_SECRET_HEADER == "X-Edge-Secret"


@pytest.mark.parametrize("method,path", [("GET", "/positions"), ("POST", "/settings"), ("GET", "/health/detailed"),
                                         ("GET", "/no-such-route")])
def test_request_without_the_secret_is_refused(locked, method, path):
    r = CLIENT.request(method, path, headers={"X-API-Key": "api-test-key"})
    assert r.status_code == 403
    assert r.json() == {"status": "error", "message": "Forbidden"}


def test_wrong_secret_is_refused(locked):
    r = CLIENT.get("/positions", headers={"X-API-Key": "api-test-key", EDGE_SECRET_HEADER: SECRET + "x"})
    assert r.status_code == 403


def test_right_secret_passes_to_the_api_key_check(locked):
    # Right edge secret, wrong API key: refused by api_key_middleware (401), not here.
    r = CLIENT.get("/positions", headers={"X-API-Key": "wrong", EDGE_SECRET_HEADER: SECRET})
    assert r.status_code == 401


def test_health_and_options_stay_open(locked):
    assert CLIENT.get("/health").status_code != 403
    assert CLIENT.options("/positions", headers={"Origin": "http://localhost:3000",
                                                 "Access-Control-Request-Method": "GET"}).status_code != 403


def test_post_to_health_is_not_exempt(locked):
    assert CLIENT.post("/health").status_code == 403


def test_unset_secret_changes_nothing(monkeypatch):
    monkeypatch.delenv("EDGE_SHARED_SECRET", raising=False)
    monkeypatch.setenv("API_KEY", "api-test-key")
    r = CLIENT.get("/positions", headers={"X-API-Key": "wrong"})
    assert r.status_code == 401  # api key check still applies; no edge check


def test_refusal_carries_a_correlation_id(locked):
    r = CLIENT.get("/positions")
    assert r.status_code == 403
    assert r.headers.get("X-Correlation-ID")


# The System Status self-tests (backend/routers/test.py) call the API's own
# public URL, not through the Worker, so they must send the edge secret too
# (ST-09 code-review high finding, 2026-12-18).
from routers import test as test_router  # noqa: E402


def test_self_call_headers_carry_the_edge_secret_when_locked(locked):
    assert test_router._self_call_headers("k") == {"X-API-Key": "k", EDGE_SECRET_HEADER: SECRET}


def test_self_call_headers_unchanged_when_unlocked(monkeypatch):
    monkeypatch.delenv("EDGE_SHARED_SECRET", raising=False)
    assert test_router._self_call_headers("k") == {"X-API-Key": "k"}
    assert test_router._self_call_headers("") == {}


def test_quick_health_self_calls_send_key_and_edge_secret(locked, monkeypatch):
    seen = []

    class FakeResponse:
        status_code = 200

    class FakeClient:
        def __init__(self, *a, **k):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *a):
            return False

        async def get(self, url, headers=None):
            seen.append(headers)
            return FakeResponse()

    monkeypatch.setattr(test_router.httpx, "AsyncClient", FakeClient)
    r = CLIENT.get("/test/quick-health", headers={"X-API-Key": "api-test-key", EDGE_SECRET_HEADER: SECRET})
    assert r.status_code == 200
    assert seen and all(h == {"X-API-Key": "api-test-key", EDGE_SECRET_HEADER: SECRET} for h in seen)
