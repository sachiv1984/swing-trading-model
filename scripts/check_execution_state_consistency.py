#!/usr/bin/env python3
"""
Mechanical form of the execution_state.json read-back in execution_prompt.md
§9.2 (ST-41, BLG-GOV-363, EPIC-06, v9.12).

§9.2 makes the top-level summary fields projections of per-story `status`
and per-EPIC `pr_status`, and requires a read-back from disk after every
state write. Done by hand, that read-back is the same memory-dependent step
the ESC-CLOSE-20260930-02 ruling exists to remove. This script checks:

  1. completed_items   == the set of stories with status done/merged
  2. blocked_items ∪ delegated_items == the set of stories with a blocked_* status
  3. merge_gate.epics_merged == EPICs with pr_status merged, and
     merge_gate.epics_pending == the remaining EPICs of the sprint. The
     sprint's EPIC list is the union of the initialised `epics` records,
     `merge_order`, and the sibling sprint_backlog_index.json's `epics` when
     present, so an EPIC not yet initialised at its own STEP 0 still counts
     as pending (ST-38, BLG-QA-240, EPIC-07, v9.15)
  4. merge_gate.all_merged is true exactly when epics_pending is empty

plus the per-record rules §9.2 names alongside them:
  - a story with status done/merged has commit_sha and completed_utc set
  - an EPIC with qa_signed_off true has status done/merged (§9.2 item 5)
  - a story with status done/merged has deviations_filed true (§3.1.A step 10a)
  - every `## ESC-EXEC-*` heading in the sibling execution_escalations.md has a
    key in open_escalations (ST-44, BLG-GOV-397, EPIC-07, v9.14)
  - the reverse: every `ESC-EXEC-*` key in open_escalations whose `cycle` is
    this file's `cycle_id` has a `## <ID>` heading in execution_escalations.md
    (a missing file counts as no headings). Keys from other cycles, or with no
    `cycle`, are skipped: they are carried, not filed here (ST-33, BLG-GOV-435,
    EPIC-06, v9.20)
  - an EPIC with pr_status merged has status merged, and so does each of its
    stories except returned_to_backlog and deferred_at_planning ones
    (execution_prompt.md STEP 4 step 2; ST-33, BLG-GOV-435, EPIC-06, v9.20)
  - a merged EPIC's QA evidence log names every file in its test_scenarios, or
    its "Scenarios run" gives a full-suite CI run ID (LL-v9.20-P4-01; ST-97,
    BLG-QA-300, EPIC-07, v9.22). "Every path in test_scenarios" is not enough:
    a file that did not run would read the same

and two timestamp checks (§9.2 "timestamps are clock reads"; ST-39,
BLG-GOV-432, EPIC-06, v9.19):
  - FAIL: a `process_notes` entry whose leading timestamp, or any `*_utc` field
    anywhere in the file, is later than this script's own clock read. A
    date-only value fails when its date is after today (UTC). Deadline fields
    (`*_due_utc`, e.g. sla_due_utc) are skipped: they are meant to be future.
  - WARN (reported, exit code unchanged): a time of day ending `:00:00` (UTC)
    that matches no commit author or committer time in this repository (`git
    log --all`). It may be an estimate; confirm it against a clock read or a
    `gh` time, which this script cannot see, or write the date only.
  Limits: only a timestamp at the start of a process note is read (one inside
  the text is not); values with no time zone are read as UTC; a gh-only time
  (e.g. a PR's mergedAt) that ends :00:00 is warned even though it is real.

Usage: python3 scripts/check_execution_state_consistency.py <execution_state.json>
Exit 0 = consistent; 1 = mismatches (one per line, naming the field); 2 = usage/IO error.
"""
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

DONE = {"done", "merged"}
NOT_SHIPPED = {"returned_to_backlog", "deferred_at_planning"}
ESC_HEADING = re.compile(r"^## (ESC-EXEC-\d{8}-\d+)\b", re.MULTILINE)
SCENARIOS_RUN = re.compile(r"Scenarios run:(.*?)(?:·|$)", re.MULTILINE)
FULL_SUITE_RUN = re.compile(r"\bfull\b.*?\bsuites?\b.*?\brun\W+\d{8,}\b", re.IGNORECASE)
# File ending -> the words that name its suite. A full suite with none of them means every suite.
SUITE_WORDS = {
    ".py": re.compile(r"\b(backend|pytest)\b", re.IGNORECASE),
    ".spec.js": re.compile(r"\b(playwright|e2e)\b", re.IGNORECASE),
    ".test.js": re.compile(r"\b(jest|frontend)\b", re.IGNORECASE),
}
TIMESTAMP = re.compile(r"^\s*(\d{4}-\d{2}-\d{2})(?:[T ](\d{2}:\d{2}(?::\d{2})?(?:\.\d+)?)(Z|[+-]\d{2}:?\d{2})?)?(?!\d)")


def _ids(values):
    return sorted(set(values or []), key=lambda s: (len(s), s))


def check_state(state: dict, escalations_md: str = None, index_epics=None) -> list:
    epics = state.get("epics", {})
    stories = {sid: rec for epic in epics.values() for sid, rec in epic.get("stories", {}).items()}
    problems = []

    done = {sid for sid, rec in stories.items() if rec.get("status") in DONE}
    recorded = set(state.get("completed_items") or [])
    if recorded != done:
        problems.append(f"completed_items: missing {_ids(done - recorded)}, unexpected {_ids(recorded - done)}")

    blocked = {sid for sid, rec in stories.items() if str(rec.get("status", "")).startswith("blocked_")}
    listed = set(state.get("blocked_items") or []) | set(state.get("delegated_items") or [])
    if listed != blocked:
        problems.append(f"blocked_items/delegated_items: blocked_* stories not listed {_ids(blocked - listed)}, "
                        f"listed but not blocked_* {_ids(listed - blocked)}")

    gate = state.get("merge_gate") or {}
    merged = {eid for eid, epic in epics.items() if epic.get("pr_status") == "merged"}
    if set(gate.get("epics_merged") or []) != merged:
        problems.append(f"merge_gate.epics_merged: expected {_ids(merged)}, found {_ids(gate.get('epics_merged'))}")
    sprint_epics = set(epics) | set(state.get("merge_order") or []) | set(index_epics or [])
    pending = sprint_epics - merged
    if set(gate.get("epics_pending") or []) != pending:
        problems.append(f"merge_gate.epics_pending: expected {_ids(pending)}, found {_ids(gate.get('epics_pending'))}")
    if bool(gate.get("all_merged")) != (not gate.get("epics_pending")):
        problems.append(f"merge_gate.all_merged: is {gate.get('all_merged')!r} but epics_pending is "
                        f"{_ids(gate.get('epics_pending'))}")

    for sid in sorted(done, key=lambda s: (len(s), s)):
        for field in ("commit_sha", "completed_utc"):
            if not stories[sid].get(field):
                problems.append(f"{sid}.{field}: empty on a story with status {stories[sid]['status']}")
        if stories[sid].get("deviations_filed") is not True:
            problems.append(f"{sid}.deviations_filed: is {stories[sid].get('deviations_filed')!r} on a story "
                            f"with status {stories[sid]['status']} (expected true)")
    for eid, epic in sorted(epics.items()):
        if epic.get("qa_signed_off") is True and epic.get("status") not in DONE:
            problems.append(f"{eid}.status: is {epic.get('status')!r} but qa_signed_off is true (expected done/merged)")
        if epic.get("pr_status") == "merged":
            if epic.get("status") != "merged":
                problems.append(f"{eid}.status: is {epic.get('status')!r} but pr_status is merged (expected merged)")
            for sid, rec in sorted((epic.get("stories") or {}).items(), key=lambda kv: (len(kv[0]), kv[0])):
                if rec.get("status") not in NOT_SHIPPED | {"merged"}:
                    problems.append(f"{eid}.stories.{sid}.status: is {rec.get('status')!r} but {eid} pr_status is "
                                    "merged (expected merged, returned_to_backlog or deferred_at_planning)")
    if escalations_md is not None:
        keys = set(state.get("open_escalations") or {})
        for esc_id in _ids(ESC_HEADING.findall(escalations_md)):
            if esc_id not in keys:
                problems.append(f"open_escalations.{esc_id}: heading in execution_escalations.md has no key")
        cycle, filed = state.get("cycle_id"), set(ESC_HEADING.findall(escalations_md))
        for esc_id, rec in sorted((state.get("open_escalations") or {}).items()):
            if (cycle and esc_id.startswith("ESC-EXEC-") and isinstance(rec, dict)
                    and rec.get("cycle") == cycle and esc_id not in filed):
                problems.append(f"open_escalations.{esc_id}: this cycle's escalation has no "
                                f"'## {esc_id}' heading in execution_escalations.md")
    return problems


def _covered_by_full_run(file_name: str, runs: list) -> bool:
    """True when one clause of "Scenarios run" gives a CI run of the full suite this file belongs to."""
    for clause in (c for run in runs for c in run.split(";")):
        m = FULL_SUITE_RUN.search(clause)
        if not m or re.search(r"\bnot\b", m.group(), re.IGNORECASE):
            continue
        named = [ending for ending, words in SUITE_WORDS.items() if words.search(m.group())]
        if not named or any(file_name.endswith(ending) for ending in named):
            return True
    return False


def check_evidence_logs(state: dict, cycle_dir: Path) -> list:
    """One problem per merged EPIC whose log does not show that its scenario files ran."""
    problems = []
    for eid, epic in sorted((state.get("epics") or {}).items()):
        files = sorted({Path(re.split(r"::| \(", str(f))[0]).name for f in epic.get("test_scenarios") or []})
        if epic.get("pr_status") != "merged" or not files:
            continue
        name = Path(epic.get("qa_evidence_log") or f"qa_evidence_{eid}.md").name
        try:
            log = (cycle_dir / name).read_text(encoding="utf-8")
        except OSError:
            problems.append(f"{eid}.qa_evidence_log: {name} cannot be read, but {eid} is merged")
            continue
        # A longer name that ends in this one (x-a.spec.js for a.spec.js) is another file.
        unnamed = [f for f in files if not re.search(rf"(?<![\w.-]){re.escape(f)}(?!\w)", log)]
        runs = SCENARIOS_RUN.findall(log)
        unnamed = [f for f in unnamed if not _covered_by_full_run(f, runs)]
        if unnamed:
            problems.append(f"{eid}.test_scenarios: {name} does not name {unnamed}, and its \"Scenarios run\" gives no "
                            "CI run ID of their full suite (name each file, or write \"full suite, CI run <ID>\")")
    return problems


def parse_timestamp(text):
    """Leading timestamp of text -> (UTC datetime, has_time), or None."""
    m = TIMESTAMP.match(text) if isinstance(text, str) else None
    if not m:
        return None
    day, tod, zone = m.groups()
    try:
        if not tod:
            return datetime.fromisoformat(day).replace(tzinfo=timezone.utc), False
        if len(tod) == 5:
            tod += ":00"
        zone = "+00:00" if zone in (None, "Z") else (zone if ":" in zone else zone[:3] + ":" + zone[3:])
        return datetime.fromisoformat(f"{day}T{tod}{zone}").astimezone(timezone.utc), True
    except ValueError:
        return None


def _timestamp_fields(state):
    """Yield (path, value) for each process note and each *_utc field."""
    for i, note in enumerate(state.get("process_notes") or []):
        yield f"process_notes[{i}]", note

    def walk(obj, path):
        if isinstance(obj, dict):
            for key, val in obj.items():
                sub = f"{path}.{key}" if path else key
                if key.endswith("_utc") and isinstance(val, str):
                    if not key.endswith("_due_utc"):
                        yield sub, val
                else:
                    yield from walk(val, sub)
        elif isinstance(obj, list):
            for i, val in enumerate(obj):
                yield from walk(val, f"{path}[{i}]")

    yield from walk({k: v for k, v in state.items() if k != "process_notes"}, "")


def check_timestamps(state: dict, now: datetime, backed=frozenset()):
    """Return (problems, warnings). backed: UTC datetimes known from git."""
    problems, warnings = [], []
    for path, value in _timestamp_fields(state):
        parsed = parse_timestamp(value)
        if not parsed:
            continue
        when, has_time = parsed
        shown = value[:25] if path.startswith("process_notes") else value
        if (when > now) if has_time else (when.date() > now.date()):
            problems.append(f"{path}: {shown!r} is later than the clock read {now:%Y-%m-%dT%H:%M:%SZ} "
                            "(write a clock read, never an estimate — §9.2)")
        elif has_time and when.minute == 0 and when.second == 0 and when.microsecond == 0 and when not in backed:
            warnings.append(f"{path}: {shown!r} ends :00:00 and matches no git commit time — "
                            "confirm it against a clock read or gh time, or write the date only")
    return problems, warnings


def git_times(cwd):
    """UTC datetimes of every commit author/committer time ending :00:00."""
    try:
        out = subprocess.run(["git", "log", "--all", "--format=%aI%n%cI"], cwd=cwd,
                             capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return frozenset()
    times = set()
    for line in out.split():
        if line[14:19] == "00:00":
            parsed = parse_timestamp(line)
            if parsed:
                times.add(parsed[0])
    return frozenset(times)


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print(__doc__.strip().splitlines()[-2], file=sys.stderr)
        return 2
    path = Path(argv[0])
    try:
        state = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {path}: {exc}", file=sys.stderr)
        return 2
    esc_path = path.parent / "execution_escalations.md"
    escalations_md = esc_path.read_text(encoding="utf-8") if esc_path.exists() else ""
    index_path = path.parent / "sprint_backlog_index.json"
    index_epics = None
    if index_path.exists():
        try:
            index_epics = list((json.loads(index_path.read_text(encoding="utf-8")).get("epics") or {}))
        except (OSError, ValueError, AttributeError) as exc:
            print(f"error: cannot read {index_path}: {exc}", file=sys.stderr)
            return 2
    problems = check_state(state, escalations_md, index_epics) + check_evidence_logs(state, path.parent)
    ts_problems, ts_warnings = check_timestamps(state, datetime.now(timezone.utc), git_times(path.parent))
    problems += ts_problems
    for p in problems:
        print(p)
    for w in ts_warnings:
        print(f"WARN {w}")
    if problems:
        print(f"\n{len(problems)} inconsistency(ies) in {path}. Correct and re-run before advancing "
              "(execution_prompt.md §9.2).", file=sys.stderr)
        return 1
    print(f"OK: {path} summary fields match per-story and per-EPIC records")
    return 0


if __name__ == "__main__":
    sys.exit(main())
