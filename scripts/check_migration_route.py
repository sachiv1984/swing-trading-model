#!/usr/bin/env python3
"""
A new record that asks someone to change a database by hand must name its migration
file, so the change goes through database-migration.yml (BLG-OPS-256).

Read: new `## DEL-` entries of a cycle's delegation_log.md and new `## DS-` sections of
docs/specs/data_model.md. One that holds SQL which changes tables or rows, or speaks of
running an Up Migration, needs one of:
  - a file name such as 20270101_001_add_column.sql (backend/migrations/)
  - an `ensure_...` function: the app makes the change when it starts
  - a line `**Migration route:** not possible: <reason>` (creating a login, for example)

Usage: --staged (pre-commit: index against HEAD) or --base <git ref> (CI).
Exit 0 = pass; 1 = a record without a route; 2 = the git ref cannot be read.
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_p1p2_acceptance import _git, _show  # noqa: E402

DATA_MODEL = "docs/specs/data_model.md"
WATCHED = re.compile(r"claude/cycles/[^/]+/delegation_log\.md|" + re.escape(DATA_MODEL))
SECTION = re.compile(r"^## ((?:DEL|DS)-[\w-]+)(.*?)(?=^## |\Z)", re.M | re.S)
CHANGE = re.compile(
    r"\b(?:alter|create|drop)\s+(?:unique\s+)?(?:table|index|type|view|schema|trigger|function|role|user)\b"
    r"|\btruncate\s+\w|\bdelete\s+from\s+\w|\binsert\s+into\s+\w|\bupdate\s+\w+\s+set\b"
    r"|\bup\s+(?:migration|statement)\b|\bguarded\s+delete\b", re.I)
ROUTE = re.compile(r"\b\d{8}_\d{3}_[a-z0-9_]+\.sql\b|\bensure_\w+|^\*\*Migration route:\*\* not possible: \S", re.M)


def sections(text):
    return {m[1]: m[2] for m in SECTION.finditer(text)}


def without_route(new, old):
    known = sections(old)
    return [name for name, body in sections(new).items()
            if name not in known and CHANGE.search(body) and not ROUTE.search(body)]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--staged", action="store_true")
    mode.add_argument("--base")
    args = parser.parse_args(argv)
    new, old = "", "HEAD"
    if args.base:
        found = _git("merge-base", args.base, "HEAD")
        if found.returncode != 0:
            print(f"[migration route] cannot find a merge base with {args.base}", file=sys.stderr)
            return 2
        new, old = "HEAD", found.stdout.strip()
    changed = _git("diff", "--name-only", *(["--cached"] if args.staged else [old, "HEAD"])).stdout.split()
    failed = [(path, name) for path in changed if WATCHED.fullmatch(path)
              for name in without_route(_show(new, path), _show(old, path))]
    for path, name in failed:
        print(f"[migration route] {name} in {path} changes a database but names no migration file. Put the SQL in "
              "backend/migrations/ and run it through the Database Migration workflow "
              "(docs/ops/database_migration_governance.md), or add '**Migration route:** not possible: <reason>'.",
              file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
