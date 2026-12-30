#!/usr/bin/env python3
"""
Skill-Silo reading trend for roadmap_prompt.md STEP 7.1 (ST-34, BLG-GOV-200,
EPIC-06, v9.20).

Reads claude/economics/skill_silo_history.md (one row per rebalance: the
pooled rolling 3-cycle governance share, with its counts) and prints:

  - the latest reading: pooled % over its 3-cycle window, and its counts
  - its direction from the prior reading (improved / worsened / unchanged)
  - the consecutive above-ceiling count: how many readings in a row, newest
    backwards, sit above the 40% ceiling (information only)
  - the two counts of the sustained-failure clause (>= 2 build-and-ship
    U-items), as ruled on 2026-12-30 (ST-119, BLG-GOV-440). A count of 3 or
    more in either triggers it:
      not improving: above 40% and less than 1 point below the prior reading
      above the limit: above 60%, whatever its direction
    The record's first reading has no prior one, so it never counts as not
    improving

The rolling figure is the reading itself, pooled over 3 cycles (§7.1, ST-42).
Readings are never averaged with each other: their windows overlap, so a mean
would count cycles twice (Metrics Definitions & Analytics Owner ruling,
2026-12-18).

With --changelog, the script also computes the current reading from
docs/product/changelog.md using compute_rebalance_diagnostics.py's own
skill_silo_diagnostic, and --append <rebalance_id> --date <YYYY-MM-DD> appends
it as a new row before reporting, so the figure STEP 8 records is the one the
script printed.

The record is checked before anything is reported: a row whose cells cannot be
read, whose total is 0, or whose Pooled % differs from round(100 * G+D+P /
total, 1) is an error, as is an --append of a rebalance already in the record.
A record with fewer than 3 rows is valid: the count covers the rows there are.

PR #2404 review fixes (2026-12-18): the report also gives
`last_skill_silo_rolling_avg` (the latest pooled % / 100, the unit
roadmap_prompt_appendix.md's state field uses); an appended row's Source
defaults to the rebalance's run manifest, not a placeholder; and appending a
reading over the same window as the prior row (no cycle shipped in between)
prints a WARN, since the consecutive count then counts the same data twice.

Usage:
  python3 scripts/skill_silo_trend.py claude/economics/skill_silo_history.md [--json]
  python3 scripts/skill_silo_trend.py claude/economics/skill_silo_history.md \\
      --changelog docs/product/changelog.md [--append <rebalance_id> --date <YYYY-MM-DD>] [--json]
Exit 0 = report printed; 1 = the record (or the append) is invalid; 2 = usage/IO error.
"""
import argparse
import importlib.util
import json
import re
import sys
from pathlib import Path

CEILING = 40.0
LIMIT = 60.0
MIN_IMPROVEMENT = 1.0
SUSTAINED = 3
HEADER = "| Rebalance | Date | Window | Governance stories (G+D+P) | Total stories | Pooled % | Source |"
ROW_RE = re.compile(r"^\|(?!-)(.+)\|\s*$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
VERSION_RE = re.compile(r"(v\d+(?:\.\d+)*)$")


class RecordError(ValueError):
    pass


def parse_record(text: str):
    """Rows of the History table, oldest first, as dicts. Raises RecordError."""
    lines = text.splitlines()
    try:
        start = next(i for i, line in enumerate(lines) if line.strip() == HEADER)
    except StopIteration:
        raise RecordError("History table header not found")
    rows = []
    for n, line in enumerate(lines[start + 2:], start=start + 3):
        if not line.strip().startswith("|"):
            break
        m = ROW_RE.match(line.strip())
        cells = [c.strip() for c in m.group(1).split("|")] if m else []
        if len(cells) != 7:
            raise RecordError(f"line {n}: expected 7 cells, found {len(cells)}")
        rebalance, date, window, gov, total, pct, source = cells
        try:
            gov, total, pct = int(gov), int(total), float(pct)
        except ValueError:
            raise RecordError(f"line {n}: counts and Pooled % must be numbers ({rebalance})")
        if not DATE_RE.match(date):
            raise RecordError(f"line {n}: date {date!r} is not YYYY-MM-DD ({rebalance})")
        if total <= 0 or not 0 <= gov <= total:
            raise RecordError(f"line {n}: needs 0 <= G+D+P <= total and total > 0 ({rebalance})")
        expected = round(100 * gov / total, 1)
        if abs(expected - pct) > 1e-9:
            raise RecordError(f"line {n}: Pooled % {pct} differs from {gov}/{total} = {expected} ({rebalance})")
        rows.append({"rebalance": rebalance, "date": date, "window": window, "governance": gov,
                     "total": total, "pooled_pct": pct, "source": source})
    seen = set()
    for row in rows:
        if row["rebalance"] in seen:
            raise RecordError(f"rebalance {row['rebalance']} appears twice")
        seen.add(row["rebalance"])
    return rows


def _run_length(flags):
    """How many of the newest flags in a row are true."""
    count = 0
    for flag in reversed(flags):
        if not flag:
            break
        count += 1
    return count


def trend(rows):
    """The STEP 7.1 trend report for rows (oldest first)."""
    if not rows:
        return {"readings": 0, "latest": None, "prior_pct": None, "direction": None,
                "consecutive_above_ceiling": 0, "consecutive_not_improving": 0,
                "consecutive_above_limit": 0, "sustained_failure": False, "skill_silo_alert": False,
                "last_skill_silo_rolling_avg": None, "ceiling": CEILING, "method": "pooled"}
    latest = rows[-1]
    direction = None
    if len(rows) > 1:
        prior = rows[-2]["pooled_pct"]
        direction = ("improved" if latest["pooled_pct"] < prior else
                     "worsened" if latest["pooled_pct"] > prior else "unchanged")
    pcts = [row["pooled_pct"] for row in rows]
    above = _run_length([p > CEILING for p in pcts])
    # the drop is rounded because 41.2 - 40.2 is not exactly 1.0 in floating point
    not_improving = _run_length([i > 0 and p > CEILING and round(pcts[i - 1] - p, 1) < MIN_IMPROVEMENT
                                 for i, p in enumerate(pcts)])
    above_limit = _run_length([p > LIMIT for p in pcts])
    return {
        "readings": len(rows),
        "latest": latest,
        "prior_pct": rows[-2]["pooled_pct"] if len(rows) > 1 else None,
        "direction": direction,
        "consecutive_above_ceiling": above,
        "consecutive_not_improving": not_improving,
        "consecutive_above_limit": above_limit,
        "sustained_failure": max(not_improving, above_limit) >= SUSTAINED,
        "skill_silo_alert": latest["pooled_pct"] > CEILING,
        "last_skill_silo_rolling_avg": round(latest["pooled_pct"] / 100, 3),
        "ceiling": CEILING,
        "method": "pooled",
    }


def _window_label(window_cycles):
    """['2026-11-11__release-v9.17', ..., '2026-11-03__release-v9.15'] -> 'v9.15–v9.17'."""
    versions = [m.group(1) for c in window_cycles if (m := VERSION_RE.search(c))]
    return f"{versions[-1]}–{versions[0]}" if versions else ", ".join(window_cycles)


def current_reading(changelog_path: Path):
    """The pooled reading from the changelog, via compute_rebalance_diagnostics.py."""
    spec = importlib.util.spec_from_file_location(
        "compute_rebalance_diagnostics", Path(__file__).resolve().parent / "compute_rebalance_diagnostics.py")
    diag = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(diag)
    silo = diag.skill_silo_diagnostic(diag.parse_cycles(changelog_path.read_text(encoding="utf-8")), 3)
    if not silo["total"] or len(silo["window_cycles"]) < 3:
        raise RecordError(f"{changelog_path}: fewer than 3 tagged cycles, no reading")
    return {"window": _window_label(silo["window_cycles"]), "governance": silo["G"] + silo["D"] + silo["P"],
            "total": silo["total"], "pooled_pct": silo["governance_pct"]}


def append_row(text: str, rows, reading, rebalance: str, date: str, source: str) -> str:
    """text with one new History row after the last; RecordError on a repeat."""
    if any(r["rebalance"] == rebalance for r in rows):
        raise RecordError(f"rebalance {rebalance} is already in the record")
    if not DATE_RE.match(date):
        raise RecordError(f"--date {date!r} is not YYYY-MM-DD")
    row = (f"| {rebalance} | {date} | {reading['window']} | {reading['governance']} | "
           f"{reading['total']} | {reading['pooled_pct']} | {source} |")
    lines = text.splitlines()
    start = next(i for i, line in enumerate(lines) if line.strip() == HEADER)
    end = start + 2
    while end < len(lines) and lines[end].strip().startswith("|"):
        end += 1
    lines.insert(end, row)
    return "\n".join(lines) + ("\n" if text.endswith("\n") else "")


def render(report, current=None) -> str:
    out = ["=== STEP 7.1 — Skill-Silo trend (pooled readings, one per rebalance) ==="]
    latest = report["latest"]
    if latest is None:
        out.append("  No readings recorded.")
    else:
        out.append(f"  Latest: {latest['rebalance']} ({latest['date']}) — {latest['pooled_pct']}% pooled "
                   f"({latest['governance']}/{latest['total']}, {latest['window']})"
                   + (" — Skill-Silo Alert (>40%)" if report["skill_silo_alert"] else ""))
        if report["direction"]:
            out.append(f"  Direction: {report['direction']} from {report['prior_pct']}%")
        else:
            out.append("  Direction: n/a (only one reading)")
        out.append(f"  last_skill_silo_rolling_avg: {report['last_skill_silo_rolling_avg']} (pooled % / 100)")
        out.append(f"  Consecutive readings above {CEILING:g}%: {report['consecutive_above_ceiling']} "
                   f"of {report['readings']} recorded")
        out.append(f"  Sustained-failure clause: {report['consecutive_not_improving']} not improving, "
                   f"{report['consecutive_above_limit']} above {LIMIT:g}% (either at {SUSTAINED} triggers it) — "
                   + ("applies: >= 2 build-and-ship U-items" if report["sustained_failure"] else "does not apply"))
    if current is not None:
        out.append(f"  Changelog reading now: {current['pooled_pct']}% pooled "
                   f"({current['governance']}/{current['total']}, {current['window']})")
    return "\n".join(out)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.strip().splitlines()[1])
    parser.add_argument("record", type=Path)
    parser.add_argument("--changelog", type=Path)
    parser.add_argument("--append", metavar="REBALANCE_ID")
    parser.add_argument("--date")
    parser.add_argument("--source", help="Source cell (default: claude/cycles/<rebalance>/run_manifest.md)")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    if args.append and not (args.changelog and args.date):
        print("error: --append needs --changelog and --date", file=sys.stderr)
        return 2
    try:
        text = args.record.read_text(encoding="utf-8")
    except OSError as exc:
        print(f"error: cannot read {args.record}: {exc}", file=sys.stderr)
        return 2
    try:
        rows = parse_record(text)
        current = current_reading(args.changelog) if args.changelog else None
        if args.append:
            source = args.source or f"claude/cycles/{args.append}/run_manifest.md"
            if rows and rows[-1]["window"] == current["window"]:
                print(f"WARN: {args.append} reads the same window ({current['window']}) as "
                      f"{rows[-1]['rebalance']}; no cycle shipped in between, so the consecutive "
                      "count includes the same data twice — say so in STEP 8", file=sys.stderr)
            text = append_row(text, rows, current, args.append, args.date, source)
            rows = parse_record(text)
            args.record.write_text(text, encoding="utf-8")
    except OSError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    except RecordError as exc:
        print(f"error: {args.record}: {exc}", file=sys.stderr)
        return 1
    report = trend(rows)
    if args.json:
        print(json.dumps({"step_7_1_skill_silo_trend": report, "changelog_reading": current}, indent=2))
    else:
        print(render(report, current))
    return 0


if __name__ == "__main__":
    sys.exit(main())
