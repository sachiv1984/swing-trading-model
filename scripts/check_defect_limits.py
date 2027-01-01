#!/usr/bin/env python3
"""
The limits on P0-P2 faults a release may close with (user decision, 2027-01-01).
Every new P0-P2 backlog item that is a fault says what caused it:

    **Cause:** this release, v9.23 - money          (or stops, security, stored data, other)
    **Cause:** older fault

  1. A fault the release caused that touches money, stops, security or stored data:
     none open. It is fixed before merge.
  2. Any other P0-P2 fault the release caused: at most MAX_OTHER open at its close.
  3. An older fault: no limit, but it has a target release (**Provisional-Target:** vX.Y).
     Moving it past that release, or dropping the target, needs the user's decision:
     **Deferral approved:** the user, YYYY-MM-DD, <target given up>, <why>

"Open" means in backlog.md with no "COMPLETE" banner. Rules 1, 2 and 3 are checked
together when the staged or pushed state says the release is verified or closed
(status Verified or Closed), so nobody has to remember to run this.
It reads what the lines say; it cannot tell whether a cause was stated honestly.

Usage:
  python3 scripts/check_defect_limits.py --staged             (pre-commit)
  python3 scripts/check_defect_limits.py --base <ref> [--epic] (CI; --epic: rule 1 on items new in this EPIC's PR)
  python3 scripts/check_defect_limits.py --release vX.Y       (what the close check would say now)
Exit 0 = pass, 1 = a rule is broken, 2 = the git ref cannot be read.
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_found_field import FOUND  # noqa: E402
from check_p1p2_acceptance import ARCHIVE, BACKLOG, PRIORITY, STATE, _git, _show, items  # noqa: E402

MAX_OTHER = 3
SENSITIVE = ("money", "stops", "security", "stored data")
CAUSE = re.compile(r"^\*\*Cause:\*\*[ \t]*(?:this release, (v\d+(?:\.\d+)+) - (money|stops|security|stored data|other)|(older fault))[ \t]*$",
                   re.MULTILINE | re.IGNORECASE)
TARGET = re.compile(r"^\*\*Provisional-Target:\*\*[ \t]*(v\d+(?:\.\d+)+)", re.MULTILINE)
DEFERRED = re.compile(r"^\*\*Deferral approved:\*\*[ \t]*the user, \d{4}-\d\d-\d\d, (v\d+(?:\.\d+)+), \S", re.MULTILINE | re.IGNORECASE)
DONE = re.compile(r"✅ (?:COMPLETE|RESOLVED)", re.IGNORECASE)


def number(version):
    return tuple(int(n) for n in version.lstrip("vV").split("."))


def older(body):
    cause = CAUSE.search(body)
    return bool(cause and cause[3])


def is_fault(body):
    found = FOUND.search(body)
    return bool(PRIORITY.search(body)) and not (found and found[1].lower() == "not a defect")


def field_problems(new, known):
    """New faults with no cause, or older faults with no target release."""
    out = []
    for blg, body in new.items():
        if blg in known or not is_fault(body):
            continue
        if not CAUSE.search(body):
            out.append(f"{blg} is a new P0-P2 fault with no valid cause. Add '**Cause:** this release, vX.Y - money' "
                       "(or stops, security, stored data, other) or '**Cause:** older fault'.")
        elif older(body) and not TARGET.search(body):
            out.append(f"{blg} is an older fault, so it needs a target release: '**Provisional-Target:** vX.Y'.")
    return out


def moved_problems(new, old):
    """Older faults whose target was put back or dropped without the user's decision."""
    out = []
    for blg, body in new.items():
        before = old.get(blg, "")
        was, now = TARGET.search(before), TARGET.search(body)
        if not was or not older(before) or DONE.search(body) or not PRIORITY.search(before):
            continue
        if now and number(now[1]) <= number(was[1]) and older(body):
            continue
        if was[1] not in {m[1] for m in DEFERRED.finditer(body)}:
            out.append(f"{blg} was due in {was[1]}. Only the user can defer it again. Ask them, then add "
                       f"'**Deferral approved:** the user, YYYY-MM-DD, {was[1]}, <why>'.")
    return out


def caused_open(backlog, release):
    """([sensitive ids], [other ids]) of open P0-P2 faults this release caused."""
    sensitive, other = [], []
    for blg, body in backlog.items():
        cause = CAUSE.search(body)
        if cause and cause[1] and cause[1].lower() == release and PRIORITY.search(body) and not DONE.search(body):
            (sensitive if cause[2].lower() in SENSITIVE else other).append(blg)
    return sensitive, other


def close_problems(backlog, release):
    sensitive, other = caused_open(backlog, release)
    out = []
    if sensitive:
        out.append(f"{release} caused {', '.join(sensitive)}, which touch money, stops, security or stored data. "
                   "None may be open when it closes: fix them first.")
    if len(other) > MAX_OTHER:
        out.append(f"{release} caused {len(other)} other open P0-P2 faults ({', '.join(other)}); the limit is {MAX_OTHER}. "
                   "Fix enough of them first.")
    for blg, body in backlog.items():
        target = TARGET.search(body)
        if older(body) and PRIORITY.search(body) and not DONE.search(body) and (not target or number(target[1]) <= number(release)):
            out.append(f"{blg} is an older fault due in {target[1] if target else 'no release'} and still open. Fix it, or ask the "
                       "user to defer it and record their decision (**Deferral approved:**) with a new target.")
    return out


def _closing(rev):
    """The release whose verification or closure this state records, else None."""
    try:
        state = json.loads(_show(rev, STATE) or "{}")
    except ValueError:
        return None
    release = re.search(r"__release-(v\d+(?:\.\d+)+)", state.get("active_cycle") or "")
    return release[1] if release and state.get("status") in ("Verified", "Verified_with_deviations", "Closed") else None


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--staged", action="store_true")
    mode.add_argument("--base")
    mode.add_argument("--release")
    parser.add_argument("--epic", action="store_true")
    args = parser.parse_args(argv)
    if args.release:
        root = Path(__file__).resolve().parent.parent
        problems = close_problems(items((root / BACKLOG).read_text(encoding="utf-8")), args.release)
    else:
        new, old = "", "HEAD"
        if args.base:
            found = _git("merge-base", args.base, "HEAD")
            if found.returncode != 0:
                print(f"[defect limits] cannot find a merge base with {args.base}", file=sys.stderr)
                return 2
            new, old = "HEAD", found.stdout.strip()
        if _show(new, BACKLOG) == _show(old, BACKLOG) and _show(new, STATE) == _show(old, STATE):
            return 0
        backlog, before = items(_show(new, BACKLOG)), items(_show(old, BACKLOG))
        known = {**items(_show(old, ARCHIVE)), **before}
        if args.staged and _git("rev-parse", "-q", "--verify", "MERGE_HEAD").returncode == 0:
            # A merge brings the other side's items and edits with it: they were checked there.
            theirs = {**items(_show("MERGE_HEAD", ARCHIVE)), **items(_show("MERGE_HEAD", BACKLOG))}
            known = {**known, **theirs}
            before = {blg: body for blg, body in before.items() if backlog.get(blg) != theirs.get(blg)}
        problems = field_problems(backlog, known) + moved_problems(backlog, before)
        release = _closing(new)
        if release:
            problems += close_problems(backlog, release)
        if args.epic:
            fresh = {blg: body for blg, body in backlog.items() if blg not in known}
            for version in sorted({m[1].lower() for body in fresh.values() if (m := CAUSE.search(body)) and m[1]}):
                problems += [f"{blg} was caused by {version} and touches money, stops, security or stored data: fix it before merge."
                             for blg in caused_open(fresh, version)[0]]
    for problem in problems:
        print(f"[defect limits] {problem}", file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
