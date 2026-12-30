#!/usr/bin/env python3
"""
Report when the product-scope exclusions are due for re-confirmation (ST-112,
BLG-GOV-412, EPIC-08, v9.22).

The four product-scope exclusions in current_roadmap.md §2 are re-confirmed
every 10 completed cycles. Each re-confirmation is a decision record,
docs/product/decisions/*strategic-exclusions-reconfirmation*.md, whose text
says "the next is due at **<n>**". That sentence is where the next-due value
lives. The highest value over all the records is the current one, so a new
record replaces it without an edit to the old one.

Compares it with completed_cycle_count in .claude_current_state.json. Run by
roadmap_prompt.md STEP -1.

Usage: python3 scripts/check_exclusions_review_due.py [--count N]
Prints nothing and exits 0 before the review is due. Prints one line and exits
1 when it is due. Exits 2 if no record gives a next-due value.
"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DUE = re.compile(r"next is due at \*\*(\d+)\*\*")


def next_due(decisions_dir):
    """(value, file name) of the latest next-due value, or None."""
    found = [(int(n), path.name)
             for path in sorted(decisions_dir.glob("*strategic-exclusions-reconfirmation*.md"))
             for n in DUE.findall(path.read_text(encoding="utf-8"))]
    return max(found) if found else None


def main(argv=None, root=ROOT):
    p = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    p.add_argument("--count", type=int, help="completed cycles (default: from .claude_current_state.json)")
    a = p.parse_args(argv)
    due = next_due(root / "docs" / "product" / "decisions")
    if due is None:
        print("error: no exclusions re-confirmation record says 'the next is due at **<n>**'", file=sys.stderr)
        return 2
    count = a.count
    if count is None:
        count = json.loads((root / ".claude_current_state.json").read_text(encoding="utf-8"))["completed_cycle_count"]
    if count < due[0]:
        return 0
    print(f"⚠ PRODUCT-SCOPE EXCLUSIONS RE-CONFIRMATION DUE — completed_cycle_count {count}, due at {due[0]} "
          f"({due[1]}). Owner: Strategy Rules & System Intent Owner")
    return 1


if __name__ == "__main__":
    sys.exit(main())
