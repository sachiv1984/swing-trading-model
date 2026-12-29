#!/usr/bin/env python3
"""
Fail a new P0-P2 backlog item for the active cycle that nobody has accepted
(ST-78, BLG-GOV-437, EPIC-08, v9.21).

execution_prompt.md STEP 4 asks for a Product Owner and a Director of Quality
acceptance when a P1 or P2 is found, before or after the merge. At v9.20 three
such items reached sprint close without one. This check fails when all hold:

  - the change adds a `### BLG-...` item to claude/backlog/backlog.md;
  - its `**Priority:**` is P0, P1 or P2;
  - its `**Source:**` names the active cycle, by cycle ID or by version
    (`v9.21` for `2026-12-22__release-v9.21`), or names no cycle at all (a
    document's own version is not a cycle): an item filed while the cycle is
    executing belongs to it unless it says otherwise;
  - no `P1/P2 found ...` line (or the list or table under it) in a
    `## Merge Gate Confirmations` section of that cycle's qa_evidence_EPIC-*.md
    names its ID.

Override, for an item filed before its QA evidence log exists: add this line to
the item, then add the row when the log is created (STEP 5.3 still checks it):
    **Merge Gate row pending:** YYYY-MM-DD - <why there is no row yet>

It applies only while the cycle's status is `Executing`. After sprint close,
Delivery Verification section 7 takes the acceptance, and Post-Ship Closure
files process items that are not found defects.

It checks that the ID is named there, not that both acceptances are
written there: a person still reads the row.

Usage:
  python3 scripts/check_p1p2_acceptance.py --staged          (pre-commit: index against HEAD)
  python3 scripts/check_p1p2_acceptance.py --base <git ref>  (CI: HEAD against its merge base with the ref)
Exit 0 = pass; 1 = an item with no acceptance row; 2 = the git ref cannot be read.
"""
import argparse
import json
import re
import subprocess
import sys

BACKLOG = "claude/backlog/backlog.md"
ARCHIVE = "claude/backlog/backlog_archive.md"
STATE = ".claude_current_state.json"
ITEM = re.compile(r"^### (BLG-[A-Z]+-[A-Z]?\d+)\b.*?(?=^#{1,3} |\Z)", re.MULTILINE | re.DOTALL)
# A field starts a line or follows a `|` on a one-line item, as in check_backlog_item_integrity.py.
PRIORITY = re.compile(r"(?:^|\|[ \t]*)\*\*Priority:\*\*\s*(P[0-2])\b", re.MULTILINE)
SOURCE = re.compile(r"(?:^|\|[ \t]*)\*\*Source:\*\*(.*?)(?=\|\s*\*\*[A-Z][\w -]*:\*\*|$)", re.MULTILINE)
PENDING = re.compile(r"^\*\*Merge Gate row pending:\*\*\s*\d{4}-\d{2}-\d{2}\s*[-–—]\s*\S", re.MULTILINE)
CYCLE_ID = re.compile(r"\d{4}-\d{2}-\d{2}__\w")
# A version straight after a file name (`strategy_rules.md` v1.15) is the document's, not a release's.
DOC_VERSION = re.compile(r"\.[a-z]{2,5}`?[ \t]+v\d+(?:\.\d+)+")
VERSION = re.compile(r"\bv\d+(?:\.\d+)+")
BLG = re.compile(r"\bBLG-[A-Z]+-[A-Z]?\d+\b")
ROW = re.compile(r"^(\s*)(?:[-*]\s+)?\**P1/P2 found[^:]*:\**\s*(.*)$")
SECTION = re.compile(r"^## Merge Gate Confirmations\b.*?(?=^## |\Z)", re.MULTILINE | re.DOTALL)


def items(text):
    """{id: item text} for every backlog item in text."""
    return {m.group(1): m.group(0) for m in ITEM.finditer(text)}


def names_cycle(source, cycle):
    """True when a Source line names the cycle by ID or by its version."""
    if cycle in source:
        return True
    version = re.search(r"__release-(v\d+(?:\.\d+)+)$", cycle)
    return bool(version and re.search(re.escape(version.group(1)) + r"(?![\d.]*\d)", source))


def in_scope(source, cycle, releases):
    """True unless the Source line names only other cycles: a cycle ID, or the version of a release that exists."""
    source = DOC_VERSION.sub("", source)
    return names_cycle(source, cycle) or not (CYCLE_ID.search(source) or releases.intersection(VERSION.findall(source)))


def accepted_ids(qa_logs):
    """
    IDs on a `P1/P2 found ...:` line of a Merge Gate Confirmations section, in the
    lines indented under it, or in the first cell of the table under it. An ID
    elsewhere in the section, or after "none", is only a mention.
    """
    ids = set()
    for section in (m.group(0) for log in qa_logs for m in SECTION.finditer(log)):
        indent = None  # of the open P1/P2 line; None = outside one
        for line in section.splitlines():
            row = ROW.match(line)
            if row:
                indent = len(row.group(1))
                if not row.group(2).lower().startswith("none"):
                    ids.update(BLG.findall(row.group(2)))
            elif indent is not None and line.strip():
                if line.lstrip().startswith("|"):
                    ids.update(BLG.findall(line.strip().strip("|").split("|")[0]))
                elif len(line) - len(line.lstrip()) > indent:
                    ids.update(BLG.findall(line))
                else:
                    indent = None
    return ids


def unaccepted(new_backlog, known_ids, cycle, qa_logs, releases):
    """[(id, priority)] of new P0-P2 items for the cycle with no row and no override."""
    accepted = accepted_ids(qa_logs)
    out = []
    for blg, body in items(new_backlog).items():
        priority, source = PRIORITY.search(body), SOURCE.search(body)
        if (blg not in known_ids and priority and in_scope(source.group(1) if source else "", cycle, releases)
                and blg not in accepted and not PENDING.search(body)):
            out.append((blg, priority.group(1)))
    return out


def _git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, errors="replace")


def _show(rev, path):
    out = _git("show", f"{rev}:{path}")
    return out.stdout if out.returncode == 0 else ""


def _qa_logs(rev, cycle):
    folder = f"claude/cycles/{cycle}/"
    listing = (_git("ls-files", "--", folder) if rev == ""
               else _git("ls-tree", "-r", "--name-only", rev, "--", folder)).stdout.splitlines()
    return [_show(rev, p) for p in listing if re.search(r"/qa_evidence_EPIC-[^/]*\.md$", p)]


def _releases(rev):
    """Versions that have a cycle folder: {"v9.20", ...}."""
    listing = (_git("ls-files", "--", "claude/cycles/") if rev == ""
               else _git("ls-tree", "--name-only", rev, "--", "claude/cycles/")).stdout
    return set(re.findall(r"__release-(v\d+(?:\.\d+)+)(?=/|$)", listing, re.MULTILINE))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--staged", action="store_true")
    mode.add_argument("--base")
    args = parser.parse_args(argv)

    if args.staged:
        new, old = "", "HEAD"
    else:
        found = _git("merge-base", args.base, "HEAD")
        if found.returncode != 0:
            print(f"[P1/P2 acceptance] cannot find a merge base with {args.base}: {found.stderr.strip()}",
                  file=sys.stderr)
            return 2
        new, old = "HEAD", found.stdout.strip()

    backlog = _show(new, BACKLOG)
    if backlog == _show(old, BACKLOG):
        return 0
    try:
        state = json.loads(_show(new, STATE) or "{}")
    except ValueError:
        state = {}
    cycle = state.get("active_cycle") or ""
    if not cycle or state.get("status") != "Executing":
        return 0

    # A merge commit brings the other side's items with it: they are not new here.
    merging = args.staged and _git("rev-parse", "-q", "--verify", "MERGE_HEAD").returncode == 0
    known = {blg for rev in [old] + ["MERGE_HEAD"] * merging for path in (BACKLOG, ARCHIVE)
             for blg in items(_show(rev, path))}
    problems = unaccepted(backlog, known, cycle, _qa_logs(new, cycle), _releases(new))
    for blg, priority in problems:
        print(f"[P1/P2 acceptance] {blg} ({priority}) is new for {cycle} and no Merge Gate row names it. Add it to "
              f"the 'P1/P2 found defects' line under '## Merge Gate Confirmations' in the finding EPIC's "
              f"claude/cycles/{cycle}/qa_evidence_EPIC-xx.md, with the Product Owner and Director of Quality "
              "acceptance and why. If that log does not exist yet, add this line to the item: "
              "**Merge Gate row pending:** YYYY-MM-DD - <reason>", file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
