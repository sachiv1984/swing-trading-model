"""
ST-72 (EPIC-05, v9.22, BLG-OPS-237): the pull request dependency scan blocks only
findings rated high or critical, or with no known severity, and always lists the
accepted risks. No test calls OSV.
"""
import http.client
import io
import json
import re
import sys
import urllib.error
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import check_dependency_vulns as vulns  # noqa: E402


def record(severity=None, aliases=()):
    """The parts of an OSV record that are read; GitHub's rating is upper case."""
    return {"aliases": list(aliases), "database_specific": {"severity": severity} if severity else {}}


def rate_with(records):
    def fetch(advisory_id):
        answer = records.get(advisory_id)
        if answer == "down":
            raise vulns.LookupFailed(advisory_id)
        return answer
    return lambda ids: vulns.severity_of(ids, fetch)


def scan(*findings):
    return {"dependencies": [
        {"name": name, "version": "1.0", "vulns": [
            {"id": i, "aliases": aliases, "fix_versions": ["2.0"], "description": "text"}]}
        for name, i, aliases in findings], "fixes": []}


@pytest.fixture
def run(tmp_path):
    def go(data, records=None, accepted=()):
        source, report, output = tmp_path / "in.json", tmp_path / "report.md", tmp_path / "out"
        source.write_text(data if isinstance(data, str) else json.dumps(data))
        (tmp_path / "accepted.json").write_text(json.dumps({"accepted": list(accepted)}))
        output.write_text("")
        code = vulns.main(["--pip-audit-json", str(source), "--accepted", str(tmp_path / "accepted.json"),
                           "--report-out", str(report), "--github-output", str(output)], rate=rate_with(records or {}))
        outputs = dict(line.split("=") for line in output.read_text().splitlines())
        return code, outputs, report.read_text() if report.exists() else ""
    return go


def row(report, advisory_id):
    return next(line for line in report.splitlines() if line.startswith("|") and f"`{advisory_id}`" in line)


def test_one_medium_and_one_high_blocks_on_the_high_and_lists_both(run):
    code, outputs, report = run(scan(("requests", "GHSA-med", []), ("idna", "GHSA-high", [])),
                                {"GHSA-med": record("MODERATE"), "GHSA-high": record("HIGH")})
    assert code == 0
    assert outputs == {"vuln_count": "2", "blocking_count": "1"}
    assert "| high | **yes** |" in row(report, "GHSA-high")
    assert "| medium | no |" in row(report, "GHSA-med")
    assert "MERGE BLOCKED: 1 finding" in report


def test_an_advisory_reported_twice_counts_once_with_every_alias(run):
    _, outputs, _ = run(scan(("h11", "PYSEC-1", ["CVE-1"]), ("h11", "PYSEC-1", ["GHSA-1"])),
                        {"GHSA-1": record("LOW")})
    assert outputs == {"vuln_count": "1", "blocking_count": "0"}


def test_a_medium_alone_does_not_block(run):
    _, outputs, report = run(scan(("requests", "GHSA-med", [])), {"GHSA-med": record("MODERATE")})
    assert outputs == {"vuln_count": "1", "blocking_count": "0"}
    assert "PASSED: 1 finding" in report and "BLOCKED" not in report


@pytest.mark.parametrize("records", [{}, {"PYSEC-1": record()}, {"PYSEC-1": "down"}, {"PYSEC-1": record("NONSENSE")}])
def test_a_finding_with_no_severity_blocks_and_says_so(run, records):
    _, outputs, report = run(scan(("pkg", "PYSEC-1", [])), records)
    assert outputs["blocking_count"] == "1"
    assert "| unknown (no rating found) | **yes** |" in row(report, "PYSEC-1")


@pytest.mark.parametrize("ids, records, expected", [
    (["PYSEC-1", "GHSA-1"], {"PYSEC-1": record(), "GHSA-1": record("LOW")}, "low"),
    # pip-audit gave no GHSA alias; OSV's own record names it.
    (["PYSEC-1"], {"PYSEC-1": record(aliases=["GHSA-1"]), "GHSA-1": record("CRITICAL")}, "critical"),
    (["A", "B"], {"A": record("MODERATE"), "B": record("HIGH")}, "high"),
    (["A", "B"], {"A": record("HIGH"), "B": "down"}, "high"),
    # What could not be read might be high.
    (["A", "B"], {"A": record("LOW"), "B": "down"}, "unknown"),
    # Two records that name each other end the search.
    (["A"], {"A": record("LOW", ["B"]), "B": record(aliases=["A"])}, "low"),
    ([], {}, "unknown"),
])
def test_severity_is_the_highest_rating_found(ids, records, expected):
    assert rate_with(records)(ids) == expected


ACCEPTED = {"id": "CVE-1", "aliases": ["GHSA-1"], "package": "Pillow", "backlog_item": "BLG-OPS-236",
            "reason": "r", "accepted_by": "x", "accepted_on": "2026-12-22"}


def test_an_accepted_risk_is_ignored_and_listed(run):
    _, outputs, report = run(scan(("pillow", "GHSA-1", ["CVE-1"])), accepted=[ACCEPTED])
    assert outputs == {"vuln_count": "0", "blocking_count": "0"}
    assert "| `CVE-1` | `Pillow` | BLG-OPS-236 | yes |" in report
    assert "beyond the accepted risks" in report


def test_accepted_risks_are_listed_when_nothing_is_found(run):
    _, _, report = run(scan(), accepted=[ACCEPTED])
    assert "| `CVE-1` | `Pillow` | BLG-OPS-236 | no: check whether the entry can be removed |" in report


def test_an_accepted_risk_does_not_cover_another_package_or_advisory(run):
    _, outputs, _ = run(scan(("other", "GHSA-1", []), ("pillow", "GHSA-2", [])), accepted=[ACCEPTED])
    assert outputs["blocking_count"] == "2"


@pytest.mark.parametrize("data", ["", "not json", "{}", '{"error": "x"}', '"text"'])
def test_an_unreadable_scan_fails_and_writes_no_report(run, data):
    assert run(data) == (1, {}, "")


def test_an_accepted_entry_without_a_backlog_item_fails(run):
    entry = {k: v for k, v in ACCEPTED.items() if k != "backlog_item"}
    assert run(scan(), accepted=[entry])[0] == 1


def test_advisory_text_cannot_break_the_table(run):
    data = scan(("pkg", "GHSA-1", []))
    data["dependencies"][0]["vulns"][0]["description"] = "a | b\n## Heading <img> @someone"
    _, _, report = run(data, {"GHSA-1": record("LOW")})
    line = next(l for l in report.splitlines() if l.startswith("- **`GHSA-1`"))
    assert "a \\| b ## Heading &lt;img>" in line and "@someone" not in line


def test_osv_404_is_no_record_and_an_outage_is_a_failure():
    def answer(code):
        def opener(url, timeout):
            raise urllib.error.HTTPError(url, code, "x", {}, io.BytesIO(b""))
        return opener
    assert vulns.fetch_osv("X", answer(404), lambda s: None) is None
    with pytest.raises(vulns.LookupFailed):
        vulns.fetch_osv("X", answer(503), lambda s: None)


def test_a_reply_cut_off_partway_is_a_failure_and_is_retried():
    class Cut(io.BytesIO):
        def read(self, *args):
            raise http.client.IncompleteRead(b"{")
    calls = []
    def opener(url, timeout):
        calls.append(url)
        return Cut()
    with pytest.raises(vulns.LookupFailed):
        vulns.fetch_osv("X", opener, lambda s: None)
    assert len(calls) == vulns.ATTEMPTS


def test_osv_is_not_called_again_once_it_is_taken_to_be_down():
    calls = []
    def down(advisory_id):
        calls.append(advisory_id)
        raise vulns.LookupFailed(advisory_id)
    osv = vulns.Osv(down)
    assert {vulns.severity_of([f"GHSA-{n}", f"CVE-{n}"], osv) for n in range(10)} == {"unknown"}
    assert len(calls) == vulns.MAX_FAILED_LOOKUPS


# ── The workflows and the accepted list ──

WORKFLOWS = [ROOT / ".github/workflows" / name for name in ("vulnerability-scan.yml", "dependency-vuln-rescan.yml")]


@pytest.mark.parametrize("path", WORKFLOWS, ids=lambda p: p.name)
def test_no_workflow_ignores_an_advisory_outside_the_list(path):
    text = path.read_text()
    assert "--ignore-vuln" not in text
    assert "accepted_dependency_risks.json" in text


def test_every_accepted_risk_names_a_backlog_item():
    entries = vulns.load_accepted()
    assert entries
    for entry in entries:
        assert re.fullmatch(r"BLG-[A-Z]+-\d+", entry["backlog_item"])
