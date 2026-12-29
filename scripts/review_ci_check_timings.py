#!/usr/bin/env python3
"""
Compare every pull-request workflow's run time with its limit and with the
previous release (ST-65, EPIC-04, v9.22, BLG-GOV-447). Read-only.

post_ship_closure.md STEP 12.9 runs this at every closure and copies the table
into closure_record.md. The limits are the "Limits for every pull-request
workflow" table in docs/ops/ci_pipeline_baseline.md §8.2.

    python3 scripts/review_ci_check_timings.py --since 2026-12-29 --previous-since 2026-12-22

--since is the date the release's cycle started, --previous-since the date the
one before it started. A run's time is from its start to its last update.

Sustained overrun: at least 3 of the workflow's last 10 successful pull-request
runs since --since are over its limit. One slow run is not reported as one. Runs
that had nothing to test are short, so "3 in a row" would hide an overrun.

Exit 0: every workflow was read and none has a sustained overrun. A workflow with
        fewer than 3 successful runs is listed as not judged.
Exit 1: every workflow was read and at least one has a sustained overrun.
Exit 2: a workflow could not be read, or has no limit. This is not a pass.
"""
import argparse
import json
import re
import statistics
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
WORKFLOWS = ROOT / ".github" / "workflows"
BASELINE = ROOT / "docs" / "ops" / "ci_pipeline_baseline.md"
RECENT = 10
SUSTAINED = 3


def pull_request_workflows(folder: Path = WORKFLOWS) -> list[str]:
    found = []
    for path in sorted(folder.glob("*.yml")):
        workflow = yaml.safe_load(path.read_text(encoding="utf-8"))
        if "pull_request" in (workflow.get(True) or workflow.get("on") or {}):  # YAML reads a bare `on` as True
            found.append(path.name)
    return found


def read_limits(text: str) -> dict[str, int]:
    """{workflow file: limit in seconds} from the §8.2 table."""
    return {name: int(limit) for name, limit in re.findall(r"^\| `([\w-]+\.yml)` \| (\d+) \|", text, re.M)}


def sustained(seconds: list[float], limit: int) -> bool:
    return sum(s > limit for s in seconds[:RECENT]) >= SUSTAINED


def _gh(path: str) -> dict:
    result = subprocess.run(["gh", "api", path], capture_output=True, text=True, timeout=60)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip()[:200] or "gh api failed")
    return json.loads(result.stdout)


def _seconds(run: dict) -> float:
    start, end = (datetime.fromisoformat(run[k].replace("Z", "+00:00")) for k in ("run_started_at", "updated_at"))
    return (end - start).total_seconds()


def read_workflow(name: str, since: str, previous_since: str, fetch=_gh) -> dict:
    """Times newest first, and the number of failed runs, or {"error": ...}."""
    before_since = date.fromisoformat(since) - timedelta(days=1)  # a run on the boundary day is this release's
    base = f"repos/{{owner}}/{{repo}}/actions/workflows/{name}/runs?event=pull_request"
    try:
        now = fetch(f"{base}&status=success&created=%3E%3D{since}&per_page={RECENT}")["workflow_runs"]
        before = fetch(f"{base}&status=success&created={previous_since}..{before_since}&per_page=100")["workflow_runs"]
        failed = fetch(f"{base}&status=failure&created=%3E%3D{since}&per_page=1")["total_count"]
        return {"now": [_seconds(r) for r in now], "before": [_seconds(r) for r in before], "failed": failed}
    except Exception as exc:
        return {"error": str(exc) or type(exc).__name__}


def review(names: list[str], limits: dict[str, int], timings: dict[str, dict]) -> tuple[str, int]:
    """(Markdown table and findings, exit code). Pure."""
    def median(values):
        return f"{statistics.median(values):.0f}s" if values else "no runs"

    rows, unread, over, thin = [], [], [], []
    for name in names:
        limit, t = limits.get(name), timings.get(name, {"error": "not read"})
        if limit is None:
            unread.append(f"{name}: no limit in ci_pipeline_baseline.md §8.2")
        if "error" in t:
            unread.append(f"{name}: {t['error']}")
            rows.append(f"| `{name}` | {limit or 'none'} | not read | | | | **Not read** | |")
            continue
        recent = t["now"][:RECENT]
        slow = sum(s > limit for s in recent) if limit else 0
        if limit is None:
            result = "**No limit**"
        elif sustained(recent, limit):
            result = "**Sustained overrun**"
            over.append(f"{name}: {slow} of {len(recent)} runs over {limit}s")
        elif len(recent) < SUSTAINED:
            result = "Too few runs to judge"
            thin.append(f"{name}: {len(recent)} successful, {t['failed']} failed")
        else:
            result = "Within limit"
        rows.append(f"| `{name}` | {limit or 'none'} | {median(recent)} | {slow} of {len(recent)} | "
                    f"{median(t['before'])} | {t['failed']} | {result} | |")
    lines = ["| Workflow | Limit (s) | Median now | Over limit | Median, previous release | Failed runs "
             "| Timing | Caught / repeated by / decision |",
             "|---|---:|---:|---:|---:|---:|---|---|", *rows, ""]
    if unread:
        lines += ["**NOT A PASS: some timings could not be judged.**", *(f"- {u}" for u in unread), ""]
    if over:
        lines += ["**Sustained overruns, one backlog item each:**", *(f"- {o}" for o in over), ""]
    if thin:
        lines += [f"**Not judged, fewer than {SUSTAINED} successful runs:**", *(f"- {t}" for t in thin), ""]
    if not unread and not over:
        lines.append(f"Every workflow was read; no sustained overrun in the {len(names) - len(thin)} that could be judged.")
    return "\n".join(lines), 2 if unread else 1 if over else 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Compare pull-request workflow times with their limits")
    parser.add_argument("--since", required=True, help="YYYY-MM-DD, start of this release's cycle")
    parser.add_argument("--previous-since", required=True, help="YYYY-MM-DD, start of the previous one")
    args = parser.parse_args(argv)
    names = pull_request_workflows()
    with ThreadPoolExecutor(8) as pool:
        timings = dict(zip(names, pool.map(lambda n: read_workflow(n, args.since, args.previous_since), names)))
    text, code = review(names, read_limits(BASELINE.read_text(encoding="utf-8")), timings)
    print(text)
    return code


if __name__ == "__main__":
    sys.exit(main())
