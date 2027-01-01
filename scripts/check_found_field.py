#!/usr/bin/env python3
"""
Every new P0-P2 backlog item says when its fault was found, so that defects which
got past our checks are counted (scripts/workforce_scorecard.py) without anyone
keeping a list. The item needs one line:

    **Found:** before merge
    **Found:** after merge, v9.22      (the release that shipped the fault, or "unknown release")
    **Found:** not a defect

Usage: --staged (pre-commit: index against HEAD) or --base <git ref> (CI).
Exit 0 = pass; 1 = an item without the line; 2 = the git ref cannot be read.
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_p1p2_acceptance import ARCHIVE, BACKLOG, PRIORITY, _git, _show, items  # noqa: E402

FOUND = re.compile(r"^\*\*Found:\*\*[ \t]*(before merge|after merge, (?:v\d+(?:\.\d+)+|unknown release)|not a defect)[ \t]*$",
                   re.MULTILINE | re.IGNORECASE)


def without_found(new_backlog, known_ids):
    return [blg for blg, body in items(new_backlog).items()
            if blg not in known_ids and PRIORITY.search(body) and not FOUND.search(body)]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--staged", action="store_true")
    mode.add_argument("--base")
    args = parser.parse_args(argv)
    new, old = "", "HEAD"
    if args.base:
        found = _git("merge-base", args.base, "HEAD")
        if found.returncode != 0:
            print(f"[found field] cannot find a merge base with {args.base}", file=sys.stderr)
            return 2
        new, old = "HEAD", found.stdout.strip()
    backlog = _show(new, BACKLOG)
    if backlog == _show(old, BACKLOG):
        return 0
    merging = args.staged and _git("rev-parse", "-q", "--verify", "MERGE_HEAD").returncode == 0
    known = {blg for rev in [old] + ["MERGE_HEAD"] * merging for path in (BACKLOG, ARCHIVE) for blg in items(_show(rev, path))}
    missing = without_found(backlog, known)
    for blg in missing:
        print(f"[found field] {blg} is a new P0-P2 item with no valid **Found:** line. Add '**Found:** before merge', "
              "'**Found:** after merge, vX.Y' (the release that shipped the fault) or '**Found:** not a defect'.", file=sys.stderr)
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
