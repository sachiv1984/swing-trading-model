"""scripts/check_staging_ai_output.py: real drafts and a briefing on staging."""
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import check_staging_ai_output as check  # noqa: E402


def _draft(text="Entry is planned at $250.0.", **data):
    return {"data": {"available": True, "fields": {"entry_rationale": text}, **data}}


@pytest.mark.parametrize("status, answer, passes", [
    (200, _draft(), True),
    (200, _draft("The $250.0 entry marks the breakout level."), False),
    (200, _draft("Exit if price closes below the $235.0 stop."), False),
    (200, _draft(""), False),
    (200, {"data": {"available": False, "error": "No drafted section passed the wording check"}}, False),
    (500, None, False),
    (None, None, False),
])
def test_a_draft_passes_only_with_clean_text(status, answer, passes):
    problems, _ = check.judge_draft(status, answer, 250.0, 235.0)
    assert (not problems) is passes


def _run_briefing(monkeypatch, summary, grace=True, actions=(), notes=(), briefing_status=200):
    def call(base, key, method, path, body=None):
        if path == "/positions":
            return 200, [{"ticker": "ACME.L", "grace_period": grace}, {"ticker": "ZZZ", "grace_period": False}]
        return briefing_status, {"summary": summary, "actions": list(actions), "summary_notes": list(notes)}
    monkeypatch.setattr(check, "call", call)
    return check.check_briefing("https://staging", "key")


@pytest.mark.parametrize("summary, expected", [
    ("ACME's stop of £4.20 is its initial stop, held during the grace period (Day 3 of 10).", 0),
    ("ACME.L's stop has not been recalculated since entry.", 1),
    ("The stop on ACME is stale.", 1),
    ("ACME's stop needs updating.", 1),
    # Another position's stop is not this check's subject, and is not a pass either.
    ("ZZZ's stop is stale.", 2),
    ("ACME is up 2% today.", 2),
])
def test_the_briefing_result(monkeypatch, summary, expected):
    assert _run_briefing(monkeypatch, summary) == expected


def test_an_action_or_app_note_is_judged_too(monkeypatch):
    action = {"ticker": "ACME.L", "description": "Hold.", "description_notes": [{"text": "The stop is overdue."}]}
    assert _run_briefing(monkeypatch, "All quiet.", actions=[action]) == 1
    note = {"kind": "stop_time", "text": "ACME.L's stop: not recalculated since entry."}
    assert _run_briefing(monkeypatch, "All quiet.", notes=[note]) == 1


def test_no_position_in_grace_and_no_briefing_are_not_a_pass(monkeypatch):
    assert _run_briefing(monkeypatch, "All quiet.", grace=False) == 2
    assert _run_briefing(monkeypatch, None) == 1
    assert _run_briefing(monkeypatch, "ACME's stop is held.", briefing_status=500) == 1


def test_the_public_log_shows_no_ticker_or_figure(monkeypatch, capsys):
    _run_briefing(monkeypatch, "ACME's stop of £4.20 is 2.5% below its price of £1,234.50, held in grace (Day 3 of 10), "
                               "while ZZZ is down 7%.")
    out = capsys.readouterr().out
    assert "Day 3 of 10" in out
    for private in ("ACME", "ZZZ", "4.20", "2.5", "1,234", "7%"):
        assert private not in out


def test_ten_plans_and_every_result_counts(monkeypatch, capsys):
    bodies = []

    def call(base, key, method, path, body=None):
        bodies.append(body)
        bad = body["ticker"] == "BARC.L"
        return 200, _draft("This is a breakout level for entry." if bad else "Entry is planned.", withheld_fields=["setup_thesis"])
    monkeypatch.setattr(check, "call", call)
    assert check.check_drafts("https://staging", "key") == 1
    assert len(bodies) == 10
    assert all(b["setup_type"] == "Breakout" and "signal_data" not in b
               and b["planned_stop_price"] < b["planned_entry_price"] for b in bodies)
    assert "9 of 10 pass; the app withheld a section in 10" in capsys.readouterr().out


def test_staging_is_compared_with_the_last_commit_that_deploys_it(monkeypatch):
    """Run 53217929474 failed: main's newest commit had changed nothing that deploys."""
    compared = []
    monkeypatch.setenv("STAGING_API_URL", "https://staging")
    monkeypatch.setenv("STAGING_API_KEY", "key")
    monkeypatch.setenv("EXPECTED_COMMIT_SHA", "newest")
    monkeypatch.setattr(check, "warm_up", lambda url: True)
    monkeypatch.setattr(check, "check_host_is_staging_backend", lambda url, key: "")
    monkeypatch.setattr(check, "latest_deploy_commit", {"newest": "last-deployed"}.get)
    monkeypatch.setattr(check, "check_deployed_commit", lambda url, key, sha: compared.append(sha) or "stop here")
    assert check.main() == 1
    assert compared == ["last-deployed"]


def test_it_starts_as_the_workflow_starts_it():
    """No packages installed, and not from the repository's folder."""
    run = subprocess.run([sys.executable, "-I", "-S", str(ROOT / "scripts/check_staging_ai_output.py")],
                         cwd="/", env={"PATH": os.environ["PATH"]}, capture_output=True, text=True, timeout=60)
    assert run.returncode == 1
    assert "must be set" in run.stdout
