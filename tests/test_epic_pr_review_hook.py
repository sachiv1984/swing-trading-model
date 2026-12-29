"""
The hook that asks for the two-agent review when an EPIC pull request opens
(.claude/hooks/check_epic_pr_review.py; user direction, 2026-12-29).
"""
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
HOOK = ROOT / ".claude" / "hooks" / "check_epic_pr_review.py"

_spec = importlib.util.spec_from_file_location("check_epic_pr_review", HOOK)
hook = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hook)

URL = "https://github.com/o/r/pull/12\n"
EPIC = "exec/2026-12-29__release-v9.22/EPIC-04"


def test_an_opened_epic_pull_request_asks_for_the_review():
    message = hook.review_request('git push && gh pr create --title "[EPIC-04] x"', URL, EPIC)
    assert "EPIC-04" in message and "#12" in message and "/epic-pr-review" in message
    assert "Do not merge" in message


def test_the_head_option_wins_over_the_current_branch():
    assert "EPIC-05" in hook.review_request(f"gh pr create --head {EPIC[:-1]}5 --fill", URL, "main")
    assert hook.review_request("gh pr create --head governance/x --fill", URL, EPIC) is None


@pytest.mark.parametrize("command, output, branch", [
    ("gh pr view 12", URL, EPIC),
    ("gh pr create --fill", "a pull request already exists", EPIC),  # nothing was opened
    ("gh pr create --fill", URL, "governance/x"),
    ("gh pr create --fill", URL, ""),
])
def test_anything_else_stays_silent(command, output, branch):
    assert hook.review_request(command, output, branch) is None


def _run(payload):
    return subprocess.run([sys.executable, str(HOOK)], input=payload, capture_output=True, text=True)


def test_the_hook_works_wherever_the_repository_is_checked_out():
    assert hook.PROJECT_ROOT == ROOT.resolve()


def test_the_hook_prints_context_for_claude():
    result = _run(json.dumps({"tool_input": {"command": f"gh pr create --head {EPIC}"},
                              "tool_response": {"stdout": URL}}))
    output = json.loads(result.stdout)["hookSpecificOutput"]
    assert output["hookEventName"] == "PostToolUse" and "#12" in output["additionalContext"]


@pytest.mark.parametrize("payload", ["", "not json", "{}", '{"tool_input": {"command": "ls"}}'])
def test_a_bad_or_unrelated_call_does_nothing(payload):
    result = _run(payload)
    assert result.returncode == 0 and result.stdout == ""


def test_the_hook_is_registered():
    settings = json.loads((ROOT / ".claude" / "settings.json").read_text())
    commands = [h["command"] for group in settings["hooks"]["PostToolUse"] if group["matcher"] == "Bash"
                for h in group["hooks"]]
    assert any(c.endswith("check-epic-pr-review.sh") for c in commands)
