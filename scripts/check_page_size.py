#!/usr/bin/env python3
"""Warn when a page or component file passes 1,000 lines (ST-17, BLG-TECH-35, v9.22).

src/pages/Positions.js grew from 1,211 to 1,672 lines with nothing to say so. This
check names every .js or .jsx file over the limit under src/pages/ and
src/components/, as a GitHub warning when it runs in CI. It never fails a build:
splitting a file is a judgement, so the exit code is always 0. Test files are skipped.

Usage: python3 scripts/check_page_size.py
"""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FOLDERS = ("src/pages", "src/components")
MAX_LINES = 1000


def oversized(root: Path = ROOT, limit: int = MAX_LINES) -> list:
    """(path relative to root, line count) of each file over the limit, longest first."""
    found = []
    for folder in FOLDERS:
        for path in sorted((root / folder).rglob("*.js*")):
            if path.suffix not in (".js", ".jsx") or path.name.endswith((".test.js", ".test.jsx")):
                continue
            count = len(path.read_text(encoding="utf-8").splitlines())
            if count > limit:
                found.append((path.relative_to(root).as_posix(), count))
    return sorted(found, key=lambda item: -item[1])


def main(root: Path = ROOT) -> int:
    files = oversized(root)
    for path, count in files:
        text = f"{path} has {count:,} lines (over {MAX_LINES:,}). Consider splitting it into smaller modules."
        if os.environ.get("GITHUB_ACTIONS") == "true":
            print(f"::warning file={path},title=Large page file::{text}")
        else:
            print(f"WARNING: {text}")
    print(f"page size: {len(files)} file(s) over {MAX_LINES:,} lines")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
