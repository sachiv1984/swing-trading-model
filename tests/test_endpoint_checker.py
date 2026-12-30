"""ST-40 (BLG-BE-258, v9.22): POST /test/endpoints is safe to run and its result means something."""
import asyncio
import json
import os
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import httpx
import psycopg2
import pytest

from routers import test as checker

URL = os.environ.get("DATABASE_URL", "")
LIVE = [{"RENDER": "true", "RENDER_SERVICE_NAME": "trading-assistant-api"}, {"DEPLOY_ENV": "production"}, {}, {"DEPLOY_ENV": "typo"}]
MAY_CHANGE = [{"RENDER": "true", "RENDER_SERVICE_NAME": "trading-assistant-api-staging"}, {"DEPLOY_ENV": "staging"}, {"DEPLOY_ENV": "development"}]
# Non-GET checks that run on the live app and answer 2xx: each writes nothing.
READ_ONLY = {"POST /digest/events", "POST /digest/si05/send", "POST /validate/calculations",
             "POST /replay/run", "POST /test/rate-limit-scenarios", "POST /portfolio/size"}


def _reachable():
    try:
        psycopg2.connect(URL, connect_timeout=2).close()
        return True
    except Exception:
        return False


def _run(monkeypatch, env, answer):
    """Run the checker with every call answered by answer(request) -> (code, body)."""
    calls = []

    def handle(request):
        calls.append((request.method, request.url.path, json.loads(request.content or b"null")))
        code, body = answer(request)
        return httpx.Response(code, json=body)

    client = httpx.AsyncClient
    monkeypatch.setattr(checker.httpx, "AsyncClient", lambda **kw: client(transport=httpx.MockTransport(handle)))
    monkeypatch.setattr(checker.os, "environ", dict(env))
    monkeypatch.setattr(checker.os, "getenv", lambda *a: None)
    result = asyncio.run(checker.test_all_endpoints(SimpleNamespace(base_url="http://app/", headers={})))
    return result, calls


def _ok(request):
    return 200, {"data": {"id": "row-1"}}


@pytest.mark.parametrize("env", LIVE)
def test_the_live_app_gets_no_call_that_changes_data(monkeypatch, env):
    result, calls = _run(monkeypatch, env, _ok)
    skipped = {r["endpoint"] for r in result["results"] if r["status"] == "skipped"}
    assert {"POST /watchlist", "POST /price-alerts", "POST /saved-filters", "POST /trade-plans", "POST /ai/chat",
            "POST /ops/purge-audit-logs", "POST /positions/nightly-stop-update"} <= skipped
    assert result["summary"]["skipped"] == len(skipped)
    assert len(calls) == result["summary"]["total"] - len(skipped)
    # Whatever else is not a GET must be one that writes nothing, or one the endpoint refuses.
    # These answers are all 200, so a check that expects a refusal fails.
    passed = {r["endpoint"] for r in result["results"] if r["status"] == "pass" and not r["endpoint"].startswith("GET ")}
    assert passed == READ_ONLY


def test_calls_that_must_be_refused_cannot_write(monkeypatch):
    """The import replaces every stored backtest row with what it is sent."""
    _, calls = _run(monkeypatch, LIVE[0], _ok)
    bodies = {path: body for method, path, body in calls if method != "GET"}
    assert bodies["/strategy/benchmark/import"] == {}
    assert bodies["/digest/si05/send"] == {"dry_run": True}
    assert bodies["/digest/events"]["dry_run"] is True


@pytest.mark.parametrize("env", MAY_CHANGE)
def test_elsewhere_nothing_is_skipped_and_each_added_row_is_deleted(monkeypatch, env):
    result, calls = _run(monkeypatch, env, _ok)
    assert result["summary"]["skipped"] == 0
    deleted = {path for method, path, _ in calls if method == "DELETE"}
    assert {f"/{t}/row-1" for t in ("watchlist", "price-alerts", "saved-filters", "trade-plans")} <= deleted
    added = {path: body for method, path, body in calls if method == "POST"}
    for path in ("/watchlist", "/price-alerts", "/trade-plans"):
        assert added[path]["ticker"].startswith("ZZTEST") and len(added[path]["ticker"]) == 10


def test_a_row_that_stays_behind_fails_its_check(monkeypatch):
    result, _ = _run(monkeypatch, {"DEPLOY_ENV": "staging"},
                     lambda r: (500, {}) if r.method == "DELETE" and r.url.path.endswith("row-1") else _ok(r))
    row = next(r for r in result["results"] if r["endpoint"] == "POST /watchlist")
    assert (row["status"], row["error"]) == ("fail", "The test row was not removed: HTTP 500")


def test_expected_codes_decide_the_result(monkeypatch):
    result, _ = _run(monkeypatch, LIVE[0], lambda r: (404, {}))
    status = {r["endpoint"]: r["status"] for r in result["results"]}
    assert status["DELETE /watchlist/test-entry-id"] == "pass"
    assert status["GET /positions"] == "fail"
    summary = result["summary"]
    assert summary["success_rate"] == round(100 * summary["passed"] / (summary["total"] - summary["skipped"]), 1)


@pytest.mark.skipif(not _reachable(), reason="needs a real Postgres (CI Phase B)")
def test_two_real_runs_leave_every_list_as_it_was():
    script = Path(__file__).with_name("_endpoint_checker_live.py")
    done = subprocess.run([sys.executable, str(script), URL], capture_output=True, text=True, timeout=240)
    assert done.returncode == 0, done.stderr[-2000:]
    out = json.loads(done.stdout.splitlines()[-1])
    assert out["after"] == out["before"]
    assert "KEEP" in out["after"]["backtest_trades"] and "TSLA" in out["after"]["watchlist"]
    assert out["digests"] == 0
    for run in out["runs"]:
        results = {r["endpoint"]: r for r in run["results"]}
        for name in ("POST /watchlist", "POST /price-alerts", "POST /saved-filters", "POST /trade-plans",
                     "DELETE /watchlist/test-entry-id", "PATCH /signals/{id} (watchlisted)"):
            assert results[name]["status"] == "pass", results[name]
    for path, answer in out["bad_ids"].items():
        assert answer == [404, {"status": "error", "message": "Not found"}], path
