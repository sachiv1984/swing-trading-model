#!/usr/bin/env python3
"""Pre-commit check: every backlog ID the staged diff mentions exists, and a
newly filed backlog ID is not already used on another branch (ST-41,
BLG-QA-279, EPIC-06, v9.19).

Two checks, both on the git INDEX (what is being committed):

  1. MISSING   Every `BLG-<NS>-<n>` in an added line of the staged diff (any
               file) must have a `### BLG-...` heading in the staged
               claude/backlog/backlog.md or backlog_archive.md. An ID filed in
               this same commit therefore passes. Guessed IDs typed into a
               spec, test or registry before the /backlog-add scan fail here.
  2. COLLISION A `### BLG-...` heading this commit adds for an ID that is new
               to this branch (absent from HEAD's backlog.md and
               backlog_archive.md) fails when origin/main or any open branch
               of the active cycle (origin/exec/<active_cycle>/*, from
               .claude_current_state.json, not yet merged into origin/main)
               already has that ID under a different title, as
               execution_prompt.md §7 scopes the ID scan. The message names
               the branch. The branch's own remote copy is skipped. Older
               cycles' leftover exec branches are not read (their IDs were
               scanned when their cycle ran; reading ~450 refs took ~10 s).

Limits: reads remote-tracking refs as last fetched (run `git fetch` first, as
execution_prompt.md §7 says, to see branches pushed since); a placeholder such
as BLG-FE-TBD has no number and is not checked; IDs in the commit message are
not checked. A line that must cite an ID that was never filed (for example a
lessons-learnt row about a guessed ID) can carry the marker `no-blg-check` to
skip check 1 for that line.

Usage: python3 scripts/check_staged_backlog_ids.py
Exit 0 = pass; 1 = a missing or colliding ID (one line each, naming it).
"""
import json
import re
import subprocess
import sys

BACKLOG = "claude/backlog/backlog.md"
ARCHIVE = "claude/backlog/backlog_archive.md"
ID = re.compile(r"\bBLG-[A-Z]+-[A-Z]?\d+\b")
HEADING = re.compile(r"^### (BLG-[A-Z]+-[A-Z]?\d+)\b[\s:—–-]*(.*)$", re.MULTILINE)
SKIP_MARKER = "no-blg-check"


def _git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, errors="replace")


def _show(spec):
    out = _git("show", spec)
    return out.stdout if out.returncode == 0 else ""


def headings(text):
    """{id: normalised title} for every `### BLG-` heading in text."""
    return {m.group(1): " ".join(m.group(2).split()) for m in HEADING.finditer(text)}


def added_lines(diff):
    """[(file, line)] for every added line of a unified diff."""
    out, path = [], None
    for line in diff.splitlines():
        if line.startswith("+++ "):
            path = line[6:] if line.startswith("+++ b/") else None
        elif line.startswith("+") and path:
            out.append((path, line[1:]))
    return out


def check(added, staged_known, head_known, other_refs):
    """Return problems.

    added: [(file, line)]; staged_known / head_known: {id: title} from the
    index / HEAD; other_refs: {ref: {id: title}} for origin/main and open
    origin/exec/** branches.
    """
    problems = []
    missing = {}
    for path, line in added:
        if SKIP_MARKER in line:
            continue
        for blg in ID.findall(line):
            if blg not in staged_known:
                missing.setdefault(blg, set()).add(path)
    for blg in sorted(missing):
        problems.append(f"MISSING {blg}: cited in {', '.join(sorted(missing[blg]))} but has no ### heading in "
                        f"the staged {BACKLOG} or {ARCHIVE} — file it with /backlog-add first, or write BLG-XX-TBD")
    new_headings = {}
    for path, line in added:
        if path in (BACKLOG, ARCHIVE):
            for blg, title in headings(line).items():
                if blg not in head_known:
                    new_headings[blg] = title
    for blg, title in sorted(new_headings.items()):
        for ref, known in sorted(other_refs.items()):
            if blg in known and known[blg] != title:
                problems.append(f"COLLISION {blg}: {ref} already uses it for \"{known[blg]}\" — take the next "
                                "free number across main and every open EPIC branch (execution_prompt.md §7)")
    return problems


def active_cycle():
    try:
        return json.loads(_show(":.claude_current_state.json") or "{}").get("active_cycle") or ""
    except ValueError:
        return ""


def other_refs(cycle=None):
    """{ref: {id: title}} for origin/main and the active cycle's unmerged origin/exec branches, not this one's own."""
    cycle = active_cycle() if cycle is None else cycle
    own = _git("rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}").stdout.strip()
    if not own:
        own = "origin/" + _git("branch", "--show-current").stdout.strip()
    refs = ["origin/main"] if _git("rev-parse", "--verify", "-q", "origin/main").returncode == 0 else []
    for ref in _git("for-each-ref", "--format=%(refname:short)", f"refs/remotes/origin/exec/{cycle}/").stdout.split():
        if ref != own and refs and _git("merge-base", "--is-ancestor", ref, "origin/main").returncode != 0:
            refs.append(ref)
    return {ref: headings(_show(f"{ref}:{BACKLOG}") + _show(f"{ref}:{ARCHIVE}")) for ref in refs if ref != own}


def main() -> int:
    diff = _git("diff", "--cached", "-U0", "--no-color", "--no-ext-diff").stdout
    added = added_lines(diff)
    if not any(ID.search(line) for _, line in added):
        return 0
    staged = headings(_show(f":{BACKLOG}") + _show(f":{ARCHIVE}"))
    head = headings(_show(f"HEAD:{BACKLOG}") + _show(f"HEAD:{ARCHIVE}"))
    problems = check(added, staged, head, other_refs())
    for p in problems:
        print(f"[backlog-id check] {p}", file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
