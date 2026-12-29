"""
ST-58 (EPIC-04, v9.22, BLG-OPS-250): the backend suite's parts. Every collected
file runs in exactly one part, and the parts are balanced (scripts/pytest_parts.py).
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import pytest_parts as parts  # noqa: E402


def _part(n, total=3):
    out = subprocess.run([sys.executable, str(ROOT / "scripts/pytest_parts.py"), "files", f"{n}/{total}"],
                         capture_output=True, text=True, check=True, cwd=ROOT)
    return out.stdout.split()


def test_every_test_file_is_in_exactly_one_part():
    everything = [f for n in (1, 2, 3) for f in _part(n)]
    on_disk = {p.relative_to(ROOT).as_posix() for pattern in ("test_*.py", "*_test.py")
               for p in (ROOT / "tests").rglob(pattern)}
    assert len(everything) == len(set(everything))
    assert set(everything) == on_disk


def test_the_parts_are_balanced():
    durations = json.loads(parts.DURATIONS_PATH.read_text())
    totals = [sum(durations.get(f.removeprefix("tests/"), 0) for f in _part(n)) for n in (1, 2, 3)]
    assert max(totals) <= 1.2 * sum(totals) / 3


def test_a_file_with_no_recorded_time_still_runs():
    assigned = parts.assign(["a.py", "b.py", "new.py"], {"a.py": 5.0, "b.py": 1.0}, 2)
    assert sorted(f for part in assigned for f in part) == ["a.py", "b.py", "new.py"]


def test_the_workflow_runs_as_many_parts_as_it_asks_for():
    job = (ROOT / ".github/workflows/ci-tests.yml").read_text()
    assert "part: [1, 2, 3]" in job and "files ${{ matrix.part }}/3" in job


def test_a_job_log_gives_seconds_per_file():
    log = "\n".join([
        "2026-12-29T10:00:00.0000000Z collected 3 items",
        "2026-12-29T10:00:02.0000000Z tests/test_a.py::test_one PASSED   [ 33%]",
        "2026-12-29T10:00:02.5000000Z tests/test_a.py::test_two[x y] SKIPPED (why) [ 66%]",
        "2026-12-29T10:00:05.5000000Z tests/sub/test_b.py::T::test_three FAILED [100%]",
        "no timestamp",
    ])
    assert parts.parse_log(log) == {"files": {"test_a.py": 2.5, "sub/test_b.py": 3.0}, "tests": 3}
