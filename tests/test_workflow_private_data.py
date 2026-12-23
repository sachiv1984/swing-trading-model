"""Workflow logs and artifacts must not expose portfolio data (BLG-SEC-52).

On a public repository anyone signed in to GitHub can read run logs and download
artifacts, so a workflow must not print an API response or upload a plain dump.
"""
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = sorted((ROOT / ".github" / "workflows").glob("*.yml"))
ENCRYPT = ROOT / "scripts" / "backup" / "encrypt_backup.sh"
VERIFY = ROOT / "scripts" / "backup" / "verify_backup_restore.sh"

# Responses that hold row counts or AI cost only, no portfolio, position or signal data.
PRINTABLE = {"/ai/check-daily-cost", "/ai/check-endpoint-anomalies", "/ops/purge-audit-logs"}


def _printed_responses(script: str) -> list[str]:
    """Private calls whose response body would reach the log."""
    found = []
    joined = re.sub(r"\\\n\s*", " ", script)
    for line in joined.splitlines():
        if line.lstrip().startswith("#") or "curl " not in line:
            continue
        telegram = "api.telegram.org" in line
        api = re.search(r"\$\{?(?:STAGING_)?API_URL\}?(/[\w/-]*)?", line)
        if not telegram and (not api or api[1] in PRINTABLE):
            continue
        if not re.search(r"(-o|--output) /dev/null", line):
            found.append("telegram" if telegram else api[1] or "?")
    return found


def _steps(workflow: dict):
    for job in workflow["jobs"].values():
        yield from job.get("steps", [])


@pytest.mark.parametrize("path", WORKFLOWS, ids=lambda p: p.name)
def test_no_workflow_prints_a_private_response(path):
    steps = _steps(yaml.safe_load(path.read_text()))
    assert [r for s in steps for r in _printed_responses(s.get("run", ""))] == []


@pytest.mark.parametrize("script, expected", [
    ('curl -f -X POST "${API_URL}/positions/nightly-stop-update"', ["/positions/nightly-stop-update"]),
    ('curl -f \\\n  -X POST "$API_URL/portfolio/snapshot"', ["/portfolio/snapshot"]),
    ('curl -sS "https://api.telegram.org/botX/sendMessage"', ["telegram"]),
    ('curl -sS -o /dev/null "${API_URL}/signals/generate"', []),
    ('curl -f "${API_URL}/ops/purge-audit-logs"', []),
])
def test_the_check_catches_a_printed_response(script, expected):
    assert _printed_responses(script) == expected


def test_only_the_encrypted_backup_is_uploaded():
    for path in WORKFLOWS:
        steps = list(_steps(yaml.safe_load(path.read_text())))
        if not any("pg_dump" in s.get("run", "") for s in steps):
            continue
        uploads = [i for i, s in enumerate(steps) if "upload-artifact" in str(s.get("uses"))]
        encrypt = next(i for i, s in enumerate(steps) if "encrypt_backup.sh" in s.get("run", ""))
        assert uploads and encrypt < uploads[0], path.name
        assert all(steps[i]["with"]["path"] == "${{ env.DUMP_FILE }}.age" for i in uploads), path.name


def test_stop_health_details_stay_out_of_the_alert_steps_log():
    steps = _steps(yaml.safe_load((ROOT / ".github/workflows/post-deploy-stop-health.yml").read_text()))
    alert = next(s for s in steps if "api.telegram.org" in s.get("run", ""))
    assert "SUMMARY" not in alert["env"]
    assert not re.search(r"echo .*\$\{?(MESSAGE|SUMMARY)", alert["run"])


def test_no_public_key_means_no_encrypted_file_and_a_failure(tmp_path):
    dump = tmp_path / "d.sql"
    dump.write_text("SELECT 1;")
    keys = tmp_path / "keys.txt"
    keys.write_text("# age1 key goes here\n")
    run = subprocess.run([ENCRYPT, dump, tmp_path / "d.age"], capture_output=True, text=True,
                         env={**os.environ, "BACKUP_RECIPIENTS_FILE": str(keys)})
    assert run.returncode == 1 and "no backup public key" in run.stdout
    assert not (tmp_path / "d.age").exists()


needs_age = pytest.mark.skipif(not shutil.which("age"), reason="age is not installed")


def _encrypt(tmp_path, sql):
    owner = tmp_path / "owner.txt"
    subprocess.run(["age-keygen", "-o", owner], check=True, capture_output=True)
    public = subprocess.run(["age-keygen", "-y", owner], check=True, capture_output=True, text=True).stdout
    (tmp_path / "keys.txt").write_text(f"# owner\n{public}")
    dump = tmp_path / "d.sql"
    dump.write_text(sql)
    subprocess.run([ENCRYPT, dump, tmp_path / "d.age", tmp_path / "check.txt"], check=True, capture_output=True,
                   env={**os.environ, "BACKUP_RECIPIENTS_FILE": str(tmp_path / "keys.txt")})
    assert not dump.exists()
    return owner


@needs_age
def test_the_encrypted_file_opens_with_the_owners_key_only(tmp_path):
    owner = _encrypt(tmp_path, "COPY positions: NVDA 100\n")
    assert b"NVDA" not in (tmp_path / "d.age").read_bytes()
    for key in (owner, tmp_path / "check.txt"):
        out = subprocess.run(["age", "-d", "-i", key, tmp_path / "d.age"], capture_output=True, text=True)
        assert out.stdout == "COPY positions: NVDA 100\n"
    other = tmp_path / "other.txt"
    subprocess.run(["age-keygen", "-o", other], check=True, capture_output=True)
    assert subprocess.run(["age", "-d", "-i", other, tmp_path / "d.age"], capture_output=True).returncode != 0


@needs_age
@pytest.mark.skipif(not os.environ.get("BACKUP_TEST_DATABASE_URL"), reason="needs an empty scratch Postgres")
@pytest.mark.parametrize("rows, ok", [("1\tNVDA\n", True), ("", False), ("NVDA\t1\n", False)],
                         ids=["restores", "empty", "bad-row"])
def test_a_restore_is_checked_without_printing_rows(tmp_path, rows, ok):
    url = os.environ["BACKUP_TEST_DATABASE_URL"]
    subprocess.run(["psql", url, "-qc", "DROP TABLE IF EXISTS public.portfolios"], check=True, capture_output=True)
    _encrypt(tmp_path, "CREATE TABLE public.portfolios (id int, name text);\n"
                       "COPY vault.secrets (id) FROM stdin;\nx\n\\.\n"
                       f"COPY public.portfolios (id, name) FROM stdin;\n{rows}\\.\n")
    run = subprocess.run([VERIFY, tmp_path / "d.age", tmp_path / "check.txt", url], capture_output=True, text=True)
    assert (run.returncode == 0) is ok, run.stdout + run.stderr
    assert "NVDA" not in run.stdout + run.stderr
    if rows.startswith("NVDA"):
        assert "ERROR:  22P02" in run.stdout
