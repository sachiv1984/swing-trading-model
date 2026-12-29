#!/usr/bin/env python3
"""
Decide what a CI run's changed files make it necessary to run.

ST-31 (EPIC-05, v9.15, BLG-OPS-191; Product Owner ruling ESC-EXEC-20261105-05):
a push or pull request that changes only claude/ and docs/ skips the code-test
suites. ST-62 (EPIC-04, v9.22, BLG-QA-252) moved the file-list logic here from
.github/actions/detect-code-changes/action.yml, so that every branch is tested
(tests/test_ci_code_changes.py).

Outputs:
  code       false when every path is under claude/ or docs/ (the code-test suites skip)
  app        false when no path can change the built app or its Lighthouse
             measurement (ST-60, v9.22, BLG-OPS-249; Director of Quality agreement 2026-12-29)
  duplicate  true when this push to exec/** already has a pull-request run of the
             same workflow for the same commit, so the suites run once (ST-57, v9.22)

Fails safe: a new branch, an unknown event, a file list at the API's limit or
shorter than the pull request's own count, or any error reading it prints `code=true` and `app=true` (run everything), and an
error reading the runs prints `duplicate=false`. A renamed file counts
under both its old and its new path.

Usage (the action passes the event fields):
    python3 scripts/ci_code_changes.py --event pull_request --repo owner/name \\
        --pr-number 12 [--before SHA] [--after SHA] [--ref BRANCH] \\
        [--workflow-ref owner/name/.github/workflows/x.yml@ref] [--gh gh]
Prints one `name=value` line per output; notes go to stderr.
"""
import argparse
import json
import subprocess
import sys

GOVERNANCE_OR_DOCS_PREFIXES = ("claude/", "docs/")
# Nothing here is read by `npm run build` or scripts/perf/. tests/ is left out:
# the Lighthouse mock API loads tests/e2e/fixtures.
NOT_APP_PREFIXES = GOVERNANCE_OR_DOCS_PREFIXES + ("backend/", ".claude/")
NOT_APP_FILES = {"CLAUDE.md", ".claude_current_state.json"}
ZERO_SHA = "0" * 40
COMPARE_FILE_LIMIT = 300  # GET /compare returns at most this many files
PR_FILE_LIMIT = 3000      # GET /pulls/{n}/files returns at most this many files


class FileListUnavailable(Exception):
    pass


def needs_code_suites(paths) -> bool:
    paths = [p.strip() for p in paths if p.strip()]
    if not paths:
        return True
    return any(not p.startswith(GOVERNANCE_OR_DOCS_PREFIXES) for p in paths)


def can_change_app(paths) -> bool:
    paths = [p.strip() for p in paths if p.strip()]
    if not paths:
        return True
    return any(p not in NOT_APP_FILES and not p.startswith(NOT_APP_PREFIXES) for p in paths)


def _gh_entries(gh, path, jq, *flags) -> list[dict]:
    """The file entries of one `gh api` call: --jq prints one JSON object a line,
    across every page."""
    try:
        result = subprocess.run([gh, "api", *flags, path, "--jq", jq],
                                capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise FileListUnavailable(f"gh api could not run ({type(exc).__name__})") from None
    if result.returncode != 0:
        raise FileListUnavailable(f"gh api failed: {result.stderr.strip()[:200]}")
    try:
        return [json.loads(line) for line in result.stdout.splitlines() if line.strip()]
    except ValueError:
        raise FileListUnavailable("gh api did not return JSON") from None


def changed_files(event, repo, pr_number="", before="", after="", gh="gh") -> list[str]:
    """Every path the event changes. Raises FileListUnavailable when unsure."""
    fields = "{filename, previous_filename}"
    if event == "pull_request" and pr_number:
        entries = _gh_entries(gh, f"repos/{repo}/pulls/{pr_number}/files?per_page=100", f".[] | {fields}", "--paginate")
        limit = PR_FILE_LIMIT
        expected = _gh_entries(gh, f"repos/{repo}/pulls/{pr_number}", "{changed_files}")[0]["changed_files"]
        if len(entries) < expected:
            raise FileListUnavailable(f"only {len(entries)} of {expected} changed files were listed")
    elif event == "push" and before and before != ZERO_SHA:
        entries = _gh_entries(gh, f"repos/{repo}/compare/{before}...{after}", f".files[] | {fields}")
        limit = COMPARE_FILE_LIMIT
    else:
        raise FileListUnavailable(f"no base to compare with for this {event} event")
    if len(entries) >= limit:
        raise FileListUnavailable(f"the file list may be cut off at {limit} files")
    return [p for e in entries for p in (e["filename"], e.get("previous_filename")) if p]


def has_pull_request_run(event, repo, ref, sha, workflow_ref, gh="gh") -> bool:
    """Whether a pull-request run of this workflow exists for the pushed commit.
    Asks for the run itself, not for an open pull request: GitHub starts no
    pull-request run while the pull request has a merge conflict."""
    if event != "push" or not ref.startswith("exec/") or not workflow_ref:
        return False
    workflow = workflow_ref.split("@")[0].rsplit("/", 1)[-1]
    runs = _gh_entries(gh, f"repos/{repo}/actions/workflows/{workflow}/runs?event=pull_request&head_sha={sha}",
                       ".workflow_runs[] | {conclusion}")
    return any(run["conclusion"] != "cancelled" for run in runs)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Decide what CI must run for the changed files")
    parser.add_argument("--event", required=True)
    parser.add_argument("--repo", required=True)
    parser.add_argument("--pr-number", default="")
    parser.add_argument("--before", default="")
    parser.add_argument("--after", default="")
    parser.add_argument("--ref", default="")
    parser.add_argument("--workflow-ref", default="")
    parser.add_argument("--gh", default="gh", help="command used for `gh api` (tests pass a stub)")
    args = parser.parse_args(argv)
    try:
        files = changed_files(args.event, args.repo, args.pr_number, args.before, args.after, args.gh)
    except Exception as exc:  # any failure means "run everything"
        print(f"::notice::Changed files unavailable, so everything runs: {exc}", file=sys.stderr)
        files = []
    try:
        duplicate = has_pull_request_run(args.event, args.repo, args.ref, args.after, args.workflow_ref, args.gh)
    except Exception as exc:
        print(f"::notice::Pull-request runs unreadable, so this push runs in full: {exc}", file=sys.stderr)
        duplicate = False
    print("Changed files:", *files[:50], sep="\n  ", file=sys.stderr)
    for name, value in (("code", needs_code_suites(files)), ("app", can_change_app(files)), ("duplicate", duplicate)):
        print(f"{name}={str(value).lower()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
