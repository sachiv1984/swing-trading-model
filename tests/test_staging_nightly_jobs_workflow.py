"""ST-16 (BLG-OPS-232, EPIC-02, v9.21): the nightly position jobs on staging."""
import re
from pathlib import Path

import yaml

WORKFLOW = Path(__file__).parent.parent / ".github" / "workflows" / "staging-nightly-jobs.yml"
TEXT = WORKFLOW.read_text()
STEPS = {s["name"]: s for s in yaml.safe_load(TEXT)["jobs"]["staging-position-jobs"]["steps"]}


def test_only_staging_secrets_are_read():
    assert set(re.findall(r"secrets\.(\w+)", TEXT)) == {"STAGING_API_URL", "STAGING_API_KEY"}


def test_the_api_is_woken_then_both_position_jobs_run():
    names = list(STEPS)
    assert names.index("Wake the staging API") < names.index("Refresh risk-off flags") < names.index("Recalculate trailing stops")
    assert '"${STAGING_API_URL}/positions/risk-off-alerts"' in STEPS["Refresh risk-off flags"]["run"]
    assert '"${STAGING_API_URL}/positions/nightly-stop-update"' in STEPS["Recalculate trailing stops"]["run"]


def test_alerts_are_evaluated_only_on_request():
    assert "inputs.evaluate_alerts" in STEPS["Evaluate alerts (manual runs only)"]["if"]
