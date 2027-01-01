"""
Review records: what a separate reviewer agent found, written by the SubagentStop
hook (.claude/hooks/record_review.py) when the agent finishes. Nobody types them,
and the verdict is worked out from the findings, not taken from the agent.

One JSON file per review: claude/cycles/<cycle_id>/reviews/<subject>__<agent>__<agent id>.json
"""
import json
import re

REVIEWERS = ("quality-verifier", "product-reviewer", "design-reviewer", "money-rules-checker", "challenger")
FOLDER = "claude/cycles/{cycle}/reviews"
BLOCK = re.compile(r"```review-record\s*\n(.*?)\n\s*```", re.DOTALL)
SUBJECT = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,60}")
SEVERITY = re.compile(r"P[0-4]")
APPROVED, COMMENTS, CHANGES = "Approved", "Approved with Comments", "Changes Requested"


def verdict(findings):
    """Any blocking finding, or any P0 or P1, means Changes Requested."""
    if any(f["blocking"] or f["severity"] in ("P0", "P1") for f in findings):
        return CHANGES
    return COMMENTS if findings else APPROVED


def parse(report):
    """(record, None) from the last review-record block of a report, or (None, what is wrong)."""
    blocks = BLOCK.findall(report or "")
    if not blocks:
        return None, "the report has no ```review-record block"
    try:
        data = json.loads(blocks[-1])
    except ValueError as exc:
        return None, f"the review-record block is not valid JSON ({exc})"
    if not isinstance(data, dict):
        return None, "the review-record block is not a JSON object"
    subject, sha, checked, findings = (data.get(k) for k in ("subject", "head_sha", "checked", "findings"))
    if not isinstance(subject, str) or not SUBJECT.fullmatch(subject):
        return None, "`subject` is missing or is not a plain name such as EPIC-03"
    if not isinstance(sha, str) or not re.fullmatch(r"[0-9a-f]{40}", sha):
        return None, "`head_sha` must be the full 40-character SHA you reviewed (git rev-parse HEAD)"
    if not isinstance(checked, list) or not checked or not all(isinstance(c, str) and c.strip() for c in checked):
        return None, "`checked` must list what you ran or read"
    if not isinstance(findings, list):
        return None, "`findings` must be a list (empty if there are none)"
    clean = []
    for number, f in enumerate(findings, 1):
        if (not isinstance(f, dict) or not isinstance(f.get("title"), str) or not f["title"].strip()
                or not isinstance(f.get("blocking"), bool) or not SEVERITY.fullmatch(str(f.get("severity")))):
            return None, f"finding {number} needs `title`, `where`, `severity` (P0 to P4) and `blocking` (true or false)"
        clean.append({"id": f"F{number}", "title": f["title"].strip(), "where": str(f.get("where") or ""),
                      "severity": f["severity"], "blocking": f["blocking"]})
    return {"subject": subject, "head_sha": sha, "verdict": verdict(clean), "findings": clean, "checked": checked}, None
