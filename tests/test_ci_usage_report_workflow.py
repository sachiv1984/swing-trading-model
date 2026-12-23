"""
ST-42 (BLG-OPS-188, EPIC-06, v9.14) — ci-usage-report.yml's monthly commit.

The workflow's only scheduled run (2026-10-01, run 36861580190) failed at
"Commit report": it pushed straight to main, and main's branch protection
requires a pull request with an approving review, which a GITHUB_TOKEN push
cannot bypass. The report now goes to its own branch and an artifact.

ST-20 (BLG-OPS-210, EPIC-02, v9.21): the owner opens the PR by hand, and
scripts/check_ci_report_prs.py sends a Telegram reminder for every report
branch with no open or merged PR.

The confirming run on main (AC 1, and AC 2's 2026-09.md) is post-merge,
tracked by BLG-OPS-202. These tests pin the workflow's shape.
"""
import importlib.util
from pathlib import Path

import pytest
import yaml

WORKFLOW = Path(__file__).parent.parent / ".github" / "workflows" / "ci-usage-report.yml"


def _steps():
    wf = yaml.safe_load(WORKFLOW.read_text())
    return {s["name"]: s for s in wf["jobs"]["generate-report"]["steps"]}, wf


def test_report_is_not_pushed_to_main():
    steps, _ = _steps()
    commit = steps["Commit report to its branch"]["run"]
    assert 'BRANCH="ci-usage-report/${YM}"' in commit
    assert 'git push --force origin "$BRANCH"' in commit
    for line in commit.splitlines():
        if "git push" in line:
            assert '"$BRANCH"' in line, line
    assert "Commit report" not in steps  # the old step that pushed to main


def test_no_pr_is_opened_and_the_token_cannot_write_prs():
    steps, wf = _steps()
    assert "gh pr create" not in WORKFLOW.read_text()
    assert wf["permissions"] == {"contents": "write", "actions": "read"}
    assert wf["jobs"]["remind"]["permissions"] == {"contents": "read", "pull-requests": "read"}


def test_report_branch_is_only_pushed_from_main():
    # From another branch the push would carry that branch's commits.
    steps, _ = _steps()
    assert steps["Commit report to its branch"]["if"] == "github.ref == 'refs/heads/main'"


def test_remind_job_runs_even_when_the_report_failed():
    _, wf = _steps()
    job = wf["jobs"]["remind"]
    assert job["needs"] == "generate-report"
    assert job["if"] == "${{ !cancelled() }}"
    step = job["steps"][-1]
    assert step["run"] == "python3 scripts/check_ci_report_prs.py"
    assert {"GH_TOKEN", "TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID"} == set(step["env"])


def test_report_is_kept_as_an_artifact():
    steps, _ = _steps()
    upload = steps["Upload report artifact"]
    assert upload["uses"].startswith("actions/upload-artifact@")
    assert upload["with"]["path"] == "docs/ops/ci_usage_reports/${{ steps.generate.outputs.year_month }}.md"


def test_year_month_input_is_validated_not_interpolated_into_the_shell():
    steps, _ = _steps()
    gen = steps["Generate report"]
    assert gen["env"]["INPUT_YEAR_MONTH"] == "${{ inputs.year_month }}"
    assert "${{ inputs" not in gen["run"]
    assert "^[0-9]{4}-(0[1-9]|1[0-2])$" in gen["run"]
    assert 'echo "year_month=$YM" >> "$GITHUB_OUTPUT"' in gen["run"]


SCRIPT = Path(__file__).parent.parent / "scripts" / "check_ci_report_prs.py"
_spec = importlib.util.spec_from_file_location("check_ci_report_prs", SCRIPT)
reminder = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(reminder)


def _run(monkeypatch, prs, extra_refs=(), send=None):
    """prs: {branch: [PR state, or (state, fields that differ)]}. Returns (exit code, messages sent)."""
    sent = []

    def fake_gh(*args):
        if args[0] == "api":
            return [{"ref": f"refs/heads/{b}", "object": {"sha": "current"}} for b in [*prs, *extra_refs]]
        assert args[:2] == ("pr", "list") and args[args.index("--state") + 1] == "all"
        found = [p if isinstance(p, tuple) else (p, {}) for p in prs[args[args.index("--head") + 1]]]
        return [{"state": s, "headRefOid": "current", "isCrossRepository": False, **other} for s, other in found]

    monkeypatch.setenv("GITHUB_REPOSITORY", "o/r")
    monkeypatch.setattr(reminder.report_branches, "__defaults__", (fake_gh,))
    monkeypatch.setattr(reminder.has_live_pr, "__defaults__", (fake_gh,))
    monkeypatch.setattr(reminder, "send_telegram", send or sent.append)
    return reminder.main(), sent


@pytest.mark.parametrize("states, reminded", [
    ([], True),
    (["OPEN"], False),
    (["MERGED"], False),
    (["CLOSED"], True),
    (["CLOSED", "OPEN"], False),
    (["CLOSED", "MERGED"], False),
    ([("MERGED", {"headRefOid": "older"})], True),  # regenerated after the merge
    ([("OPEN", {"headRefOid": "older"})], False),
    ([("OPEN", {"isCrossRepository": True})], True),  # a fork's branch of the same name
])
def test_reminder_fires_only_without_an_open_or_merged_pr(monkeypatch, states, reminded):
    code, sent = _run(monkeypatch, {"ci-usage-report/2026-10": states})
    assert code == 0
    assert bool(sent) is reminded


def test_one_message_lists_every_waiting_report_with_a_prefilled_link(monkeypatch):
    code, sent = _run(monkeypatch, {
        "ci-usage-report/2026-11": [], "ci-usage-report/2026-09": ["MERGED"], "ci-usage-report/2026-10": [],
    }, extra_refs=["ci-usage-report/2026-10-old"])
    assert code == 0 and len(sent) == 1
    assert sent[0].splitlines() == [
        "CI usage report: 2 waiting for a pull request. Open each link and create the PR:",
        "2026-10: https://github.com/o/r/compare/main...ci-usage-report/2026-10?expand=1"
        "&title=%5BGOVERNANCE%5D%20Add%20monthly%20CI%20usage%20report%202026-10",
        "2026-11: https://github.com/o/r/compare/main...ci-usage-report/2026-11?expand=1"
        "&title=%5BGOVERNANCE%5D%20Add%20monthly%20CI%20usage%20report%202026-11",
    ]


def test_no_report_branches_sends_nothing(monkeypatch):
    assert _run(monkeypatch, {}) == (0, [])


def test_an_unsent_reminder_fails_the_run_without_showing_the_token(monkeypatch, capsys):
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "sample-token")
    monkeypatch.setenv("TELEGRAM_CHAT_ID", "1")

    def refuse(url, **_):
        raise OSError(f"cannot reach {url}")

    monkeypatch.setattr("urllib.request.urlopen", refuse)
    code, _ = _run(monkeypatch, {"ci-usage-report/2026-10": []}, send=reminder.send_telegram)
    out = capsys.readouterr().out
    assert code == 1
    assert "::error::Telegram send failed (OSError)" in out and "sample-token" not in out


def test_missing_telegram_secrets_fail_the_run(monkeypatch):
    monkeypatch.delenv("TELEGRAM_BOT_TOKEN", raising=False)
    monkeypatch.delenv("TELEGRAM_CHAT_ID", raising=False)
    code, _ = _run(monkeypatch, {"ci-usage-report/2026-10": []}, send=reminder.send_telegram)
    assert code == 1


def test_a_failed_github_read_fails_the_run(monkeypatch):
    class Failed:
        returncode, stdout, stderr = 1, "", "HTTP 401"

    monkeypatch.setenv("GITHUB_REPOSITORY", "o/r")
    monkeypatch.setattr(reminder.subprocess, "run", lambda *a, **k: Failed())
    assert reminder.main() == 1
