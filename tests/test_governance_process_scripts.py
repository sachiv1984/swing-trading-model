"""
Governance process scripts of EPIC-08, v9.22:
  ST-99  scripts/list_unmet_criteria.py       criteria not met as written
  ST-101 scripts/count_process_commits.py     process-only and code-touching commits
  ST-102 scripts/write_story_records.py       a story's records from one source
  ST-105 scripts/report_qa_log_size.py        QA log bytes per story
  ST-112 scripts/check_exclusions_review_due.py
"""
import importlib.util
import json
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
V921 = ROOT / "claude" / "cycles" / "2026-12-22__release-v9.21"
NOW = "2026-12-30T18:00:00Z"


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


unmet = _load("list_unmet_criteria")
commits = _load("count_process_commits")
records = _load("write_story_records")
size = _load("report_qa_log_size")
exclusions = _load("check_exclusions_review_due")


# --- ST-99: criteria not met as written -------------------------------------------

def test_the_v9_21_records_give_the_four_known_criteria():
    found = {(story, criterion) for _, story, criterion, _ in unmet.unmet(V921)}
    # ST-22's row says "AC part met" with no number; it has one open criterion, AC 1
    assert found == {("ST-12", "AC 2"), ("ST-22", ""), ("ST-34", "AC 3"), ("ST-87", "AC 2")}


def test_close_check_finds_the_story_the_v9_21_close_left_out(capsys):
    assert unmet.main([str(V921), "--close"]) == 1
    assert [l for l in capsys.readouterr().out.splitlines() if l.startswith("MISSING")] == [
        "MISSING ST-12: not in sprint_close.md Deviations"]


@pytest.mark.parametrize("line, expected", [
    ("- **ST-07 AC 2: not met as written.** Ruled 2026-12-30 by the Product Owner", [("ST-07", "AC 2")]),
    ("- **ST-07 AC 2: met, 2026-12-30.** ST-08 AC 1: not met.", [("ST-08", "AC 1")]),
    ("- **ST-07 AC 2: met, 2026-12-30.**", []),
    ("| ST-07 | not met | ST-07 AC 2 |", []),
])
def test_prose_lines(line, expected):
    assert [(s, c) for s, c, _ in unmet.from_prose(line)] == expected


def test_a_pipe_in_code_is_part_of_the_cell_and_a_broken_row_is_an_error():
    head = "| ST Item | What | AC | Result | Deviations |\n|---|---|---|---|---|\n"
    assert unmet.from_rows(head + "| ST-01 | runs `a | b` | x | Fail | AC 1 open |")[0][:2] == ("ST-01", "AC 1")
    with pytest.raises(ValueError):
        unmet.from_rows(head + "| ST-01 | a | b | x | Fail | AC 1 open |")


@pytest.mark.parametrize("line, criterion", [
    ("- Not met as written: ST-07 AC 2", "AC 2"), ("- ST-07 AC 1 met; AC 2 not met as written", "AC 2"),
    ("- ST-07: the second criterion was not met as written", ""),
])
def test_the_fixed_words_are_always_found(line, criterion):
    assert [i[:2] for i in unmet.from_prose(line)] == [("ST-07", criterion)]


def test_a_full_pass_row_is_not_listed():
    head = "| ST Item | Result | Deviations |\n|---|---|---|\n"
    assert unmet.from_rows(head + "| ST-01 | Pass | None |\n| ST-02 | Pass with notes | None |\n") == []
    assert unmet.from_rows(head + "| ST-03 | Pass_with_deviation | AC 1 open, BLG-XX-TBD |\n") == [
        ("ST-03", "AC 1", "Pass_with_deviation: AC 1 open, BLG-XX-TBD")]


# --- ST-101: commit counts ---------------------------------------------------------

@pytest.mark.parametrize("paths, kind", [
    (["claude/cycles/x/execution_state.json"], "process"),
    (["docs/governance/a.md", "CLAUDE.md", ".claude/settings.json"], "process"),
    (["docs/specs/a.md", "claude/x.md"], "spec"),
    (["claude/x.md", "docs/specs/a.md", "tests/test_a.py"], "code"),
    ([], "process"),
])
def test_commit_classes_follow_the_audit(paths, kind):
    assert commits.classify(paths) == kind


def test_counts_in_a_small_repository(tmp_path):
    def git(*args, date="2026-01-02T12:00:00Z"):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args], cwd=tmp_path, check=True,
                       capture_output=True, env={"PATH": "/usr/bin:/bin", "HOME": str(tmp_path),
                                                 "GIT_AUTHOR_DATE": date, "GIT_COMMITTER_DATE": date})

    def commit(path, date):
        target = tmp_path / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(date)
        git("add", "-A")
        git("commit", "-m", path, date=date)

    git("init", "-b", "main")
    # the end of v1.0 and the start and end of v1.1 all fall on one day
    commit("claude/before.md", "2026-01-02T08:00:00Z")
    commit("claude/cycles/one/closure_record.md", "2026-01-02T09:00:00Z")
    commit("claude/a.md", "2026-01-02T10:00:00Z")
    commit("docs/specs/b.md", "2026-01-02T11:00:00Z")
    commit("scripts/c.py", "2026-01-02T12:00:00Z")
    commit("claude/cycles/two/closure_record.md", "2026-01-02T13:00:00Z")
    commit("claude/after.md", "2026-01-02T14:00:00Z")
    start, end = (commits.closed_at("main", c, tmp_path) for c in ("one", "two"))
    assert commits.count("main", start, end, tmp_path) == {"process": 2, "spec": 1, "code": 1}
    assert commits.closed_at("main", "three", tmp_path) is None
    assert commits.count("main", end, None, tmp_path) == {"process": 1, "spec": 0, "code": 0}


def test_row_and_unknown_release(capsys):
    assert commits.row("v9.13", {"process": 61, "spec": 13, "code": 35}, 40) == \
        "| v9.13 | 61 | 13 | 35 | 109 | 40 | 1.52 |"
    assert commits.main(["--release", "v0.1"]) == 2


# --- ST-102: a story's records from one source -------------------------------------

LOG = "# QA\n\n## Merge Gate Confirmations\n\n- **QA sign-off:** by hand\n- **Merge:** <pending>\n"
PR = {"number": 7, "state": "MERGED", "mergedAt": "2026-12-30T17:00:00Z", "mergedBy": {"login": "owner"},
      "mergeCommit": {"oid": "b" * 40}, "headRefOid": "a" * 40, "headRefName": "exec/c1/EPIC-01",
      "baseRefName": "main"}


def _story(status="in_progress", deviations=True):
    return {"status": status, "deviations_filed": deviations, "commit_sha": None, "completed_utc": None,
            "acceptance_verified": False}


@pytest.fixture
def cycle(tmp_path):
    folder = tmp_path / "claude" / "cycles" / "c1"
    folder.mkdir(parents=True)
    esc = {"cycle": "c1", "disposition": "Open", "summary": "s"}
    state = {"cycle_id": "c1", "sealed": False,
             "epics": {"EPIC-01": {"status": "in_progress", "pr_status": "open", "pr_number": 7,
                                   "branch": "exec/c1/EPIC-01",
                                   "stories": {"ST-01": _story(), "ST-02": _story(deviations=False)}},
                       "EPIC-02": {"status": "not_started", "pr_status": "none",
                                   "stories": {"ST-03": _story("blocked_backend"), "ST-04": _story("blocked_qa")}}},
             "completed_items": [], "blocked_items": [], "delegated_items": ["ST-03"],
             "open_escalations": {"ESC-EXEC-1": esc, "ESC-EXEC-0": {**esc, "cycle": "c0"},
                                  "ESC-EXEC-2": {**esc, "disposition": "Resolved"}}}
    (folder / "execution_state.json").write_text(json.dumps(state))
    (folder / "qa_evidence_EPIC-01.md").write_text(LOG)
    (tmp_path / ".claude_current_state.json").write_text(json.dumps({"open_escalations": {}}))
    archive = tmp_path / "claude" / "escalations"
    archive.mkdir()
    (archive / "resolved_archive.json").write_text(json.dumps({"records": {"ESC-EXEC-2": {}}}))
    return folder


def _run(pr=PR):
    def run(*cmd):
        if cmd[0] == "gh":
            return json.dumps(pr)
        return "c" * 40 if cmd[1] == "rev-parse" else "2026-12-30T16:00:00+00:00"
    return run


MERGED = ("--merged", "EPIC-01", "--pr", "7", "--merged-by", "the user")


def _write(cycle, *args, pr=PR):
    code = records.main([str(cycle), *args], root=cycle.parents[2], run=_run(pr), now=NOW)
    return code, json.loads((cycle / "execution_state.json").read_text())


def test_done_writes_the_story_the_summary_and_the_mirror(cycle):
    code, state = _write(cycle, "--done", "ST-01", "--commit", "HEAD")
    story = state["epics"]["EPIC-01"]["stories"]["ST-01"]
    assert code == 0
    assert (story["status"], story["commit_sha"], story["completed_utc"], story["acceptance_verified"]) == (
        "done", "c" * 40, "2026-12-30T16:00:00+00:00", True)
    assert state["completed_items"] == ["ST-01"]
    assert (state["delegated_items"], state["blocked_items"]) == (["ST-03"], ["ST-04"])
    pointer = json.loads((cycle.parents[2] / ".claude_current_state.json").read_text())
    # not the other cycle's record, nor the one already archived
    assert list(pointer["open_escalations"]) == ["ESC-EXEC-1"]


def test_done_refuses_a_story_without_its_deviation_check(cycle):
    before = (cycle / "execution_state.json").read_text()
    assert _write(cycle, "--done", "ST-01,ST-02", "--commit", "HEAD")[0] == 1
    assert (cycle / "execution_state.json").read_text() == before


def test_merged_writes_the_state_and_the_qa_log_line(cycle):
    state = json.loads((cycle / "execution_state.json").read_text())
    for story in state["epics"]["EPIC-01"]["stories"].values():
        story["status"] = "done"
    (cycle / "execution_state.json").write_text(json.dumps(state))
    code, state = _write(cycle, *MERGED)
    assert code == 0
    assert state["merge_gate"] == {"epics_merged": ["EPIC-01"], "epics_pending": ["EPIC-02"], "all_merged": False}
    assert {s["status"] for s in state["epics"]["EPIC-01"]["stories"].values()} == {"merged"}
    log = (cycle / "qa_evidence_EPIC-01.md").read_text()
    assert "- **Merge:** PR #7 at head `aaaaaaaaa`, merged by the user, under the account owner, 2026-12-30T17:00:00Z, merge commit `bbbbbbbbb`" in log
    assert "- **QA sign-off:** by hand" in log  # the human confirmations are never written


def _finish(cycle, **extra):
    path = cycle / "execution_state.json"
    state = json.loads(path.read_text())
    for story in state["epics"]["EPIC-01"]["stories"].values():
        story["status"] = "done"
    path.write_text(json.dumps({**state, **extra}))


@pytest.mark.parametrize("change", [{"state": "OPEN"}, {"headRefName": "exec/c1/EPIC-02"}, {"baseRefName": "dev"},
                                    {"number": 8}])
def test_merged_refuses_a_pr_that_is_not_this_epics_merge(cycle, change):
    _finish(cycle)
    assert _write(cycle, *MERGED, pr={**PR, **change})[0] == 1


def test_an_epic_named_only_in_the_merge_order_stays_pending(cycle):
    _finish(cycle, merge_order=["EPIC-01", "EPIC-02", "EPIC-03"])
    (cycle / "sprint_backlog_index.json").write_text(json.dumps({"epics": {"EPIC-04": {}}}))
    _, state = _write(cycle, *MERGED)
    assert state["merge_gate"]["epics_pending"] == ["EPIC-02", "EPIC-03", "EPIC-04"]


def test_a_recorded_merge_line_is_kept_and_never_replaced_by_another(cycle):
    _finish(cycle)
    log = cycle / "qa_evidence_EPIC-01.md"
    kept = LOG.replace("<pending>", "PR #7 at head `a`, merged by X, merge commit `bbbbbbbbb`. CI: 64 passed")
    log.write_text(kept)
    assert _write(cycle, *MERGED)[0] == 0 and log.read_text() == kept
    log.write_text(LOG.replace("<pending>", "PR #6, merge commit `ddddddddd`"))
    assert _write(cycle, *MERGED)[0] == 1


@pytest.mark.parametrize("change", [{"status": "blocked_qa"}, {"status": "returned_to_backlog"},
                                    {"status": "deferred_at_planning"}, {"sign_off_record": {"status": "blocked"}}])
def test_done_refuses_a_blocked_story_and_an_uncleared_sign_off(cycle, change):
    path = cycle / "execution_state.json"
    state = json.loads(path.read_text())
    state["epics"]["EPIC-01"]["stories"]["ST-01"].update(change)
    path.write_text(json.dumps(state))
    assert _write(cycle, "--done", "ST-01", "--commit", "HEAD")[0] == 1


def test_the_mirror_does_not_reopen_a_resolved_escalation_or_hide_a_record_without_a_cycle(capsys):
    done = {"cycle": "c1", "disposition": "Resolved"}
    pointer = {"open_escalations": {"E": done}}
    state = {"cycle_id": "c1", "open_escalations": {"E": {**done, "disposition": "Open"}, "F": {"disposition": "Open"}}}
    assert records.mirror(state, pointer, {}) == [] and pointer["open_escalations"] == {"E": done}
    err = capsys.readouterr().err
    assert "E is Resolved" in err and "F has no cycle" in err


def test_a_deferred_escalation_moves_out_of_the_open_map():
    rec = {"cycle": "c1", "disposition": "Deferred"}
    pointer = {"open_escalations": {"E": {"cycle": "c1", "disposition": "Open"}}, "deferred_escalations": {}}
    state = {"cycle_id": "c1", "open_escalations": {"E": rec}}
    assert records.mirror(state, pointer, {}) == ["E"]
    assert pointer == {"open_escalations": {}, "deferred_escalations": {"E": rec}}
    assert records.mirror(state, pointer, {}) == []


@pytest.mark.parametrize("pr", [PR, {**PR, "state": "OPEN"}])
def test_merged_refuses_open_stories_and_an_unmerged_pr(cycle, pr):
    before = (cycle / "execution_state.json").read_text()
    assert _write(cycle, *MERGED, pr=pr)[0] == 1  # ST-01 is in progress
    assert (cycle / "execution_state.json").read_text() == before


def test_a_sealed_record_is_refused(cycle):
    state = json.loads((cycle / "execution_state.json").read_text())
    (cycle / "execution_state.json").write_text(json.dumps({**state, "sealed": True}))
    assert _write(cycle)[0] == 1


# --- ST-105: QA log size ------------------------------------------------------------

def test_log_size_per_story(tmp_path, capsys):
    base, now = tmp_path / "base", tmp_path / "now"
    base.mkdir(), now.mkdir()
    row = "| ST-01 | x |\n"
    (base / "qa_evidence_EPIC-01.md").write_text(row + "a" * (1000 - len(row)))
    (now / "qa_evidence_EPIC-01.md").write_text(row + "a" * (700 - len(row)))
    assert size.main([str(now)], baseline=base) == 0
    out = capsys.readouterr().out
    assert "700 bytes per story; v9.19: 1000; change -30% (target -30%: met)" in out and "⚠" not in out
    (now / "qa_evidence_EPIC-01.md").write_text(row + "a" * (900 - len(row)))
    assert size.main([str(now)], baseline=base) == 0  # advisory: never fails
    assert "⚠" in capsys.readouterr().out
    assert size.main([str(tmp_path)], baseline=base) == 2


# --- ST-112: exclusions re-confirmation ----------------------------------------------

def test_exclusions_review_is_reported_at_101_and_silent_before(tmp_path, capsys):
    folder = tmp_path / "docs" / "product" / "decisions"
    folder.mkdir(parents=True)
    (folder / "a--strategic-exclusions-reconfirmation.md").write_text("so the next is due at **101**.")
    assert exclusions.main(["--count", "100"], root=tmp_path) == 0
    assert capsys.readouterr().out == ""
    assert exclusions.main(["--count", "101"], root=tmp_path) == 1
    out = capsys.readouterr().out
    assert "RE-CONFIRMATION DUE" in out and "due at 101" in out


def test_a_newer_record_replaces_the_next_due_value(tmp_path):
    folder = tmp_path / "docs" / "product" / "decisions"
    folder.mkdir(parents=True)
    assert exclusions.main(["--count", "1"], root=tmp_path) == 2  # no record: an error, not silence
    for name, due in (("a", 101), ("b", 111)):
        (folder / f"{name}--strategic-exclusions-reconfirmation.md").write_text(f"so the next is due at **{due}**.")
    (tmp_path / ".claude_current_state.json").write_text('{"completed_cycle_count": 105}')
    assert exclusions.main([], root=tmp_path) == 0
    assert exclusions.main(["--count", "111"], root=tmp_path) == 1
