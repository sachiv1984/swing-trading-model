"""Checks behind the AI workforce rules: review records, independent sign-off, job watch, charters, scorecard."""
import importlib.util
import json
import subprocess
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pytest

FAKE_ID = "BLG-BE-" + "9" * 6  # built here, so the backlog-ID check does not look for it

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import agent_replay  # noqa: E402
import check_charter_references as charters  # noqa: E402
import check_found_field as found_field  # noqa: E402
import check_independent_signoff as signoff  # noqa: E402
import check_scheduled_jobs as jobs  # noqa: E402
import reconcile_issue  # noqa: E402
import review_records as rr  # noqa: E402
import workforce_scorecard as scorecard  # noqa: E402

spec = importlib.util.spec_from_file_location("record_review", ROOT / ".claude/hooks/record_review.py")
hook = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hook)

SHA = "a" * 40
ENGINE = "- Signed off by: Sprint Execution Engine (agent-mediated, Director of Quality role — §5.3)\n- Date: 2027-01-05\n"


def report(findings=(), **over):
    data = {"subject": "EPIC-03", "head_sha": SHA, "checked": ["ran the tests"], "findings": list(findings), **over}
    return f"Review text\n```review-record\n{json.dumps(data)}\n```\n"


def finding(blocking=False, severity="P3", title="x"):
    return {"title": title, "where": "a.py:1", "severity": severity, "blocking": blocking}


# --- review records -------------------------------------------------------

@pytest.mark.parametrize("findings,expected", [
    ([], rr.APPROVED), ([finding()], rr.COMMENTS), ([finding(True)], rr.CHANGES),
    ([finding(False, "P1")], rr.CHANGES), ([finding(), finding(True, "P4")], rr.CHANGES)])
def test_the_verdict_comes_from_the_findings(findings, expected):
    record, problem = rr.parse(report(findings, verdict="Approved"))
    assert problem is None and record["verdict"] == expected


@pytest.mark.parametrize("text", [
    "", "no block", "```review-record\n{bad\n```", report(head_sha="abc"), report(checked=[]), report(subject="../x"),
    report(findings=[{"title": "x", "severity": "P2"}]), report(findings=[finding() | {"severity": "high"}])])
def test_an_unusable_record_is_refused(text):
    record, problem = rr.parse(text)
    assert record is None and problem


@pytest.fixture
def repo(tmp_path):
    (tmp_path / ".claude_current_state.json").write_text('{"active_cycle": "2026-12-31__release-v9.23"}')
    (tmp_path / ".claude/agents").mkdir(parents=True)
    (tmp_path / ".claude/agents/quality-verifier.md").write_text("v1")
    return tmp_path


def transcript(path, text, handback):
    part = ({"type": "tool_use", "name": "SubagentHandback", "input": {"message": text}} if handback
            else {"type": "text", "text": text})
    line = {"type": "assistant", "timestamp": "2027-01-05T10:00:00Z",
            "message": {"id": "m1", "model": "claude-x", "usage": {"input_tokens": 5, "output_tokens": 7}, "content": [part]}}
    later = json.loads(json.dumps(line)) | {"timestamp": "2027-01-05T10:02:00Z"}  # same message id: usage counted once
    path.write_text(json.dumps(line) + "\n" + json.dumps(later) + "\n")
    return str(path)


@pytest.mark.parametrize("handback", [True, False])
def test_the_hook_writes_the_record_from_either_kind_of_report(repo, handback):
    data = {"agent_type": "quality-verifier", "agent_id": "abc1", "last_assistant_message": "done",
            "agent_transcript_path": transcript(repo / "t.jsonl", report([finding(True)]), handback)}
    answer = hook.handle_stop(data, repo, lambda sha: True)
    saved = json.loads((repo / "claude/cycles/2026-12-31__release-v9.23/reviews/EPIC-03__quality-verifier__abc1.json").read_text())
    assert "Changes Requested" in answer["systemMessage"]
    assert (saved["verdict"], saved["tokens_out"], saved["seconds"], saved["model"]) == (rr.CHANGES, 7, 120, "claude-x")


def test_a_report_without_a_record_goes_back_once_and_is_never_counted(repo):
    data = {"agent_type": "quality-verifier", "last_assistant_message": "Looks good, approved"}
    assert hook.handle_stop(data, repo, lambda s: True)["decision"] == "block"
    assert "does not count" in hook.handle_stop(data | {"stop_hook_active": True}, repo, lambda s: True)["systemMessage"]
    made_up = data | {"last_assistant_message": report()}
    assert hook.handle_stop(made_up, repo, lambda s: False)["decision"] == "block"
    assert hook.handle_stop({"agent_type": "general-purpose", "last_assistant_message": report()}, repo) is None
    assert not (repo / "claude").exists()


@pytest.mark.parametrize("path,code", [
    ("claude/cycles/c/reviews/EPIC-01__quality-verifier__a.json", 2), ("tests/agent_replay/results/a.json", 2),
    ("claude/cycles/c/qa_evidence_EPIC-01.md", 0)])
def test_a_record_cannot_be_edited_by_hand(path, code):
    data = {"hook_event_name": "PreToolUse", "tool_input": {"file_path": str(ROOT / path)}}
    assert subprocess.run([sys.executable, str(ROOT / ".claude/hooks/record_review.py")], input=json.dumps(data),
                          capture_output=True, text=True, timeout=30).returncode == code


def test_every_reviewer_has_a_definition_that_cannot_edit_and_a_registered_hook():
    settings = json.loads((ROOT / ".claude/settings.json").read_text())
    matcher = settings["hooks"]["SubagentStop"][0]["matcher"].split("|")
    assert sorted(matcher) == sorted(rr.REVIEWERS)
    for agent in rr.REVIEWERS:
        head = (ROOT / f".claude/agents/{agent}.md").read_text().split("---")[1]
        assert f"name: {agent}\n" in head and "tools: Read, Grep, Glob, Bash\n" in head


# --- independent sign-off -------------------------------------------------

def rec(agent="quality-verifier", findings=(), when="2027-01-05T10:00:00Z", epic="EPIC-03"):
    clean = [f | {"id": f"F{n}"} for n, f in enumerate(findings, 1)]
    return {"agent": agent, "subject": epic, "head_sha": SHA, "finished": when, "findings": clean, "verdict": rr.verdict(clean)}


def refused(log, records, needed=("quality-verifier",), stale=None):
    return signoff.problems("EPIC-03", log, records, set(needed), lambda sha: stale)


def test_a_sign_off_written_by_the_builder_is_refused():
    assert refused(ENGINE, []) == ["no quality-verifier review is recorded"]
    assert refused(ENGINE, [rec(epic="EPIC-04")])
    assert refused("- Signed off by: Sprint Execution Engine (autonomous class)\n", [])
    assert refused(ENGINE, [rec()]) == []


def test_a_log_not_signed_yet_or_signed_by_the_human_needs_no_record():
    assert refused("- Signed off by: <exact format from Part 2>\n", []) == []
    assert refused("- Signed off by: Director of Quality\n", []) == []
    assert refused("- Signed off by: Director of Quality (autonomous class)\n", [])


def test_code_changed_after_the_review_needs_a_new_one():
    assert "does not cover" in refused(ENGINE, [rec()], stale="changed since aaa: backend/x.py")[0]


def test_a_blocking_finding_stays_open_until_fixed_or_accepted_by_the_user():
    bad = rec(findings=[finding(), finding(True, "P2", "wrong currency")])
    assert "F2 (P2) is open: wrong currency" in refused(ENGINE, [bad])[0]
    assert refused(ENGINE, [bad, rec(when="2027-01-05T12:00:00Z")]) == []
    line = "- **Review finding accepted:** quality-verifier F2 - the user, 2027-01-05, fixed next release\n"
    assert refused(ENGINE + line, [bad]) == []
    assert refused(ENGINE + line.replace("F2", "F1"), [bad])
    assert refused(ENGINE + line.replace("the user", "the engine"), [bad])
    assert refused("- Signed off by: Director of Quality\n", [bad])


@pytest.mark.parametrize("changes,extra", [
    ({"backend/services/x.py": "stop = price - 5 * atr_value"}, {"money-rules-checker"}),
    ({"src/components/A.js": "const colour = 'red'"}, set()),
    ({"tests/test_x.py": "price = 1"}, set()),
    ({"backend/database.py": "def a(): pass"}, {"design-reviewer"}),
    ({".github/workflows/nightly.yml": "x"}, {"design-reviewer"}),
    ({"docs/a.md": "price"}, set())])
def test_the_diff_decides_which_reviewers_are_needed(changes, extra):
    assert signoff.needed_reviewers(changes, {".github/workflows/nightly.yml"}) == {"quality-verifier"} | extra


def test_the_gate_end_to_end_in_a_real_repository(tmp_path):
    def run(*args, code=0):
        out = subprocess.run(args, cwd=tmp_path, capture_output=True, text=True, timeout=30)
        assert out.returncode == code, out.stderr
        return out
    def git(*args):
        return run("git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args).stdout.strip()
    check = [sys.executable, str(ROOT / "scripts/check_independent_signoff.py")]
    ci = [*check, "--epic", "EPIC-01", "--base", "main"]
    cycle = tmp_path / "claude/cycles/c1"
    (cycle / "reviews").mkdir(parents=True)
    (tmp_path / "backend").mkdir()
    (tmp_path / ".claude_current_state.json").write_text('{"active_cycle": "c1"}')
    git("init", "-q", "-b", "main"); git("add", "."); git("commit", "-qm", "start")
    git("checkout", "-qb", "exec/c1/EPIC-01")
    (tmp_path / "backend/a.py").write_text("x = 1\n")
    git("add", "."); git("commit", "-qm", "code")
    (cycle / "qa_evidence_EPIC-01.md").write_text(ENGINE)
    git("add", ".")
    assert "no quality-verifier review" in run(*check, "--staged", "--base", "main", code=1).stderr
    record = rec(epic="EPIC-01") | {"head_sha": git("rev-parse", "HEAD")}
    (cycle / "reviews/r.json").write_text(json.dumps(record))
    git("add", "."); run(*check, "--staged", "--base", "main")
    git("commit", "-qm", "records"); run(*ci)
    (tmp_path / "backend/a.py").write_text("x = 2\n")
    git("commit", "-qam", "later change")
    assert "backend/a.py" in run(*ci, code=1).stderr


# --- scheduled jobs -------------------------------------------------------

NOW = datetime(2027, 1, 6, 12, 0, tzinfo=timezone.utc)  # a Wednesday
INFO = {"state": "active", "created_at": "2026-01-01T00:00:00Z"}


def run_at(when, conclusion="success"):
    return {"created_at": when, "status": "completed", "conclusion": conclusion, "html_url": "u"}


@pytest.mark.parametrize("cron,expected", [
    ("30 7 * * 1-5", "2027-01-06 07:30"), ("0 19 * * 0", "2027-01-03 19:00"), ("0 6 1 1,4,7,10 *", "2027-01-01 06:00"),
    ("*/15 * * * *", "2027-01-06 12:00"), ("20 4,16 * * *", "2027-01-06 04:20"), ("0 1 * * 7", "2027-01-03 01:00")])
def test_last_slot(cron, expected):
    assert f"{jobs.last_slot(cron, NOW):%Y-%m-%d %H:%M}" == expected


def test_a_failed_missed_disabled_or_untried_job_is_reported():
    daily = ["0 6 * * *"]
    assert jobs.judge(daily, INFO, [run_at("2027-01-06T06:05:00Z")], None, NOW) == []
    assert "failed on its last run" in jobs.judge(daily, INFO, [run_at("2027-01-06T06:05:00Z", "failure")], None, NOW)[0]
    assert "has not run since its slot of 2027-01-05" in jobs.judge(daily, INFO, [run_at("2027-01-04T06:05:00Z")], None, NOW)[0]
    assert "switched off" in jobs.judge(daily, INFO | {"state": "disabled_inactivity"}, [], None, NOW)[0]
    quarterly, old = ["0 6 1 1,4,7,10 *"], [run_at("2027-01-01T06:05:00Z")]
    assert "start it once by hand" in jobs.judge(quarterly, INFO, old, NOW - timedelta(days=3), NOW)[0]
    assert jobs.judge(quarterly, INFO, old, NOW - timedelta(hours=3), NOW) == []


def test_no_workflow_waits_for_one_that_does_not_exist():
    assert jobs.dead_triggers(jobs.load()) == []
    one = {"a.yml": ({"name": "A", "on": {"workflow_run": {"workflows": ["Old name"]}}}, "")}
    assert jobs.dead_triggers(one) == [("a.yml", "Old name")]


# --- charters, found field, issue, scorecard, replay ----------------------

def test_role_charters_point_at_things_that_exist_and_agree_on_managers():
    assert charters.check() == []


def test_a_broken_path_or_reporting_line_is_found():
    assert charters.missing_paths("a.md", "see `docs/gone.md`\n`docs/later.md` (not yet written)", lambda p: False) == [
        "a.md:1 names `docs/gone.md`, which does not exist"]
    team = "#### QA Lead\n\n**Reports to:** Director of Quality\n"
    assert charters.reporting_conflicts(team, {"QA Lead": "**Reports to:** Director of Quality (x)  \n"}) == []
    assert charters.reporting_conflicts(team, {"QA Lead": "**Reports to:** PMO Lead\n"})


@pytest.mark.parametrize("line,ok", [
    ("**Found:** before merge", True), ("**Found:** after merge, v9.22", True), ("**Found:** after merge, unknown release", True),
    ("**Found:** not a defect", True), ("**Found:** after merge", False), ("", False)])
def test_a_new_serious_item_says_when_it_was_found(line, ok):
    body = f"### {FAKE_ID} — X\n**Priority:** P2 (Medium)\n{line}\n"
    assert (found_field.without_found(body, set()) == []) is ok
    assert found_field.without_found(body, {FAKE_ID}) == []
    assert found_field.without_found(body.replace("P2", "P3"), set()) == []


@pytest.mark.parametrize("open_body,body,expected", [
    (None, "- a", "opened"), ("- a", "- a", "unchanged"), ("- a", "- b", "updated"), ("- a", "", "closed"), (None, "", "nothing")])
def test_the_alert_issue_follows_the_problems(open_body, body, expected):
    def fake(*args, text=None):
        if args[:2] == ("issue", "list"):
            return json.dumps([] if open_body is None else [{"number": 1, "body": open_body}])
        return ""
    assert reconcile_issue.reconcile("l", "t", body, fake) == expected


def test_the_scorecard_counts_escaped_defects_and_flags_a_missing_reviewer(tmp_path):
    folder = tmp_path / "claude/cycles/2027-01-05__release-v9.24"
    (folder / "reviews").mkdir(parents=True)
    (tmp_path / "claude/backlog").mkdir()
    (tmp_path / "claude/charter").mkdir()
    (tmp_path / "claude/charter/team_charter.md").write_text("")
    (tmp_path / "claude/backlog/backlog.md").write_text(f"### {FAKE_ID} — X\n**Priority:** P2\n**Found:** after merge, v9.24\n")
    for n in (3, 4):
        (folder / f"qa_evidence_EPIC-0{n}.md").write_text(ENGINE)
    (folder / "reviews/r.json").write_text(json.dumps(rec()))
    text, missed = scorecard.build(tmp_path, date(2027, 1, 6))
    assert "| v9.24 | 1 of 2 | 0 |" in text and "- v9.24: 1" in text
    assert any("1 QA sign-off(s) with no separate reviewer" in m for m in missed)


def test_replay_scoring():
    scenario = {"expect": ["currenc|pound", "heat"]}
    result = {"findings": [finding(True, title="Heat calculator adds pounds to dollars")]}
    assert agent_replay.score(scenario, result)[0]
    assert not agent_replay.score(scenario, {"findings": [finding(False, title="Heat calculator adds pounds to dollars")]})[0]
    assert not agent_replay.score({}, result)[0]


# --- merged roles -----------------------------------------------------------------

import re as _re  # noqa: E402

import check_sprint_backlog_owners as _owners  # noqa: E402
import compute_role_share_history as _share  # noqa: E402

_MERGED = _owners.merged_roles()
_REPO = Path(__file__).resolve().parent.parent


def test_merged_roles_point_at_a_current_role():
    assert _MERGED
    assert set(_MERGED.values()) <= _owners.canonical_roles()
    assert not set(_MERGED) & _owners.canonical_roles()


def test_a_merged_role_is_refused_with_its_replacement_and_still_counted():
    found = _owners.check_text("**Owner:** QA Lead\n", _owners.canonical_roles())
    assert len(found) == 1 and "use 'QA & Testing Owner'" in found[0]
    assert _share.owner_roles("QA Lead; QA & Testing Owner") == ["QA & Testing Owner"]


def _live_lines(path):
    """Lines that instruct someone today: not a header's edit history or a change-log row."""
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.startswith("**Last Updated:**") and not _re.match(r"\| v?\d+\.\d+ ", line):
            yield number, line


def test_no_live_prompt_names_a_merged_role():
    prompts = [p for p in (_REPO / "claude/system").rglob("*.md") if p.name != "prompt_change_log.md" and "changelogs" not in p.parts]
    bad = [f"{p.name}:{n}: {name}" for p in prompts for n, line in _live_lines(p) for name in _MERGED if name in line]
    assert not bad, bad


def test_no_open_backlog_item_is_owned_by_a_merged_role():
    text = (_REPO / "claude/backlog/backlog.md").read_text(encoding="utf-8")
    bad = [line for line in text.splitlines() if line.startswith("**Owner:**")
           for name in line[10:].split(";") if name.strip() in _MERGED]
    assert not bad, bad


# --- limits on faults a release may close with ------------------------------------

import check_defect_limits as _limits  # noqa: E402


def _fault(blg, cause, target="TBD", extra=""):
    return {blg: f"### {blg} — X\n**Priority:** P2 (Medium)\n**Provisional-Target:** {target}\n"
                 f"**Found:** before merge\n**Cause:** {cause}\n{extra}"}


@pytest.mark.parametrize("kind", ["money", "stops", "security", "stored data"])
def test_a_release_cannot_close_with_a_serious_fault_it_caused(kind):
    item = _fault(FAKE_ID, f"this release, v9.23 - {kind}")
    assert len(_limits.close_problems(item, "v9.23")) == 1
    assert _limits.close_problems(item, "v9.24") == []
    assert _limits.close_problems({k: v + "> ✅ COMPLETE — fixed\n" for k, v in item.items()}, "v9.23") == []


def test_three_other_faults_pass_and_four_do_not():
    four = {k: v for n in range(4) for k, v in _fault(f"BLG-FE-{n}", "this release, v9.23 - other").items()}
    assert _limits.close_problems(dict(list(four.items())[:3]), "v9.23") == []
    assert "the limit is 3" in _limits.close_problems(four, "v9.23")[0]


def test_an_older_fault_needs_a_target_and_cannot_pass_it_silently():
    assert _limits.field_problems(_fault(FAKE_ID, "older fault"), {})
    assert _limits.field_problems(_fault(FAKE_ID, "older fault", "v9.24"), {}) == []
    assert _limits.close_problems(_fault(FAKE_ID, "older fault", "v9.24"), "v9.23") == []
    assert _limits.close_problems(_fault(FAKE_ID, "older fault", "v9.24"), "v9.24")
    assert _limits.close_problems(_fault(FAKE_ID, "older fault", "v9.9"), "v9.10")


def test_only_the_user_can_defer_an_older_fault():
    old = _fault(FAKE_ID, "older fault", "v9.24")
    approved = "**Deferral approved:** the user, 2027-02-01, v9.24, waiting for the new feed\n"
    for target in ("v9.25", "TBD"):
        assert _limits.moved_problems(_fault(FAKE_ID, "older fault", target), old)
    once = _fault(FAKE_ID, "older fault", "v9.25", approved)
    assert _limits.moved_problems(once, old) == []
    assert _limits.moved_problems(_fault(FAKE_ID, "older fault", "v9.26", approved), once)


def test_a_new_fault_states_its_cause():
    bare = {k: v.replace("**Cause:** older fault\n", "") for k, v in _fault(FAKE_ID, "older fault", "v9.24").items()}
    assert _limits.field_problems(bare, {}) and _limits.field_problems(bare, bare) == []
    assert _limits.field_problems({k: v.replace("before merge", "not a defect") for k, v in bare.items()}, {}) == []


def test_limits_apply_at_the_epic_pull_request_and_when_the_release_is_verified(tmp_path):
    def git(*args):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "core.hooksPath=/dev/null", *args],
                       cwd=tmp_path, check=True, capture_output=True)

    def state(status):
        (tmp_path / ".claude_current_state.json").write_text(
            json.dumps({"active_cycle": "2026-12-31__release-v9.23", "status": status}))

    def run(*args):
        return subprocess.run([sys.executable, str(ROOT / "scripts/check_defect_limits.py"), *args],
                              cwd=tmp_path, capture_output=True, text=True)

    (tmp_path / "claude/backlog").mkdir(parents=True)
    backlog = tmp_path / "claude/backlog/backlog.md"
    backlog.write_text("# Backlog\n")
    state("Executing")
    git("init", "-q"); git("add", "-A"); git("commit", "-qm", "a"); git("tag", "start")
    backlog.write_text("# Backlog\n" + _fault(FAKE_ID, "this release, v9.23 - money")[FAKE_ID])
    git("add", "-A")
    assert run("--staged").returncode == 0
    git("commit", "-qm", "b")
    assert run("--base", "start").returncode == 0
    epic = run("--base", "start", "--epic")
    assert epic.returncode == 1 and "fix it before merge" in epic.stderr
    state("Verified")
    git("add", "-A")
    refused = run("--staged")
    assert refused.returncode == 1 and FAKE_ID in refused.stderr
