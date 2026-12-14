"""
ST-41 (BLG-QA-279, EPIC-06, v9.19) — scripts/check_staged_backlog_ids.py, the
pre-commit check that every backlog ID a staged diff mentions exists, and that
a newly filed ID is not already used on another open branch.

IDs in this file are built at run time (blg("FE", 9001)) so that committing the
file does not trip the check it tests.
"""
import importlib.util
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "check_staged_backlog_ids.py"
_spec = importlib.util.spec_from_file_location("ckblg", SCRIPT)
ckblg = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ckblg)


def blg(ns, n):
    return "BLG-" + ns + "-" + str(n)


A, B, NEW = blg("FE", 9001), blg("QA", 9002), blg("GOV", 9003)
KNOWN = {A: "Existing item", B: "Archived item"}


def test_existing_id_passes():
    assert ckblg.check([("docs/x.md", f"see {A} and {B}")], KNOWN, KNOWN, {}) == []


def test_missing_id_fails_naming_the_id_and_file():
    problems = ckblg.check([("tests/t.py", f"# tracked by {NEW}")], KNOWN, KNOWN, {})
    assert len(problems) == 1 and problems[0].startswith(f"MISSING {NEW}:") and "tests/t.py" in problems[0]


def test_id_filed_in_the_same_commit_passes():
    staged = {**KNOWN, NEW: "New item"}
    added = [(ckblg.BACKLOG, f"### {NEW} — New item"), ("docs/x.md", f"follow-up {NEW}")]
    assert ckblg.check(added, staged, KNOWN, {"origin/main": KNOWN}) == []


def test_id_another_open_branch_uses_fails_naming_the_branch():
    staged = {**KNOWN, NEW: "My item"}
    added = [(ckblg.BACKLOG, f"### {NEW} — My item")]
    refs = {"origin/main": KNOWN, "origin/exec/c/EPIC-05": {**KNOWN, NEW: "Their item"}}
    problems = ckblg.check(added, staged, KNOWN, refs)
    assert problems == [p for p in problems if p.startswith(f"COLLISION {NEW}: origin/exec/c/EPIC-05")]
    assert len(problems) == 1


def test_same_item_on_another_branch_is_not_a_collision():
    staged = {**KNOWN, NEW: "Shared item"}
    added = [(ckblg.BACKLOG, f"### {NEW} —   Shared   item")]
    refs = {"origin/exec/c/EPIC-05": {NEW: "Shared item"}}
    assert ckblg.check(added, {**staged, NEW: "Shared item"}, KNOWN, refs) == []


def test_retitling_an_id_already_on_this_branch_is_not_a_collision():
    added = [(ckblg.BACKLOG, f"### {A} — Existing item, reworded")]
    assert ckblg.check(added, {**KNOWN, A: "Existing item, reworded"}, KNOWN, {"origin/main": KNOWN}) == []


@pytest.mark.parametrize("line", [
    "placeholder BLG-FE-TBD and BLG-XXX-TBD and BLG-FE-??? are not IDs",
    f"a lessons row about a guessed {NEW} that was never filed (no-blg-check)",
])
def test_placeholders_and_marked_lines_pass(line):
    assert ckblg.check([("x.md", line)], KNOWN, KNOWN, {}) == []


def test_spec_debt_d_form_is_checked():
    d = blg("SPEC", "D9004")
    assert ckblg.check([("x.md", d)], KNOWN, KNOWN, {})[0].startswith(f"MISSING {d}:")
    assert ckblg.check([("x.md", d)], {d: "t"}, {}, {}) == []


def test_added_lines_reads_only_added_lines_with_their_file():
    diff = (f"diff --git a/x.md b/x.md\n--- a/x.md\n+++ b/x.md\n@@ -1 +1 @@\n-old {A}\n+new {B}\n"
            f"diff --git a/y.md b/y.md\ndeleted file mode 100644\n--- a/y.md\n+++ /dev/null\n@@ -1 +0,0 @@\n-gone {NEW}\n")
    assert ckblg.added_lines(diff) == [("x.md", f"new {B}")]


# --- end to end against a real git index -------------------------------------

def _git(repo, *args):
    subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True)


@pytest.fixture
def repo(tmp_path):
    _git(tmp_path, "init", "-q", "-b", "work")
    _git(tmp_path, "config", "user.email", "t@example.invalid")
    _git(tmp_path, "config", "user.name", "t")
    backlog = tmp_path / ckblg.BACKLOG
    backlog.parent.mkdir(parents=True)
    backlog.write_text(f"# Backlog\n\n### {A} — Existing item\n")
    (tmp_path / ckblg.ARCHIVE).write_text(f"### {B} — Archived item\n")
    (tmp_path / ".claude_current_state.json").write_text('{"active_cycle": "c"}')
    _git(tmp_path, "add", ".")
    _git(tmp_path, "commit", "-q", "-m", "base")
    _git(tmp_path, "update-ref", "refs/remotes/origin/main", "HEAD")
    # another open EPIC branch that filed NEW under a different title
    _git(tmp_path, "checkout", "-q", "-b", "other")
    backlog.write_text(backlog.read_text() + f"\n### {NEW} — Their item\n")
    _git(tmp_path, "commit", "-qam", "other files NEW")
    _git(tmp_path, "update-ref", "refs/remotes/origin/exec/c/EPIC-05", "HEAD")
    _git(tmp_path, "checkout", "-q", "work")
    return tmp_path


def _run(repo):
    return subprocess.run([sys.executable, str(SCRIPT)], cwd=repo, capture_output=True, text=True)


def test_e2e_missing_reference_is_blocked(repo):
    (repo / "spec.md").write_text(f"tracked by {blg('FE', 9005)}\n")
    _git(repo, "add", "spec.md")
    out = _run(repo)
    assert out.returncode == 1 and f"MISSING {blg('FE', 9005)}" in out.stderr


def test_e2e_file_and_reference_in_one_commit_passes(repo):
    backlog = repo / ckblg.BACKLOG
    new = blg("FE", 9006)
    backlog.write_text(backlog.read_text() + f"\n### {new} — Fresh item\n")
    (repo / "spec.md").write_text(f"tracked by {new} and {A}\n")
    _git(repo, "add", ".")
    out = _run(repo)
    assert out.returncode == 0, out.stderr


def test_e2e_id_used_on_open_branch_is_blocked_naming_it(repo):
    backlog = repo / ckblg.BACKLOG
    backlog.write_text(backlog.read_text() + f"\n### {NEW} — My item\n")
    _git(repo, "add", ".")
    out = _run(repo)
    assert out.returncode == 1 and f"COLLISION {NEW}: origin/exec/c/EPIC-05" in out.stderr


def test_e2e_other_cycle_branch_is_not_read(repo):
    _git(repo, "update-ref", "refs/remotes/origin/exec/old/EPIC-01", "refs/remotes/origin/exec/c/EPIC-05")
    _git(repo, "update-ref", "-d", "refs/remotes/origin/exec/c/EPIC-05")
    backlog = repo / ckblg.BACKLOG
    backlog.write_text(backlog.read_text() + f"\n### {NEW} — My item\n")
    _git(repo, "add", ".")
    assert _run(repo).returncode == 0


def test_e2e_own_remote_branch_is_not_read(repo):
    # this branch pushed NEW earlier under an old title, then renumbers/retitles it
    _git(repo, "update-ref", "refs/remotes/origin/work", "refs/remotes/origin/exec/c/EPIC-05")
    _git(repo, "update-ref", "-d", "refs/remotes/origin/exec/c/EPIC-05")
    backlog = repo / ckblg.BACKLOG
    backlog.write_text(backlog.read_text() + f"\n### {NEW} — My item\n")
    _git(repo, "add", ".")
    out = _run(repo)
    assert out.returncode == 0, out.stderr
