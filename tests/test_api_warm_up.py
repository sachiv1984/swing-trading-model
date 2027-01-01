"""
ST-21 (BLG-OPS-227, EPIC-04, v9.20) — scripts/api_warm_up.py wakes a Render
free-plan API before a scheduled check's first call: GET /health, retrying
a timeout, a connection error, a 429 or a 502/503/504, up to 3 attempts of 60 s.
"""
import io
import socket
import sys
import urllib.error
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import api_warm_up  # noqa: E402


class _Resp:
    def __init__(self, status):
        self.status = status

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def _http_error(code):
    return urllib.error.HTTPError("https://api.example/health", code, "x", {}, io.BytesIO(b""))


@pytest.mark.parametrize("answers,expected_calls,awake", [
    ([_Resp(200)], 1, True),
    ([socket.timeout("timed out"), _Resp(200)], 2, True),
    ([_http_error(503), _http_error(502), _Resp(200)], 3, True),
    ([_http_error(500)], 1, True),                      # the app answered: awake
    ([_http_error(401)], 1, True),
    ([urllib.error.URLError("refused")] * 3, 3, False),
    ([_http_error(504)] * 3, 3, False),
    ([ConnectionResetError(), socket.timeout(), _http_error(503)], 3, False),
], ids=["awake", "timeout-then-ok", "proxy-then-ok", "app-500", "app-401",
        "unreachable", "proxy-every-time", "mixed-never-up"])
def test_warm_up(answers, expected_calls, awake, capsys):
    calls, sleeps = [], []

    def opener(req, timeout):
        calls.append((req.full_url, timeout, dict(req.header_items())))
        answer = answers[len(calls) - 1]
        if isinstance(answer, Exception):
            raise answer
        return answer

    assert api_warm_up.warm_up("https://api.example/", sleep=sleeps.append, opener=opener, label="staging") is awake
    assert len(calls) == expected_calls
    assert all(url == "https://api.example/health" and t == 60 for url, t, _ in calls)
    assert all(headers == {} for _, _, headers in calls)   # /health needs no key or edge secret
    assert sleeps == [5] * (expected_calls - 1 if awake else expected_calls - 1)
    out = capsys.readouterr().out
    assert out.count("[INFO] staging warm-up GET /health attempt") == expected_calls


def test_warm_up_never_raises_on_an_unexpected_error():
    def opener(req, timeout):
        raise ValueError("bad url")
    assert api_warm_up.warm_up("https://api.example", sleep=lambda s: None, opener=opener) is False


def test_a_429_is_retried_after_the_attempts_own_time(capsys):
    """ST-78 (BLG-OPS-254, v9.23): run 52780311011 failed because a 429 during
    the wake-up counted as an answer and the next call met the same limit."""
    answers, sleeps = [_http_error(429), _http_error(429), _Resp(200)], []

    def opener(req, timeout):
        answer = answers.pop(0)
        if isinstance(answer, Exception):
            raise answer
        return answer

    assert api_warm_up.warm_up("https://api.example", sleep=sleeps.append, opener=opener) is True
    assert answers == [] and len(sleeps) == 2
    assert all(59 < s <= 60 for s in sleeps)
    assert capsys.readouterr().out.count("HTTP 429") == 2


@pytest.mark.parametrize("status,elapsed,expected", [
    (429, 0.0, 60), (429, 50, 10), (429, 58, 5), (429, 60, 5), (502, 0.0, 5), (504, 30, 5), (200, 1, None), (500, 1, None)])
def test_the_wait_never_makes_an_attempt_longer_than_a_timeout(status, elapsed, expected):
    wait = api_warm_up.wait_after(status, elapsed, 60, 5)
    assert wait == expected
    assert wait is None or elapsed + wait <= 65


# High review (2026-12-22): the job timeout must cover the script's worst
# case, or GitHub cancels the job before the alert step runs.
WORST_WARM_UP_S = api_warm_up.WARMUP_ATTEMPTS * api_warm_up.WARMUP_TIMEOUT_S + \
    (api_warm_up.WARMUP_ATTEMPTS - 1) * api_warm_up.WARMUP_RETRY_DELAY_S
SETUP_ALLOWANCE_S = 90  # checkout, Python setup, pip install, alert step


@pytest.mark.parametrize("workflow,warm_ups,first_calls_s", [
    ("api-key-cross-environment-check.yml", 2, 4 * 15),
    ("nightly-stop-update-staleness-check.yml", 1, 30),
    ("post-deploy-stop-health.yml", 1, 60),
])
def test_job_timeout_covers_the_worst_case(workflow, warm_ups, first_calls_s):
    import yaml
    wf = yaml.safe_load((Path(__file__).resolve().parent.parent / ".github" / "workflows" / workflow).read_text())
    (job,) = wf["jobs"].values()
    worst = warm_ups * WORST_WARM_UP_S + first_calls_s + SETUP_ALLOWANCE_S
    assert job["timeout-minutes"] * 60 >= worst, (workflow, worst)
