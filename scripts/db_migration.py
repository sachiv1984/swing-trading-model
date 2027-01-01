#!/usr/bin/env python3
"""Check, try, apply and roll back one database migration (BLG-OPS-256).

Run by .github/workflows/database-migration.yml; the rules are in
docs/ops/database_migration_governance.md. Database URLs come from the named
environment variable, never from the command line.

  check <file>                        validate the file; print its text and checksum
  gate <env.json> <policies.json>     the production environment is protected
  approved <approvals.json>           this run was approved for that environment
  backup <started-at> --url-env X     the last backup is recent enough
  trial <file> --source-env X --scratch-env Y
                                      copy the schema (no rows) and try the migration
  apply|rollback <file> --sha256 H --url-env X

Logs of a public repository are public and a Postgres message can quote a row, so
only the error code and object names are printed.
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ENVIRONMENT = "production-database"
DIRECTORY = Path("backend/migrations")
NAME = re.compile(r"\d{8}_\d{3}_[a-z0-9_]{1,50}\.sql")
FIELDS = ("Migration", "Description", "Author", "Date", "Reversible", "Risk assessment")
BACKUP_MAX_AGE = timedelta(hours=36)
LOCK_KEY = 256256  # one migration at a time, whoever starts it

LITERALS = re.compile(
    r"--[^\n]*|/\*.*?\*/|(\$\w*\$).*?\1|[eE]'(?:[^'\\]|\\.|'')*'|'(?:[^']|'')*'", re.S)
# Anything that ends the transaction, cannot run in one, or changes who can log in.
FORBIDDEN = re.compile(
    r"(?:^|;)\s*(commit|rollback|abort|begin|end|start\s+transaction|savepoint|release|prepare\s+transaction"
    r"|vacuum|copy|alter\s+system|set\s+(?:session|role)|reset|(?:create|alter|drop)\s+(?:role|user|database))\b"
    r"|\b(concurrently)\b|(\\)", re.I)


class Refused(Exception):
    """A rule was not met. The text is safe to print."""


def down_path(path):
    return path.with_name(path.name[:-4] + ".down.sql")


def bare(sql):
    """The SQL without comments, strings or function bodies."""
    return LITERALS.sub(" ", sql)


def _scan(path):
    sql = path.read_text(encoding="utf-8")
    code = bare(sql)
    if not code.strip(" \n\t;"):
        raise Refused(f"{path.name} has no statements")
    found = FORBIDDEN.search(code)
    if found:
        raise Refused(f"{path.name} uses '{next(g for g in found.groups() if g)}', which a migration may not")
    return sql, code


def load(name):
    """(path, reversible, sha256 of the up and down files together)."""
    if not NAME.fullmatch(name):
        raise Refused("the name must look like 20270101_001_short_description.sql")
    path = DIRECTORY / name
    if not path.is_file():
        raise Refused(f"{path} does not exist on this commit")
    sql, code = _scan(path)
    header = dict(re.findall(r"^-- ([A-Z][\w ]*): *(\S.*)$", sql, re.M))
    missing = [f for f in FIELDS if f not in header]
    if missing:
        raise Refused(f"header fields missing: {', '.join(missing)}")
    if header["Migration"] != name:
        raise Refused("the Migration header names another file")
    tables = set(re.findall(r"create\s+table\s+(?:if\s+not\s+exists\s+)?([\w.\"]+)", code, re.I))
    secured = set(re.findall(r"alter\s+table\s+(?:if\s+exists\s+)?([\w.\"]+)\s+enable\s+row\s+level\s+security", code, re.I))
    if tables - secured:
        raise Refused(f"row-level security is not enabled on: {', '.join(sorted(tables - secured))}")
    answer = header["Reversible"].split()[0].strip(".,").lower()
    if answer not in ("yes", "no"):
        raise Refused("Reversible must be Yes or No")
    down = down_path(path)
    if (answer == "yes") != down.is_file():
        raise Refused(f"Reversible is {answer}, but {down.name} is {'there' if down.is_file() else 'missing'}")
    digest = hashlib.sha256(path.read_bytes())
    if answer == "yes":
        _scan(down)
        digest.update(b"\0" + down.read_bytes())
    return path, answer == "yes", digest.hexdigest()


def check_gate(environment, policies):
    """Raise unless a run can only reach the production login with a person's approval."""
    if environment.get("name") != ENVIRONMENT:
        raise Refused(f"the environment {ENVIRONMENT} does not exist")
    reviewers = [r for rule in environment.get("protection_rules") or [] if rule.get("type") == "required_reviewers"
                 for r in rule.get("reviewers") or []]
    if not reviewers:
        raise Refused(f"{ENVIRONMENT} has no required reviewer")
    if environment.get("can_admins_bypass") is not False:
        raise Refused(f"administrators can bypass the rules of {ENVIRONMENT}")
    names = [(p.get("name"), p.get("type", "branch")) for p in policies.get("branch_policies") or []]
    if names != [("main", "branch")]:
        raise Refused(f"{ENVIRONMENT} must allow the main branch and nothing else")


def check_approved(approvals):
    if not any(a.get("state") == "approved" and ENVIRONMENT in [e.get("name") for e in a.get("environments") or []]
               for a in approvals):
        raise Refused(f"this run has no approval for {ENVIRONMENT}")


def connect(url_env):
    import psycopg2
    url = os.environ.get(url_env)
    if not url:
        raise Refused(f"{url_env} is not set")
    return psycopg2.connect(url, connect_timeout=15, application_name="database-migration")


def _applied(cur):
    """{file name: (sha256, applied_at)}; empty before the first migration."""
    cur.execute("SELECT to_regclass('migration_log.applied') IS NOT NULL")
    if not cur.fetchone()[0]:
        return {}
    cur.execute("SELECT filename, sha256, applied_at FROM migration_log.applied")
    return {name: (sha, at) for name, sha, at in cur.fetchall()}


def check_backup(started_at, url_env, now=None):
    started = datetime.fromisoformat(started_at.replace("Z", "+00:00"))
    now = now or datetime.now(timezone.utc)
    if now - started > BACKUP_MAX_AGE:
        raise Refused("the last successful backup is more than 36 hours old: run production-db-backup.yml first")
    with connect(url_env) as conn, conn.cursor() as cur:
        times = [at for _, at in _applied(cur).values()]
    conn.close()
    if times and started <= max(times):
        raise Refused("the last successful backup is older than the last migration: run production-db-backup.yml first")


def run(name, action, url_env, sha256=None, run_id=None):
    """Apply or roll back in one transaction, with its log row. Returns what was done."""
    path, reversible, actual = load(name)
    if sha256 and sha256 != actual:
        raise Refused("the file is not the one that was checked")
    if action == "rollback" and not reversible:
        raise Refused("this migration is not reversible")
    conn = connect(url_env)
    try:
        with conn.cursor() as cur:
            cur.execute("SET LOCAL lock_timeout = '5s'")
            cur.execute("SET LOCAL statement_timeout = '120s'")
            cur.execute("SELECT pg_advisory_xact_lock(%s)", (LOCK_KEY,))
            cur.execute("SELECT txid_current()")
            transaction = cur.fetchone()
            applied = _applied(cur)
            if name in applied and applied[name][0] != actual:
                raise Refused("a different version of this file was applied here before")
            if (name in applied) == (action == "apply"):
                conn.rollback()
                return "nothing to do: already applied" if action == "apply" else "nothing to do: not applied here"
            cur.execute("CREATE SCHEMA IF NOT EXISTS migration_log")
            cur.execute("""CREATE TABLE IF NOT EXISTS migration_log.applied (
                filename TEXT PRIMARY KEY, sha256 TEXT NOT NULL, run_id TEXT,
                applied_at TIMESTAMPTZ NOT NULL DEFAULT now())""")
            cur.execute("ALTER TABLE migration_log.applied ENABLE ROW LEVEL SECURITY")
            cur.execute((path if action == "apply" else down_path(path)).read_text(encoding="utf-8"))
            cur.execute("SELECT txid_current()")
            if cur.fetchone() != transaction:
                raise Refused("the file ended its own transaction: check this database by hand")
            if action == "apply":
                cur.execute("INSERT INTO migration_log.applied (filename, sha256, run_id) VALUES (%s, %s, %s)",
                            (name, actual, run_id))
            else:
                cur.execute("DELETE FROM migration_log.applied WHERE filename = %s", (name,))
        conn.commit()
        return "applied" if action == "apply" else "rolled back"
    finally:
        conn.close()  # an open transaction is rolled back


def _tool(name):
    return str(Path(os.environ["PG_BIN"]) / name) if os.environ.get("PG_BIN") else name


def dump_schema(url_env):
    """The public schema as SQL: definitions only, no rows, owners or grants."""
    done = subprocess.run(
        [_tool("pg_dump"), "--schema-only", "--schema=public", "--no-owner", "--no-acl", os.environ[url_env]],
        capture_output=True, text=True)
    if done.returncode:
        raise Refused(f"could not read the schema from {url_env}")
    # \restrict carries a random key; the public schema itself already exists; a server
    # older than 17 does not know transaction_timeout.
    return "\n".join(line for line in done.stdout.splitlines()
                     if not re.match(r"\\(un)?restrict |CREATE SCHEMA public;|COMMENT ON SCHEMA public |SET transaction_timeout |-- Dumped ", line))


def copy_schema(source_env, scratch_env):
    conn = connect(scratch_env)
    with conn, conn.cursor() as cur:
        cur.execute("SELECT count(*) FROM pg_tables WHERE schemaname = 'public'")
        if cur.fetchone()[0]:
            raise Refused("the scratch database is not empty")
        cur.execute("CREATE SCHEMA IF NOT EXISTS extensions")
        for extension in ("uuid-ossp", "pgcrypto"):
            cur.execute(f'CREATE EXTENSION IF NOT EXISTS "{extension}" WITH SCHEMA extensions')
        for role in ("anon", "authenticated", "service_role"):
            cur.execute("SELECT 1 FROM pg_roles WHERE rolname = %s", (role,))
            if not cur.fetchone():
                cur.execute(f"CREATE ROLE {role}")
    conn.close()
    done = subprocess.run([_tool("psql"), os.environ[scratch_env], "-X", "-q", "-v", "ON_ERROR_STOP=1",
                           "-v", "VERBOSITY=sqlstate"], input=dump_schema(source_env), capture_output=True, text=True)
    if done.returncode:
        raise Refused("the schema did not load into the scratch database: "
                      + ", ".join(re.findall(r"ERROR: +([0-9A-Z]{5})", done.stderr)[:3]))


def trial(name, action, source_env, scratch_env):
    """Forward, back and forward again on a copy of the real schema."""
    _, reversible, sha256 = load(name)
    copy_schema(source_env, scratch_env)
    if action == "rollback":
        # The source already has the migration, so the copy's log must say so.
        conn = connect(scratch_env)
        with conn, conn.cursor() as cur:
            cur.execute("CREATE SCHEMA migration_log")
            cur.execute("CREATE TABLE migration_log.applied (filename TEXT PRIMARY KEY, sha256 TEXT NOT NULL,"
                        " run_id TEXT, applied_at TIMESTAMPTZ NOT NULL DEFAULT now())")
            cur.execute("INSERT INTO migration_log.applied (filename, sha256) VALUES (%s, %s)", (name, sha256))
        conn.close()
    there, back = ("apply", "rollback") if action == "apply" else ("rollback", "apply")
    before = dump_schema(scratch_env)
    run(name, there, scratch_env)
    after = dump_schema(scratch_env)
    if not reversible:
        return "applied to a copy of the schema; it has no rollback, so none was tested"
    run(name, back, scratch_env)
    if dump_schema(scratch_env) != before:
        raise Refused("undoing it does not give back the schema it started from")
    run(name, there, scratch_env)
    if dump_schema(scratch_env) != after:
        raise Refused("running it a second time gives a different schema")
    return "forward, back and forward again on a copy of the schema: all matched"


def show(name, out):
    path, reversible, sha256 = load(name)
    for file in [path] + ([down_path(path)] if reversible else []):
        print(f"### {file.name}\n\n````sql\n{file.read_text(encoding='utf-8').rstrip()}\n````\n", file=out)
    print(f"Checksum: `{sha256}`\n", file=out)
    if not reversible:
        print("**This migration cannot be undone.**\n", file=out)
    return sha256


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("check").add_argument("file")
    gate = commands.add_parser("gate")
    gate.add_argument("environment")
    gate.add_argument("policies")
    commands.add_parser("approved").add_argument("approvals")
    backup = commands.add_parser("backup")
    backup.add_argument("started_at")
    backup.add_argument("--url-env", required=True)
    attempt = commands.add_parser("trial")
    attempt.add_argument("file")
    attempt.add_argument("--action", choices=("apply", "rollback"), default="apply")
    attempt.add_argument("--source-env", required=True)
    attempt.add_argument("--scratch-env", required=True)
    for action in ("apply", "rollback"):
        command = commands.add_parser(action)
        command.add_argument("file")
        command.add_argument("--sha256", required=True)
        command.add_argument("--url-env", required=True)
    args = parser.parse_args(argv)

    def read(path):
        return json.loads(Path(path).read_text(encoding="utf-8"))

    try:
        if args.command == "check":
            show(args.file, sys.stdout)
        elif args.command == "gate":
            check_gate(read(args.environment), read(args.policies))
            print(f"{ENVIRONMENT} is protected")
        elif args.command == "approved":
            check_approved(read(args.approvals))
            print("this run was approved")
        elif args.command == "backup":
            check_backup(args.started_at, args.url_env)
            print("the last backup is recent enough")
        elif args.command == "trial":
            print(trial(args.file, args.action, args.source_env, args.scratch_env))
        else:
            print(run(args.file, args.command, args.url_env, args.sha256, os.environ.get("GITHUB_RUN_ID")))
    except Refused as error:
        print(f"::error::{error}")
        return 1
    except Exception as error:  # psycopg2 messages can quote a row or the login
        diag = getattr(error, "diag", None)
        names = [getattr(diag, f, None) for f in ("table_name", "column_name", "constraint_name")]
        print(f"::error::{type(error).__name__} {getattr(error, 'pgcode', None) or ''} "
              f"{' '.join(n for n in names if n)}".rstrip() + " (nothing was changed by this step)")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
