#!/usr/bin/env python3
"""
Split the backend test suite into parallel parts (ST-58, EPIC-04, v9.22, BLG-OPS-250).

CI Pytest Phase B runs the whole suite as several jobs, each with its own
Postgres. This script gives every test file to exactly one part, balanced by the
durations in tests/part-durations.json (longest file first, the same method as
scripts/playwright_shards.py).

    python3 scripts/pytest_parts.py files 2/3
        Print part 2's test files (used by .github/workflows/ci-tests.yml).

    python3 scripts/pytest_parts.py measure RUN_ID [RUN_ID ...] [--write]
        Read finished ci-tests.yml runs through `gh` and print each part's tests
        and test time. --write also refreshes tests/part-durations.json.

A file missing from part-durations.json gets the median duration, so a new test
file always runs. Refresh the file when the slowest part drifts past 20% of the
mean.
"""
import argparse
import json
import re
import statistics
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from playwright_shards import assign  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = REPO_ROOT / "tests"
DURATIONS_PATH = TESTS_DIR / "part-durations.json"


def test_files(tests_dir: Path = TESTS_DIR) -> list[str]:
    """What `pytest tests/` collects: test_*.py and *_test.py, at any depth."""
    found = {p for pattern in ("test_*.py", "*_test.py") for p in tests_dir.rglob(pattern)}
    return sorted(p.relative_to(tests_dir).as_posix() for p in found)


def parse_log(text: str) -> dict:
    """Tests run and seconds per test file in one job's timestamped `pytest -v`
    log. A test's time is the gap since the previous result line, so it includes
    its fixtures; the first gap starts at the `collected N items` line."""
    files, tests, previous = {}, 0, None
    for line in text.splitlines():
        stamp, _, rest = line.partition("Z ")
        try:
            now = datetime.fromisoformat(stamp[:26])
        except ValueError:
            continue
        if re.search(r"collected \d+ items", rest):
            previous = now
        elif previous and (m := re.match(r"tests/(\S+?\.py)::.* (?:PASSED|FAILED|SKIPPED|XFAIL|XPASS|ERROR)\b", rest)):
            files[m[1]] = files.get(m[1], 0.0) + (now - previous).total_seconds()
            tests, previous = tests + 1, now
    return {"files": files, "tests": tests}


def _gh(*args: str) -> str:
    return subprocess.run(["gh", *args], capture_output=True, text=True, check=True, cwd=REPO_ROOT).stdout


def measure(run_id: str) -> dict[str, dict]:
    jobs = {j["name"]: j["databaseId"] for j in json.loads(_gh("run", "view", run_id, "--json", "jobs"))["jobs"]}
    parts = {n: i for n, i in jobs.items() if "Phase B part" in n} or {n: i for n, i in jobs.items() if "Phase B" in n}
    if not parts:
        sys.exit(f"ERROR: run {run_id} has no Pytest Phase B job.")
    with ThreadPoolExecutor(4) as pool:
        logs = pool.map(lambda job: _gh("api", f"repos/{{owner}}/{{repo}}/actions/jobs/{job}/logs"), parts.values())
        return dict(sorted(zip(parts, map(parse_log, logs))))


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Split the backend test suite into parallel parts")
    sub = parser.add_subparsers(dest="command", required=True)
    files = sub.add_parser("files")
    files.add_argument("part", help="current/total, for example 2/3")
    timing = sub.add_parser("measure")
    timing.add_argument("run_id", nargs="+")
    timing.add_argument("--write", action="store_true")
    args = parser.parse_args(argv)

    if args.command == "files":
        current, total = map(int, args.part.split("/"))
        if not 1 <= current <= total:
            parser.error("part must be between 1 and total")
        durations = json.loads(DURATIONS_PATH.read_text(encoding="utf-8"))
        print("\n".join(f"tests/{f}" for f in assign(test_files(), durations, total)[current - 1]))
        return 0

    seen: dict[str, list[float]] = {}
    with ThreadPoolExecutor(4) as pool:
        measured = list(pool.map(measure, args.run_id))
    for run_id, parts in zip(args.run_id, measured):
        print(f"run {run_id}: {sum(p['tests'] for p in parts.values())} tests; "
              + "; ".join(f"{n}: {p['tests']} tests, {sum(p['files'].values()):.0f}s" for n, p in parts.items()))
        for part in parts.values():
            for name, seconds in part["files"].items():
                seen.setdefault(name, []).append(seconds)
    if args.write:
        known = set(test_files())
        data = {f: round(statistics.mean(v), 2) for f, v in sorted(seen.items()) if f in known}
        DURATIONS_PATH.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
        print(f"wrote {len(data)} files to {DURATIONS_PATH.relative_to(REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
