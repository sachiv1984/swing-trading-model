"""main takes changes only through a pull request, and a database change names its
migration file (BLG-OPS-256)."""
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import check_migration_route as route  # noqa: E402


@pytest.fixture
def repo(tmp_path):
    """A clone on main with the hook on, one unpushed commit, and a stand-in for gh."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1", SECRET_SCAN="true",
               GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.com", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.com")
    work, fake = tmp_path / "work", tmp_path / "bin"
    fake.mkdir()
    (fake / "gh").write_text('#!/bin/sh\necho "$1 $2 $*" >> "$GH_LOG"\n'
                             'case "$2" in list) cat "$GH_OPEN" 2>/dev/null;; create) echo https://pr/1 | tee "$GH_OPEN";; esac\nexit 0\n')
    (fake / "gh").chmod(0o755)
    env.update(PATH=f"{fake}:{env['PATH']}", GH_LOG=str(tmp_path / "log"), GH_OPEN=str(tmp_path / "open"))

    def run(*args, cwd=work, ok=True):
        done = subprocess.run(args, cwd=cwd, env=env, capture_output=True, text=True)
        assert not ok or done.returncode == 0, done.stderr
        return done

    def commit(name):
        (work / name).write_text(name)
        run("git", "add", name)
        run("git", "-c", "core.hooksPath=/dev/null", "commit", "-q", "-m", f"[GOVERNANCE] Add {name}")
    run("git", "init", "-q", "--bare", "-b", "main", "origin.git", cwd=tmp_path)
    run("git", "clone", "-q", "origin.git", "work", cwd=tmp_path)
    run("git", "checkout", "-q", "-B", "main")
    commit("first")
    run("git", "push", "-q", "origin", "main")
    run("git", "config", "core.hooksPath", str(ROOT / ".githooks"))
    run.commit = commit
    run.log = lambda: (tmp_path / "log").read_text()
    return run


SEND = str(ROOT / "scripts" / "push_main.sh")


def test_a_direct_push_to_main_is_refused_and_names_the_command(repo):
    repo.commit("second")
    for target in ("main", "HEAD:main", "HEAD:refs/heads/main"):
        done = repo("git", "push", "origin", target, ok=False)
        assert done.returncode and "scripts/push_main.sh" in done.stderr
    repo("git", "push", "-q", "origin", "HEAD:refs/heads/exec/x")


def test_the_commits_go_to_one_pull_request_and_later_ones_join_it(repo):
    repo.commit("second")
    assert "https://pr/1" in repo(SEND).stdout
    repo.commit("third")
    repo(SEND)
    assert repo.log().count("pr create") == 2  # the log line names the command twice: one call
    assert "--title [GOVERNANCE] Add second" in repo.log() and "pr edit" in repo.log()
    head = repo("git", "rev-parse", "HEAD").stdout
    assert repo("git", "ls-remote", "origin", "refs/heads/governance/main-updates").stdout.split()[0] == head.strip()
    assert repo("git", "log", "--format=%s", "origin/main").stdout == "[GOVERNANCE] Add first\n"


def test_nothing_to_send_and_the_wrong_branch(repo):
    assert "Nothing to send" in repo(SEND).stdout
    repo("git", "checkout", "-q", "-b", "other")
    assert repo(SEND, ok=False).returncode == 1


def test_it_stops_when_github_is_ahead(repo):
    repo.commit("second")
    repo("git", "push", "-q", "--no-verify", "origin", "HEAD:refs/heads/main")
    repo("git", "reset", "-q", "--hard", "HEAD~1")
    repo.commit("third")
    done = repo(SEND, ok=False)
    assert done.returncode == 1 and "git merge" in done.stderr


@pytest.mark.parametrize("body, missing", [
    ("run the Up statement of `data_model.md` DS-52 in the Supabase SQL editor", True),
    ("`ALTER TABLE positions ADD COLUMN x INT;`", True),
    ("run the guarded delete on production", True),
    ("UPDATE positions SET x = 1;", True),
    ("run DS-36's Verification query and paste the rows: SELECT 1 FROM t", False),
    ("Create a free API key and set it on Render", False),
    ("`ALTER TABLE t ADD COLUMN x INT;` in `20270101_001_add_x.sql`", False),
    ("`ALTER TABLE t ADD COLUMN x INT;` made by `ensure_x_column()` at startup", False),
    ("CREATE ROLE reader LOGIN;\n**Migration route:** not possible: creates a login", False),
    ("CREATE ROLE reader LOGIN;\n**Migration route:** not possible:", True),
])
def test_a_database_change_by_hand_needs_a_route(body, missing):
    log = f"# Log\n\n## DEL-20270102-01\n{body}\n"
    assert route.without_route(log, "# Log\n") == (["DEL-20270102-01"] if missing else [])
    assert route.without_route(log + "more", log) == []  # records already there are left alone
