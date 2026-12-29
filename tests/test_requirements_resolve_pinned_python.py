"""
Pinned-Python resolve check — ST-37 (EPIC-05, v9.19, BLG-TECH-24).

Unit tests for scripts/check_requirements_resolve_pinned_python.py: the version parse,
the pip command it builds, and the exit code for pip's answer (pip itself is faked, so
these run offline). The real resolve, against the package index, runs in
.github/workflows/requirements-resolve-pinned-python.yml.
"""
import os
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))

import check_requirements_resolve_pinned_python as check  # noqa: E402

REPO_ROOT = Path(__file__).parent.parent


@pytest.mark.parametrize("text, expected", [
    ("3.11.0", "3.11"),
    ("3.11.0\n", "3.11"),
    ("3.11", "3.11"),
    ("  3.12.7 ", "3.12"),
    ("3.10.14", "3.10"),
])
def test_pinned_major_minor(text, expected):
    assert check.pinned_major_minor(text) == expected


@pytest.mark.parametrize("text", ["", "3", "python3.11", "3.11.x", "latest", None])
def test_pinned_major_minor_rejects_non_versions(text):
    with pytest.raises(ValueError):
        check.pinned_major_minor(text)


def test_the_repo_pin_matches_render_and_ci():
    """The check reads backend/.python-version; it is only right if Render and CI agree."""
    pin = check.pinned_major_minor((REPO_ROOT / "backend" / ".python-version").read_text())
    render = (REPO_ROOT / "render.yaml").read_text()
    assert f'value: "{(REPO_ROOT / "backend" / ".python-version").read_text().strip()}"' in render
    workflow = (REPO_ROOT / ".github" / "workflows" / "ci-tests.yml").read_text()
    assert f"python-version: '{pin}'" in workflow


def test_pip_command_resolves_every_file_for_the_pinned_python(tmp_path):
    files = [tmp_path / "requirements.txt", tmp_path / "requirements-dev.txt"]
    cmd = check.build_pip_command("py", "3.11", files, tmp_path / "t")
    assert cmd[:4] == ["py", "-m", "pip", "install"]
    for flag in ("--dry-run", "--ignore-installed", "--only-binary=:all:"):
        assert flag in cmd
    assert cmd[cmd.index("--python-version") + 1] == "3.11"
    assert cmd[cmd.index("--implementation") + 1] == "cp"
    assert cmd[cmd.index("--target") + 1] == str(tmp_path / "t")
    assert [cmd[i + 1] for i, a in enumerate(cmd) if a == "-r"] == [str(f) for f in files]
    # Never --no-deps: a transitive dependency that needs a newer Python must fail too.
    assert "--no-deps" not in cmd


def _setup(tmp_path, version="3.11.0"):
    (tmp_path / ".python-version").write_text(version)
    req = tmp_path / "requirements.txt"
    req.write_text("numpy==2.4.6\n")
    return ["--python-version-file", str(tmp_path / ".python-version"), str(req)]


def _fake_pip(monkeypatch, returncode, stderr=""):
    seen = {}

    def run(cmd, capture_output, text):
        seen["cmd"] = cmd
        return subprocess.CompletedProcess(cmd, returncode, stdout="", stderr=stderr)

    monkeypatch.setattr(check.subprocess, "run", run)
    return seen


def test_resolves_exit_0(tmp_path, monkeypatch, capsys):
    seen = _fake_pip(monkeypatch, 0)
    assert check.main(_setup(tmp_path)) == 0
    assert seen["cmd"][seen["cmd"].index("--python-version") + 1] == "3.11"
    assert "OK:" in capsys.readouterr().out


def test_does_not_resolve_exit_1_with_pips_reason(tmp_path, monkeypatch, capsys):
    _fake_pip(monkeypatch, 1, "ERROR: No matching distribution found for numpy==2.5.3")
    assert check.main(_setup(tmp_path)) == 1
    out = capsys.readouterr().out
    assert "FAIL:" in out and "Python 3.11" in out
    assert "No matching distribution found for numpy==2.5.3" in out
    assert "--only-binary" in out  # the wheel-only limit is named in the failure


def test_bad_version_file_exit_2(tmp_path, monkeypatch):
    _fake_pip(monkeypatch, 0)
    assert check.main(_setup(tmp_path, version="latest")) == 2


def test_missing_requirement_file_exit_2(tmp_path, monkeypatch):
    _fake_pip(monkeypatch, 0)
    (tmp_path / ".python-version").write_text("3.11.0")
    args = ["--python-version-file", str(tmp_path / ".python-version"), str(tmp_path / "nope.txt")]
    assert check.main(args) == 2


def test_default_files_are_both_backend_requirement_files():
    assert [p.relative_to(REPO_ROOT).as_posix() for p in check.REQUIREMENT_FILES] == [
        "backend/requirements.txt", "backend/requirements-dev.txt"]


# --- the check reports on every pull request (ST-61, v9.22, BLG-OPS-230) -------

def _workflow():
    return yaml.safe_load(
        (REPO_ROOT / ".github/workflows/requirements-resolve-pinned-python.yml").read_text())


def test_no_path_filter_can_leave_the_check_pending():
    on = _workflow()[True]
    for event in ("pull_request", "push"):
        assert not {"paths", "paths-ignore"} & set(on[event])


def test_the_runner_python_is_not_an_exact_patch():
    """setup-python has no 3.11.0 build for the current runner image, so asking for
    the exact pin would fail every run that has to resolve."""
    steps = _workflow()["jobs"]["requirements-resolve-pinned-python"]["steps"]
    setup = next(s for s in steps if "setup-python" in s.get("uses", ""))
    assert setup["with"] == {"python-version": "3.11"}


def _decide(tmp_path, changed, event="pull_request", base=True):
    """Run the workflow's own decision step in a repository whose last commit
    changes `changed`."""
    def git(*args):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args],
                       cwd=tmp_path, check=True, capture_output=True)
    git("init")
    if base:
        git("commit", "--allow-empty", "-m", "base")
    path = tmp_path / changed
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("x")
    git("add", "-A")
    git("commit", "-m", "change")
    step = next(s for s in _workflow()["jobs"]["requirements-resolve-pinned-python"]["steps"] if s.get("id") == "scope")
    output = tmp_path / "output"
    subprocess.run(["bash", "-e", "-c", step["run"]], cwd=tmp_path, check=True, capture_output=True,
                   env={**os.environ, "EVENT": event, "GITHUB_OUTPUT": str(output)})
    return output.read_text().strip()


@pytest.mark.parametrize("changed, resolve", [
    ("backend/requirements.txt", "true"),
    ("backend/requirements-dev.txt", "true"),
    ("backend/.python-version", "true"),
    ("scripts/check_requirements_resolve_pinned_python.py", "true"),
    (".github/workflows/requirements-resolve-pinned-python.yml", "true"),
    ("backend/main.py", "false"),
    ("docs/a.md", "false"),
])
def test_a_pull_request_resolves_only_when_it_could_change_the_answer(tmp_path, changed, resolve):
    assert _decide(tmp_path, changed) == f"resolve={resolve}"


def test_it_resolves_on_a_push_and_when_the_change_cannot_be_read(tmp_path):
    (tmp_path / "a").mkdir()
    (tmp_path / "b").mkdir()
    assert _decide(tmp_path / "a", "docs/a.md", event="push") == "resolve=true"
    assert _decide(tmp_path / "b", "docs/a.md", base=False) == "resolve=true"
