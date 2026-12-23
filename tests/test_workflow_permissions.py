"""Workflows must state the read access they need (BLG-OPS-245, v9.21 EPIC-03).

A `permissions:` block sets every scope it does not list to none. On a public
repository the checkout still works without `contents`; on a private one it fails
with "repository not found". Nine workflows broke or would have broken that way
when the repository became private on 2026-12-23.
"""
from pathlib import Path

import pytest
import yaml

WORKFLOWS = sorted((Path(__file__).resolve().parents[1] / ".github" / "workflows").glob("*.yml"))


def _missing_scopes(workflow: dict) -> list[str]:
    missing = []
    for name, job in workflow["jobs"].items():
        permissions = job.get("permissions", workflow.get("permissions"))
        uses = [str(step.get("uses", "")) for step in job.get("steps", [])]
        needs = set()
        if any(u.startswith("actions/checkout@") for u in uses):
            needs.add("contents")
        if any(u.startswith("gitleaks/gitleaks-action@") for u in uses):
            needs.add("pull-requests")
        if permissions is None:
            # The repository default grants contents: read only.
            granted = {"contents"}
        elif isinstance(permissions, str):
            granted = needs if permissions in ("read-all", "write-all") else set()
        else:
            granted = {scope for scope, level in permissions.items() if level != "none"}
        missing += [f"{name}: {scope}" for scope in sorted(needs - granted)]
    return missing


@pytest.mark.parametrize("path", WORKFLOWS, ids=lambda p: p.name)
def test_every_job_states_the_read_access_it_needs(path):
    assert _missing_scopes(yaml.safe_load(path.read_text())) == []


def test_the_check_catches_a_checkout_without_contents():
    job = {"permissions": {"pull-requests": "write"}, "steps": [{"uses": "actions/checkout@v4"}]}
    assert _missing_scopes({"jobs": {"build": job}}) == ["build: contents"]


def test_the_check_catches_gitleaks_on_the_default_permissions():
    job = {"steps": [{"uses": "gitleaks/gitleaks-action@v2"}]}
    assert _missing_scopes({"jobs": {"scan": job}}) == ["scan: pull-requests"]
