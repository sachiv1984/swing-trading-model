"""
ST-41 (BLG-GOV-363, EPIC-06, v9.12) — scripts/check_execution_state_consistency.py
passes on a consistent execution_state.json and fails, naming the field, for
each of execution_prompt.md §9.2's four equality breaks.

ST-44 (BLG-GOV-397, EPIC-07, v9.14) adds two checks: a done/merged story must
have deviations_filed true, and every `## ESC-EXEC-*` heading in the sibling
execution_escalations.md must have a key in open_escalations.

ST-38 (BLG-QA-240, EPIC-07, v9.15): the expected epics_pending set is the
sprint's full EPIC list (initialised epics ∪ merge_order ∪ the sibling
sprint_backlog_index.json), so an EPIC not yet initialised counts as pending.

ST-39 (BLG-GOV-432, EPIC-06, v9.19): a process note or *_utc field later than
the script's clock read fails, naming the field; an unbacked :00:00 time of day
is reported as a warning.

ST-33 (BLG-GOV-435, EPIC-06, v9.20): an ESC-EXEC-* key in open_escalations whose
cycle is this cycle needs a `## <ID>` heading in execution_escalations.md; an
EPIC with pr_status merged needs status merged on itself and on every story
other than returned_to_backlog and deferred_at_planning ones.

ST-97 (BLG-QA-300, EPIC-07, v9.22): a merged EPIC's evidence log names every
test_scenarios file, or its "Scenarios run" gives a full-suite CI run ID.
"""
import copy
import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("ckstate", ROOT / "scripts" / "check_execution_state_consistency.py")
ckstate = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ckstate)

CONSISTENT = {
    "completed_items": ["ST-01", "ST-02"],
    "blocked_items": ["ST-03"],
    "delegated_items": ["ST-04"],
    "open_escalations": {"ESC-EXEC-20261013-01": {"item": "ST-03", "disposition": "Open"}},
    "merge_gate": {"epics_merged": ["EPIC-01"], "epics_pending": ["EPIC-02"], "all_merged": False},
    "epics": {
        "EPIC-01": {"status": "merged", "pr_status": "merged", "qa_signed_off": True, "stories": {
            "ST-01": {"status": "merged", "commit_sha": "a1", "completed_utc": "2026-10-13T00:00:00Z", "deviations_filed": True},
        }},
        "EPIC-02": {"status": "in_progress", "pr_status": "none", "qa_signed_off": False, "stories": {
            "ST-02": {"status": "done", "commit_sha": "b2", "completed_utc": "2026-10-13T01:00:00Z", "deviations_filed": True},
            "ST-03": {"status": "blocked_decision", "commit_sha": None, "completed_utc": None},
            "ST-04": {"status": "blocked_backend", "commit_sha": None, "completed_utc": None},
            "ST-05": {"status": "not_started", "commit_sha": None, "completed_utc": None},
        }},
    },
}


def _break(fn):
    state = copy.deepcopy(CONSISTENT)
    fn(state)
    return ckstate.check_state(state)


def test_consistent_state_passes():
    assert ckstate.check_state(CONSISTENT) == []


@pytest.mark.parametrize("mutate, field", [
    # equality 1: completed_items vs done/merged stories
    (lambda s: s["completed_items"].remove("ST-02"), "completed_items"),
    (lambda s: s["epics"]["EPIC-02"]["stories"]["ST-05"].update(status="done", commit_sha="c", completed_utc="t", deviations_filed=True), "completed_items"),
    # equality 2: blocked_items ∪ delegated_items vs blocked_* stories
    (lambda s: s["delegated_items"].clear(), "blocked_items/delegated_items"),
    (lambda s: s["blocked_items"].append("ST-05"), "blocked_items/delegated_items"),
    # equality 3: merge_gate.epics_merged / epics_pending vs pr_status
    (lambda s: s["epics"]["EPIC-02"].update(pr_status="merged"), "merge_gate.epics_merged"),
    (lambda s: s["merge_gate"].update(epics_pending=[]), "merge_gate.epics_pending"),
    # equality 4: all_merged vs epics_pending empty
    (lambda s: s["merge_gate"].update(all_merged=True), "merge_gate.all_merged"),
])
def test_each_equality_break_names_its_field(mutate, field):
    problems = _break(mutate)
    assert problems and any(p.startswith(field + ":") for p in problems), problems


def test_done_story_without_commit_sha_or_completed_utc_fails():
    problems = _break(lambda s: s["epics"]["EPIC-02"]["stories"]["ST-02"].update(commit_sha=None, completed_utc=""))
    assert "ST-02.commit_sha: empty on a story with status done" in problems
    assert "ST-02.completed_utc: empty on a story with status done" in problems


def test_qa_signed_off_epic_must_be_done():
    problems = _break(lambda s: s["epics"]["EPIC-02"].update(qa_signed_off=True))
    assert any(p.startswith("EPIC-02.status:") for p in problems)


def test_cli_exit_codes(tmp_path, capsys):
    good = tmp_path / "good.json"
    good.write_text(json.dumps(CONSISTENT))
    assert ckstate.main([str(good)]) == 0
    bad_state = copy.deepcopy(CONSISTENT)
    bad_state["merge_gate"]["all_merged"] = True
    bad = tmp_path / "bad.json"
    bad.write_text(json.dumps(bad_state))
    assert ckstate.main([str(bad)]) == 1
    assert "merge_gate.all_merged" in capsys.readouterr().out
    assert ckstate.main([]) == 2


ESCALATIONS_MD = """# Execution Escalations

## ESC-EXEC-20261013-01

- **ST/EPIC item:** ST-03 / EPIC-02
"""


def test_consistent_state_with_escalations_passes():
    assert ckstate.check_state(CONSISTENT, ESCALATIONS_MD) == []


@pytest.mark.parametrize("status", ["done", "merged"])
def test_done_story_with_deviations_filed_false_fails_naming_the_story(status):
    problems = _break(lambda s: s["epics"]["EPIC-02"]["stories"]["ST-02"].update(status=status, deviations_filed=False))
    assert f"ST-02.deviations_filed: is False on a story with status {status} (expected true)" in problems


def test_done_story_without_deviations_filed_fails():
    problems = _break(lambda s: s["epics"]["EPIC-02"]["stories"]["ST-02"].pop("deviations_filed"))
    assert any(p.startswith("ST-02.deviations_filed:") for p in problems), problems


def test_not_started_story_with_deviations_filed_false_passes():
    assert _break(lambda s: s["epics"]["EPIC-02"]["stories"]["ST-05"].update(deviations_filed=False)) == []


def test_escalation_heading_without_open_escalations_key_fails_naming_the_id():
    md = ESCALATIONS_MD + "\n## ESC-EXEC-20261014-02\n\n- **ST/EPIC item:** ST-04 / EPIC-02\n"
    problems = ckstate.check_state(CONSISTENT, md)
    assert problems == ["open_escalations.ESC-EXEC-20261014-02: heading in execution_escalations.md has no key"]


def test_escalation_check_ignores_non_heading_mentions():
    md = ESCALATIONS_MD + "\nSee ESC-EXEC-20261099-09 and ### ESC-EXEC-20261099-08 in prose.\n"
    assert ckstate.check_state(CONSISTENT, md) == []


def test_cli_reads_sibling_escalations_file(tmp_path, capsys):
    (tmp_path / "execution_state.json").write_text(json.dumps(CONSISTENT))
    (tmp_path / "execution_escalations.md").write_text(ESCALATIONS_MD)
    assert ckstate.main([str(tmp_path / "execution_state.json")]) == 0
    (tmp_path / "execution_escalations.md").write_text(ESCALATIONS_MD + "\n## ESC-EXEC-20261014-02\n")
    assert ckstate.main([str(tmp_path / "execution_state.json")]) == 1
    assert "open_escalations.ESC-EXEC-20261014-02" in capsys.readouterr().out


SEVEN = ["EPIC-01", "EPIC-02", "EPIC-03", "EPIC-04", "EPIC-05", "EPIC-06", "EPIC-07"]


def _partial(pending, all_merged):
    """Two EPICs merged and initialised; five listed in merge_order only."""
    return {
        "merge_order": SEVEN,
        "completed_items": ["ST-01", "ST-02"],
        "blocked_items": [], "delegated_items": [],
        "merge_gate": {"epics_merged": ["EPIC-01", "EPIC-02"], "epics_pending": pending, "all_merged": all_merged},
        "epics": {
            "EPIC-01": {"status": "merged", "pr_status": "merged", "qa_signed_off": True, "stories": {
                "ST-01": {"status": "merged", "commit_sha": "a1", "completed_utc": "t", "deviations_filed": True}}},
            "EPIC-02": {"status": "merged", "pr_status": "merged", "qa_signed_off": True, "stories": {
                "ST-02": {"status": "merged", "commit_sha": "b2", "completed_utc": "t", "deviations_filed": True}}},
        },
    }


def test_partially_initialised_sprint_passes_with_uninitialised_epics_pending():
    assert ckstate.check_state(_partial(SEVEN[2:], False)) == []


def test_empty_pending_fails_when_merge_order_lists_an_unmerged_epic():
    problems = ckstate.check_state(_partial([], True))
    assert any(p.startswith("merge_gate.epics_pending:") and "EPIC-05" in p for p in problems), problems


def test_index_epics_count_as_pending_without_merge_order():
    state = _partial(SEVEN[2:], False)
    del state["merge_order"]
    assert any(p.startswith("merge_gate.epics_pending:") for p in ckstate.check_state(state))
    assert ckstate.check_state(state, index_epics=SEVEN) == []


def test_cli_reads_sibling_sprint_backlog_index(tmp_path, capsys):
    state = _partial(SEVEN[2:], False)
    del state["merge_order"]
    (tmp_path / "execution_state.json").write_text(json.dumps(state))
    assert ckstate.main([str(tmp_path / "execution_state.json")]) == 1
    capsys.readouterr()
    (tmp_path / "sprint_backlog_index.json").write_text(json.dumps({"epics": {e: {} for e in SEVEN}}))
    assert ckstate.main([str(tmp_path / "execution_state.json")]) == 0


# --- ST-39 (BLG-GOV-432): timestamp checks -------------------------------------
from datetime import datetime, timezone  # noqa: E402

NOW = datetime(2026, 12, 14, 12, 30, 15, tzinfo=timezone.utc)


def _ts(state, backed=frozenset()):
    return ckstate.check_timestamps(state, NOW, backed)


@pytest.mark.parametrize("note", [
    "2026-12-14T12:30:16Z STEP 0 initialised",          # one second ahead
    "2026-12-14T13:31:00+01:00 offset form, 12:31:00Z",
    "2026-12-14 12:45:10 no zone, read as UTC",
    "2026-12-14T12:31 minutes only",
    "2026-12-15: date only, tomorrow",
])
def test_future_dated_process_note_fails_naming_the_field(note):
    problems, _ = _ts({"process_notes": ["2026-12-14T09:00:01Z fine", note]})
    assert len(problems) == 1 and problems[0].startswith("process_notes[1]:"), problems


def test_future_utc_field_fails_naming_its_path():
    state = copy.deepcopy(CONSISTENT)
    state["epics"]["EPIC-02"]["stories"]["ST-02"]["completed_utc"] = "2026-12-14T17:20:00Z"
    problems, _ = _ts(state)
    assert problems == [p for p in problems if p.startswith("epics.EPIC-02.stories.ST-02.completed_utc:")]
    assert len(problems) == 1


def test_present_and_past_timestamps_pass():
    state = {"process_notes": ["2026-12-14T12:30:15Z exactly now", "2026-12-14 today, date only", "2026-12-14: colon form",
                               "EPIC-01 (2026-12-20): a date inside the text is not read", "no timestamp"],
             "last_updated_utc": "2026-12-14T12:30:15+00:00", "x": {"blocked_since_utc": None}}
    assert _ts(state) == ([], [])


def test_deadline_fields_may_be_in_the_future():
    state = {"open_escalations": {"ESC-EXEC-20261214-01": {"raised_utc": "2026-12-14T10:11:12Z",
                                                           "sla_due_utc": "2026-12-17T10:11:12Z"}}}
    assert _ts(state) == ([], [])


def test_unbacked_round_time_is_reported_as_a_warning():
    state = {"process_notes": ["2026-11-17T15:00:00Z: PR review posted"],
             "epics": {"EPIC-01": {"stories": {"ST-01": {"completed_utc": "2026-11-17T18:00:00Z"}}}}}
    problems, warnings = _ts(state)
    assert problems == []
    assert [w.split(":")[0] for w in warnings] == ["process_notes[0]", "epics.EPIC-01.stories.ST-01.completed_utc"]


def test_round_time_matching_a_git_commit_time_is_not_reported():
    backed = frozenset({datetime(2026, 11, 17, 15, 0, tzinfo=timezone.utc)})
    state = {"process_notes": ["2026-11-17T16:00:00+01:00 same instant as the commit"]}
    assert _ts(state, backed) == ([], [])


def test_non_round_times_are_not_reported():
    assert _ts({"process_notes": ["2026-11-17T15:00:01Z x", "2026-11-17T15:01:00Z y"]}) == ([], [])


def test_cli_fails_on_future_note_and_warns_without_failing(tmp_path, capsys):
    state = copy.deepcopy(CONSISTENT)
    state["process_notes"] = ["2999-01-01T10:11:12Z written ahead of the clock"]
    path = tmp_path / "execution_state.json"
    path.write_text(json.dumps(state))
    assert ckstate.main([str(path)]) == 1
    assert "process_notes[0]:" in capsys.readouterr().out
    state["process_notes"] = ["2001-01-01T10:00:00Z an estimate"]
    path.write_text(json.dumps(state))
    assert ckstate.main([str(path)]) == 0
    assert "WARN process_notes[0]:" in capsys.readouterr().out


# --- ST-33 (BLG-GOV-435, EPIC-06, v9.20) ------------------------------------

CYCLE = "2026-12-17__release-v9.20"


def _with_cycle_escalation(cycle=CYCLE, esc_id="ESC-EXEC-20261218-01", **extra):
    state = copy.deepcopy(CONSISTENT)
    state["cycle_id"] = CYCLE
    # shape copied from the sealed v9.19 open_escalations records
    state["open_escalations"][esc_id] = {
        "cycle": cycle, "summary": "ST-05/EPIC-02 — owner ruling", "trigger_type": "Lifecycle",
        "owning_authority": "Head of Specs Team", "raised_utc": "2026-12-18T08:30:00Z",
        "sla_due_utc": "2026-12-19T08:30:00Z", "blocks_execution": False, "disposition": "Open", **extra}
    return state


def test_unfiled_this_cycle_escalation_fails_naming_the_id():
    problems = ckstate.check_state(_with_cycle_escalation(), ESCALATIONS_MD)
    assert problems == ["open_escalations.ESC-EXEC-20261218-01: this cycle's escalation has no "
                        "'## ESC-EXEC-20261218-01' heading in execution_escalations.md"]


@pytest.mark.parametrize("disposition", ["Open", "Resolved", "Deferred"])
def test_unfiled_check_applies_whatever_the_disposition(disposition):
    problems = ckstate.check_state(_with_cycle_escalation(disposition=disposition), ESCALATIONS_MD)
    assert any("ESC-EXEC-20261218-01" in p for p in problems)


def test_filed_this_cycle_escalation_passes():
    md = ESCALATIONS_MD + "\n## ESC-EXEC-20261218-01\n\n- **ST/EPIC item:** ST-05 / EPIC-02\n"
    assert ckstate.check_state(_with_cycle_escalation(), md) == []


def test_heading_mentioned_only_in_prose_does_not_count_as_filed():
    md = ESCALATIONS_MD + "\nSee ESC-EXEC-20261218-01 and ### ESC-EXEC-20261218-01.\n"
    assert ckstate.check_state(_with_cycle_escalation(), md) != []


def test_escalation_carried_from_another_cycle_is_skipped():
    state = _with_cycle_escalation(cycle="2026-09-09__release-v9.3", esc_id="ESC-EXEC-20260910-01")
    assert ckstate.check_state(state, ESCALATIONS_MD) == []


def test_escalation_with_no_cycle_is_skipped():
    state = _with_cycle_escalation()
    state["open_escalations"]["ESC-EXEC-20261218-01"].pop("cycle")
    assert ckstate.check_state(state, ESCALATIONS_MD) == []


def test_non_exec_escalation_keys_are_skipped():
    assert ckstate.check_state(_with_cycle_escalation(esc_id="ESC-CLOSE-20261218-01"), ESCALATIONS_MD) == []


def test_cli_missing_escalations_file_fails_on_unfiled_this_cycle_escalation(tmp_path, capsys):
    (tmp_path / "execution_state.json").write_text(json.dumps(_with_cycle_escalation()))
    assert ckstate.main([str(tmp_path / "execution_state.json")]) == 1
    assert "open_escalations.ESC-EXEC-20261218-01" in capsys.readouterr().out


def test_cli_missing_escalations_file_passes_with_no_this_cycle_escalations(tmp_path):
    (tmp_path / "execution_state.json").write_text(json.dumps(CONSISTENT))
    assert ckstate.main([str(tmp_path / "execution_state.json")]) == 0


def _merged_epic_02(story_status, epic_status="merged"):
    def mutate(s):
        epic = s["epics"]["EPIC-02"]
        epic.update(status=epic_status, pr_status="merged", qa_signed_off=True)
        epic["stories"] = {
            "ST-02": {"status": "merged", "commit_sha": "b2", "completed_utc": "t", "deviations_filed": True},
            "ST-06": {"status": story_status, "commit_sha": "c6", "completed_utc": "t", "deviations_filed": True},
        }
        done = story_status in ckstate.DONE
        s.update(completed_items=["ST-01", "ST-02"] + (["ST-06"] if done else []), blocked_items=[], delegated_items=[],
                 merge_gate={"epics_merged": ["EPIC-01", "EPIC-02"], "epics_pending": [], "all_merged": True})
        s["open_escalations"] = {}
    return _break(mutate)


@pytest.mark.parametrize("status", ["done", "in_progress", "not_started"])
def test_merged_epic_with_unmerged_story_fails_naming_epic_and_story(status):
    assert _merged_epic_02(status) == [
        f"EPIC-02.stories.ST-06.status: is {status!r} but EPIC-02 pr_status is merged "
        "(expected merged, returned_to_backlog or deferred_at_planning)"]


@pytest.mark.parametrize("status", ["merged", "returned_to_backlog", "deferred_at_planning"])
def test_merged_epic_with_merged_or_unshipped_story_passes(status):
    assert _merged_epic_02(status) == []


def test_merged_pr_with_epic_status_done_fails_naming_the_epic():
    assert _merged_epic_02("merged", epic_status="done") == [
        "EPIC-02.status: is 'done' but pr_status is merged (expected merged)"]


def test_sealed_v9_19_state_passes():
    path = ROOT / "claude" / "cycles" / "2026-12-10__release-v9.19" / "execution_state.json"
    state = json.loads(path.read_text(encoding="utf-8"))
    md = (path.parent / "execution_escalations.md").read_text(encoding="utf-8")
    assert ckstate.check_state(state, md) == []


# ── Evidence log names its scenario files (ST-97, BLG-QA-300) ───────────────

SCENARIOS = ["tests/e2e/a.spec.js", "tests/test_b.py::TestB", "src/lib/c.test.js"]


def _log_problems(tmp_path, log, pr_status="merged", scenarios=SCENARIOS):
    if log is not None:
        (tmp_path / "qa_evidence_EPIC-01.md").write_text(log)
    epic = {"pr_status": pr_status, "test_scenarios": scenarios,
            "qa_evidence_log": "claude/cycles/x/qa_evidence_EPIC-01.md"}
    return ckstate.check_evidence_logs({"epics": {"EPIC-01": epic}}, tmp_path)


def _line(run):
    return f"**QA test coverage:** Scenarios run: {run} · Regression areas: all · Known deviations: none\n"


@pytest.mark.parametrize("run", [
    "every path in `test_scenarios`",
    "the files above",
    "full suite in CI (all passed)",                       # no run ID
    "`a.spec.js`, CI run 52728695738",                     # a run ID, not of the full suite
    "SC-A-01 to SC-A-09, full backend suite locally",
])
def test_log_missing_a_file_and_a_full_run_id_fails(tmp_path, run):
    problems = _log_problems(tmp_path, "`tests/e2e/a.spec.js` `tests/test_b.py`\n" + _line(run))
    assert len(problems) == 1
    assert problems[0].startswith("EPIC-01.test_scenarios:") and "['c.test.js']" in problems[0]


def test_full_run_id_outside_scenarios_run_does_not_count(tmp_path):
    log = "Full suite, CI run 52728695738.\n" + _line("the files above") + "full suite, CI run 52728695738\n"
    assert len(_log_problems(tmp_path, log)) == 1


def test_a_longer_file_name_does_not_stand_in_for_a_shorter_one(tmp_path):
    log = "x-a.spec.js test_b.py c.test.js\n" + _line("the files above")
    assert "['a.spec.js']" in _log_problems(tmp_path, log)[0]


@pytest.mark.parametrize("log", [
    "`tests/e2e/a.spec.js`, `test_b.py`, c.test.js\n" + _line("the files above"),
    _line("full suite, CI run 52728695738 (head `77a547cd3`)"),
    _line("full backend suite at `4f3138be3`: CI run 52784935164 passed; full Playwright suite, CI run 52784935097; "
          "full Jest suite, CI run 52784935098"),
    _line("full suite, [CI run 52728695738](https://example.invalid/runs/52728695738)"),
])
def test_log_naming_every_file_or_a_full_run_passes(tmp_path, log):
    assert _log_problems(tmp_path, log) == []


@pytest.mark.parametrize("run, unnamed", [
    ("full suite not run; only b.spec.js, CI run 52728695738", ["a.spec.js", "c.test.js", "test_b.py"]),
    ("full suite not run, b.spec.js in CI run 52728695738", ["a.spec.js", "c.test.js", "test_b.py"]),
    ("full backend suite locally; b.spec.js, CI run 52728695738", ["a.spec.js", "c.test.js", "test_b.py"]),
    ("full backend suite, CI run 52728695738", ["a.spec.js", "c.test.js"]),
    ("full Playwright suite, CI run 52728695738", ["c.test.js", "test_b.py"]),
])
def test_a_full_run_covers_only_its_own_suite(tmp_path, run, unnamed):
    problems = _log_problems(tmp_path, _line(run))
    assert len(problems) == 1 and str(unnamed) in problems[0]


def test_a_note_after_the_file_name_is_ignored(tmp_path):
    log = "a.spec.js\n" + _line("the files above")
    assert _log_problems(tmp_path, log, scenarios=["tests/e2e/a.spec.js (SC-A-01)"]) == []


def test_only_merged_epics_with_scenarios_are_checked(tmp_path):
    assert _log_problems(tmp_path, None, pr_status="open") == []
    assert _log_problems(tmp_path, None, scenarios=[]) == []
    assert "cannot be read" in _log_problems(tmp_path, None)[0]


def test_the_command_reports_a_log_problem(tmp_path, capsys):
    state = copy.deepcopy(CONSISTENT)
    state["epics"]["EPIC-01"]["test_scenarios"] = SCENARIOS
    (tmp_path / "execution_escalations.md").write_text("## ESC-EXEC-20261013-01\n")
    (tmp_path / "execution_state.json").write_text(json.dumps(state))
    (tmp_path / "qa_evidence_EPIC-01.md").write_text(_line("the files above"))
    assert ckstate.main([str(tmp_path / "execution_state.json")]) == 1
    assert "EPIC-01.test_scenarios" in capsys.readouterr().out
    (tmp_path / "qa_evidence_EPIC-01.md").write_text(_line("full suite, CI run 52728695738"))
    assert ckstate.main([str(tmp_path / "execution_state.json")]) == 0
