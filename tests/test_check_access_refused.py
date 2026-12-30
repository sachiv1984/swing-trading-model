"""
ST-66 (EPIC-05, v9.22, BLG-OPS-243): the daily probe alerts when production answers
a request that has no access token, and a probe that proved nothing never passes.
"""
import http.server
import sys
import threading
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import check_access_refused as check  # noqa: E402

TEAM = "team.cloudflareaccess.com"
SIGN_IN = (302, TEAM, False)


@pytest.fixture
def run(monkeypatch):
    monkeypatch.setenv("EDGE_APP_URL", "https://app.example/")
    monkeypatch.setenv("EDGE_ACCESS_TEAM_DOMAIN", TEAM)
    monkeypatch.setenv("API_URL", "https://api.example")

    def go(site=SIGN_IN, site_api=SIGN_IN, render=(403, None, True), argv=(), telegram_fails=False):
        answers = {"https://app.example/": site, "https://app.example/api/positions": site_api,
                   "https://api.example/positions": render, "https://api.example/health": (200, None, True)}
        sent = []

        def get(url):
            answer = answers[url]
            if isinstance(answer, Exception):
                raise answer
            return answer

        def send(message):
            if telegram_fails:
                raise RuntimeError("Telegram is down")
            sent.append(message)

        monkeypatch.setattr(check, "send_telegram", send)
        return check.main(list(argv), get=get, sleep=lambda s: None, wake=lambda url: True), sent
    return go


def test_every_request_refused_passes_without_a_message(run):
    assert run() == (0, [])


@pytest.mark.parametrize("probe,label", [
    ("site", check.SITE), ("site_api", check.SITE_API), ("render", check.RENDER_API)])
def test_an_open_address_sends_one_message_and_fails(run, probe, label):
    code, sent = run(**{probe: (200, None, True)})
    assert code == 1
    assert len(sent) == 1
    assert f"{label}: HTTP 200" in sent[0]
    assert "example" not in sent[0]


def test_render_answering_401_says_the_edge_check_is_off(run):
    code, sent = run(render=(401, None, True))
    assert code == 1 and "edge secret check is off" in sent[0]


@pytest.mark.parametrize("status,host,is_json,team,expected", [
    (403, None, True, None, "refused"),
    (403, None, True, TEAM, "answered"),
    (403, None, False, None, "unknown"),
    (403, None, False, TEAM, "unknown"),
    (302, TEAM, True, TEAM, "refused"),
    (302, "evil.example", True, TEAM, "answered"),
    (302, f"{TEAM}.evil.example", True, TEAM, "answered"),
    (302, None, True, TEAM, "answered"),
    (302, TEAM, True, None, "answered"),
    (200, None, True, TEAM, "answered"),
    (401, None, True, None, "answered"),
    (404, None, True, None, "answered"),
    (422, None, True, None, "answered"),
    (408, None, True, None, "unknown"),
    (429, None, True, None, "unknown"),
    (500, None, True, None, "unknown"),
    (503, None, True, None, "unknown"),
])
def test_verdict(status, host, is_json, team, expected):
    assert check.verdict(status, host, is_json, team) == expected


@pytest.mark.parametrize("answers, named", [
    ({"render": (401, None, True)}, "edge secret check is off"),
    ({"site": (403, None, True), "site_api": (403, None, True)}, "Cloudflare Access is off"),
])
def test_one_lock_off_is_reported_without_saying_the_data_is_open(run, answers, named):
    code, sent = run(**answers)
    assert code == 1 and len(sent) == 1
    assert named in sent[0] and "still refused" in sent[0] and "open to anyone" not in sent[0]


def test_an_open_address_is_named_as_open_even_beside_a_lock_that_is_off(run):
    _, sent = run(site=(200, None, True), render=(401, None, True))
    assert "open to anyone" in sent[0] and "still refused" not in sent[0]


@pytest.mark.parametrize("answer", [(503, None, True), (403, None, False), TimeoutError(), ConnectionResetError()])
def test_no_usable_answer_fails_without_claiming_the_data_is_open(run, answer):
    assert run(render=answer) == (1, [])


def test_an_open_address_is_reported_even_when_another_gives_no_answer(run):
    code, sent = run(site=(200, None, True), render=(503, None, True))
    assert code == 1 and len(sent) == 1


def test_a_late_answer_is_used(monkeypatch):
    answers = iter([(503, None, True), TimeoutError(), (403, None, True)])

    def get(url):
        answer = next(answers)
        if isinstance(answer, Exception):
            raise answer
        return answer
    assert check.probe("x", "u", None, get, lambda s: None) == ("refused", 403)


def test_a_message_that_cannot_be_sent_fails(run):
    assert run(site=(200, None, True), telegram_fails=True)[0] == 1


def test_the_open_route_test_sends_a_marked_message_and_passes(run):
    code, sent = run(argv=["--test-open-route"])
    assert code == 0
    assert len(sent) == 1 and sent[0].startswith("TEST: ") and check.OPEN_ROUTE in sent[0]


def test_the_open_route_test_still_fails_when_real_data_is_open(run):
    code, sent = run(argv=["--test-open-route"], render=(200, None, True))
    assert code == 1
    # A real alert: no TEST mark, and the test route is not named.
    assert len(sent) == 1 and not sent[0].startswith("TEST") and check.OPEN_ROUTE not in sent[0]


def test_the_open_route_test_fails_when_the_message_cannot_be_sent(run):
    assert run(argv=["--test-open-route"], telegram_fails=True)[0] == 1


@pytest.mark.parametrize("name", ["EDGE_APP_URL", "EDGE_ACCESS_TEAM_DOMAIN", "API_URL"])
def test_a_missing_setting_fails(run, monkeypatch, name):
    monkeypatch.setenv(name, "")
    assert run() == (1, [])


def test_fetch_follows_no_redirect_and_sends_no_credentials():
    seen = []

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            seen.append(({k.lower() for k in self.headers}, self.headers["User-Agent"]))
            self.send_response(302)
            self.send_header("Location", f"https://{TEAM}/cdn-cgi/access/login")
            self.end_headers()

        def log_message(self, *args):
            pass

    server = http.server.HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        assert check.fetch(f"http://127.0.0.1:{server.server_port}/positions") == (302, TEAM, False)
    finally:
        server.shutdown()
        server.server_close()
    assert len(seen) == 1
    assert not seen[0][0] & {"x-api-key", "x-edge-secret", "cookie", "authorization"}
    # Cloudflare answers 403 to Python's default User-Agent before Access is reached.
    assert seen[0][1] == check.USER_AGENT


def test_the_output_holds_no_address(run, capsys):
    run(site=(200, None, True), render=(503, None, True))
    assert "example" not in capsys.readouterr().out


def test_the_workflow_runs_daily_and_passes_every_setting():
    workflow = yaml.safe_load((ROOT / ".github/workflows/access-refusal-check.yml").read_text())
    minute, hour, *rest = workflow[True]["schedule"][0]["cron"].split()
    assert minute.isdigit() and hour.isdigit() and rest == ["*", "*", "*"]
    env = workflow["jobs"]["refusal"]["steps"][-1]["env"]
    assert {"EDGE_APP_URL", "EDGE_ACCESS_TEAM_DOMAIN", "API_URL",
            "TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID"} <= set(env)


def test_the_runbook_section_the_message_names_exists():
    text = (ROOT / "docs/ops/access_control_runbook.md").read_text()
    assert "### 6.1 " in text
    assert "section 6.1" in check.build_message([(check.SITE, 200)])
