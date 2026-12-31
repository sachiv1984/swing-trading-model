#!/usr/bin/env python3
"""
Write a story's or a merge's routine records together (ST-102, BLG-GOV-426,
EPIC-08, v9.22).

execution_state.json is the source. The other records are projections of it,
so one run writes them all and they go into one commit (execution_prompt.md
STEP 3.1.A step 4a):

  1. story state: status, commit_sha, completed_utc (read from git),
     acceptance_verified, and the summary fields (completed_items,
     blocked_items, delegated_items, merge_gate, last_updated_utc)
  2. merge-gate record: pr_status and status `merged` for the EPIC and its
     stories, and the `- **Merge:**` line of qa_evidence_EPIC-xx.md
  3. escalation mirror: this cycle's entries of open_escalations, copied to
     .claude_current_state.json, a `Deferred` one to deferred_escalations. An entry already in the resolved archive is
     not copied back. A copied `Resolved` entry stays there until
     scripts/archive_resolved_escalations.py runs, in the same commit

It never writes a judgement: deviations_filed, notes, the QA sign-off and the
Product Owner acceptance are written by hand, before the run.

Usage:
  python3 scripts/write_story_records.py <cycle_dir> --done ST-98,ST-100 --commit <sha>
  python3 scripts/write_story_records.py <cycle_dir> --merged EPIC-08 --pr 2650 --merged-by "the user"
  python3 scripts/write_story_records.py <cycle_dir>            # recompute only
--done refuses a story whose deviations_filed is not true, that is blocked, or whose
sign-off is not cleared. --merged reads the PR with `gh` and refuses one that is not
MERGED into main from the EPIC's own branch.
Exit 0 = written; 1 = refused, nothing written; 2 = usage or read error.
"""
import argparse
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MERGE_LINE = re.compile(r"^- \*\*Merge:\*\*.*$", re.M)
FINISHED = {"done", "merged"}
STAYS = {"returned_to_backlog", "deferred_at_planning"}


class Refused(ValueError):
    pass


def _run(*cmd):
    return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()


def _stories(state):
    return {sid: s for e in state["epics"].values() for sid, s in (e.get("stories") or {}).items()}


def _ordered(existing, wanted):
    """`wanted` IDs, in the existing list's order first, new ones after."""
    kept = [i for i in existing if i in wanted]
    return kept + sorted(wanted - set(kept), key=lambda i: int(re.sub(r"\D", "", i) or 0))


def mark_done(state, ids, sha, completed):
    stories = _stories(state)
    for sid in ids:
        if sid not in stories:
            raise Refused(f"{sid} is not in execution_state.json")
        if stories[sid].get("deviations_filed") is not True:
            raise Refused(f"{sid}: run the deviation check and set deviations_filed first (step 10a)")
        if stories[sid].get("status") == "merged":
            raise Refused(f"{sid} is already merged")
        if stories[sid].get("status") in STAYS:
            raise Refused(f"{sid} left the sprint ({stories[sid]['status']})")
        if str(stories[sid].get("status")).startswith("blocked_"):
            raise Refused(f"{sid} is {stories[sid]['status']}: clear the block and set it in_progress first")
        record = stories[sid].get("sign_off_record")
        if isinstance(record, dict) and record.get("status") not in (None, "cleared"):
            raise Refused(f"{sid}: its sign-off is {record['status']}, not cleared (step 11)")
    for sid in ids:
        stories[sid].update(status="done", commit_sha=sha, completed_utc=completed, acceptance_verified=True)


def mark_merged(state, epic_id, pr_number):
    epic = state["epics"].get(epic_id)
    if epic is None:
        raise Refused(f"{epic_id} is not in execution_state.json")
    open_stories = [sid for sid, s in epic["stories"].items() if s["status"] not in FINISHED | STAYS]
    if open_stories:
        raise Refused(f"{epic_id} still has open stories: {', '.join(open_stories)}")
    epic.update(status="merged", pr_status="merged", pr_number=pr_number)
    for s in epic["stories"].values():
        if s["status"] in FINISHED:
            s["status"] = "merged"


def check_pr(epic, epic_id, pr):
    """The PR must be this EPIC's own, merged into main."""
    if pr["state"] != "MERGED":
        raise Refused(f"PR #{pr['number']} is {pr['state']}, not MERGED")
    if pr["headRefName"] != epic.get("branch") or pr["baseRefName"] != "main":
        raise Refused(f"PR #{pr['number']} merges {pr['headRefName']} into {pr['baseRefName']}, "
                      f"not {epic_id}'s branch {epic.get('branch')} into main")
    if epic.get("pr_number") not in (None, pr["number"]):
        raise Refused(f"{epic_id} records PR #{epic['pr_number']}, not #{pr['number']}")


def recompute(state, now, index_epics=()):
    """The derived summary fields (execution_prompt.md §9.2)."""
    stories = _stories(state)
    state["completed_items"] = _ordered(state.get("completed_items") or [],
                                        {i for i, s in stories.items() if s["status"] in FINISHED})
    blocked = {i for i, s in stories.items() if str(s["status"]).startswith("blocked_")}
    delegated = {i for i in blocked if i in (state.get("delegated_items") or [])}
    state["delegated_items"] = _ordered(state.get("delegated_items") or [], delegated)
    state["blocked_items"] = _ordered(state.get("blocked_items") or [], blocked - delegated)
    gate = state.setdefault("merge_gate", {})
    merged = {i for i, e in state["epics"].items() if e.get("pr_status") == "merged"}
    gate["epics_merged"] = _ordered(gate.get("epics_merged") or [], merged)
    # an EPIC not yet initialised still counts, as in check_execution_state_consistency.py
    sprint = dict.fromkeys([*(state.get("merge_order") or []), *state["epics"], *index_epics])
    gate["epics_pending"] = [i for i in sprint if i not in merged]
    gate["all_merged"] = not gate["epics_pending"]
    state["last_updated_utc"] = now


def mirror(state, pointer, archived):
    """Copy this cycle's escalations into the state pointer. Returns the IDs that changed.
    A `Deferred` one lives in deferred_escalations, never in open_escalations (shared_standards.md §4)."""
    maps = {name: pointer.setdefault(name, {}) for name in ("open_escalations", "deferred_escalations")}
    changed = []
    for esc_id, rec in sorted((state.get("open_escalations") or {}).items()):
        if not isinstance(rec, dict) or not rec.get("cycle"):
            print(f"warning: {esc_id} has no cycle field and was not mirrored", file=sys.stderr)
            continue
        if rec["cycle"] != state.get("cycle_id") or esc_id in archived:
            continue
        if (maps["open_escalations"].get(esc_id) or {}).get("disposition") == "Resolved" != rec.get("disposition"):
            print(f"warning: {esc_id} is Resolved in .claude_current_state.json but {rec.get('disposition')} in "
                  "execution_state.json; not mirrored, correct execution_state.json", file=sys.stderr)
            continue
        home, other = ("deferred_escalations", "open_escalations") if rec.get("disposition") == "Deferred" else (
            "open_escalations", "deferred_escalations")
        if maps[home].get(esc_id) != rec or esc_id in maps[other]:
            maps[home][esc_id] = dict(rec)
            maps[other].pop(esc_id, None)
            changed.append(esc_id)
    return changed


def merge_line(log_text, pr, merged_by):
    """The QA log with its `- **Merge:**` line written from the PR record. The engine merges under
    the user's own account, so the login does not say who merged: merged_by does."""
    found = MERGE_LINE.findall(log_text)
    if len(found) != 1:
        raise Refused("the QA evidence log needs exactly one `- **Merge:**` line in ## Merge Gate Confirmations")
    sha = pr["mergeCommit"]["oid"][:9]
    if "merge commit `" in found[0]:
        if f"PR #{pr['number']} " in found[0] and sha in found[0]:
            return log_text  # already recorded, perhaps with more detail
        raise Refused("the `- **Merge:**` line already records another merge")
    line = (f"- **Merge:** PR #{pr['number']} at head `{pr['headRefOid'][:9]}`, merged by {merged_by}, under the "
            f"account {pr['mergedBy']['login']}, {pr['mergedAt']}, merge commit `{sha}`")
    return MERGE_LINE.sub(lambda _: line, log_text)


def _load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def _dump(data):
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def main(argv=None, root=ROOT, run=_run, now=None):
    p = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    p.add_argument("cycle_dir", type=Path)
    p.add_argument("--done", help="comma-separated ST IDs")
    p.add_argument("--commit", help="the pushed commit that delivers them")
    p.add_argument("--merged", metavar="EPIC-xx")
    p.add_argument("--pr", type=int)
    p.add_argument("--merged-by", metavar="WHO", help='who merged, e.g. "the user" or "Claude Code at the user\'s request"')
    a = p.parse_args(argv)
    if bool(a.done) != bool(a.commit) or not bool(a.merged) == bool(a.pr) == bool(a.merged_by):
        p.error("--done needs --commit, and --merged needs --pr and --merged-by")
    now = now or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    state_path, pointer_path = a.cycle_dir / "execution_state.json", root / ".claude_current_state.json"
    archive_path = root / "claude" / "escalations" / "resolved_archive.json"
    writes = {}
    try:
        state, pointer = _load(state_path), _load(pointer_path)
        archived = _load(archive_path).get("records", {}) if archive_path.exists() else {}
        if state.get("sealed"):
            raise Refused("execution_state.json is sealed")
        if a.done:
            sha = run("git", "rev-parse", a.commit)
            mark_done(state, a.done.split(","), sha, run("git", "log", "-1", "--format=%aI", sha))
        if a.merged:
            pr = json.loads(run("gh", "pr", "view", str(a.pr), "--json",
                                "number,state,mergedAt,mergedBy,mergeCommit,headRefOid,headRefName,baseRefName"))
            check_pr(state["epics"].get(a.merged) or {}, a.merged, pr)
            mark_merged(state, a.merged, a.pr)
            log_path = a.cycle_dir / f"qa_evidence_{a.merged}.md"
            writes[log_path] = merge_line(log_path.read_text(encoding="utf-8"), pr, a.merged_by)
        index_path = a.cycle_dir / "sprint_backlog_index.json"
        recompute(state, now, _load(index_path).get("epics") or {} if index_path.exists() else ())
        writes[state_path] = _dump(state)
        mirrored = mirror(state, pointer, archived)
        if mirrored:
            pointer["last_updated_utc"] = now
            writes[pointer_path] = _dump(pointer)
    except Refused as exc:
        print(f"refused, nothing written: {exc}", file=sys.stderr)
        return 1
    except (OSError, KeyError, TypeError, json.JSONDecodeError, subprocess.CalledProcessError) as exc:
        print(f"error, nothing written: {exc}", file=sys.stderr)
        return 2
    for path, text in writes.items():
        path.write_text(text, encoding="utf-8")
    print("Written; commit these together:\n" + "\n".join(f"  {path}" for path in writes))
    if any(pointer["open_escalations"].get(i, {}).get("disposition") == "Resolved" for i in mirrored):
        print("Then run: python3 scripts/archive_resolved_escalations.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
