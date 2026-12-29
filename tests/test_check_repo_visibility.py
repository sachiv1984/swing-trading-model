"""
ST-57 (EPIC-04, v9.22, BLG-OPS-245): the daily visibility check alerts when the
repository is not public, and a check that could not run never passes.
"""
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import check_repo_visibility as check  # noqa: E402


@pytest.fixture
def run(monkeypatch):
    monkeypatch.setenv("GITHUB_REPOSITORY", "o/r")

    def go(stdout="", returncode=0, telegram_fails=False):
        sent = []

        def send(message):
            if telegram_fails:
                raise RuntimeError("Telegram is down")
            sent.append(message)

        monkeypatch.setattr(check, "send_telegram", send)
        monkeypatch.setattr(check.subprocess, "run", lambda *a, **k: subprocess.CompletedProcess(
            a, returncode, stdout=stdout, stderr="HTTP 502"))
        return check.main(), sent
    return go


def test_public_passes_without_a_message(run):
    assert run("public\n") == (0, [])


@pytest.mark.parametrize("visibility", ["private", "internal"])
def test_not_public_sends_one_message_and_fails(run, visibility):
    code, sent = run(visibility)
    assert code == 1
    assert len(sent) == 1 and visibility in sent[0]


@pytest.mark.parametrize("answer", [{"returncode": 1}, {"stdout": ""}, {"stdout": "null"}])
def test_an_unreadable_visibility_fails(run, answer):
    assert run(**answer) == (1, [])


def test_a_message_that_cannot_be_sent_fails(run):
    assert run("private", telegram_fails=True)[0] == 1


def test_the_section_the_message_names_exists():
    text = (ROOT / "docs/ops/scheduled_workflows_inventory.md").read_text()
    assert "## If the repository becomes private" in text
    assert "If the repository becomes private" in check.build_message("o/r", "private")
