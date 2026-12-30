#!/usr/bin/env python3
"""
Decide which pip-audit findings block a merge (ST-72, BLG-OPS-237, v9.22).

pip-audit reports no severity, so each finding's ID and aliases are looked up in OSV
(https://api.osv.dev), which carries GitHub's reviewed rating: low, moderate, high
or critical. When several records are rated, the highest counts.

  high, critical   blocks
  moderate, low    reported, does not block
  unknown          blocks: no record has a rating, or a lookup failed and nothing
                   that was read is high or critical

Advisories in docs/security/accepted_dependency_risks.json are ignored and listed in
every report with their backlog item. An entry matches a finding by package and by
ID or alias.

vulnerability-scan.yml runs this file on every pull request;
check_dependency_vuln_rescan.py uses the same functions for the monthly rescan.

Usage:
    check_dependency_vulns.py --pip-audit-json audit_results.json \\
        --report-out audit_report.md --github-output "$GITHUB_OUTPUT"

Exit 0: the report was written; `blocking_count` in the output says whether to block.
Exit 1: the scan result or the accepted list cannot be read, so nothing is known.
"""
import argparse
import http.client
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ACCEPTED_PATH = Path(__file__).resolve().parent.parent / "docs" / "security" / "accepted_dependency_risks.json"
OSV_URL = "https://api.osv.dev/v1/vulns/"
ATTEMPTS = 3
TIMEOUT_S = 10
MAX_FAILED_LOOKUPS = 2  # then OSV is taken to be down, so the job ends in time to report
RANK = {"low": 1, "moderate": 2, "medium": 2, "high": 3, "critical": 4}
NAMES = {1: "low", 2: "medium", 3: "high", 4: "critical"}
UNKNOWN = "unknown"
BLOCKING = ("critical", "high", UNKNOWN)


class LookupFailed(Exception):
    """OSV did not answer, which is not the same as having no record."""


def fetch_osv(advisory_id, opener=urllib.request.urlopen, sleep=time.sleep):
    """OSV's record, or None when it has none under this ID."""
    url = OSV_URL + urllib.parse.quote(advisory_id, safe="")
    for attempt in range(1, ATTEMPTS + 1):
        try:
            with opener(url, timeout=TIMEOUT_S) as response:
                record = json.load(response)
            if isinstance(record, dict):
                return record
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                return None
        except (OSError, ValueError, http.client.HTTPException):
            pass
        if attempt < ATTEMPTS:
            sleep(2 * attempt)
    raise LookupFailed(advisory_id)


class Osv:
    """fetch_osv, which stops calling once MAX_FAILED_LOOKUPS IDs have failed."""

    def __init__(self, fetch=fetch_osv):
        self.fetch, self.failed = fetch, 0

    def __call__(self, advisory_id):
        if self.failed >= MAX_FAILED_LOOKUPS:
            raise LookupFailed(advisory_id)
        try:
            return self.fetch(advisory_id)
        except LookupFailed:
            self.failed += 1
            raise


def severity_of(ids, fetch=Osv()):
    """Highest rating among these IDs and the aliases OSV gives for them:
    critical, high, medium, low or unknown."""
    queue, seen, best, failed = [i for i in ids if i], set(), 0, False
    while queue:
        advisory_id = queue.pop(0)
        if advisory_id in seen:
            continue
        seen.add(advisory_id)
        try:
            record = fetch(advisory_id)
        except LookupFailed:
            failed = True
            continue
        if record is None:
            continue
        details = record.get("database_specific")
        label = details.get("severity") if isinstance(details, dict) else None
        best = max(best, RANK.get(str(label).lower(), 0))
        queue += [alias for alias in record.get("aliases") or [] if alias not in seen]
    if best < RANK["high"] and (failed or not best):
        return UNKNOWN
    return NAMES[best]


def load_accepted(path=ACCEPTED_PATH):
    entries = json.loads(Path(path).read_text())["accepted"]
    for entry in entries:
        missing = [key for key in ("id", "aliases", "package", "backlog_item", "reason", "accepted_by", "accepted_on")
                   if key not in entry]
        if missing:
            raise ValueError(f"accepted risk {entry.get('id', '?')} has no {', '.join(missing)}")
    return entries


def _package(name):
    return re.sub(r"[-_.]+", "-", str(name)).lower()


def read_findings(data):
    """One dict per finding; pip-audit repeats an advisory it learns of from two
    sources, so repeats are dropped. Raises ValueError when this is not a pip-audit result."""
    dependencies = data.get("dependencies") if isinstance(data, dict) else data
    if not isinstance(dependencies, list):
        raise ValueError("not a pip-audit result: no list of dependencies")
    found = [{"package": dep.get("name"), "version": dep.get("version"), "id": vuln.get("id") or "UNKNOWN",
              "aliases": vuln.get("aliases") or [], "fix": ", ".join(vuln.get("fix_versions") or []),
              "description": vuln.get("description") or ""}
             for dep in dependencies for vuln in dep.get("vulns") or []]
    merged = {}
    for f in found:
        first = merged.setdefault((f["package"], f["version"], f["id"]), f)
        first["aliases"] = sorted({*first["aliases"], *f["aliases"]})
    return list(merged.values())


def classify(findings, accepted, rate=severity_of):
    """(findings to report, each with its severity; IDs of the accepted entries found)."""
    reported, matched = [], set()
    for finding in findings:
        ids = {finding["id"], *finding["aliases"]}
        entry = next((e for e in accepted if _package(e["package"]) == _package(finding["package"])
                      and ids & {e["id"], *e["aliases"]}), None)
        if entry:
            matched.add(entry["id"])
        else:
            reported.append({**finding, "severity": rate([finding["id"], *finding["aliases"]])})
    reported.sort(key=lambda f: BLOCKING.index(f["severity"]) if f["severity"] in BLOCKING else 9 - RANK[f["severity"]])
    return reported, matched


def _cell(text, limit=300):
    """One line of plain text: advisory text must not break the table or the page."""
    text = re.sub(r"\s+", " ", str(text)).replace("|", "\\|").replace("<", "&lt;").replace("`", "'").replace("@", "@\u200b")
    return text[:limit]


def accepted_section(accepted, matched):
    lines = ["### Accepted risks (ignored)", ""]
    if not accepted:
        return lines + ["None."]
    lines += ["| ID | Package | Backlog item | In this scan? |", "|---|---|---|---|"]
    lines += [f"| `{e['id']}` | `{e['package']}` | {e['backlog_item']} | "
              f"{'yes' if e['id'] in matched else 'no: check whether the entry can be removed'} |" for e in accepted]
    return lines + ["", "The reasons are in `docs/security/accepted_dependency_risks.json`."]


def build_report(reported, accepted, matched):
    blocking = [f for f in reported if f["severity"] in BLOCKING]
    lines = ["## Dependency Vulnerability Scan Report", "",
             "**Tool:** pip-audit, severities from OSV  |  **Scope:** backend/requirements.txt, backend/requirements-dev.txt",
             ""]
    if blocking:
        lines += [f"### MERGE BLOCKED: {len(blocking)} finding(s) rated high or critical, or with no known severity"]
    elif reported:
        lines += [f"### Merge gate PASSED: {len(reported)} finding(s), none rated high or critical"]
    else:
        lines += ["### Merge gate PASSED: no vulnerabilities found" + (" beyond the accepted risks below" if matched else "")]
    if reported:
        lines += ["", "| Package | Version | ID | Severity | Blocks? | Fix |", "|---|---|---|---|---|---|"]
        for f in reported:
            severity = "unknown (no rating found)" if f["severity"] == UNKNOWN else f["severity"]
            lines.append(f"| `{_cell(f['package'])}` | `{_cell(f['version'])}` | `{_cell(f['id'])}` | {severity} | "
                         f"{'**yes**' if f in blocking else 'no'} | {_cell(f['fix']) or 'none yet'} |")
        if any(f["severity"] == UNKNOWN for f in reported):
            lines += ["", "A finding whose severity is unknown blocks until it is rated, fixed or accepted. "
                          "If OSV could not be reached, re-run the check."]
        lines += ["", "**Descriptions**", ""]
        lines += [f"- **`{_cell(f['id'])}`** ({_cell(f['package'])}): {_cell(f['description'], 200)}" for f in reported]
    return "\n".join([*lines, "", *accepted_section(accepted, matched)]) + "\n"


def main(argv=None, rate=severity_of):
    parser = argparse.ArgumentParser(description="Decide which pip-audit findings block a merge")
    parser.add_argument("--pip-audit-json", required=True)
    parser.add_argument("--accepted", default=str(ACCEPTED_PATH))
    parser.add_argument("--report-out", required=True)
    parser.add_argument("--github-output")
    args = parser.parse_args(argv)
    try:
        accepted = load_accepted(args.accepted)
        findings = read_findings(json.loads(Path(args.pip_audit_json).read_text()))
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        print(f"::error::Cannot read the scan result or the accepted list: {exc}")
        return 1
    reported, matched = classify(findings, accepted, rate)
    report = build_report(reported, accepted, matched)
    Path(args.report_out).write_text(report)
    print(report)
    if args.github_output:
        with open(args.github_output, "a") as out:
            out.write(f"vuln_count={len(reported)}\n")
            out.write(f"blocking_count={sum(f['severity'] in BLOCKING for f in reported)}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
