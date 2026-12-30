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
                   "BLG-" "OPS-900 (P2), accepted by the Product Owner and Director of Quality, 2026-12-23\n")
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
    "- **P1/P2 found after the merge (LL-v9.19-P3-02):** BLG-" "OPS-900 (P2), accepted by the PO and DoQ, 2026-12-23\n",
    "- **P1/P2 found defects filed during this EPIC:** two\n  - BLG-" "OPS-900 (P2): accepted 2026-12-23, PO and DoQ\n",
    "**P1/P2 found defects filed during this EPIC:** no P1.\n\n| Item | PO acceptance | DoQ acceptance |\n|---|---|---|\n"
    "| BLG-" "OPS-900 x | Accepted 2026-12-23 | Accepted 2026-12-23 |\n",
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


# ST-98 (BLG-GOV-449, EPIC-08, v9.22): the row says who accepted the item and when, or that it is fixed.
sys.path.insert(0, str(SCRIPT.parent))
import check_p1p2_acceptance as check  # noqa: E402

A, B = "BLG-" "OPS-900", "BLG-" "OPS-901"


def missing(row, blg=A):
    """What the check finds missing for blg in one P1/P2 row; [] = accepted or fixed, None = no row is about it."""
    log = f"# QA\n\n## Merge Gate Confirmations\n\n- **P1/P2 found defects filed during this EPIC:** {row}\n"
    return check.acceptances([log]).get(blg)


# The v9.21 rows, word for word, from 62fc7425f~1 (before the acceptances of 2026-12-29) and 62fc7425f (as sealed).
BE_251_ON = (
    "BLG-BE-251 (P1), found in ST-22 and fixed by hotfix PR #2501 (merge commit `2106f7e53`, 2026-12-23): accepted by "
    "the user as Product Owner and Director of Quality, in session 2026-12-29, with its last criterion still open. That "
    "criterion is the production evaluation of the 2026-12-31 month-end, confirmed by a read of "
    "`momentum_signal_runs.evaluated_month_end` on or after 2027-01-01. The item stays open until then. BLG-BE-261 (P2, "
    "v9.22), found while checking BLG-BE-251 in production: accepted by the user as Product Owner and Director of "
    "Quality, in session 2026-12-29, as a known issue; no wrong exit has been seen, and exits need confirmation. "
    "BLG-FE-371 (P2), a user report fixed outside the sprint plan by hotfix PR #2504 on 2026-12-23 and recorded here "
    "because no EPIC owns it: accepted by the user as Product Owner and Director of Quality, in session 2026-12-29, "
    'including the "Enter a number." wording; complete.')
EPIC_02_BEFORE = "BLG-FE-366 (P2, v9.22), filed by Product Owner ruling 2026-12-23. " + BE_251_ON
EPIC_02_SEALED = (
    "BLG-FE-366 (P2, v9.22), filed by Product Owner ruling 2026-12-23: accepted by the user as Product Owner and "
    "Director of Quality, in session, recorded 2026-12-29T16:15:16Z at sprint close, as a known issue to fix in v9.22 "
    "(the report already tells the user to verify the figures and take tax advice). " + BE_251_ON)
EPIC_03_BEFORE = (
    "BLG-SEC-52 (P1, v9.22), BLG-OPS-245 (P1, v9.22) and BLG-SEC-53 (P2, v9.22), all older than or outside this EPIC's "
    "code.")
EPIC_03_SEALED = EPIC_03_BEFORE + (
    " BLG-SEC-52 is complete (2026-12-29, the owner's decision). BLG-OPS-245 and BLG-SEC-53: accepted by the user as "
    "Product Owner and Director of Quality, in session, recorded 2026-12-29T16:15:16Z at sprint close, as known issues "
    "to fix in v9.22. Reasons: BLG-OPS-245's limits apply only while the repository is private, and it is public again; "
    "for BLG-SEC-53, the local pre-commit and pre-PR scans still run.")


@pytest.mark.parametrize("row, blg", [
    (EPIC_02_BEFORE, "BLG-FE-366"), (EPIC_03_BEFORE, "BLG-SEC-52"),
    (EPIC_03_BEFORE, "BLG-OPS-245"), (EPIC_03_BEFORE, "BLG-SEC-53"),
])
def test_the_v921_rows_fail_as_they_stood_before_the_acceptances(row, blg):
    assert missing(row, blg) == ['the word "accepted"']


@pytest.mark.parametrize("row, blg", [
    (EPIC_02_SEALED, "BLG-FE-366"), (EPIC_02_SEALED, "BLG-BE-251"), (EPIC_02_SEALED, "BLG-BE-261"),
    (EPIC_02_SEALED, "BLG-FE-371"), (EPIC_03_SEALED, "BLG-SEC-52"), (EPIC_03_SEALED, "BLG-OPS-245"),
    (EPIC_03_SEALED, "BLG-SEC-53"),
])
def test_the_v921_rows_pass_as_sealed(row, blg):
    assert missing(row, blg) == []


@pytest.mark.parametrize("row", [
    f"{A} (P2), fixed in this EPIC",
    f"{A} (P2): a wrong label. Fixed in `abc1234`",
    f"one, `{A}` (P2, wrong total). Fixed on this branch in `9e807be8` before merge",
    f"{A} (P2), complete.",
])
def test_a_row_that_says_the_defect_is_fixed_passes_without_an_acceptance(row):
    assert missing(row) == []


@pytest.mark.parametrize("row", [
    f"{A} (P2), not fixed here", f"{A} (P2), to be fixed in v9.23", f"{A} (P2) has not been fixed.",
    f"{A} (P2), partly fixed", f"{A} (P2), open until fixed", f"{A} (P2): the fixed 2R line is wrong",
    f"{A} (P2), a known issue to fix in v9.23", f"{A} (P2), incomplete.",
])
def test_words_near_fixed_do_not_pass(row):
    assert missing(row) == ['the word "accepted"']


@pytest.mark.parametrize("row, parts", [
    (f"{A} (P2): accepted by the Product Owner, 2026-12-23", ["the Director of Quality"]),
    (f"{A} (P2): accepted by the DoQ, 2026-12-23", ["the Product Owner"]),
    (f"{A} (P2), filed 2026-12-20: accepted by the PO and DoQ", ["a date"]),
    (f"{A} (P2): accepted", ["the Product Owner", "the Director of Quality", "a date"]),
    (f"{A} (P2): not yet accepted by the PO and DoQ, 2026-12-23", ['the word "accepted"']),
    (f"{A} (P2): to be accepted by the PO and DoQ, 2026-12-23", ['the word "accepted"']),
])
def test_each_missing_part_is_named(row, parts):
    assert missing(row) == parts


def test_an_acceptance_covers_only_the_items_its_sentence_is_about():
    ok = "accepted by the PO and DoQ, 2026-12-23"
    assert missing(f"{A} (P2) and {B} (P2): {ok}", B) == []
    assert missing(f"{A} (P2), found while checking {B}: {ok}", B) is None
    assert missing(f"{A} (P2), documentation. {B} (P2). Accepted by the PO and DoQ, 2026-12-23") != []
    assert missing(f"{A} (P2): {ok}; {B} (P2), open", B) == ['the word "accepted"']
    assert missing(f"{A} (P2): will not be fixed, {ok}") == []


def test_a_table_needs_both_roles():
    head = "no P1.\n\n| Item | PO acceptance | DoQ acceptance |\n|---|---|---|\n"
    assert missing(f"{head}| {A} x | Accepted 2026-12-23 | Pending |") == ["the Director of Quality"]
    assert missing(f"{head}| {A} x | Fixed in-branch (`abc`) | Fixed |") == []


def test_the_message_names_the_missing_part(repo):
    repo.file_item()
    repo.write(QA, f"# QA\n\n## Merge Gate Confirmations\n\n- **P1/P2 found defects:** {A} (P2): accepted by the PO, "
                   "2026-12-23\n")
    out = repo.check()
    assert out.returncode == 1 and "missing the Director of Quality" in out.stderr


def test_the_prompt_states_the_same_rule():
    text = (SCRIPT.parent.parent / "claude/system/execution_prompt_appendix.md").read_text(encoding="utf-8")
    rule = text[text.index("**Checked (BLG-GOV-437"):]
    rule = rule[:rule.index("\n")]
    for part in ("accepted", "Product Owner", "Director of Quality", "date", "fixed"):
        assert part in rule


@pytest.mark.parametrize("text, lacking", [
    ("found after the login bug was fixed in ST-12; still open", ['the word "accepted"']),
    ("still open; a related typo was fixed in abc123", ['the word "accepted"']),
    ("fixed in the next release", ['the word "accepted"']),
    ("fixed, but only on staging", ['the word "accepted"']),
    ("should get fixed in v9.23", ['the word "accepted"']),
    ("accepted by the Director of Quality, 2026-12-30; Product Owner acceptance pending", ["the Product Owner"]),
    ("accepted by the Product Owner, 2026-12-30, awaiting the Director of Quality", ["the Director of Quality"]),
])
def test_a_fix_of_something_else_or_an_open_decision_does_not_count(text, lacking):
    assert missing(f"{A} (P1): {text}") == lacking
