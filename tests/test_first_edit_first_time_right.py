"""ST-100 (BLG-GOV-451, EPIC-08, v9.22): the first-time-right line is asked for before the first code edit.

.claude/hooks/check_first_edit.py refuses an Edit or Write to non-test src/ or backend/ code on an
exec/** branch until the current story's notes hold the line. The commit hook is unchanged
(tests/test_commit_gates_first_time_right.py).
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
HOOKS = ROOT / ".claude" / "hooks"
sys.path.insert(0, str(HOOKS))
import check_first_edit as hook  # noqa: E402

BRANCH = "exec/2026-12-29__release-v9.22/EPIC-05"
PASS_A = "First-time-right: 2026-12-30 pass A — 1 done"


def state(**stories):
    """state(ST_14=("in_progress", notes)) -> an execution_state with those EPIC-05 stories."""
    return {"epics": {"EPIC-05": {"stories": {k.replace("_", "-"): {"status": s, "notes": n}
                                              for k, (s, n) in stories.items()}}}}


@pytest.mark.parametrize("path", ["backend/services/x.py", "src/pages/Positions.js"])
@pytest.mark.parametrize("notes", ["", "First-time-right: 2026-12-30 pass B — done"])
def test_blocks_until_the_current_story_has_the_line(path, notes):
    reason = hook.first_edit_block(path, BRANCH, state(ST_14=("in_progress", notes), ST_15=("not_started", PASS_A)))
    assert reason and "/first-time-right" in reason and "ST-14" in reason and "ST-15" not in reason


@pytest.mark.parametrize("notes", [PASS_A, "First-time-right: 2026-12-30 not applicable — dependency pin only"])
def test_allows_once_the_line_exists(notes):
    assert hook.first_edit_block("src/a.js", BRANCH, state(ST_14=("in_progress", notes))) is None


def test_every_story_in_progress_needs_the_line():
    reason = hook.first_edit_block("src/a.js", BRANCH, state(ST_14=("in_progress", PASS_A), ST_15=("in_progress", "")))
    assert "ST-15" in reason and "ST-14" not in reason


def test_no_story_in_progress():
    assert "in_progress" in hook.first_edit_block("src/a.js", BRANCH, state(ST_13=("done", PASS_A), ST_14=("not_started", "")))
    assert hook.first_edit_block("src/a.js", BRANCH, state(ST_14=("not_started", PASS_A))) is None
    assert hook.first_edit_block("src/a.js", BRANCH, state(ST_13=("done", ""), ST_14=("blocked_qa", ""))) is None


@pytest.mark.parametrize("branch", ["main", "hotfix/x", "governance/2026-12-29-release-v9.22", ""])
def test_other_branches_are_not_affected(branch):
    assert hook.first_edit_block("src/a.js", branch, state(ST_14=("in_progress", ""))) is None


@pytest.mark.parametrize("path", ["docs/specs/data_model.md", "scripts/x.py", "tests/test_x.py", "src/lib/a.test.js",
                                  "backend/routers/test.py", "claude/backlog/backlog.md", "../other/src/a.js"])
def test_other_paths_are_not_affected(path):
    assert hook.first_edit_block(path, BRANCH, state(ST_14=("in_progress", ""))) is None


def test_silent_when_the_state_cannot_be_read():
    assert hook.first_edit_block("src/a.js", BRANCH, None) is None
    assert hook.first_edit_block("src/a.js", "exec/x/EPIC-09", state(ST_14=("in_progress", ""))) is None


@pytest.mark.parametrize("branch, notes, code", [(BRANCH, "", 2), (BRANCH, PASS_A, 0), ("main", "", 0)])
def test_end_to_end(tmp_path, branch, notes, code):
    repo, hooks = tmp_path / "repo", tmp_path / "hooks"
    (repo / "src").mkdir(parents=True)
    hooks.mkdir()
    subprocess.run(["git", "init", "-q", "-b", branch], cwd=repo, check=True)
    (repo / "es.json").write_text(json.dumps(state(ST_14=("in_progress", notes))))
    (repo / ".claude_current_state.json").write_text(json.dumps({"execution_state_path": "es.json"}))
    shutil.copy(HOOKS / "check_first_edit.py", hooks)
    gates = (HOOKS / "check_commit_gates.py").read_text()
    marker = 'PROJECT_ROOT = "/root/swing-trading-model"'
    assert marker in gates
    (hooks / "check_commit_gates.py").write_text(gates.replace(marker, f'PROJECT_ROOT = "{repo}"'))
    for path in (str(repo / "src" / "new.js"), "src/new.js"):
        out = subprocess.run([sys.executable, str(hooks / "check_first_edit.py")], capture_output=True, text=True,
                             input=json.dumps({"tool_input": {"file_path": path}}))
        assert out.returncode == code, out.stderr
        assert ("BLOCKED" in out.stderr) == (code == 2)


def test_the_hook_is_registered_for_edit_and_write():
    groups = json.loads((ROOT / ".claude" / "settings.json").read_text())["hooks"]["PreToolUse"]
    assert any(g["matcher"] == "Edit|Write" and any(h["command"].endswith("/check-first-edit.sh") for h in g["hooks"])
               for g in groups)
