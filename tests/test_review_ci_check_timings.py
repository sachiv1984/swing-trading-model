"""
ST-65 (EPIC-04, v9.22, BLG-GOV-447): the closure review of CI check times. A
sustained overrun is named, one slow run is not, and unread timings never pass.
"""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import review_ci_check_timings as review  # noqa: E402


def timings(now, before=(50,), failed=0):
    return {"now": list(now), "before": list(before), "failed": failed}


def test_a_sustained_overrun_is_named():
    text, code = review.review(["a.yml"], {"a.yml": 100}, {"a.yml": timings([120, 30, 130, 110])})
    assert code == 1
    assert "Sustained overrun" in text and "a.yml: 3 of 4 runs over 100s" in text


def test_one_slow_run_is_not_sustained():
    text, code = review.review(["a.yml"], {"a.yml": 100}, {"a.yml": timings([900, 50, 50, 50])})
    assert code == 0
    assert "Within limit" in text and "1 of 4" in text


def test_only_the_last_ten_runs_count():
    assert review.sustained([50] * 10 + [500] * 5, 100) is False


@pytest.mark.parametrize("limits,times", [
    ({"a.yml": 100}, {"a.yml": {"error": "HTTP 500"}}),
    ({"a.yml": 100}, {}),
    ({}, {"a.yml": timings([10, 10, 10])}),
])
def test_unread_timings_or_a_missing_limit_are_never_a_pass(limits, times):
    text, code = review.review(["a.yml"], limits, times)
    assert code == 2
    assert "NOT A PASS" in text


def test_a_workflow_with_too_few_runs_says_so():
    text, code = review.review(["a.yml"], {"a.yml": 100}, {"a.yml": timings([], failed=9)})
    assert code == 0
    assert "Too few runs to judge" in text and "no runs" in text
    assert "a.yml: 0 successful, 9 failed" in text  # the summary must not read as a pass
    assert "in the 0 that could be judged" in text


def test_a_workflow_is_read_from_the_api():
    def fetch(path):
        run = {"run_started_at": "2026-12-29T10:00:00Z", "updated_at": "2026-12-29T10:01:30Z"}
        return {"workflow_runs": [run], "total_count": 4}
    assert review.read_workflow("a.yml", "2026-12-29", "2026-12-22", fetch) == {"now": [90], "before": [90], "failed": 4}


def test_the_two_periods_do_not_share_the_boundary_day():
    paths = []

    def fetch(path):
        paths.append(path)
        return {"workflow_runs": [], "total_count": 0}
    review.read_workflow("a.yml", "2026-12-29", "2026-12-22", fetch)
    assert "created=%3E%3D2026-12-29" in paths[0]
    assert "created=2026-12-22..2026-12-28" in paths[1]


def test_an_api_error_is_reported_not_raised():
    def fetch(path):
        raise RuntimeError("HTTP 403")
    assert review.read_workflow("a.yml", "2026-12-29", "2026-12-22", fetch) == {"error": "HTTP 403"}


def test_every_pull_request_workflow_has_a_limit_and_every_limit_a_workflow():
    """A new workflow with a pull_request trigger adds its row to
    docs/ops/ci_pipeline_baseline.md §8.2 in the same commit."""
    assert set(review.read_limits(review.BASELINE.read_text())) == set(review.pull_request_workflows())
