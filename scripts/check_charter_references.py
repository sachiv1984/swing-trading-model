#!/usr/bin/env python3
"""
Check that role charters and reviewer agents point at things that exist.

  - every repository path in backticks in claude/agents/*.md, .claude/agents/*.md and
    claude/charter/team_charter.md exists;
  - a role's own "Reports to" names the same manager as the team charter's.

The lifecycle audit passed its charter-reference check (G2) as "Unchanged" for
months while 13 charters named a guide that did not exist. This runs in CI through
tests/test_workforce_checks.py, so the answer is worked out each time.

A line that says a file is "not yet written" may name a missing path.

Usage: python3 scripts/check_charter_references.py    Exit 0 = pass, 1 = problems.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEAM = "claude/charter/team_charter.md"
PATH = re.compile(r"`/?((?:docs|claude|backend|src|tests|scripts|\.github|\.claude)/[^`\s*<>{}]*\.(?:md|py|ya?ml|js|json))`")
REPORTS = re.compile(r"^\*\*Reports to:\*\*\s*(.+)$", re.MULTILINE)


def missing_paths(name, text, exists):
    return [f"{name}:{number} names `{path}`, which does not exist"
            for number, line in enumerate(text.splitlines(), 1) if "not yet written" not in line
            for path in PATH.findall(line) if not exists(path)]


def _manager(text):
    """First manager named, without notes: "Head of Engineering (x), Product Owner" -> "Head of Engineering"."""
    return re.split(r"[(,\\]", text)[0].strip()


def reporting_conflicts(team, charters):
    """charters: {role name: text}. Roles the team charter does not list are skipped."""
    lines = {}
    for section in re.split(r"^#{2,4} ", team, flags=re.MULTILINE)[1:]:
        found = REPORTS.search(section)
        if found:
            lines[re.sub(r"^[\d.]+\s*", "", section.split("\n")[0]).strip()] = _manager(found.group(1))
    out = []
    for role, text in charters.items():
        own = REPORTS.search(text)
        if role in lines and (not own or _manager(own.group(1)) != lines[role]):
            out.append(f"{role}: own charter reports to {_manager(own.group(1)) if own else 'nobody'}, "
                       f"team charter says {lines[role]}")
    return out


def check(root=ROOT):
    files = [p for folder in ("claude/agents", ".claude/agents") for p in sorted((root / folder).glob("*.md"))
             if not p.name.startswith("_")] + [root / TEAM]
    out = [line for p in files for line in missing_paths(str(p.relative_to(root)), p.read_text(encoding="utf-8"),
                                                         lambda path: (root / path).exists())]
    charters = {}
    for p in sorted((root / "claude/agents").glob("[a-z]*.md")):
        text = p.read_text(encoding="utf-8")
        role = re.search(r"^\*\*Role:\*\*\s*(.+?)[\s\\]*$", text, re.MULTILINE)
        if role:
            charters[role.group(1)] = text
    return out + reporting_conflicts((root / TEAM).read_text(encoding="utf-8"), charters)


if __name__ == "__main__":
    result = check()
    print("\n".join(result) or "Charter references hold.")
    sys.exit(1 if result else 0)
