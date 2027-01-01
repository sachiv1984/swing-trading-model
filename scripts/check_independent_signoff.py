#!/usr/bin/env python3
"""
Refuse an EPIC's QA sign-off that no separate reviewer stands behind.

For each qa_evidence_EPIC-xx.md of the active cycle whose sign-off block is
filled in by the engine (any `Signed off by:` that is not the human Director of
Quality), this needs, from claude/cycles/<cycle>/reviews/ (written by a hook when
a reviewer agent finishes, see scripts/review_records.py):

  - a quality-verifier record for that EPIC, plus one from money-rules-checker or
    design-reviewer when the diff touches what they cover (`needed_reviewers`);
  - each made on this branch, with no code committed since. Changes under docs/,
    claude/cycles/ and claude/backlog/ do not make a review out of date, and
    neither does merging main in;
  - no blocking finding left in the latest record of any reviewer. The user can
    accept one, on its own line in the log:
        - **Review finding accepted:** quality-verifier F2 - the user, 2027-01-05, <why>

A human sign-off (`Signed off by: Director of Quality`) needs no record, but an
open blocking finding still has to be fixed or accepted.

Usage:
  python3 scripts/check_independent_signoff.py --staged                       (pre-commit: logs staged on an exec/** branch)
  python3 scripts/check_independent_signoff.py --epic EPIC-03 --base origin/main   (CI, on the pull request)
Exit 0 = pass; 1 = refused; 2 = git could not be read.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from review_records import CHANGES, FOLDER  # noqa: E402

SIGNER = re.compile(r"^\W*Signed off by:\**[ \t]*(\S.*)$", re.MULTILINE)
HUMAN = re.compile(r"Director of Quality\b(?!\s*\((?:autonomous|agent))", re.IGNORECASE)
ACCEPTED = re.compile(r"^\W*Review finding accepted:\**\s*([a-z-]+)\s+(F\d+)\s*[-–—]+\s*the user,\s*\d{4}-\d{2}-\d{2},\s*\S",
                      re.MULTILINE | re.IGNORECASE)
RECORDS_ONLY = ("docs/", "claude/cycles/", "claude/backlog/", ".claude_current_state.json")
TEST_FILE = re.compile(r"(^|/)(tests?|__tests__)/|\.(test|spec)\.|(^|/)test_|^backend/routers/test\.py$")
MONEY = re.compile(r"(?:\b|_)(?:atr|stop|stops|fx|gbp|usd|pence|pnl|fee|fees|cash|tax|currency|drawdown|equity|risk|heat|"
                   r"price|prices|shares|sizing|multiplier)(?:\b|_)", re.IGNORECASE)
DESIGN = re.compile(r"^backend/(?:database\.py|main\.py|utils/)|\.sql$|(^|/)migrations?/")


def signers(log):
    """Filled-in signers of a QA evidence log; template placeholders are not signers."""
    return [s.strip() for s in SIGNER.findall(log) if not s.strip().startswith("<")]


def is_code(path):
    return not path.startswith(RECORDS_ONLY)


def needed_reviewers(changes, scheduled=()):
    """Reviewers this diff needs. changes: {path: changed lines}; scheduled: workflow files that run on a schedule."""
    needed = {"quality-verifier"}
    for path, lines in changes.items():
        if TEST_FILE.search(path):
            continue
        if path.startswith(("backend/", "src/")) and MONEY.search(lines):
            needed.add("money-rules-checker")
        if DESIGN.search(path) or path in scheduled:
            needed.add("design-reviewer")
    return needed


def problems(epic, log, records, needed, state_of):
    """Why this EPIC's sign-off is refused; empty when it stands.
    state_of(sha) -> None when the review covers the current code, else what is wrong with it."""
    who = signers(log)
    if not who:
        return []
    latest = {}
    for r in sorted((r for r in records if r.get("subject") == epic), key=lambda r: r.get("finished") or ""):
        latest[r["agent"]] = r
    out = []
    if not all(HUMAN.match(s) for s in who):
        for agent in sorted(needed):
            if agent not in latest:
                out.append(f"no {agent} review is recorded")
            else:
                stale = state_of(latest[agent]["head_sha"])
                if stale:
                    out.append(f"the {agent} review does not cover this code: {stale}")
    accepted = {(a.lower(), f.upper()) for a, f in ACCEPTED.findall(log)}
    for agent, record in sorted(latest.items()):
        if record["verdict"] != CHANGES:
            continue
        for f in record["findings"]:
            if (f["blocking"] or f["severity"] in ("P0", "P1")) and (agent, f["id"]) not in accepted:
                out.append(f"{agent} {f['id']} ({f['severity']}) is open: {f['title']}")
    return out


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, errors="replace")


def _changes(diff):
    changes, path = {}, None
    for line in diff.splitlines():
        if line.startswith("diff --git "):
            path = line.rsplit(" b/", 1)[-1]
            changes[path] = ""
        elif path and line[:1] in "+-" and not line.startswith(("+++", "---")):
            changes[path] += line[1:] + "\n"
    return changes


def _state_of(base, staged_code):
    def state(sha):
        if git("merge-base", "--is-ancestor", sha, "HEAD").returncode != 0:
            return f"commit {sha[:9]} is not on this branch"
        log = git("log", "--no-merges", "--name-only", "--format=", f"{sha}..HEAD", "--not", base).stdout.split("\n")
        later = sorted({p for p in log if p and is_code(p)} | staged_code)
        return f"changed since {sha[:9]}: {', '.join(later[:5])}{' ...' if len(later) > 5 else ''}" if later else None
    return state


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--staged", action="store_true")
    parser.add_argument("--epic")
    parser.add_argument("--base", default="origin/main")
    args = parser.parse_args(argv)

    cycle = json.loads(Path(".claude_current_state.json").read_text()).get("active_cycle") or ""
    folder = f"claude/cycles/{cycle}/"
    staged = set()
    if args.staged:
        if not git("branch", "--show-current").stdout.startswith("exec/"):
            return 0
        staged = set(git("diff", "--cached", "--name-only").stdout.splitlines())
        epics = [m[1] for p in sorted(staged) if (m := re.fullmatch(re.escape(folder) + r"qa_evidence_(EPIC-\d+)\.md", p))]
    else:
        epics = [args.epic] if args.epic else []
    if not epics:
        return 0
    if git("rev-parse", "--verify", "-q", args.base).returncode != 0:
        print(f"[independent sign-off] cannot read {args.base}; fetch it first", file=sys.stderr)
        return 2

    diff = git("diff", "-U0", f"{args.base}...HEAD").stdout + (git("diff", "--cached", "-U0").stdout if args.staged else "")
    changes = _changes(diff)
    scheduled = {p for p in changes if p.startswith(".github/workflows/") and Path(p).exists()
                 and re.search(r"^\s*schedule:", Path(p).read_text(), re.MULTILINE)}
    records = [json.loads(p.read_text()) for p in sorted(Path(FOLDER.format(cycle=cycle)).glob("*.json"))]
    state = _state_of(args.base, {p for p in staged if is_code(p)})
    failed = False
    for epic in epics:
        path = f"{folder}qa_evidence_{epic}.md"
        log = git("show", f":{path}").stdout if args.staged else (Path(path).read_text() if Path(path).exists() else "")
        for problem in problems(epic, log, records, needed_reviewers(changes, scheduled), state):
            failed = True
            print(f"[independent sign-off] {epic}: {problem}", file=sys.stderr)
    if failed:
        print("Run each reviewer named above as its own agent (.claude/agents/) on the current head; a hook records it. "
              "Fix a blocking finding and run that reviewer again, or have the user accept it in the QA evidence log.",
              file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
