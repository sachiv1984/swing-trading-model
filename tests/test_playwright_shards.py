"""
scripts/playwright_shards.py (ST-62, EPIC-06, v9.21, BLG-QA-241): every spec
file runs on exactly one shard, and shards are balanced by measured duration.
"""
import importlib.util
import json
from pathlib import Path

import pytest

_PATH = Path(__file__).parent.parent / "scripts" / "playwright_shards.py"
_spec = importlib.util.spec_from_file_location("playwright_shards", _PATH)
ps = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ps)

LOG = "\n".join([
    "2026-12-29T09:49:13.3Z   ✓  1 [chromium] › tests/e2e/a.spec.js:12:3 › A › first (light) (1.5s)",
    "2026-12-29T09:49:14.3Z   ✘  2 [chromium] › tests/e2e/b.spec.js:5:1 › second (500ms)",
    "2026-12-29T09:49:15.3Z   ✓  3 [chromium] › tests/e2e/b.spec.js:5:1 › second (retry #1) (700ms)",
    "2026-12-29T09:49:17.8Z   1 flaky",
    "2026-12-29T09:49:17.8Z     [chromium] › tests/e2e/b.spec.js:5:1 › second ────",
    "2026-12-29T09:49:17.9Z   1 passed (4.4m)",
])


@pytest.mark.parametrize("total", [1, 3, 8])
def test_every_real_spec_is_on_exactly_one_shard(total):
    files = ps.spec_files()
    durations = json.loads(ps.DURATIONS_PATH.read_text())
    assigned = [f for shard in ps.assign(files, durations, total) for f in shard]
    assert sorted(assigned) == files
    assert len(files) > 100


def test_a_spec_with_no_recorded_duration_still_runs():
    shards = ps.assign(["new.spec.js", "old.spec.js"], {"old.spec.js": 5.0}, 2)
    assert sorted(f for s in shards for f in s) == ["new.spec.js", "old.spec.js"]


def test_real_durations_balance_within_five_percent():
    durations = json.loads(ps.DURATIONS_PATH.read_text())
    loads = [sum(durations[f] for f in shard) for shard in ps.assign(list(durations), durations, 8)]
    assert max(loads) <= 1.05 * sum(loads) / 8


def test_parse_log_reads_phase_files_retries_and_flaky_tests():
    parsed = ps.parse_log(LOG)
    assert parsed["phase"] == pytest.approx(264)
    assert parsed["files"] == {"a.spec.js": 1.5, "b.spec.js": pytest.approx(1.2)}
    assert parsed["tests"] == 2  # a retry is not another test
    assert parsed["flaky"] == ["[chromium] › tests/e2e/b.spec.js:5:1 › second ────"]


def test_no_spec_file_is_left_out():
    # The pixel baselines run in the blocking shards: the chromium project's own
    # testIgnore replaces the top-level one. BLG-QA-296 decides whether they stay.
    on_disk = {p.relative_to(ps.E2E_DIR).as_posix() for p in ps.E2E_DIR.rglob("*.spec.js")}
    assert set(ps.spec_files()) == on_disk
    assert "visual-regression-baselines.spec.js" in on_disk
