"""
ST-25 (BLG-OPS-222, EPIC-02, v9.21): the scheduled health check also polls the
front end, expecting Cloudflare Access's login redirect. Runs the workflow's
own shell step with a stand-in curl.
"""
import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).parent.parent
STEPS = yaml.safe_load((ROOT / ".github/workflows/health-check-alert.yml").read_text())["jobs"]["health-check"]["steps"]
POLL = next(s for s in STEPS if s.get("id") == "front_end")
ALERT = next(s for s in STEPS if "front end failed" in s["name"])
LOGIN = "302 https://team.example.com/cdn-cgi/access/login/app"


def _poll(tmp_path, answers, app_url="https://app.example.com", test_url=""):
    """Run the step; `answers` are curl's outputs in turn. Returns (code, outputs)."""
    (tmp_path / "answers").write_text("\n".join(answers) + "\n")
    for name, body in {
        "curl": 'echo "$*" >> "$DIR/calls"; n=$(wc -l < "$DIR/calls"); sed -n "${n}p" "$DIR/answers"',
        "sleep": ":",
    }.items():
        stub = tmp_path / name
        stub.write_text(f"#!/bin/sh\n{body}\n")
        stub.chmod(0o755)
    out = tmp_path / "out"
    result = subprocess.run(
        ["bash", "-e", "-c", POLL["run"]], capture_output=True, text=True,
        env={"PATH": f"{tmp_path}:/usr/bin:/bin", "DIR": str(tmp_path), "GITHUB_OUTPUT": str(out),
             "APP_URL": app_url, "TEST_URL": test_url, "TEAM_DOMAIN": "team.example.com"},
    )
    outputs = dict(line.split("=", 1) for line in out.read_text().splitlines()) if out.exists() else {}
    return result.returncode, outputs


@pytest.mark.parametrize("answers, fail_count", [
    ([LOGIN], "0"),
    (["000 ", "503 ", LOGIN], "2"),  # recovered: no alert
    (["000 "] * 3, "3"),
    (["200 "] * 3, "3"),  # the login is no longer in front of the site
    (["302 https://elsewhere.example.com/"] * 3, "3"),
    (["302 https://team.example.com.evil.example/"] * 3, "3"),
])
def test_only_three_failures_in_a_row_alert(tmp_path, answers, fail_count):
    code, outputs = _poll(tmp_path, answers)
    assert (code, outputs["fail_count"]) == (0, fail_count)
    assert "steps.front_end.outputs.fail_count == '3'" in ALERT["if"]


def test_the_test_url_replaces_the_real_one(tmp_path):
    _poll(tmp_path, [LOGIN], test_url="https://wrong.example.com")
    calls = (tmp_path / "calls").read_text()
    assert "wrong.example.com" in calls and "app.example.com" not in calls


def test_a_missing_setting_fails_the_run(tmp_path):
    assert _poll(tmp_path, [LOGIN], app_url="")[0] == 1
