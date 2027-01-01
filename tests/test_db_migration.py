"""The migration workflow's rules (BLG-OPS-256): which files it accepts, what must be
true of the production environment, and that no job can reach production without it."""
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import db_migration as m  # noqa: E402

NAME = "20270101_001_add_note.sql"
HEADER = """-- Migration: 20270101_001_add_note.sql
-- Description: d
-- Author: a
-- Date: 2027-01-01
-- Reversible: {}
-- Risk assessment: Low
"""


@pytest.fixture
def write(tmp_path, monkeypatch):
    monkeypatch.setattr(m, "DIRECTORY", tmp_path)

    def _write(up, down="ALTER TABLE t DROP COLUMN note;", reversible="Yes"):
        (tmp_path / NAME).write_text(HEADER.format(reversible) + up)
        if down is not None:
            (tmp_path / NAME.replace(".sql", ".down.sql")).write_text(down)
        return NAME
    return _write


UP = "ALTER TABLE t ADD COLUMN note TEXT;"


def test_a_good_file_loads_and_its_checksum_covers_both_files(write):
    first = m.load(write(UP))[2]
    assert m.load(write(UP))[2] == first
    assert m.load(write(UP, down="ALTER TABLE t DROP COLUMN IF EXISTS note;"))[2] != first


@pytest.mark.parametrize("name", ["../x.sql", "20270101_001_a.sql; rm -rf /", "20270101_001_A.sql", "20270101_001_a.down.sql", "a.sql"])
def test_other_names_are_refused(name):
    with pytest.raises(m.Refused, match="name must look like"):
        m.load(name)


@pytest.mark.parametrize("sql", [
    UP + " COMMIT;", "BEGIN; " + UP, UP + "\n/* x */ rollback;", "CREATE INDEX CONCURRENTLY i ON t (a);",
    "VACUUM t;", "CREATE ROLE x;", "ALTER USER postgres PASSWORD 'x';", "COPY t FROM PROGRAM 'id';",
    "\\! id", UP + " END;", "SET ROLE x;", "-- only a comment",
])
def test_statements_that_leave_the_transaction_or_change_logins_are_refused(write, sql):
    with pytest.raises(m.Refused):
        m.load(write(sql))


@pytest.mark.parametrize("sql", [
    "DO $$ BEGIN UPDATE t SET a = 1; END $$;", "INSERT INTO t VALUES ('; COMMIT;');", UP + " -- then COMMIT;",
    "COMMENT ON COLUMN t.a IS 'it''s; begin';",
])
def test_those_words_in_text_or_a_function_body_are_fine(write, sql):
    assert m.load(write(sql))


def test_a_new_table_needs_row_level_security(write):
    with pytest.raises(m.Refused, match="row-level security"):
        m.load(write("CREATE TABLE n (id INT);"))
    assert m.load(write("CREATE TABLE n (id INT); ALTER TABLE n ENABLE ROW LEVEL SECURITY;"))


def test_reversible_and_the_rollback_file_must_agree(write, tmp_path):
    with pytest.raises(m.Refused, match="missing"):
        m.load(write(UP, down=None))
    with pytest.raises(m.Refused, match="there"):
        m.load(write(UP, reversible="No"))
    with pytest.raises(m.Refused, match="Yes or No"):
        m.load(write(UP, reversible="Conditional"))


def environment(**changes):
    return {"name": "production-database", "can_admins_bypass": False,
            "protection_rules": [{"type": "branch_policy"},
                                 {"type": "required_reviewers", "reviewers": [{"type": "User"}]}], **changes}


MAIN = {"branch_policies": [{"name": "main", "type": "branch"}]}


def test_a_protected_environment_passes():
    m.check_gate(environment(), MAIN)


@pytest.mark.parametrize("env, policies", [
    ({"message": "Not Found"}, MAIN),
    (environment(protection_rules=[]), MAIN),  # what GitHub makes for a missing one
    (environment(protection_rules=[{"type": "required_reviewers", "reviewers": []}]), MAIN),
    (environment(can_admins_bypass=True), MAIN),
    ({k: v for k, v in environment().items() if k != "can_admins_bypass"}, MAIN),
    (environment(), {"branch_policies": []}),
    (environment(), {"branch_policies": MAIN["branch_policies"] + [{"name": "exec/*"}]}),
    (environment(), {"branch_policies": [{"name": "main", "type": "tag"}]}),
])
def test_an_unprotected_environment_is_refused(env, policies):
    with pytest.raises(m.Refused):
        m.check_gate(env, policies)


@pytest.mark.parametrize("approvals, ok", [
    ([], False),
    ([{"state": "rejected", "environments": [{"name": "production-database"}]}], False),
    ([{"state": "approved", "environments": [{"name": "other"}]}], False),
    ([{"state": "approved", "environments": [{"name": "production-database"}]}], True),
])
def test_the_run_itself_must_be_approved(approvals, ok):
    if ok:
        m.check_approved(approvals)
    else:
        with pytest.raises(m.Refused):
            m.check_approved(approvals)


def test_an_old_backup_is_refused():
    old = (datetime.now(timezone.utc) - timedelta(hours=37)).isoformat()
    with pytest.raises(m.Refused, match="36 hours"):
        m.check_backup(old, "UNUSED")


def test_an_unexpected_error_does_not_print_its_text(monkeypatch, capsys):
    def boom(*_):
        raise RuntimeError("password=secret row=(1, AAPL)")
    monkeypatch.setattr(m, "check_backup", boom)
    assert m.main(["backup", "2027-01-01T00:00:00Z", "--url-env", "X"]) == 1
    assert "secret" not in capsys.readouterr().out


def _workflows():
    for path in sorted((ROOT / ".github" / "workflows").glob("*.y*ml")):
        yield path.name, yaml.safe_load(path.read_text())


def test_only_the_approved_job_names_the_production_login():
    users = [(name, job_id) for name, flow in _workflows() for job_id, job in flow["jobs"].items()
             if "MIGRATION_DATABASE_URL" in json.dumps(job) or "MIGRATION_DATABASE_URL" in json.dumps(flow.get("env", {}))]
    assert users == [("database-migration.yml", "production")]


def test_the_production_job_waits_for_approval_then_checks_before_it_changes_anything():
    jobs = dict(_workflows())["database-migration.yml"]["jobs"]
    job = jobs["production"]
    assert job["environment"] == m.ENVIRONMENT
    assert job["needs"] == ["check", "staging"] and jobs["staging"]["needs"] == ["check", "trial"]
    assert jobs["trial"]["needs"] == "check"
    text = [s.get("run", "") for s in job["steps"]]
    order = [next(i for i, t in enumerate(text) if word in t) for word in (" approved ", " backup ", '"$ACTION" "$FILE"')]
    assert order == sorted(order) and len(set(order)) == 3
    assert not any("secrets." in json.dumps(s) for s in job["steps"][:order[0] + 1])
    assert not any(s.get("continue-on-error") for j in jobs.values() for s in j["steps"])


def test_every_migration_in_the_repository_is_valid(monkeypatch):
    monkeypatch.setattr(m, "DIRECTORY", ROOT / "backend" / "migrations")
    for path in sorted((ROOT / "backend" / "migrations").glob("*.sql")):
        if path.name.endswith(".down.sql"):
            assert path.with_name(path.name.replace(".down.sql", ".sql")).is_file()
        else:
            m.load(path.name)
