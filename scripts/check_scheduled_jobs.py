#!/usr/bin/env python3
"""
Find scheduled GitHub workflows that failed, did not run, or were changed and
never tried. Read-only. Run daily by .github/workflows/workforce-watch.yml.

For every workflow with a `schedule:` trigger:
  - failing:  its last finished run on main did not succeed;
  - missed:   no run since its last cron slot, allowing GRACE_HOURS because GitHub
              starts scheduled runs hours late;
  - off:      GitHub has disabled it;
  - untried:  its file, or a script it calls, changed over a day ago and it has not
              run since.
For every workflow with a `workflow_run:` trigger: the workflow it waits for exists.
(Renaming "Deploy to GitHub Pages" silently stopped the after-deploy stop check.)

It cannot see its own absence: if this job stops, only GitHub's own emails tell.

Usage: python3 scripts/check_scheduled_jobs.py    (needs `gh` signed in, and full git history)
Exit 0 = nothing found; 1 = problems, one per line; 2 = GitHub could not be read.
"""
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
FOLDER = ".github/workflows"
GRACE_HOURS = 12
UNTRIED_HOURS = 24


def load(folder=ROOT / FOLDER):
    """{file name: (workflow, text)}; YAML reads a bare `on` as True."""
    out = {}
    for path in sorted(Path(folder).glob("*.yml")):
        text = path.read_text(encoding="utf-8")
        data = yaml.safe_load(text)
        data["on"] = data.get("on") or data.get(True) or {}
        out[path.name] = (data, text)
    return out


def dead_triggers(workflows):
    """[(file, name it waits for)] where no workflow has that name."""
    names = {data.get("name") for data, _ in workflows.values()}
    return [(file, wanted) for file, (data, _) in workflows.items() if isinstance(data["on"], dict)
            for wanted in (data["on"].get("workflow_run") or {}).get("workflows", []) if wanted not in names]


def _field(spec, low, high):
    values = set()
    for part in spec.split(","):
        part, _, step = part.partition("/")
        if part == "*":
            first, last = low, high
        elif "-" in part:
            first, last = map(int, part.split("-"))
        else:
            first = int(part)
            last = high if step else first
        values |= set(range(first, last + 1, int(step or 1)))
    return values


def last_slot(cron, before):
    """The latest time at or before `before` that the cron expression names, within 400 days, or None."""
    minute, hour, dom, month, dow = cron.split()
    minutes, hours = sorted(_field(minute, 0, 59), reverse=True), sorted(_field(hour, 0, 23), reverse=True)
    doms, months = _field(dom, 1, 31), _field(month, 1, 12)
    dows = {d % 7 for d in _field(dow, 0, 7)}
    for back in range(400):
        day = (before - timedelta(days=back)).replace(hour=0, minute=0, second=0, microsecond=0)
        in_dom, in_dow = day.day in doms, (day.weekday() + 1) % 7 in dows
        # Cron: when both day fields are restricted, either one matching is enough.
        matches = (in_dom or in_dow) if dom != "*" and dow != "*" else (in_dom and in_dow)
        if day.month not in months or not matches:
            continue
        for h in hours:
            for m in minutes:
                slot = day.replace(hour=h, minute=m)
                if slot <= before:
                    return slot
    return None


def _time(text):
    return datetime.fromisoformat(text.replace("Z", "+00:00"))


def judge(crons, info, runs, changed, now):
    """Problems of one scheduled workflow, as plain sentences.
    info: GitHub's record of the workflow; runs: its runs on main, newest first; changed: last change, or None."""
    if info.get("state") != "active":
        return [f"is switched off on GitHub ({info.get('state')})"]
    out = []
    finished = [r for r in runs if r["status"] == "completed" and r["conclusion"] not in ("skipped", "cancelled")]
    if finished and finished[0]["conclusion"] != "success":
        good = next((r["created_at"][:10] for r in finished if r["conclusion"] == "success"), "none in its recent runs")
        out.append(f"failed on its last run, {finished[0]['created_at'][:16]}Z (last success: {good}) {finished[0]['html_url']}")
    newest = _time(runs[0]["created_at"]) if runs else None
    slots = [s for c in crons if (s := last_slot(c, now - timedelta(hours=GRACE_HOURS)))]
    since = max([_time(info["created_at"]), *([changed] if changed else [])])  # a new or re-timed job had no earlier slot
    if slots and max(slots) > since and (newest is None or newest < max(slots)):
        out.append(f"has not run since its slot of {max(slots):%Y-%m-%d %H:%M}Z")
    if changed and now - changed > timedelta(hours=UNTRIED_HOURS) and (newest is None or newest < changed):
        out.append(f"was changed on {changed:%Y-%m-%d} and has not run since; start it once by hand to prove it works")
    return out


def _gh(path):
    result = subprocess.run(["gh", "api", path], capture_output=True, text=True, timeout=60)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip()[:200] or "gh api failed")
    return json.loads(result.stdout)


def _last_change(paths):
    out = subprocess.run(["git", "log", "-1", "--first-parent", "-m", "--format=%cI", "HEAD", "--", *paths],
                         cwd=ROOT, capture_output=True, text=True, timeout=60).stdout.strip()
    return datetime.fromisoformat(out).astimezone(timezone.utc) if out else None


def _check(file, workflow, infos, now):
    data, text = workflow
    crons = [s["cron"] for s in (data["on"].get("schedule") or [])] if isinstance(data["on"], dict) else []
    if not crons or file not in infos:  # not scheduled, or not on main yet
        return []
    runs = _gh(f"repos/{{owner}}/{{repo}}/actions/workflows/{file}/runs?branch=main&per_page=20")["workflow_runs"]
    scripts = [s for s in sorted(set(re.findall(r"\bscripts/[\w/.-]+\.(?:py|sh|js|mjs)\b", text))) if (ROOT / s).exists()]
    changed = _last_change([f"{FOLDER}/{file}", *scripts])
    return [f"{file} {p}" for p in judge(crons, infos[file], runs, changed, now)]


def main():
    now = datetime.now(timezone.utc)
    workflows = load()
    found = [f"{file} waits for a workflow named \"{name}\", which does not exist" for file, name in dead_triggers(workflows)]
    try:
        infos = {Path(w["path"]).name: w for w in
                 _gh("repos/{owner}/{repo}/actions/workflows?per_page=100")["workflows"]}
        with ThreadPoolExecutor(max_workers=8) as pool:
            found += [line for lines in pool.map(lambda item: _check(*item, infos, now), workflows.items()) for line in lines]
    except (RuntimeError, KeyError, ValueError, subprocess.TimeoutExpired) as exc:
        print(f"GitHub could not be read: {exc}", file=sys.stderr)
        return 2
    print("\n".join(f"- {line}" for line in found) or "All scheduled workflows ran and succeeded.")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
