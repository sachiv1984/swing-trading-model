#!/usr/bin/env python3
# PreToolUse hook logic (Edit|Write) — asks for the first-time-right Pass A line
# before the first code edit of a story, not only at its commit (BLG-GOV-451, v9.22;
# LL-v9.21-P3-02: 14 v9.21 stories recorded the line after the build).
#
# On an exec/**/EPIC-xx branch, an edit to non-test src/ or backend/ code is refused
# (exit 2) until the current story's execution_state.json notes hold a
# "First-time-right: <date> pass A — ..." or "... not applicable — ..." line. The line
# test is check_commit_gates.py's own, so the two hooks accept the same records.
#
# An edit names no story, so the current story is read from the EPIC's state:
#   - its `in_progress` stories; each needs the line;
#   - with none in progress, any `not_started` story that already has the line;
#   - with no `not_started` story either, the edit is a fix after the build: allowed.
# Silent when it cannot tell (no EPIC in the branch name, unreadable state). It sees
# only the Edit and Write tools: a file changed through Bash (sed, a script) is caught
# by the commit hook, which stays as it is.
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_commit_gates import FTR_PASS_A, PROJECT_ROOT, approve, is_code_file, load_execution_state, run  # noqa: E402


def first_edit_block(path, branch, execution_state):
    """Return the reason to refuse the edit, or None. Pure: no I/O, so it can be unit-tested.
    path is relative to the repository root."""
    epic_id = re.fullmatch(r"exec/.+/(EPIC-\d+)", branch or "")
    if not epic_id or not is_code_file(path) or not isinstance(execution_state, dict):
        return None
    stories = ((execution_state.get("epics") or {}).get(epic_id.group(1)) or {}).get("stories") or {}

    def recorded(story):
        return bool(FTR_PASS_A.search(str(story.get("notes") or "")))

    def with_status(status):
        return {sid: s for sid, s in stories.items() if (s or {}).get("status") == status}

    current = with_status("in_progress")
    if current:
        missing = sorted(sid for sid, s in current.items() if not recorded(s))
        if not missing:
            return None
        who = ", ".join(missing)
    else:
        waiting = with_status("not_started")
        if not waiting or any(recorded(s) for s in waiting.values()):
            return None
        who = f"the current story (no {epic_id.group(1)} story is in_progress)"
    return (
        f"BLOCKED — first-time-right Pass A not recorded for {who}: {path} is application code. Before the first code "
        "edit, run /first-time-right pass A and add its line to the story's notes in execution_state.json: "
        "'First-time-right: <date> pass A — ...', or 'First-time-right: <date> not applicable — <reason>'. If no story "
        "is in_progress, set the one you are working on (also when fixing a finished story)."
    )


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        approve()
    file_path = (data.get("tool_input") or {}).get("file_path") or ""
    if not file_path:
        approve()
    path = os.path.relpath(os.path.realpath(os.path.join(PROJECT_ROOT, file_path)), os.path.realpath(PROJECT_ROOT))
    if not is_code_file(path):
        approve()
    reason = first_edit_block(path, run(["git", "branch", "--show-current"]).strip(), load_execution_state())
    if reason:
        print(reason, file=sys.stderr)
        sys.exit(2)
    approve()


if __name__ == "__main__":
    main()
