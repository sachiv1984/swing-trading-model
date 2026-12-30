"""
ST-67 (EPIC-05, v9.22, BLG-SEC-53): scripts/pre_pr_secret_scan.sh, which CI's
Secret Scan runs, scans every commit of a pull request or push.

The repositories are made in a temporary folder and the planted token is assembled
at run time, so this file does not trip the scan itself. The scans are skipped when
gitleaks is not installed; secret-scanning.yml installs it and runs this file.
"""
import os
import random
import shutil
import string
import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).parent.parent
SCRIPT = ROOT / "scripts" / "pre_pr_secret_scan.sh"
HAS_GITLEAKS = shutil.which("gitleaks") or (Path.home() / ".local/bin/gitleaks").exists()
needs_gitleaks = pytest.mark.skipif(not HAS_GITLEAKS, reason="gitleaks not installed (scripts/install_gitleaks.sh)")

TOKEN = "ghp_" + "".join(random.Random(67).choices(string.ascii_letters + string.digits, k=36))


class Repo:
    def __init__(self, path):
        self.path = path
        path.mkdir()
        # Git's own environment must not leak in when a hook runs the tests.
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.git("init", "-q", "-b", "main")
        for key, value in (("user.email", "t@example.com"), ("user.name", "t"), ("core.hooksPath", "/dev/null")):
            self.git("config", key, value)
        shutil.copy(ROOT / ".gitleaks.toml", path)
        self.commit("base")
        self.mark_origin_main()

    def git(self, *args, check=True):
        return subprocess.run(["git", *args], cwd=self.path, env=self.env, check=check,
                              capture_output=True, text=True).stdout.strip()

    def commit(self, text, name="notes.txt"):
        (self.path / name).write_text(text + "\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "change")
        return self.git("rev-parse", "HEAD")

    def mark_origin_main(self):
        self.git("update-ref", "refs/remotes/origin/main", "main")

    def scan(self, *args):
        return subprocess.run(["bash", str(SCRIPT), *args], cwd=self.path, env=self.env,
                              capture_output=True, text=True)


@pytest.fixture
def repo(tmp_path):
    return Repo(tmp_path / "repo")


def _branch(repo, commits, secret_at=None):
    # fast-import makes all the commits in one git call.
    stream = ""
    for n in range(1, commits + 1):
        text = (f'token = "{TOKEN}"' if n == secret_at else f"line {n}") + "\n"
        stream += (f"commit refs/heads/work\ncommitter t <t@example.com> {1800000000 + n} +0000\ndata 6\nchange\n"
                   + ("from refs/heads/main\n" if n == 1 else "")
                   + f"M 100644 inline notes.txt\ndata {len(text)}\n{text}\n")
    subprocess.run(["git", "fast-import", "--quiet"], cwd=repo.path, env=repo.env, check=True, input=stream, text=True)
    repo.git("checkout", "-q", "work")


@needs_gitleaks
@pytest.mark.parametrize("secret_at", [1, 31, 34])
def test_a_secret_in_any_commit_fails_even_when_a_later_commit_removes_it(repo, secret_at):
    _branch(repo, 35, secret_at)
    result = repo.scan("main")
    assert result.returncode == 1, result.stdout + result.stderr
    assert "(35 commits)" in result.stdout
    assert TOKEN not in result.stdout + result.stderr


@needs_gitleaks
def test_a_clean_branch_of_35_commits_passes(repo):
    _branch(repo, 35)
    assert repo.scan("main").returncode == 0


@needs_gitleaks
def test_a_branch_with_only_an_empty_commit_passes(repo):
    repo.git("checkout", "-q", "-b", "work")
    repo.git("commit", "-q", "--allow-empty", "-m", "retrigger")
    assert repo.scan("main").returncode == 0


@needs_gitleaks
def test_a_secret_typed_into_a_merge_fails(repo):
    _branch(repo, 1)
    repo.git("checkout", "-q", "main")
    repo.commit("a line that conflicts")
    repo.mark_origin_main()
    repo.git("checkout", "-q", "work")
    repo.git("merge", "main", check=False)
    repo.commit(f'token = "{TOKEN}"')
    assert len(repo.git("rev-list", "--parents", "-1", "HEAD").split()) == 3
    assert repo.scan("main").returncode == 1


@needs_gitleaks
def test_a_push_range_includes_the_commits_of_a_merged_branch(repo):
    before = repo.git("rev-parse", "main")
    _branch(repo, 33, secret_at=32)
    repo.git("checkout", "-q", "main")
    repo.git("merge", "-q", "--no-ff", "-m", "merge", "work")
    after = repo.git("rev-parse", "main")
    assert repo.scan("--range", f"{before}..{after}").returncode == 1


@needs_gitleaks
@pytest.mark.parametrize("args", [
    ("--range",), ("--range", "HEAD"), ("--range", "--all..HEAD"),
    ("--range", "0" * 40 + "..HEAD"), ("no-such-branch",)])
def test_a_range_that_cannot_be_read_is_not_a_pass(repo, args):
    assert repo.scan(*args).returncode == 3


@needs_gitleaks
def test_one_full_sha_scans_everything_up_to_it(repo):
    _branch(repo, 3, secret_at=1)
    assert repo.scan("--range", repo.git("rev-parse", "HEAD")).returncode == 1


@needs_gitleaks
@pytest.mark.parametrize("fault", ["echo 'fatal: unknown value for --diff-merges: remerge' >&2; exit 128",
                                   "echo 'warning: something' >&2"])
def test_a_git_error_inside_the_scan_is_not_a_pass(repo, tmp_path, fault):
    """gitleaks exits 0, having scanned nothing, when git log writes to stderr."""
    _branch(repo, 2, secret_at=1)
    folder = tmp_path / "bin"
    folder.mkdir()
    fake = folder / "git"
    fake.write_text(f'#!/bin/bash\ncase "$*" in *" log "*|log\\ *) {fault};; esac\nexec {shutil.which("git")} "$@"\n')
    fake.chmod(0o755)
    repo.env["PATH"] = f"{folder}:{repo.env['PATH']}"
    result = repo.scan("main")
    assert result.returncode in (1, 4), result.stdout
    assert "clean" not in result.stdout


def test_ci_scans_the_whole_history_with_the_script():
    job = yaml.safe_load((ROOT / ".github/workflows/secret-scanning.yml").read_text())["jobs"]["secret-scan"]
    checkout, *_, scan = job["steps"]
    assert checkout["with"]["fetch-depth"] == 0
    assert 'pre_pr_secret_scan.sh "$BASE_BRANCH"' in scan["run"]
    assert '--range "${BEFORE}..${AFTER}"' in scan["run"]
    assert '--range "$AFTER"' in scan["run"]
    assert not any("gitleaks-action" in str(step.get("uses")) for step in job["steps"])
