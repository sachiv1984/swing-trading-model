"""ST-78 (BLG-GOV-437, EPIC-08, v9.21): a new P1/P2 for the active cycle needs a Merge Gate row.

Runs the real script in a throwaway git repository, in both modes.
"""
import json
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "check_p1p2_acceptance.py"
# Made-up backlog IDs are split ("BLG-" "OPS-900") so check_staged_backlog_ids.py does not read them as real.
CYCLE = "2026-12-22__release-v9.21"
QA = f"claude/cycles/{CYCLE}/qa_evidence_EPIC-02.md"


def item(blg="BLG-" "OPS-900", priority="P2 (Medium)", source=f"ST-12, EPIC-02, cycle `{CYCLE}` — 2026-12-23", extra=""):
    return (f"### {blg} — A title\n**Priority:** {priority}\n**Type:** Operations\n**Owner:** PMO Lead\n"
            f"**Source:** {source}\n**Effort:** S\n**Provisional-Target:** TBD\n{extra}\n**Problem**\nText.\n\n---\n\n")


class Repo:
    def __init__(self, path):
        self.path = path
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "t@example.com")
        self.git("config", "user.name", "t")
        self.state("Executing")
        self.write("claude/backlog/backlog.md", "# Backlog\n\n" + item("BLG-" "OPS-1", source=f"cycle `{CYCLE}`"))
        self.write("claude/backlog/backlog_archive.md", "# Archive\n")
        for version in ("v9.20", "v9.210"):
            self.write(f"claude/cycles/2026-12-17__release-{version}/release_plan.md", "# Plan\n")
        self.write(QA, "# QA\n\n## Merge Gate Confirmations\n\n- **P1/P2 found defects filed during this EPIC:** none\n")
        self.commit()
        self.git("branch", "base")

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.path, check=True, capture_output=True, text=True)

    def write(self, rel, text):
        p = self.path / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
        self.git("add", rel)

    def state(self, status):
        self.write(".claude_current_state.json", json.dumps({"active_cycle": CYCLE, "status": status}))

    def file_item(self, **kw):
        old = (self.path / "claude/backlog/backlog.md").read_text(encoding="utf-8")
        self.write("claude/backlog/backlog.md", old + item(**kw))

    def commit(self):
        self.git("commit", "-q", "-m", "x")

    def run(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *args], cwd=self.path, capture_output=True, text=True)

    def check(self):
        """The same answer from the staged check and, once committed, from the CI check."""
        staged = self.run("--staged")
        self.commit()
        ci = self.run("--base", "base")
        assert staged.returncode == ci.returncode, (staged.stderr, ci.stderr)
        return staged


@pytest.fixture
def repo(tmp_path):
    return Repo(tmp_path)


def test_new_p2_for_the_active_cycle_without_a_row_fails_and_names_it(repo):
    repo.file_item()
    out = repo.check()
    assert out.returncode == 1
    assert "BLG-" "OPS-900" in out.stderr and "Merge Gate Confirmations" in out.stderr


def test_p1_and_a_source_that_names_only_the_version_fail(repo):
    repo.file_item(priority="P1 (High)", source="ST-67 (EPIC-07, v9.21, `BLG-SPEC-249`) — 2026-12-29")
    assert repo.check().returncode == 1


@pytest.mark.parametrize("source", [
    "ST-12 (EPIC-02) — 2026-12-23",
    "User report — 2026-12-23",
    "ST-12, against `strategy_rules.md` v1.15 — 2026-12-23",
    "ST-12, against openapi.yaml v9.20 — 2026-12-23",
    "ST-12, prompt version v3.108 — 2026-12-23",
])
def test_a_source_that_names_no_cycle_counts_as_this_one(repo, source):
    repo.file_item(source=source)
    assert repo.check().returncode == 1


def test_passes_once_the_row_names_the_item(repo):
    repo.file_item()
    repo.write(QA, "# QA\n\n## Merge Gate Confirmations\n\n- **P1/P2 found defects filed during this EPIC:** "
                   "BLG-" "OPS-900 (P2), accepted by the Product Owner and Director of Quality\n")
    assert repo.check().returncode == 0


def test_a_mention_outside_the_merge_gate_section_does_not_count(repo):
    repo.file_item()
    repo.write(QA, "# QA\n\nBLG-" "OPS-900 filed.\n\n## Merge Gate Confirmations\n\nnone\n\n## Notes\n\nBLG-" "OPS-900\n")
    assert repo.check().returncode == 1


@pytest.mark.parametrize("kw", [
    {"priority": "P3 (Low)"},
    {"source": "cycle `2026-12-17__release-v9.20` — 2026-12-20"},
    {"source": "found after v9.20 shipped — 2026-12-20"},
    {"source": "hotfix after v9.210 — 2026-12-20"},
    {"extra": "**Merge Gate row pending:** 2026-12-23 - EPIC-05 has no QA log yet\n"},
])
def test_p3_another_cycle_and_a_dated_override_pass(repo, kw):
    repo.file_item(**kw)
    assert repo.check().returncode == 0


def test_an_undated_override_fails(repo):
    repo.file_item(extra="**Merge Gate row pending:** later\n")
    assert repo.check().returncode == 1


def test_editing_an_existing_item_passes(repo):
    text = (repo.path / "claude/backlog/backlog.md").read_text(encoding="utf-8")
    repo.write("claude/backlog/backlog.md", text.replace("Text.", "New text."))
    assert repo.check().returncode == 0


def test_does_not_apply_after_sprint_close(repo):
    repo.state("Sprint_Complete")
    repo.file_item()
    assert repo.check().returncode == 0


def test_unreadable_base_ref_is_an_error_not_a_pass(repo):
    assert repo.run("--base", "no-such-ref").returncode == 2


def test_the_hook_and_ci_both_run_it():
    root = SCRIPT.parent.parent
    assert "scripts/check_p1p2_acceptance.py --staged" in (root / ".githooks/pre-commit").read_text()
    assert "scripts/check_p1p2_acceptance.py --base" in (root / ".github/workflows/backlog-item-integrity.yml").read_text()


def test_a_one_line_item_is_read_like_any_other(repo):
    old = (repo.path / "claude/backlog/backlog.md").read_text(encoding="utf-8")
    repo.write("claude/backlog/backlog.md", old + "### BLG-" "OPS-900 — A title\n**Type:** Ops | **Priority:** P2 (Medium) "
               f"| **Source:** cycle `{CYCLE}` | **Effort:** S\n\n**Problem**\nText.\n")
    assert repo.check().returncode == 1


@pytest.mark.parametrize("log", [
    "- **P1/P2 found defects filed during this EPIC:** none\n- **After the merge:** filed as BLG-" "OPS-900, now P2\n",
    "- **P1/P2 found defects filed during this EPIC:** none (BLG-" "OPS-900 is P3)\n",
])
def test_a_mention_that_is_not_an_acceptance_row_does_not_count(repo, log):
    repo.file_item()
    repo.write(QA, "# QA\n\n## Merge Gate Confirmations\n\n" + log)
    assert repo.check().returncode == 1


@pytest.mark.parametrize("log", [
    "- **P1/P2 found after the merge (LL-v9.19-P3-02):** BLG-" "OPS-900 (P2), accepted\n",
    "- **P1/P2 found defects filed during this EPIC:** two\n  - BLG-" "OPS-900 (P2): accepted\n",
    "**P1/P2 found defects filed during this EPIC:** no P1.\n\n| Item | PO |\n|---|---|\n| BLG-" "OPS-900 x | Accepted |\n",
])
def test_every_row_layout_in_use_counts(repo, log):
    repo.file_item()
    repo.write(QA, "# QA\n\n## Merge Gate Confirmations\n\n" + log)
    assert repo.check().returncode == 0


def test_items_that_arrive_with_a_merge_from_main_are_not_new(repo):
    repo.git("checkout", "-q", "-b", "exec")
    repo.write("other.txt", "x")
    repo.commit()
    repo.git("checkout", "-q", "main")
    repo.file_item()
    repo.commit()
    repo.git("checkout", "-q", "exec")
    repo.git("merge", "-q", "--no-commit", "--no-ff", "main")
    assert repo.run("--staged").returncode == 0
    repo.file_item(blg="BLG-" "OPS-901")
    out = repo.run("--staged")
    assert out.returncode == 1 and "BLG-" "OPS-901" in out.stderr and "BLG-" "OPS-900" not in out.stderr
