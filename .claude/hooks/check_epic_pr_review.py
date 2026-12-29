#!/usr/bin/env python3
# PostToolUse hook logic (Bash). When `gh pr create` has just opened a pull
# request from an exec/<cycle>/EPIC-xx branch, asks Claude to run the
# /epic-pr-review skill on it: a Director of Quality and a Product Owner agent
# review, posted as one PR comment (user direction, 2026-12-29).
# It only adds a reminder: it runs no review itself, blocks nothing, and stays
# silent whenever it cannot tell that an EPIC pull request was opened.
import json
import re
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def review_request(command, output, current_branch):
    """The reminder text, or None. Pure: no I/O, so it can be unit-tested."""
    if not re.search(r"\bgh\s+pr\s+create\b", command):
        return None
    url = re.search(r"https://github\.com/[\w.-]+/[\w.-]+/pull/(\d+)", output)
    head = re.search(r"(?:--head|-H)[ =]['\"]?([^\s'\"]+)", command)
    epic = re.fullmatch(r"exec/[^/]+/(EPIC-\d+)[\w-]*", head[1] if head else current_branch)
    if not url or not epic:
        return None
    return (
        f"{epic[1]}'s pull request #{url[1]} is open. The user asked for every EPIC pull request to be reviewed at this "
        f"point: run the /epic-pr-review skill on #{url[1]} now (.claude/skills/epic-pr-review/SKILL.md). "
        "Do not merge the pull request."
    )


def main():
    try:
        data = json.load(sys.stdin)
        command = data.get("tool_input", {}).get("command", "")
        if "gh" not in command:
            return
        response = data.get("tool_response", "")
        output = response if isinstance(response, str) else str(response.get("stdout", ""))
        branch = subprocess.run(["git", "branch", "--show-current"], cwd=PROJECT_ROOT,
                                capture_output=True, text=True, timeout=10).stdout.strip()
        message = review_request(command, output, branch)
    except Exception:
        return
    if message:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": message}}))


if __name__ == "__main__":
    main()
