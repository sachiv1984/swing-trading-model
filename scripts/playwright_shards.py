#!/usr/bin/env python3
"""
Playwright shard balancing and timing (ST-62, EPIC-06, v9.21, BLG-QA-241).

Playwright's own --shard splits the suite by test count in file-name order, so
the slow accessibility specs all landed on shard 1 (264s against a 174s mean,
run 52493666985). This script assigns whole spec files to shards by measured
duration instead: longest file first, each to the shard with the least time.

    python3 scripts/playwright_shards.py files 3/8
        Print shard 3's spec files (used by .github/workflows/playwright.yml).

    python3 scripts/playwright_shards.py measure RUN_ID [RUN_ID ...] [--write]
        Read the shard job logs of finished runs through `gh`. Print each
        shard's test phase, the slowest-to-mean ratio and any flaky test.
        --write also refreshes tests/e2e/shard-durations.json from those runs.

A spec missing from shard-durations.json gets the median file duration, so a
new spec always runs; refresh the file when the slowest shard drifts past 20%
of the mean.
"""
import argparse
import json
import re
import statistics
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
E2E_DIR = REPO_ROOT / "tests" / "e2e"
DURATIONS_PATH = E2E_DIR / "shard-durations.json"
# Not in the default Playwright run (playwright.config.js testIgnore).
EXCLUDED = {"visual-regression-baselines.spec.js"}
UNITS = {"ms": 0.001, "s": 1, "m": 60}


def spec_files(e2e_dir: Path = E2E_DIR) -> list[str]:
    return sorted(p.relative_to(e2e_dir).as_posix() for p in e2e_dir.rglob("*.spec.js") if p.name not in EXCLUDED)


def assign(files: list[str], durations: dict[str, float], total: int) -> list[list[str]]:
    """Every file on exactly one of `total` shards, balanced by duration."""
    default = statistics.median(durations.values()) if durations else 1.0
    shards: list[list[str]] = [[] for _ in range(total)]
    loads = [0.0] * total
    for name in sorted(files, key=lambda f: (-durations.get(f, default), f)):
        i = loads.index(min(loads))
        shards[i].append(name)
        loads[i] += durations.get(name, default)
    return [sorted(s) for s in shards]


def parse_log(text: str) -> dict:
    """Test phase seconds, seconds per spec file, tests run and flaky tests in
    one shard job's list-reporter output."""
    out = {"phase": 0.0, "files": {}, "tests": 0, "flaky": []}
    in_flaky = False
    for raw in text.splitlines():
        line = re.sub(r"\x1b\[[0-9;]*m", "", raw)
        line = re.sub(r"^\S+Z ", "", line)
        test = re.search(r"[✓✘]\s+\d+ \[[\w-]+\] › tests/e2e/(\S+?\.spec\.js):.*?(?:\(([\d.]+)(ms|s|m)\))?$", line)
        if test:
            in_flaky = False
            seconds = float(test[2]) * UNITS[test[3]] if test[2] else 0.0
            out["files"][test[1]] = out["files"].get(test[1], 0.0) + seconds
            out["tests"] += "(retry #" not in line
        elif re.match(r"\s*\d+ flaky\s*$", line):
            in_flaky = True
        elif in_flaky and re.match(r"\s+\[[\w-]+\] › ", line):
            out["flaky"].append(line.strip())
        elif done := re.match(r"\s*\d+ passed \(([\d.]+)(ms|s|m)\)", line):
            in_flaky = False
            out["phase"] = float(done[1]) * UNITS[done[2]]
    return out


def _gh(*args: str) -> str:
    return subprocess.run(["gh", *args], capture_output=True, text=True, check=True, cwd=REPO_ROOT).stdout


def measure(run_id: str) -> dict[int, dict]:
    jobs = json.loads(_gh("run", "view", run_id, "--json", "jobs"))["jobs"]
    shards = {int(m[1]): j["databaseId"] for j in jobs
              if (m := re.search(r"E2E Acceptance Tests \((\d+)/\d+\)", j["name"]))}
    if not shards:
        sys.exit(f"ERROR: run {run_id} has no Playwright E2E shard jobs.")
    with ThreadPoolExecutor(8) as pool:
        logs = pool.map(lambda job: _gh("api", f"repos/{{owner}}/{{repo}}/actions/jobs/{job}/logs"), shards.values())
        return dict(sorted(zip(shards, map(parse_log, logs))))


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Playwright shard balancing and timing")
    sub = parser.add_subparsers(dest="command", required=True)
    files = sub.add_parser("files")
    files.add_argument("shard", help="current/total, for example 3/8")
    timing = sub.add_parser("measure")
    timing.add_argument("run_id", nargs="+")
    timing.add_argument("--write", action="store_true")
    args = parser.parse_args(argv)

    if args.command == "files":
        current, total = map(int, args.shard.split("/"))
        if not 1 <= current <= total:
            parser.error("shard must be between 1 and total")
        durations = json.loads(DURATIONS_PATH.read_text(encoding="utf-8"))
        print("\n".join(f"tests/e2e/{f}" for f in assign(spec_files(), durations, total)[current - 1]))
        return 0

    seen: dict[str, list[float]] = {}
    for run_id in args.run_id:
        shards = measure(run_id)
        phases = [s["phase"] for s in shards.values()]
        mean = statistics.mean(phases)
        print(f"run {run_id}: {sum(s['tests'] for s in shards.values())} tests; test phase per shard "
              + ", ".join(f"{i}={s['phase']:.0f}s" for i, s in shards.items())
              + f"; mean {mean:.0f}s, slowest {max(phases):.0f}s ({max(phases) / mean - 1:+.0%})")
        for i, s in shards.items():
            for name in s["flaky"]:
                print(f"  flaky (shard {i}): {name}")
            for name, seconds in s["files"].items():
                seen.setdefault(name, []).append(seconds)
    if args.write:
        known = set(spec_files())
        data = {f: round(statistics.mean(v), 1) for f, v in sorted(seen.items()) if f in known}
        DURATIONS_PATH.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
        print(f"wrote {len(data)} files to {DURATIONS_PATH.relative_to(REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
