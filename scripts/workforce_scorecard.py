#!/usr/bin/env python3
"""
How the AI workforce is doing, worked out from records that already exist. There
is no scorecard document to keep up to date: run this to see it.

Runs by itself in two places: the SessionStart hook prints any missed target, and
.github/workflows/workforce-watch.yml keeps one GitHub issue open while a target is
missed and closes it when none is.

Sources: review records (written by a hook), QA evidence logs, `**Found:**` lines in
the backlog, delegation logs, sprint backlogs, role charters and replay results.
Cycles from FIRST_CYCLE on are judged; earlier ones had no review records.

Usage: python3 scripts/workforce_scorecard.py [--missed]    (--missed: only missed targets, nothing if none)
Exit 0 always, so that reading it never blocks work.
"""
import json
import re
import statistics
import sys
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from agent_replay import RESULTS, SCENARIOS, agent_version, score  # noqa: E402
from check_charter_references import check as charter_problems  # noqa: E402
from check_defect_limits import close_problems  # noqa: E402
from check_found_field import FOUND  # noqa: E402
from check_independent_signoff import HUMAN, signers  # noqa: E402
from check_p1p2_acceptance import items  # noqa: E402
from check_sprint_backlog_owners import merged_roles  # noqa: E402
from review_records import CHANGES, REVIEWERS  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
FIRST_CYCLE = "2026-12-31__release-v9.23"
QUIET_ROLE_DAYS = 183


def _json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def cycle_figures(folder):
    """Figures of one cycle folder."""
    records = [r for r in map(_json, sorted((folder / "reviews").glob("*.json"))) if r.get("agent") in REVIEWERS]
    verified = {r["subject"] for r in records if r["agent"] == "quality-verifier"}
    signed = independent = 0
    for log in sorted(folder.glob("qa_evidence_EPIC-*.md")):
        who = signers(log.read_text(encoding="utf-8"))
        if who:
            signed += 1
            epic = re.search(r"EPIC-\d+", log.name)[0]
            independent += epic in verified or all(HUMAN.match(s) for s in who)
    delegations = folder / "delegation_log.md"
    text = delegations.read_text(encoding="utf-8") if delegations.exists() else ""
    entries = re.split(r"^## (?=DEL-)", text, flags=re.MULTILINE)[1:]
    return {"signed": signed, "independent": independent, "records": records, "delegations": len(entries),
            "rulings": sum("delegated_decision" in e for e in entries)}


def escaped(backlogs):
    """{release: count} of P0-P2 items whose Found line says after merge."""
    out = Counter()
    for blg_items in map(items, backlogs):
        for body in blg_items.values():
            found = FOUND.search(body)
            if found and found[1].lower().startswith("after merge"):
                out[found[1].split(",", 1)[1].strip()] += 1
    return out


def quiet_roles(root, today):
    """Charter roles that own no story in any sprint backlog of the last six months."""
    owners, first = "", None
    for path in sorted((root / "claude/cycles").glob("*/sprint_backlog.md")):
        started = path.parent.name[:10]
        if re.fullmatch(r"\d{4}-\d\d-\d\d", started) and date.fromisoformat(started) >= today - timedelta(days=QUIET_ROLE_DAYS):
            owners += "\n".join(l for l in path.read_text(encoding="utf-8").splitlines() if "Owner" in l or l.startswith("|"))
            first = first or started
    roles = [m[1].strip() for p in sorted((root / "claude/agents").glob("[a-z]*.md"))
             if (m := re.search(r"^\*\*Role:\*\*\s*(.+?)[\s\\]*$", p.read_text(encoding="utf-8"), re.MULTILINE))]
    for old, new in merged_roles(root / "claude/agents").items():
        owners = owners.replace(old, new)
    return [r for r in roles if r not in owners] if first else []


def replay_status(root):
    """(lines for the table, agents whose definition has not been tested since it changed or that fail)."""
    scenarios = _json(root / SCENARIOS).get("scenarios", [])
    results = [r for r in map(_json, sorted((root / RESULTS).glob("*.json"))) if r]
    lines, due = [], []
    for agent in sorted({s["agent"] for s in scenarios}):
        version = agent_version(agent, root)
        passed, run, wanted = 0, 0, [s for s in scenarios if s["agent"] == agent]
        for s in wanted:
            mine = [r for r in results if r["subject"] == f"REPLAY-{s['id']}" and r.get("agent_version") == version]
            if mine:
                run += 1
                passed += score(s, max(mine, key=lambda r: r.get("finished") or ""))[0]
        lines.append(f"| {agent} | {passed} of {run} run | {len(wanted)} |")
        if run < len(wanted):
            due.append(f"{agent}: {len(wanted) - run} of {len(wanted)} replay tests not run since its definition changed "
                       "(scripts/agent_replay.py)")
        elif passed < run:
            due.append(f"{agent}: failed {run - passed} of {run} replay tests")
    return lines, due


def build(root=ROOT, today=None):
    """(markdown report, [missed targets])."""
    today = today or date.today()
    cycles = {p.name: cycle_figures(p) for p in sorted((root / "claude/cycles").glob("*__release-*")) if p.name >= FIRST_CYCLE}
    missed, out = [], ["# Workforce scorecard", "", "## By release", "",
                       "| Release | Independent QA sign-offs | Delegations to the user (not rulings) |", "|---|---|---|"]
    for name, f in cycles.items():
        out.append(f"| {name.split('release-')[-1]} | {f['independent']} of {f['signed']} | {f['delegations'] - f['rulings']} |")
        if f["independent"] < f["signed"]:
            missed.append(f"{name}: {f['signed'] - f['independent']} QA sign-off(s) with no separate reviewer behind them")

    by_agent = defaultdict(list)
    for f in cycles.values():
        for r in f["records"]:
            by_agent[r["agent"]].append(r)
    out += ["", "## Reviewers", "", "| Agent | Reviews | Asked for changes | Findings | Median time | Median tokens written | Models |",
            "|---|---|---|---|---|---|---|"]
    for agent in REVIEWERS:
        rs = by_agent[agent]
        if rs:
            out.append(f"| {agent} | {len(rs)} | {sum(r['verdict'] == CHANGES for r in rs)} | {sum(len(r['findings']) for r in rs)} | "
                       f"{statistics.median(r.get('seconds') or 0 for r in rs) / 60:.0f} min | "
                       f"{statistics.median(r.get('tokens_out') or 0 for r in rs):.0f} | "
                       f"{', '.join(sorted({r.get('model') or '?' for r in rs}))} |")
    verifier = by_agent["quality-verifier"]
    if len(verifier) >= 20 and not any(r["verdict"] == CHANGES for r in verifier):
        missed.append(f"quality-verifier has not asked for a change in {len(verifier)} reviews; check that it still finds faults")

    escapes = escaped((root / p).read_text(encoding="utf-8") for p in
                      ("claude/backlog/backlog.md", "claude/backlog/backlog_archive.md") if (root / p).exists())
    out += ["", "## P0-P2 defects found after merge, by the release that shipped them", ""]
    out += [f"- {release}: {count}" for release, count in sorted(escapes.items())] or ["None recorded yet (counted from `**Found:**` lines)."]

    release = re.search(r"__release-(v[\d.]+)", _json(root / ".claude_current_state.json").get("active_cycle") or "")
    backlog = root / "claude/backlog/backlog.md"
    broken_limits = close_problems(items(backlog.read_text(encoding="utf-8")), release[1]) if release and backlog.exists() else []
    out += ["", "## Would block this release from closing now", ""] + ([f"- {p}" for p in broken_limits] or ["Nothing."])
    missed += broken_limits

    lines, due = replay_status(root)
    missed += due
    out += ["", "## Replay of past faults, on each agent's current definition", "", "| Agent | Passed | Tests |", "|---|---|---|", *lines]
    broken = charter_problems(root)
    if broken:
        missed.append(f"{len(broken)} broken reference(s) in role charters (scripts/check_charter_references.py)")
    quiet = quiet_roles(root, today)
    out += ["", "## Roles that owned no story in six months", "", ", ".join(quiet) or "None.",
            "", "## Missed targets", ""] + ([f"- {m}" for m in missed] or ["None."])
    return "\n".join(out) + "\n", missed


if __name__ == "__main__":
    report, misses = build()
    print("\n".join(f"- {m}" for m in misses) if "--missed" in sys.argv else report, end="\n" if "--missed" in sys.argv and misses else "")
