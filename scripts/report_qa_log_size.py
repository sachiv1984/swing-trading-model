#!/usr/bin/env python3
"""
QA evidence log size per story (ST-105, BLG-GOV-436, EPIC-08, v9.22).

Prints bytes per story for each qa_evidence_EPIC-*.md of a cycle, and the
cycle's figure (all bytes divided by all stories) against the v9.19 logs. The
target is at least 30% fewer bytes per story than v9.19
(qa_evidence_template.md Part 2, Row Style). A story is counted once per log,
from the first cell of the evidence table.

Usage: python3 scripts/report_qa_log_size.py <cycle_dir>
Advisory: always exits 0 once the logs are read; 2 = no logs.
"""
import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASELINE = ROOT / "claude" / "cycles" / "2026-12-10__release-v9.19"
TARGET = 0.70
ROW = re.compile(r"^\|\s*\**(ST-\d+)\b", re.M)


def sizes(cycle_dir):
    """[(log name, bytes, stories)]"""
    return [(p.name, p.stat().st_size, len(set(ROW.findall(p.read_text(encoding="utf-8")))))
            for p in sorted(cycle_dir.glob("qa_evidence_EPIC-*.md"))]


def per_story(rows):
    stories = sum(r[2] for r in rows)
    return sum(r[1] for r in rows) / stories if stories else None


def main(argv=None, baseline=BASELINE):
    p = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    p.add_argument("cycle_dir", type=Path)
    rows = sizes(p.parse_args(argv).cycle_dir)
    base, now = per_story(sizes(baseline)), per_story(rows)
    if not now or not base:
        print("error: no QA evidence log with a story row", file=sys.stderr)
        return 2
    budget = base * TARGET
    for name, size, stories in rows:
        each = size / stories if stories else size
        flag = f" ⚠ over the {budget:.0f}-byte budget" if each > budget else ""
        print(f"{name}: {size} bytes, {stories} stories, {each:.0f} per story{flag}")
    print(f"Cycle: {now:.0f} bytes per story; v9.19: {base:.0f}; change {100 * (now / base - 1):+.0f}% "
          f"(target -30%: {'met' if now <= budget else 'not met'})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
