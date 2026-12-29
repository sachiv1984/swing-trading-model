#!/usr/bin/env python3
"""
Move Resolved escalation records out of .claude_current_state.json
(ST-77, BLG-GOV-424, EPIC-08, v9.21).

`open_escalations` and `deferred_escalations` hold records that still need
someone. A record whose `disposition` is `Resolved` moves, unchanged, to
claude/escalations/resolved_archive.json, keyed by its escalation ID. Run it in
the commit that resolves an escalation. state_schema.json rejects a Resolved
record left in either map.

Safe to run again: with nothing to move it writes nothing. If an ID is already
in the archive with different content, nothing is written and the script fails,
so an archived record is never overwritten.

Usage: python3 scripts/archive_resolved_escalations.py [--dry-run]
Exit 0 = moved, or nothing to move; 1 = an ID conflicts with the archive.
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / ".claude_current_state.json"
ARCHIVE = ROOT / "claude" / "escalations" / "resolved_archive.json"
MAPS = ("open_escalations", "deferred_escalations")
EMPTY_ARCHIVE = {
    "owner": "PMO Lead",
    "description": "Resolved escalation records moved out of .claude_current_state.json by "
                   "scripts/archive_resolved_escalations.py. Append-only: never edit a record here.",
    "records": {},
}


def split_resolved(state, archive):
    """Return (new_state, new_archive, moved_ids, conflicting_ids). Inputs are not changed."""
    new_state = dict(state)
    records = dict(archive.get("records") or {})
    moved, conflicts = [], []
    for name in MAPS:
        if name not in state:
            continue
        kept = {}
        for esc_id, record in (state[name] or {}).items():
            if not isinstance(record, dict) or record.get("disposition") != "Resolved":
                kept[esc_id] = record
            elif esc_id in records and records[esc_id] != record:
                kept[esc_id] = record
                conflicts.append(esc_id)
            else:
                records[esc_id] = record
                moved.append(esc_id)
        new_state[name] = kept
    return new_state, {**archive, "records": records}, moved, conflicts


def main(argv=None, state_path=STATE, archive_path=ARCHIVE):
    parser = argparse.ArgumentParser(description="Archive Resolved escalation records.")
    parser.add_argument("--dry-run", action="store_true", help="report only; write nothing")
    args = parser.parse_args(argv)

    state = json.loads(state_path.read_text(encoding="utf-8"))
    archive = (json.loads(archive_path.read_text(encoding="utf-8"))
               if archive_path.exists() else EMPTY_ARCHIVE)
    new_state, new_archive, moved, conflicts = split_resolved(state, archive)

    if conflicts:
        print("FAIL: already archived with different content, nothing written: "
              + ", ".join(conflicts))
        return 1
    if not moved:
        print("OK: no Resolved escalation records to archive")
        return 0
    if not args.dry_run:
        # Archive first: if the second write fails, the records exist in both
        # places and a re-run finishes the move.
        archive_path.parent.mkdir(parents=True, exist_ok=True)
        archive_path.write_text(json.dumps(new_archive, indent=2, ensure_ascii=False) + "\n",
                                encoding="utf-8")
        state_path.write_text(json.dumps(new_state, indent=2, ensure_ascii=False) + "\n",
                              encoding="utf-8")
    print(f"{'Would move' if args.dry_run else 'Moved'} {len(moved)} record(s): " + ", ".join(moved))
    return 0


if __name__ == "__main__":
    sys.exit(main())
