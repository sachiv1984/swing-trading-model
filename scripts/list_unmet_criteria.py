#!/usr/bin/env python3
"""
List every acceptance criterion a cycle did not meet as written (ST-99,
BLG-GOV-450, EPIC-08, v9.22).

Reads each qa_evidence_EPIC-*.md in the cycle folder, for
execution_prompt_appendix.md STEP 5.1 (Close Reconciliation). It finds a
criterion in two places:

  - an evidence-table row graded `Pass_with_deviation` or `Fail`
  - a line outside the table that names `ST-xx AC n` and says the criterion was
    not met, was met only in part, or was accepted or ruled on in another form

The list is deliberately wide: read each line before copying it. A line
with a story ID and the words "not met as written" (qa_evidence_template.md
Part 2) is always found, without its AC number if that is not clear.

With --close, also reads the cycle's sprint_close.md (its Deviations section)
and its section of docs/System_status_report.md, and fails for a listed story
that either does not name. It looks for the story ID only: check by hand that each
of the story's criteria is stated there.

Usage: python3 scripts/list_unmet_criteria.py <cycle_dir> [--close]
Exit 0 = listed (or nothing found); 1 = --close found one missing; 2 = read error.
"""
import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STORY = r"ST-\d+"
AC_REF = re.compile(r"\b(ST-\d+)(?:'s)?(?:,?\s*\(?|\s+)AC[\s-]?(\d+(?:(?:,| and| &)\s*(?:AC[\s-]?)?\d+)*)")
AC_IN_ROW = re.compile(r"\bAC[\s-]?(\d+)")
GRADED = re.compile(r"^(Pass[_ ]with[_ ]deviations?|Fail(?:ed)?)\b", re.I)
FIXED_WORDS = re.compile(r"\bnot met as written\b", re.I)
NOT_MET = re.compile(
    r"\bnot (?:been )?met\b|\bunmet\b|\bpart(?:ly|ially)[ -]met\b|\bmet (?:only )?in part\b|\bnarrowed\b"
    r"|\bruling\b[^.]*\baccept|\bmet on (?:the|a) .{0,40}\bpage\b|\bmet (?:instead|another way)\b"
    r"|\baccepted (?:as|by|instead)\b", re.I)


def _cells(line):
    hidden = re.sub(r"`[^`]*`", lambda m: m.group().replace("|", "\0"), line.strip().strip("|"))
    return [c.replace("\0", "|").strip() for c in re.split(r"(?<!\\)\|", hidden)]


def from_rows(text):
    """[(story, 'AC n' or '', grade and deviation text)] for rows graded below Pass."""
    found = []
    header = None
    for line in text.splitlines():
        if not line.lstrip().startswith("|"):
            header = None
            continue
        cells = _cells(line)
        if "Result" in cells:
            header = cells
            continue
        if not header or not re.match(STORY, cells[0].strip("* ")):
            continue
        if len(cells) != len(header):
            raise ValueError(f"{cells[0]}: the row has {len(cells)} cells under {len(header)} headings; escape a `|`")
        result = cells[header.index("Result")].strip("*` ")
        if not GRADED.match(result):
            continue
        note = cells[header.index("Deviations")] if "Deviations" in header else ""
        story = re.match(STORY, cells[0].strip("* ")).group()
        acs = sorted(set(AC_IN_ROW.findall(note)), key=int)
        found.append((story, f"AC {', '.join(acs)}" if acs else "", f"{result}: {note}"))
    return found


def from_prose(text):
    """[(story, 'AC n', sentence)] for each un-tabled `ST-xx AC n` whose own text says it was not met."""
    found = []
    for line in text.splitlines():
        if line.lstrip().startswith("|"):
            continue
        refs = list(AC_REF.finditer(line))
        listed = len(found)
        for i, ref in enumerate(refs):
            end = refs[i + 1].start() if i + 1 < len(refs) else len(line)
            own = line[ref.start():end]
            if NOT_MET.search(own):
                said = FIXED_WORDS.search(own)
                nearest = AC_IN_ROW.findall(own[:said.start()]) if said else []
                acs = nearest[-1] if len(nearest) > 1 else ref.group(2)
                found.append((ref.group(1), f"AC {acs}", own.strip(" *-")))
        if FIXED_WORDS.search(line) and len(found) == listed:
            story = re.search(STORY, line)
            if story:
                criterion = f"AC {refs[0].group(2)}" if len(refs) == 1 else ""
                found.append((story.group(), criterion, line.strip(" *-")))
    return found


def unmet(cycle_dir):
    """[(log name, story, criterion, text)] over the cycle's QA evidence logs."""
    logs = sorted(cycle_dir.glob("qa_evidence_EPIC-*.md"))
    if not logs:
        raise OSError(f"no qa_evidence_EPIC-*.md in {cycle_dir}")
    out = []
    for log in logs:
        text = log.read_text(encoding="utf-8")
        out += [(log.name, *item) for item in from_rows(text) + from_prose(text)]
    return out


def section(text, start):
    """The body of the first `## ` heading matching `start`, to the next `## ` heading."""
    m = re.search(rf"^## {start}.*?$(.*?)(?=^## |\Z)", text, re.M | re.S)
    return m.group(1) if m else ""


def missing_from_close(items, close_text, report_text, cycle_id):
    """['ST-xx: where'] for each listed story that the close or the report does not name."""
    places = {"sprint_close.md Deviations": section(close_text, "Deviations"),
              "System_status_report.md": section(report_text, re.escape(f"Sprint: {cycle_id}"))}
    stories = sorted({i[1] for i in items}, key=lambda s: int(s[3:]))
    return [f"{s}: not in {where}" for s in stories for where, body in places.items()
            if not re.search(rf"\b{s}\b", body)]


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    p.add_argument("cycle_dir", type=Path)
    p.add_argument("--close", action="store_true")
    a = p.parse_args(argv)
    try:
        items = unmet(a.cycle_dir)
        if a.close:
            close = (a.cycle_dir / "sprint_close.md").read_text(encoding="utf-8")
            report = (ROOT / "docs" / "System_status_report.md").read_text(encoding="utf-8")
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if not items:
        print("No criterion found that was not met as written.")
    for log, story, criterion, text in items:
        print(f"{story} {criterion or 'AC (see the row)'} — {log}: {text[:240]}")
    if a.close:
        gaps = missing_from_close(items, close, report, a.cycle_dir.resolve().name)
        for gap in gaps:
            print(f"MISSING {gap}")
        return 1 if gaps else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
