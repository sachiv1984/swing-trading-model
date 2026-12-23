"""
ST-30 (EPIC-03, v9.21, BLG-SEC-47): backend/main.py no_store_middleware.

Every API response is Cache-Control: no-store (plus Pragma: no-cache) unless
its path is in CACHEABLE_PATHS (/health). The header is set outside the auth
checks, so refused requests carry it too.
"""
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "backend"))

from fastapi.routing import APIRoute  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
import main  # noqa: E402

CLIENT = TestClient(main.app, raise_server_exceptions=False)


@pytest.fixture(autouse=True)
def _open_api(monkeypatch):
    monkeypatch.delenv("EDGE_SHARED_SECRET", raising=False)
    monkeypatch.delenv("API_KEY", raising=False)


def _assert_no_store(response):
    assert response.headers.get("cache-control") == "no-store"
    assert response.headers.get("pragma") == "no-cache"


# One route per group the story names. Each handler is replaced by a stub, so
# the test needs no database and proves the header on a 200, not on an error.
GROUPS = {
    "portfolio": "/portfolio",
    "position": "/positions",
    "trade": "/trades",
    "trade CSV": "/trades/export/csv",
    "cash": "/cash/summary",
    "journal": "/trades/{trade_id}/reflection",
    "plan": "/trade-plans",
    "AI": "/ai/journal-summary/history",
    "report": "/reports/monthly-pnl",
    "settings": "/settings",
}


@pytest.mark.parametrize("path", GROUPS.values(), ids=GROUPS.keys())
def test_a_successful_response_from_each_group_is_no_store(path, monkeypatch):
    matched = []

    async def stub(route, scope, receive, send):
        matched.append(route.path)
        await send({"type": "http.response.start", "status": 200,
                    "headers": [(b"content-type", b"application/json")]})
        await send({"type": "http.response.body", "body": b'{"status": "ok"}'})

    monkeypatch.setattr(APIRoute, "handle", stub)
    response = CLIENT.get(path.replace("{trade_id}", "1"))
    assert response.status_code == 200
    assert len(matched) == 1 and path.endswith(matched[0])
    _assert_no_store(response)


def test_health_has_no_cache_header():
    response = CLIENT.get("/health")
    assert "cache-control" not in response.headers
    assert "pragma" not in response.headers


def test_only_health_is_exempt():
    assert main.CACHEABLE_PATHS == {"/health"}
    _assert_no_store(CLIENT.get("/health/no-such-check"))


def test_refused_and_unknown_requests_are_no_store(monkeypatch):
    _assert_no_store(CLIENT.get("/no-such-route"))
    monkeypatch.setenv("API_KEY", "k")
    refused = CLIENT.get("/positions")
    assert refused.status_code == 401
    _assert_no_store(refused)
    monkeypatch.setenv("EDGE_SHARED_SECRET", "s")
    refused = CLIENT.get("/positions", headers={"X-API-Key": "k"})
    assert refused.status_code == 403
    _assert_no_store(refused)


def test_openapi_declares_the_header_on_every_shared_response_but_health():
    spec = yaml.safe_load((ROOT / "docs/reference/openapi.yaml").read_text())
    headers = spec["components"]["headers"]
    assert headers["CacheControlNoStore"]["schema"]["enum"] == ["no-store"]
    assert headers["PragmaNoCache"]["schema"]["enum"] == ["no-cache"]
    missing = {name for name, r in spec["components"]["responses"].items()
               if set(r.get("headers", {})) != {"Cache-Control", "Pragma"}}
    assert missing == {"OkOperationalHealth"}
