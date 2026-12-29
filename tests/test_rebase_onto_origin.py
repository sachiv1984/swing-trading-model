"""
ST-64 (EPIC-04, v9.22, BLG-OPS-225): the snapshot workflow's rebase works when a
build or test step left another tracked file modified, and names the real cause
when it cannot run (scripts/rebase_onto_origin.sh). Uses real git repositories.
"""
import os
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
SCRIPT = ROOT / "scripts" / "rebase_onto_origin.sh"
ENV = {**os.environ, "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null",
       "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com",
       "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com"}


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, env=ENV, check=True, capture_output=True, text=True).stdout.strip()


def commit(cwd, name, text):
    (cwd / name).write_text(text)
    git(cwd, "add", name)
    git(cwd, "commit", "-m", name)


@pytest.fixture
def clone(tmp_path):
    """A clone with one local commit (the new baselines), on a branch whose origin
    has moved on by one other commit."""
    origin, other, work = tmp_path / "origin.git", tmp_path / "other", tmp_path / "work"
    git(tmp_path, "init", "--bare", "-b", "b", str(origin))
    git(tmp_path, "clone", str(origin), str(other))
    commit(other, "tracked.txt", "one")
    commit(other, "shot.png", "old")
    git(other, "push", "origin", "HEAD:b")
    git(tmp_path, "clone", "-b", "b", str(origin), str(work))
    commit(work, "shot.png", "new")
    commit(other, "elsewhere.txt", "x")
    git(other, "push", "origin", "HEAD:b")
    return work, other


def run(work, branch="b"):
    return subprocess.run(["bash", str(SCRIPT), branch], cwd=work, env=ENV, capture_output=True, text=True)


def test_a_modified_tracked_file_does_not_stop_the_rebase(clone):
    work, _ = clone
    (work / "tracked.txt").write_text("changed by the build")
    result = run(work)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "tracked.txt" in result.stdout  # the log names it
    assert (work / "elsewhere.txt").exists()
    assert (work / "tracked.txt").read_text() == "changed by the build"
    assert git(work, "show", "--name-only", "--format=", "HEAD") == "shot.png"  # and it is not committed


def test_a_conflict_is_reported_as_one_and_undone(clone):
    work, other = clone
    commit(other, "shot.png", "someone else's")
    git(other, "push", "origin", "HEAD:b")
    head = git(work, "rev-parse", "HEAD")
    result = run(work)
    assert result.returncode == 1
    assert "conflicted" in result.stdout and "shot.png" in result.stdout
    assert git(work, "rev-parse", "HEAD") == head


def test_a_refused_rebase_is_not_called_a_conflict(clone):
    work, _ = clone
    (work / "elsewhere.txt").write_text("untracked, in the way")
    result = run(work)
    assert result.returncode == 1
    assert "not a conflict" in result.stdout


def test_a_failed_fetch_says_so(clone):
    result = run(clone[0], "no-such-branch")
    assert result.returncode == 1
    assert "Could not fetch" in result.stdout


def test_the_workflow_uses_the_script():
    assert "scripts/rebase_onto_origin.sh" in (ROOT / ".github/workflows/update-visual-snapshots.yml").read_text()
