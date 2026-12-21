"""
ST-13 (EPIC-02, v9.20, BLG-OPS-231): .gitleaks.toml's UUID allowlist
(Cybersecurity & Trust Lead decision, 2026-12-18).

- A made-up UUID in docs/reference/openapi.yaml or docs/specs/api_contracts/
  no longer fails the scan, and the same sample does fail with the allowlist
  removed (so the sample really exercises it).
- A deliberately bad sample, a real-format API key in the same files, still
  fails; so does the UUID anywhere else, and a UUID with extra characters.

Runs gitleaks against a scratch folder that mirrors the repo paths, with the
repo's own .gitleaks.toml. The secret-shaped samples are assembled at run
time so this file does not itself trip CI's Secret Scan.

Skipped when gitleaks is not installed; secret-scanning.yml installs the
pinned version (scripts/install_gitleaks.sh) and runs this file, so CI always
runs it.
"""
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
GITLEAKS = shutil.which("gitleaks") or (
    str(Path.home() / ".local/bin/gitleaks") if (Path.home() / ".local/bin/gitleaks").exists() else None
)
pytestmark = pytest.mark.skipif(GITLEAKS is None, reason="gitleaks not installed (scripts/install_gitleaks.sh)")

# Built at run time: never a literal in this file.
UUID = "-".join(["3f9a2c71", "8e4b", "4d2a", "9c6f", "1b7e5d0a4c82"])
GENERIC_KEY = "Zq7" + "Lm2Vx9Tb4Np8Rk3Wy6Hc1Jd5Gf0Sa" + "Qe7Uo2Ii9"  # 40 mixed chars, high entropy
ANTHROPIC_KEY = "sk-ant-" + "api03-" + "Xb4" * 31 + "AA"  # the rule's exact shape: 93 chars then AA


def _config_without_uuid_block(tmp: Path) -> Path:
    text = (ROOT / ".gitleaks.toml").read_text()
    stripped = re.sub(
        r"\n  \[\[rules\.allowlists\]\]\n  # ST-13 .*?\n  \]\n  regexes = \[\n.*?\n  \]\n",
        "\n",
        text,
        flags=re.S,
    )
    assert stripped != text, "UUID allowlist block not found in .gitleaks.toml"
    path = tmp / "no_uuid_allowlist.toml"
    path.write_text(stripped)
    return path


def _scan(tmp_path, files, config=None):
    src = tmp_path / "src_tree"
    for rel, body in files.items():
        p = src / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(body)
    report = tmp_path / "report.json"
    subprocess.run(
        [GITLEAKS, "dir", ".", "--config", str(config or ROOT / ".gitleaks.toml"),
         "--report-format", "json", "--report-path", str(report), "--no-banner", "--exit-code", "0"],
        check=True, capture_output=True, cwd=src,
    )
    findings = json.loads(report.read_text() or "[]")
    # Scanned from the tree root with source ".", so paths are repo-relative,
    # as in CI's git-mode scan; the allowlist's ^-anchored paths need that.
    return sorted((f["RuleID"], os.path.normpath(f["File"])) for f in findings)


def _openapi(value, key="idempotency_key"):
    return f"paths:\n  /x:\n    post:\n      example:\n        {key}: \"{value}\"\n"


def _contract(value, key="idempotency_key"):
    return f"## POST /x\n\n```json\n{{\"{key}\": \"{value}\"}}\n```\n"


def test_uuid_examples_pass_in_both_spec_locations(tmp_path):
    files = {
        "docs/reference/openapi.yaml": _openapi(UUID),
        "docs/specs/api_contracts/positions_endpoints.md": _contract(UUID),
    }
    assert _scan(tmp_path, files) == []


def test_the_uuid_samples_do_fail_without_the_allowlist(tmp_path):
    files = {
        "docs/reference/openapi.yaml": _openapi(UUID),
        "docs/specs/api_contracts/positions_endpoints.md": _contract(UUID),
    }
    found = _scan(tmp_path, files, config=_config_without_uuid_block(tmp_path))
    assert found == [
        ("generic-api-key", "docs/reference/openapi.yaml"),
        ("generic-api-key", "docs/specs/api_contracts/positions_endpoints.md"),
    ]


def test_real_format_keys_in_the_same_files_still_fail(tmp_path):
    files = {
        "docs/reference/openapi.yaml": _openapi(GENERIC_KEY, key="api_key"),
        "docs/specs/api_contracts/positions_endpoints.md": _contract(ANTHROPIC_KEY, key="api_key"),
    }
    found = _scan(tmp_path, files)
    assert ("generic-api-key", "docs/reference/openapi.yaml") in found
    assert ("anthropic-api-key", "docs/specs/api_contracts/positions_endpoints.md") in found, found


def test_uuid_outside_the_spec_locations_still_fails(tmp_path):
    files = {
        "docs/specs/frontend/pages/positions.md": _contract(UUID),
        "docs/specs/api_contracts/nested/x.md": _contract(UUID),
        "src/config.js": f"const api_key = \"{UUID}\";\n",
    }
    found = _scan(tmp_path, files)
    assert {f for _, f in found} == {
        "docs/specs/frontend/pages/positions.md",
        "docs/specs/api_contracts/nested/x.md",
        "src/config.js",
    }


def test_uuid_with_extra_characters_is_not_allowlisted(tmp_path):
    files = {"docs/reference/openapi.yaml": _openapi(UUID + "9fQ2"), }
    assert _scan(tmp_path, files) == [("generic-api-key", "docs/reference/openapi.yaml")]


def test_spec_paths_nested_elsewhere_are_not_allowlisted(tmp_path):
    # The allowlist names the two repo-root spec locations only.
    files = {"edge/docs/reference/openapi.yaml": _openapi(UUID)}
    assert _scan(tmp_path, files) == [("generic-api-key", "edge/docs/reference/openapi.yaml")]
