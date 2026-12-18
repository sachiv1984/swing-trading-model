"""
ST-35 (BLG-GOV-201, EPIC-06, v9.20) — claude/system/templates/qa_evidence_template.md
Part 1 (the log skeleton) keeps every field Delivery Verification STEP -1.3
and STEP 2.1–2.3 read, the `Date: YYYY-MM-DD` line quality_gate.yml greps,
and no placeholder scripts/check_doq_signoff_staleness.py flags; the sample
log built from it for v9.19 EPIC-06 is at least 30% shorter than the original.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "claude" / "system" / "templates" / "qa_evidence_template.md"
SAMPLE = ROOT / "claude" / "cycles" / "2026-12-17__release-v9.20" / "st35_sample_log_v9.19_EPIC-06.md"
ORIGINAL = ROOT / "claude" / "cycles" / "2026-12-10__release-v9.19" / "qa_evidence_EPIC-06.md"

# What delivery_verification_prompt.md STEP -1.3 / 2.1–2.3 and execution_prompt.md
# STEP 3.2.A / STEP 4 read from a log.
REQUIRED = [
    "Owner: Director of Quality",
    "Class: Planning Document (Class 4)",
    "**EPIC:**",
    "**Cycle:**",
    "**Sprint goal:**",
    "**Test scenarios used:**",
    "| ST Item | Spec Reference | What was built | Acceptance criteria | Result | Deviations |",
    "**Checks:** AC coverage",
    "Frontend testing gate",
    "Testing-gap consistency",
    "Governance self-consistency",
    "Scenarios run:",
    "Regression areas:",
    "Known deviations:",
    "## DoQ Sign-Off",
    "All acceptance criteria verified against canonical spec",
    "No unresolved P0 or P1 deviations",
    "Regression areas checked",
    "Strategy values checked:",
    "Autonomous class (BLG-GOV-19",
    "- Signed off by:",
    "- Date:",
    "- Comments:",
    "## Merge Gate Confirmations",
    "**QA sign-off:**",
    "**Product Owner acceptance:**",
    "**Merge:**",
    "**P1/P2 found defects filed during this EPIC:**",
]


def _skeleton():
    text = TEMPLATE.read_text(encoding="utf-8")
    m = re.search(r"## Part 1 — Log Skeleton\n\n````markdown\n(.*?)\n````", text, re.S)
    assert m, "Part 1 skeleton block not found"
    return m.group(1)


def test_skeleton_keeps_every_field_verification_reads():
    skeleton = _skeleton()
    missing = [f for f in REQUIRED if f not in skeleton]
    assert not missing, missing


def test_skeleton_has_no_stale_placeholder():
    assert "Pending DoQ" not in _skeleton() and "Awaiting QA" not in _skeleton()


def test_skeleton_points_at_part_2_instead_of_repeating_it():
    skeleton = _skeleton()
    assert "qa_evidence_template.md` Part 2" in skeleton
    for guidance in ("Pass_with_deviation` (added", "Signer format requirement", "Delegated-QA sign-off pattern"):
        assert guidance not in skeleton
        assert guidance in TEMPLATE.read_text(encoding="utf-8")


def test_sample_log_has_every_field_and_passes_the_ci_readers():
    sample = SAMPLE.read_text(encoding="utf-8")
    missing = [f for f in REQUIRED if f not in sample]
    assert not missing, missing
    assert re.search(r"Date:\s*\d{4}-\d{2}-\d{2}", sample)  # quality_gate.yml "Verify QA Evidence"
    assert "Pending DoQ" not in sample and "Awaiting QA" not in sample
    assert sample.count("- [x]") >= 3  # STEP 2.3: the three checkboxes marked


def test_sample_log_is_at_least_30_percent_shorter():
    original, sample = len(ORIGINAL.read_bytes()), len(SAMPLE.read_bytes())
    assert sample <= 0.70 * original, (sample, original)
