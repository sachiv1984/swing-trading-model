#!/usr/bin/env python3
"""
Process-only and code-touching commits per release (ST-101, BLG-GOV-425,
EPIC-08, v9.22).

Counts the non-merge commits on `main` in each release's window and splits
them as docs/governance/governance_overhead_audit_2026-11-02.md (Method 2) does:

  code-touching  any file under src/, backend/, tests/, scripts/, .github/ or public/
  spec-only      otherwise, any file under docs/ outside docs/governance/
  process-only   everything else (claude/, docs/governance/, CLAUDE.md, .claude/)

A window runs from just after the previous release's closure commit (the one that
adds its closure_record.md) to this release's own, so one day can hold the end of one
release and the start of the next, and a later run gives the same counts. A release
not closed yet is open: it ends at the ref. Shipped
stories are those with status `done` or `merged` in execution_state.json.

Usage:
  python3 scripts/count_process_commits.py --release v9.22
  python3 scripts/count_process_commits.py --from v9.13 --to v9.17 [--ref main]
Prints one Markdown row per release for claude/cycles/velocity_metrics.md
("Process and Code Commits per Release"), then the pooled figure: all
process-only commits divided by all shipped stories over the releases printed,
and the process-only share of all commits.
Exit 0 = printed; 2 = unknown release or git error.
"""
import argparse
import json
import re
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CODE = ("src/", "backend/", "tests/", "scripts/", ".github/", "public/")
CYCLE_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})__release-v(\d+)\.(\d+)$")
HEADER = ("| Release | Process-only | Spec-only | Code-touching | All | Stories shipped | Process-only per story |\n"
          "|---------|-------------:|----------:|--------------:|----:|----------------:|-----------------------:|")


def classify(paths):
    """'code', 'spec' or 'process' for one commit's changed paths."""
    if any(p.startswith(CODE) for p in paths):
        return "code"
    if any(p.startswith("docs/") and not p.startswith("docs/governance/") for p in paths):
        return "spec"
    return "process"


def releases(cycles_dir):
    """[(version tuple, start date, folder)], oldest version first."""
    found = [((int(m.group(2)), int(m.group(3))), m.group(1), d)
             for d in cycles_dir.iterdir() if d.is_dir() and (m := CYCLE_RE.match(d.name))]
    return sorted(found)


def shipped(cycle_dir):
    path = cycle_dir / "execution_state.json"
    if not path.exists():
        return 0
    epics = json.loads(path.read_text(encoding="utf-8")).get("epics", {})
    return sum(s.get("status") in ("done", "merged")
               for e in epics.values() for s in (e.get("stories") or {}).values())


def closed_at(ref, folder, repo=ROOT):
    """Commit time (epoch seconds) of the commit that first added the release's closure_record.md, or None."""
    out = subprocess.run(["git", "log", ref, "--no-merges", "--diff-filter=A", "--format=%ct", "--",
                          f"claude/cycles/{folder}/closure_record.md"],
                         cwd=repo, capture_output=True, text=True, check=True).stdout.split()
    return int(out[-1]) if out else None


@lru_cache(maxsize=1)
def _log(ref, repo):
    return subprocess.run(["git", "-c", "core.quotepath=off", "log", ref, "--no-merges", "--name-only",
                           "--format=%x00%ct"], cwd=repo, capture_output=True, text=True, check=True).stdout


def commits(ref, after, until, repo=ROOT):
    """Changed-path lists of the non-merge commits on ref committed in (after, until], epoch seconds."""
    found = []
    for block in _log(ref, repo).split("\0")[1:]:
        when, *paths = block.split("\n")
        if (after is None or int(when) > after) and (until is None or int(when) <= until):
            found.append([p for p in paths if p])
    return found


def count(ref, after, until, repo=ROOT):
    totals = {"process": 0, "spec": 0, "code": 0}
    for paths in commits(ref, after, until, repo):
        totals[classify(paths)] += 1
    return totals


def row(name, totals, stories):
    per = f"{totals['process'] / stories:.2f}" if stories else "—"
    return (f"| {name} | {totals['process']} | {totals['spec']} | {totals['code']} | "
            f"{sum(totals.values())} | {stories} | {per} |")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    p.add_argument("--release")
    p.add_argument("--from", dest="first")
    p.add_argument("--to", dest="last")
    p.add_argument("--ref", default="main")
    a = p.parse_args(argv)
    first, last = a.first or a.release, a.last or a.release
    if not first or not last:
        p.error("give --release, or --from and --to")
    known = releases(ROOT / "claude" / "cycles")
    names = [f"v{v[0]}.{v[1]}" for v, _, _ in known]
    if first not in names or last not in names:
        print(f"error: no cycle folder for {first if first not in names else last}", file=sys.stderr)
        return 2
    lo, hi = names.index(first), names.index(last)
    print(HEADER)
    process = stories_total = every = 0
    for i in range(lo, hi + 1):
        folder = known[i][2]
        try:
            after = closed_at(a.ref, known[i - 1][2].name) if i else None
            if i and after is None:
                print(f"error: {names[i - 1]} has no closure commit on {a.ref}, so {names[i]}'s window has no start",
                      file=sys.stderr)
                return 2
            totals = count(a.ref, after, closed_at(a.ref, folder.name))
        except subprocess.CalledProcessError as exc:
            print(f"error: {exc.stderr.strip()}", file=sys.stderr)
            return 2
        stories = shipped(folder)
        process, stories_total, every = (process + totals["process"], stories_total + stories,
                                         every + sum(totals.values()))
        print(row(names[i], totals, stories))
    if stories_total:
        print(f"\nPooled, {first} to {last}: {process}/{stories_total} = {process / stories_total:.2f} process-only "
              f"commits per shipped story; {process}/{every} = {100 * process / every:.0f}% of commits")
    return 0


if __name__ == "__main__":
    sys.exit(main())
