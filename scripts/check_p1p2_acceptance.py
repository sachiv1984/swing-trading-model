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
    says of that ID either that it was accepted, by the Product Owner and the
    Director of Quality, with a date, or that it is fixed (ST-98, BLG-GOV-449).

Override, for an item filed before its QA evidence log exists: add this line to
the item, then add the row when the log is created (STEP 5.1 row 6 still checks it):
    **Merge Gate row pending:** YYYY-MM-DD - <why there is no row yet>

It applies only while the cycle's status is `Executing`. After sprint close,
Delivery Verification section 7 takes the acceptance, and Post-Ship Closure
files process items that are not found defects.

How a statement is matched to an ID: a sentence is about the first ID it names,
plus any joined to it by commas or "and" (`BLG-A (P2) and BLG-B (P2): accepted
by ...`); a sentence that names no ID, or that starts with "Accepted" or
"Fixed", is about the sentence before it. An ID mentioned later in a sentence
gets nothing from it. A table row is about the ID in its first cell, and its
column headings count ("PO acceptance", "DoQ acceptance").

It reads the words, not whether they are true: a person still reads the row.

Usage:
  python3 scripts/check_p1p2_acceptance.py --staged          (pre-commit: index against HEAD)
  python3 scripts/check_p1p2_acceptance.py --base <git ref>  (CI: HEAD against its merge base with the ref)
Exit 0 = pass; 1 = an item with no complete acceptance; 2 = the git ref cannot be read.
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
PARENS = re.compile(r"\([^()]*\)")
# The first ID of a sentence and any joined to it by commas or "and", each with an optional "(...)" after it.
SUBJECT = re.compile(rf"{BLG.pattern}(?:(?:\s*\([^()]*\))?(?:,?\s+and\s+|,\s+){BLG.pattern})*")
SENTENCE = re.compile(r"(?<=\.)\s+(?=[A-Z(*])|(?<=;)\s+(?=\**BLG-)")
ACCEPTED = re.compile(r"\baccepted\b", re.IGNORECASE)
# The defect itself is said to be fixed: the word opens the clause that follows the item's ID, so
# "found after the login bug was fixed" and "should get fixed in v9.23" are not claims. It is followed by
# punctuation or a joining word, so "Fixed 2R line is wrong" is not one either.
FIXED = re.compile(r"[\s*:,.–—-]*(?:(?:and|it|is|was|are|were|has|have|been|now|both|all|also|already|since|later|then|"
                   r"filed|found)\s+)*(?:fixed|resolved|completed?)\b(?=\W*$|\s*[.,;:()]|\s+(?:in|by|on|here|with|at|"
                   r"during|before|after|outside|since|and|this)\b)(?!\s+(?:in|by|on|with)\s+(?:the\s+|a\s+)?(?:next|later|"
                   r"future|coming)\b)(?!,?\s+but\b)", re.IGNORECASE)
NEGATED = re.compile(r"(?:\b(?:not|never|cannot|until|unless|once|when|if|be|being|partly|partially)|n't)[ \t]+"
                     r"(?:\w+[ \t]+){0,2}$", re.IGNORECASE)
PO = re.compile(r"\bProduct Owner\b|\bPO\b")
DOQ = re.compile(r"\bDirector of Quality\b|\bDoQ\b")
DATE = re.compile(r"\b\d{4}-\d{2}-\d{2}")
# A role that has not decided yet: "Product Owner acceptance pending", "awaiting the Product Owner".
UNDECIDED_AFTER = re.compile(r"[ \t]*(?:'s[ \t]+)?(?:\w+[ \t]+){0,2}(?:is[ \t]+)?(?:not|never|pending|awaited|outstanding|"
                             r"undecided|to[ \t]+\w+|still|hasn't|required|needed|missing|declined|refused|rejected)\b",
                             re.IGNORECASE)
UNDECIDED_BEFORE = re.compile(r"\b(?:pending|await\w*|needs?|without|waiting[ \t]+(?:for|on)|not(?:[ \t]+yet)?[ \t]+by|"
                              r"subject[ \t]+to)[ \t]+(?:the[ \t]+)?$", re.IGNORECASE)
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


def _says(word, text):
    """True when text says the word and does not negate it or put it in the future ("not yet accepted", "to be fixed")."""
    return any(not NEGATED.search(text[:m.start()]) for m in word.finditer(text))


def _decided(role, text):
    """True when text names the role somewhere without saying that its decision is still open."""
    return any(not UNDECIDED_AFTER.match(text[m.end():]) and not UNDECIDED_BEFORE.search(text[:m.start()])
               for m in role.finditer(text))


def _is_fixed(sentence, subject):
    """True when a clause about the subject itself opens with "fixed"."""
    rest = sentence[subject.end():] if subject else sentence
    rest = PARENS.sub("", rest)
    return any(FIXED.match(clause) for clause in re.split(r"[:;]\s+", rest))


def _missing(clause):
    """What an acceptance in this clause leaves out; empty when it is complete."""
    if not _says(ACCEPTED, clause):
        return ['the word "accepted"']
    return ([name for name, role in (("the Product Owner", PO), ("the Director of Quality", DOQ))
             if not _decided(role, clause)] + ([] if DATE.search(clause) else ["a date"]))


def _judge(result, ids, clauses, fixed):
    """Record for each ID the fewest missing parts any of these clauses leaves; none when the text says it is fixed."""
    def rank(parts):  # no acceptance at all is worse than an incomplete one
        return any("accepted" in p for p in parts), len(parts)

    missing = [] if fixed else min((_missing(c) for c in clauses), key=rank)
    for blg in ids:
        if blg not in result or rank(missing) < rank(result[blg]):
            result[blg] = missing


def _sentences(text, ids, result):
    """Judge each sentence of a P1/P2 line; returns the IDs the next sentence is about when it names none."""
    for sentence in SENTENCE.split(text.replace("`", "")):
        subject = SUBJECT.search(sentence)
        if re.match(r"\W*(none|no P1)\b", sentence, re.IGNORECASE):
            ids = []
            continue
        if subject and not re.match(r"\W*(accepted|fixed|resolved)\b", sentence, re.IGNORECASE):
            ids = BLG.findall(PARENS.sub("", subject.group(0)))
        # "filed 2026-12-23: accepted by ..." - a date before the colon is not the acceptance's.
        about = None if re.match(r"\W*(accepted|fixed|resolved)\b", sentence, re.IGNORECASE) else subject
        _judge(result, ids, re.split(r":\s+", sentence), _is_fixed(sentence, about))
    return ids


def acceptances(qa_logs):
    """
    {id: missing parts} for every ID that a `P1/P2 found ...:` line of a Merge Gate
    Confirmations section is about, or the lines indented under it, or the table
    under it. An empty list = accepted or fixed. An ID elsewhere in the section, or
    after "none", is only a mention.
    """
    result = {}
    for section in (m.group(0) for log in qa_logs for m in SECTION.finditer(log)):
        indent, ids, header = None, [], None  # indent of the open P1/P2 line; None = outside one
        for line in section.splitlines():
            row = ROW.match(line)
            if row:
                indent, header = len(row.group(1)), None
                ids = _sentences(row.group(2), [], result)
            elif indent is not None and line.strip():
                if line.lstrip().startswith("|"):
                    cells = [c.strip() for c in line.strip().strip("|").split("|")]
                    if header is None:
                        header = cells
                        continue
                    accepted = [f"{h} {c}" for h, c in zip(header, cells) if _says(ACCEPTED, c)]
                    _judge(result, BLG.findall(cells[0]), [", ".join(accepted)],
                           any(_is_fixed(c, None) for c in cells[1:]))
                elif len(line) - len(line.lstrip()) > indent:
                    ids = _sentences(line, ids, result)
                else:
                    indent = None
    return result


def unaccepted(new_backlog, known_ids, cycle, qa_logs, releases):
    """[(id, priority, missing)] of new P0-P2 items for the cycle not accepted, fixed or overridden.
    missing is None when no row is about the item."""
    rows = acceptances(qa_logs)
    out = []
    for blg, body in items(new_backlog).items():
        priority, source = PRIORITY.search(body), SOURCE.search(body)
        if (blg not in known_ids and priority and in_scope(source.group(1) if source else "", cycle, releases)
                and rows.get(blg) != [] and not PENDING.search(body)):
            out.append((blg, priority.group(1), rows.get(blg)))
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
    for blg, priority, missing in problems:
        why = ("no Merge Gate row is about it" if missing is None
               else f"its Merge Gate row does not say it is fixed, and the acceptance is missing {', '.join(missing)}")
        print(f"[P1/P2 acceptance] {blg} ({priority}) is new for {cycle} and {why}. On the 'P1/P2 found defects' "
              f"line under '## Merge Gate Confirmations' in the finding EPIC's "
              f"claude/cycles/{cycle}/qa_evidence_EPIC-xx.md, write '{blg} ({priority}): accepted by the Product "
              "Owner and Director of Quality, YYYY-MM-DD, <why>', or '... fixed in <commit>'. If that log does not "
              "exist yet, add this line to the item: **Merge Gate row pending:** YYYY-MM-DD - <reason>",
              file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
