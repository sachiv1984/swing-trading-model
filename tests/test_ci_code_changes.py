"""
ST-31 (EPIC-05, v9.15, BLG-OPS-191; Product Owner ruling ESC-EXEC-20261105-05):
governance-only and docs-only pushes skip the five code-test suites, except
that CI Pytest Phase A runs the docs-coupled tests.

Covers the classifier (scripts/ci_code_changes.py), the docs-coupled selector
(tests/docs_coupled.py) and the wiring of the five workflows. The live check,
a governance-only PR on main reporting every required check without running
the suites, is post-merge (BLG-OPS-211).
"""
import importlib.util
import json
import os
import re
import subprocess
import sys
import tokenize
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).parent.parent
WORKFLOWS = ROOT / ".github" / "workflows"

_spec = importlib.util.spec_from_file_location("ci_code_changes", ROOT / "scripts" / "ci_code_changes.py")
ci_code_changes = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ci_code_changes)

from tests import docs_coupled  # noqa: E402
from tests.docs_coupled import is_docs_coupled  # noqa: E402

# Workflow file -> the suite job(s) that skip on a governance-only change.
SUITES = {
    "ci-tests.yml": ["pytest-phase-b-part"],
    "smoke-tests.yml": ["smoke"],
    "service-coverage.yml": ["service-coverage"],
    "golden-outputs.yml": ["golden-outputs"],
    "integration-tests.yml": ["portfolio-integration"],
}


# --- classifier -------------------------------------------------------------

@pytest.mark.parametrize("paths", [
    ["claude/backlog/backlog.md"],
    ["claude/cycles/x/execution_state.json", "docs/specs/data_model.md"],
    ["docs/ops/runbook.md", "", "  "],
])
def test_governance_or_docs_only_changes_skip_the_suites(paths):
    assert ci_code_changes.needs_code_suites(paths) is False


@pytest.mark.parametrize("paths", [
    ["backend/main.py"],
    ["docs/specs/data_model.md", "backend/database.py"],
    ["claude/system/execution_prompt.md", ".github/workflows/ci-tests.yml"],
    ["tests/conftest.py"],
    ["CLAUDE.md"],              # repo-root file, not under claude/
    ["claudefile.txt"],         # prefix match is on the directory, not the word
    ["src/pages/Positions.js"],
])
def test_any_path_outside_claude_and_docs_runs_the_suites(paths):
    assert ci_code_changes.needs_code_suites(paths) is True


def test_an_empty_file_list_fails_safe_and_runs_the_suites():
    assert ci_code_changes.needs_code_suites([]) is True


# --- file list from the event, with a stubbed gh (ST-62, v9.22, BLG-QA-252) ----

SCRIPT = str(ROOT / "scripts" / "ci_code_changes.py")
ZERO_SHA = "0" * 40


def _run(tmp_path, *args, files=(), exit_code=0, stdout=None, count=None, runs=()):
    """Run the script as the action does, with a `gh` that logs its arguments. It
    prints one JSON object per file, the pull request's own file count, or one
    object per workflow run. Returns (outputs, the gh calls)."""
    entries = [f if isinstance(f, dict) else {"filename": f, "previous_filename": None} for f in files]
    (tmp_path / "files").write_text("\n".join(map(json.dumps, entries)) if stdout is None else stdout)
    (tmp_path / "count").write_text(json.dumps({"changed_files": len(entries) if count is None else count}))
    (tmp_path / "runs").write_text("\n".join(json.dumps({"conclusion": c}) for c in runs))
    calls = tmp_path / "calls"
    calls.write_text("")
    gh = tmp_path / "gh"
    gh.write_text(f'''#!/bin/sh
echo "$@" >> "{calls}"
case "$*" in
  *actions/workflows*) cat "{tmp_path}/runs" ;;
  *"{{changed_files}}"*) cat "{tmp_path}/count" ;;
  *) cat "{tmp_path}/files" ;;
esac
exit {exit_code}
''')
    gh.chmod(0o755)
    result = subprocess.run([sys.executable, SCRIPT, "--repo", "o/r", "--gh", str(gh), *args],
                            capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    return dict(line.split("=", 1) for line in result.stdout.splitlines()), calls.read_text()


PR = ("--event", "pull_request", "--pr-number", "12", "--before", "", "--after", "abc")
PUSH = ("--event", "push", "--pr-number", "", "--before", "aaa", "--after", "bbb")


@pytest.mark.parametrize("event,path", [(PR, "repos/o/r/pulls/12/files"), (PUSH, "repos/o/r/compare/aaa...bbb")])
@pytest.mark.parametrize("files,code", [
    (["claude/a.md", "docs/b.md"], "false"),
    (["claude/a.md", "backend/c.py"], "true"),
    # moved out of backend/: the old path counts too
    ([{"filename": "docs/c.py", "previous_filename": "backend/c.py"}], "true"),
])
def test_a_readable_list_decides(tmp_path, event, path, files, code):
    outputs, call = _run(tmp_path, *event, files=files)
    assert outputs["code"] == code
    assert path in call


def test_a_new_branch_runs_the_suites_without_asking_github(tmp_path):
    outputs, call = _run(tmp_path, "--event", "push", "--before", ZERO_SHA, "--after", "bbb", files=["docs/a.md"])
    assert outputs["code"] == outputs["app"] == "true"
    assert call == ""


@pytest.mark.parametrize("event,limit", [(PUSH, 300), (PR, 3000)])
def test_a_list_at_the_api_limit_runs_the_suites(tmp_path, event, limit):
    files = [f"docs/{i}.md" for i in range(limit)]
    assert _run(tmp_path, *event, files=files)[0]["code"] == "true"
    assert _run(tmp_path, *event, files=files[:-1])[0]["code"] == "false"


def test_a_list_shorter_than_the_pull_requests_own_count_runs_everything(tmp_path):
    outputs, _ = _run(tmp_path, *PR, files=["docs/a.md"], count=2)
    assert outputs["code"] == outputs["app"] == "true"


@pytest.mark.parametrize("event", [PR, PUSH])
@pytest.mark.parametrize("failure", [
    {"exit_code": 1, "files": ["docs/a.md"]},  # an error after a partial, docs-only answer
    {"stdout": "not json"},
    {"stdout": ""},
    {"stdout": "{}"},
])
def test_an_api_failure_runs_the_suites(tmp_path, event, failure):
    outputs, _ = _run(tmp_path, *event, **failure)
    assert outputs["code"] == outputs["app"] == "true"


def test_a_missing_gh_or_an_unknown_event_runs_the_suites(tmp_path):
    assert _run(tmp_path, *PR, "--gh", str(tmp_path / "absent"))[0]["code"] == "true"
    assert _run(tmp_path, "--event", "workflow_dispatch", files=["docs/a.md"])[0]["code"] == "true"


# --- can the change affect the app? (ST-60, v9.22, BLG-OPS-249) ---------------

@pytest.mark.parametrize("files,app", [
    (["docs/a.md", "claude/b.md", "backend/c.py", ".claude/d.json", "CLAUDE.md", ".claude_current_state.json"], "false"),
    (["docs/a.md", "src/App.js"], "true"),
    (["package-lock.json"], "true"),
    (["tests/e2e/fixtures/a.js"], "true"),  # the mock API loads the fixtures
    ([{"filename": "docs/a.js", "previous_filename": "src/a.js"}], "true"),
    (["docs-x/a.md"], "true"),              # folders match whole, and only at the root
    (["src/docs/a.md"], "true"),
    (["src/CLAUDE.md"], "true"),
])
def test_only_changes_that_cannot_affect_the_app_skip_lighthouse(tmp_path, files, app):
    assert _run(tmp_path, *PR, files=files)[0]["app"] == app


def test_lighthouse_skips_only_a_pull_request_on_an_explicit_false():
    workflow = _load("lighthouse-ci.yml")
    assert workflow["jobs"]["lighthouse"]["if"] == (
        "${{ !cancelled() && (github.event_name != 'pull_request' || needs.changes.outputs.app != 'false') }}")
    assert "paths" not in workflow[True]["pull_request"] and "paths-ignore" not in workflow[True]["pull_request"]
    assert "GITHUB_STEP_SUMMARY" in str(workflow["jobs"]["changes"]["steps"])


# --- one run per commit (ST-57, v9.22, BLG-OPS-245) ---------------------------

EXEC_PUSH = (*PUSH, "--ref", "exec/c/EPIC-01", "--workflow-ref", "o/r/.github/workflows/x.yml@refs/heads/exec/c/EPIC-01")


@pytest.mark.parametrize("runs,duplicate", [
    ([None], "true"),            # still running
    (["success"], "true"),
    (["failure"], "true"),
    ([], "false"),               # no pull request, or one with a conflict
    (["cancelled"], "false"),
    (["cancelled", "success"], "true"),
])
def test_a_push_leaves_the_suites_to_the_pull_requests_run(tmp_path, runs, duplicate):
    outputs, calls = _run(tmp_path, *EXEC_PUSH, files=["backend/a.py"], runs=runs)
    assert outputs == {"code": "true", "app": "false", "duplicate": duplicate}
    assert "repos/o/r/actions/workflows/x.yml/runs?event=pull_request&head_sha=bbb" in calls


@pytest.mark.parametrize("args", [
    (*EXEC_PUSH[:-4], "--ref", "main", *EXEC_PUSH[-2:]),
    (*PR, "--ref", "exec/c/EPIC-01", *EXEC_PUSH[-2:]),
    (*PUSH, "--ref", "exec/c/EPIC-01"),
])
def test_only_a_push_to_an_exec_branch_can_be_a_duplicate(tmp_path, args):
    assert _run(tmp_path, *args, files=["backend/a.py"], runs=["success"])[0]["duplicate"] == "false"


def test_unreadable_runs_mean_the_push_runs_in_full(tmp_path):
    assert _run(tmp_path, *EXEC_PUSH, runs=["success"], exit_code=1)[0]["duplicate"] == "false"


# --- workflow wiring ----------------------------------------------------------

def _load(name):
    return yaml.safe_load((WORKFLOWS / name).read_text())


@pytest.mark.parametrize("name", sorted(SUITES))
def test_workflow_still_triggers_on_every_push_and_pr(name):
    """No workflow-level path filter: a filtered-out workflow never reports its
    checks, which leaves a required check pending (backlog_archive.md:2167)."""
    on = _load(name).get(True) or _load(name).get("on")
    for event in ("push", "pull_request"):
        assert event in on
        assert "paths" not in (on[event] or {}) and "paths-ignore" not in (on[event] or {})


@pytest.mark.parametrize("name", sorted(SUITES))
def test_workflow_has_a_changes_job_using_the_detector(name):
    jobs = _load(name)["jobs"]
    changes = jobs["changes"]
    assert changes["outputs"]["code"] == "${{ steps.detect.outputs.code }}"
    if name != "ci-tests.yml":
        assert changes["outputs"]["duplicate"] == "${{ steps.detect.outputs.duplicate }}"
        assert changes["permissions"]["actions"] == "read"
    uses = [step.get("uses") for step in changes["steps"]]
    assert "./.github/actions/detect-code-changes" in uses
    sparse = changes["steps"][0]["with"]["sparse-checkout"]
    assert "scripts/ci_code_changes.py" in sparse


@pytest.mark.parametrize("name,job", [(n, j) for n, js in SUITES.items() for j in js])
def test_suite_job_skips_only_on_an_explicit_false(name, job):
    """A skipped job reports success, so required checks still report. The
    condition skips only on "false": if detection fails, the suite runs."""
    spec = _load(name)["jobs"][job]
    assert spec["needs"] == "changes"
    # ci-tests.yml never defers: a later push can cancel the pull request's run.
    defers = "" if name == "ci-tests.yml" else " && needs.changes.outputs.duplicate != 'true'"
    assert spec["if"] == "${{ !cancelled() && needs.changes.outputs.code != 'false'" + defers + " }}"


def test_a_push_leaves_every_playwright_job_to_the_pull_requests_run():
    """ST-77 (BLG-OPS-255, v9.23): 12 jobs ran twice for one commit, on a plan
    that runs 20 at once. Only an explicit "true" skips them."""
    workflow = _load("playwright.yml")
    jobs = dict(workflow["jobs"])
    changes = jobs.pop("changes")
    assert changes["outputs"]["duplicate"] == "${{ steps.detect.outputs.duplicate }}"
    assert changes["permissions"]["actions"] == "read"
    result = jobs.pop("pull-request-result")
    assert result["needs"] == "changes"
    assert result["if"] == "${{ !cancelled() && needs.changes.outputs.duplicate == 'true' }}"
    assert len(jobs) == 5
    for name, job in jobs.items():
        assert "changes" in ([job["needs"]] if isinstance(job["needs"], str) else job["needs"]), name
        assert job["if"] == "${{ !cancelled() && needs.changes.outputs.duplicate != 'true' }}", name
    # Cancelling the pull request's run would leave a commit with no result.
    assert "concurrency" not in workflow
    # A skipped job passes a required check, so a skipped duplicate has another name.
    for name in ("mock-schema-check", "playwright-visual"):
        assert jobs[name]["name"].startswith("${{ needs.changes.outputs.duplicate == 'true' && ")
        assert "(left to the pull request)" in jobs[name]["name"]


@pytest.mark.parametrize("answers,passes", [
    (["completed success u"], True),
    (["completed failure u"], False),
    (["completed cancelled u"], False),
    (["in_progress null u", "", "completed success u"], True),   # "" is a failed read
    (["queued null u", "completed failure u"], False),
])
def test_a_duplicate_push_takes_the_pull_requests_result(tmp_path, answers, passes):
    (step,) = _load("playwright.yml")["jobs"]["pull-request-result"]["steps"]
    (tmp_path / "answers").write_text("\n".join(answers) + "\n")
    gh = tmp_path / "gh"
    gh.write_text('#!/bin/bash\na=$(head -1 answers); sed -i 1d answers; [ -n "$a" ] && echo "$a"\n')
    gh.chmod(0o755)
    env = {**os.environ, "PATH": f"{tmp_path}:{os.environ['PATH']}", "RUNS": "x", "POLL_SECONDS": "0", "WAIT_SECONDS": "15"}
    result = subprocess.run(["bash", "-e", "-c", step["run"]], cwd=tmp_path, env=env, capture_output=True, timeout=20)
    assert (result.returncode == 0) is passes
    assert (tmp_path / "answers").read_text() == ""
    assert b"Not finished" not in result.stdout


def test_a_wait_that_runs_out_fails_as_not_finished(tmp_path):
    (step,) = _load("playwright.yml")["jobs"]["pull-request-result"]["steps"]
    (tmp_path / "gh").write_text("#!/bin/bash\necho 'in_progress null u'\n")
    (tmp_path / "gh").chmod(0o755)
    env = {**os.environ, "PATH": f"{tmp_path}:{os.environ['PATH']}", "RUNS": "x", "POLL_SECONDS": "1", "WAIT_SECONDS": "1"}
    result = subprocess.run(["bash", "-e", "-c", step["run"]], env=env, capture_output=True, text=True, timeout=20)
    assert result.returncode == 1 and "Not finished" in result.stdout


@pytest.mark.parametrize("detection,code,parts,passes", [
    ("success", "true", "success", True),
    ("success", "true", "failure", False),   # one failed part fails the check
    ("success", "true", "cancelled", False),
    ("success", "true", "skipped", False),
    ("success", "false", "skipped", True),   # docs-only
    ("failure", "", "skipped", False),
    ("failure", "", "success", True),
])
def test_phase_b_passes_only_when_its_parts_did_or_had_nothing_to_run(detection, code, parts, passes):
    """The one check that can be required for Phase B (ST-58, v9.22, BLG-OPS-250)."""
    job = _load("ci-tests.yml")["jobs"]["pytest-phase-b"]
    assert job["if"] == "${{ always() }}"  # a skipped job would count as a pass
    assert job["needs"] == ["changes", "pytest-phase-b-part"]
    env = {**os.environ, "DETECTION": detection, "CODE": code, "PARTS": parts}
    result = subprocess.run(["bash", "-e", "-c", job["steps"][0]["run"]], env=env, capture_output=True)
    assert (result.returncode == 0) is passes


def test_a_push_that_tested_nothing_does_not_use_the_required_name():
    """Its commit can hold code from an earlier push, so its pass must not stand
    in for the pull request's Phase B."""
    name = _load("ci-tests.yml")["jobs"]["pytest-phase-b"]["name"]
    assert name.startswith("${{ github.event_name == 'push' && needs.changes.outputs.code == 'false' && ")
    assert name.endswith("|| 'Pytest Phase B (integration — real Postgres service)' }}")


def test_the_advisory_coverage_job_cannot_fail_the_run():
    assert _load("ci-tests.yml")["jobs"]["backend-coverage"]["continue-on-error"] is True


def test_phase_a_always_runs_and_switches_to_the_docs_coupled_subset():
    """Pytest Phase A is a required check: it is never skipped. On a
    governance-only change it runs the docs-coupled tests instead of its list."""
    job = _load("ci-tests.yml")["jobs"]["pytest-phase-a"]
    assert job["needs"] == "changes"
    assert job["if"] == "${{ !cancelled() }}"
    steps = {s.get("name"): s for s in job["steps"]}
    subset = steps["Run docs-coupled tests (governance-only or docs-only change, ST-31)"]
    assert subset["if"] == "needs.changes.outputs.code == 'false'"
    assert "--docs-coupled-only" in subset["run"]
    assert steps["Run Phase A clean tests"]["if"] == "needs.changes.outputs.code != 'false'"
    assert steps["Run mock harness smoke tests (BLG-QA-08)"]["if"] == "needs.changes.outputs.code != 'false'"


def _run_action(tmp_path, script):
    """Run the action's own shell step in a directory holding `script`."""
    action = yaml.safe_load((ROOT / ".github/actions/detect-code-changes/action.yml").read_text())
    step = action["runs"]["steps"][0]
    (tmp_path / "scripts").mkdir()
    (tmp_path / "scripts" / "ci_code_changes.py").write_text(script)
    output = tmp_path / "output"
    env = {**os.environ, "EVENT": "push", "REPO": "o/r", "PR_NUMBER": "", "BEFORE": ZERO_SHA, "AFTER": "b",
           "GITHUB_OUTPUT": str(output)}
    subprocess.run(["bash", "-e", "-c", step["run"]], cwd=tmp_path, env=env, check=True, capture_output=True)
    return output.read_text().splitlines()


def test_the_action_passes_the_event_to_the_script(tmp_path):
    assert "code=true" in _run_action(tmp_path, Path(SCRIPT).read_text())


def test_the_action_runs_everything_when_the_script_crashes(tmp_path):
    assert _run_action(tmp_path, "import sys; print('code=false'); sys.exit(1)") == [
        "code=true", "app=true", "duplicate=false"]


# --- docs-coupled selector ----------------------------------------------------

@pytest.mark.parametrize("module", [
    "test_strategy_version_registry.py",
    "test_exit_reason_values.py",
    "test_scan_backlog_gate_conditions_gating_item_shipped.py",
    "test_check_backlog_item_integrity.py",
    "test_ci_code_changes.py",
])
def test_known_docs_reading_tests_are_selected(module):
    assert is_docs_coupled(ROOT / "tests" / module)


@pytest.mark.parametrize("module", [
    "test_stop_reconciliation.py",
    "test_watchlist_service.py",
])
def test_pure_code_tests_are_not_selected(module):
    assert not is_docs_coupled(ROOT / "tests" / module)


@pytest.mark.parametrize("source,expected", [
    ('p = ROOT / "claude" / "backlog" / "backlog.md"', True),
    ("open('docs/specs/data_model.md')", True),
    ('read("strategy_rules.md")', True),
    ('subprocess.run(["python3", "scripts/check_x.py"])', True),
    ("from backend.services import x  # no document read", False),
    ("assert claude_cost == 3", False),
])
def test_selection_rule(tmp_path, source, expected):
    f = tmp_path / "test_sample.py"
    f.write_text(source)
    assert is_docs_coupled(f) is expected


# --- tests that read documents through a backend endpoint (ST-63, v9.22, BLG-QA-253)

@pytest.mark.parametrize("source,expected", [
    ("def test_x(client):\n    assert client.get('/changelog/latest').status_code == 200", True),
    ('client.get("/ai/spend-trend?days=30")', True),
    ("from services.changelog_digest_service import build", True),
    ("client.get('/portfolio/latest-price')", False),
    ("client.get('/positions')", False),
])
def test_a_test_that_reaches_a_document_through_the_backend_is_selected(tmp_path, source, expected):
    f = tmp_path / "test_sample.py"
    f.write_text(source)
    assert is_docs_coupled(f) is expected


def _backend(tmp_path, **files):
    for name, source in files.items():
        (tmp_path / f"{name}.py").write_text(source)
    return docs_coupled.runtime_readers(tmp_path)


ROUTE = "from fastapi import APIRouter\nrouter = APIRouter(prefix='/notes')\n"


def test_a_new_reader_and_its_endpoints_are_found_without_a_list(tmp_path):
    modules, routes = _backend(
        tmp_path,
        notes_store='from pathlib import Path\nNOTES = Path(__file__).parent / "docs" / "notes.md"\n',
        notes_service="from notes_store import NOTES\n",
        routes_top=ROUTE + "from notes_service import read as r\n@router.get('/top')\ndef a():\n    return r()\n"
                           "@router.get('/other')\ndef b():\n    return 1\n",
        routes_lazy=ROUTE + "@router.get('/lazy/{id}')\nasync def c(id):\n    import notes_store\n    return 1\n",
        plain='"""Contract: docs/specs/x.md"""\nURL = "/documents/x"\n',
    )
    assert modules == {"notes_store", "notes_service"}
    assert routes == {"/top", "/lazy/{id}"}


def test_a_route_that_reads_a_document_itself_is_found(tmp_path):
    _, routes = _backend(
        tmp_path, routes_direct=ROUTE + "@router.get('/direct')\ndef d():\n    return open('claude/x.md').read()\n")
    assert routes == {"/direct"}


def test_todays_readers_are_covered():
    """Guard: the scan must keep finding the backend's known document readers. If a
    module here moved or was renamed, update this list; if it is still there and
    was not found, fix runtime_readers()."""
    modules, routes = docs_coupled.runtime_readers()
    assert {"changelog_service", "changelog_digest_service", "ai_spend_trend_service"} <= modules
    assert {"/latest", "/spend-trend", "/spend-trend-by-feature"} <= routes


def test_every_backend_mention_of_a_document_folder_belongs_to_a_reader():
    """A cruder text search must not find a reader the scan missed: outside comments
    and docstrings, only the readers hold a string naming docs/ or claude/."""
    modules, _ = docs_coupled.runtime_readers()
    missed = []
    for path in docs_coupled.BACKEND.rglob("*.py"):
        if not docs_coupled._SKIP_DIRS.isdisjoint(path.relative_to(docs_coupled.BACKEND).parts):
            continue
        with path.open("rb") as f:
            tokens = [t for t in tokenize.tokenize(f.readline) if t.type == tokenize.STRING]
        for t in tokens:
            if re.fullmatch(r"""[rfbu]*["'](docs|claude)(/.*)?["']""", t.string) and path.stem not in modules:
                missed.append(f"{path.name}:{t.start[0]} {t.string}")
    assert missed == []
