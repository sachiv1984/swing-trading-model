#!/usr/bin/env python3
"""Fail when a backend CREATE TABLE has no matching row-level security step.

BLG-BE-247 (ST-11, EPIC-02, v9.20). Every public table the backend creates
must have row-level security (RLS) on, or Supabase's REST API can read and
write it with the project's public key (decision: docs/specs/data_model.md
DS-46). The backend turns RLS on at runtime with ``db_rls.enable_rls(cur,
"<table>")`` straight after each ``CREATE TABLE``.

What it checks: every ``.execute(...)`` call in ``backend/**/*.py`` whose SQL
string contains ``CREATE TABLE [IF NOT EXISTS] <name>`` must be followed, later
in the same statement block (same function body and branch), by a bare
``enable_rls(<cursor>, "<name>")`` statement or a bare ``.execute(...)`` whose
SQL contains ``ALTER TABLE <name> ENABLE ROW LEVEL SECURITY``. A step before the
CREATE (it finds no table yet), in another function, or nested in an ``if`` or
loop (it may not run) does not count.

Skipped: ``backend/mutants/`` (mutation-testing copies), ``backend/tests/``,
virtualenvs, and ``CREATE TEMP``/``TEMPORARY TABLE`` (session-only, never in
``public``).

What it cannot see: SQL built at runtime from a variable or f-string whose
table name is not a literal, SQL run from files outside ``backend/`` (e.g.
migrations applied by hand from ``docs/specs/data_model.md``), and tables
created by Supabase or the dashboard. The live check for those is
``SELECT tablename FROM pg_tables WHERE schemaname = 'public' AND NOT
rowsecurity;`` (data_model.md DS-46).

Usage: python3 scripts/check_backend_rls.py [backend_root]
Exit 0 when every CREATE TABLE has its RLS step, 1 otherwise (each miss is
named as file:line table).
"""

from __future__ import annotations

import ast
import re
import sys
from pathlib import Path

CREATE_RE = re.compile(
    r"CREATE\s+(?!TEMP\b|TEMPORARY\b)(?:UNLOGGED\s+)?TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?"
    r"(?:public\.)?\"?([A-Za-z_][A-Za-z0-9_]*)\"?",
    re.IGNORECASE,
)
ALTER_RLS_RE = re.compile(
    r"ALTER\s+TABLE\s+(?:IF\s+EXISTS\s+)?(?:ONLY\s+)?(?:public\.)?\"?([A-Za-z_][A-Za-z0-9_]*)\"?"
    r"\s+ENABLE\s+ROW\s+LEVEL\s+SECURITY",
    re.IGNORECASE,
)
SKIP_PARTS = {"mutants", "tests", ".venv", "venv", "__pycache__", "site-packages"}


def _strings(node: ast.AST):
    for sub in ast.walk(node):
        if isinstance(sub, ast.Constant) and isinstance(sub.value, str):
            yield sub.value


def _is_execute(node: ast.AST) -> bool:
    return (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "execute"
        and bool(node.args)
    )


def _rls_step_table(stmt: ast.stmt) -> set[str]:
    """Tables a statement switches RLS on for, when it is a bare
    ``enable_rls(cur, "<t>")`` call or a bare ``.execute("ALTER TABLE <t>
    ENABLE ROW LEVEL SECURITY")``. Anything nested (an ``if``, a loop) does not
    count: it might not run."""
    if not isinstance(stmt, ast.Expr) or not isinstance(stmt.value, ast.Call):
        return set()
    call = stmt.value
    func = call.func
    if (
        ((isinstance(func, ast.Name) and func.id == "enable_rls")
         or (isinstance(func, ast.Attribute) and func.attr == "enable_rls"))
        and len(call.args) >= 2
        and isinstance(call.args[1], ast.Constant)
        and isinstance(call.args[1].value, str)
    ):
        return {call.args[1].value.lower()}
    if _is_execute(call):
        return {m.group(1).lower() for s in _strings(call.args[0]) for m in ALTER_RLS_RE.finditer(s)}
    return set()


def created_tables(path: Path) -> set[str]:
    """Table names created by an .execute(...) CREATE TABLE in this file."""
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    return {
        m.group(1).lower()
        for n in ast.walk(tree)
        if _is_execute(n)
        for s in _strings(n.args[0])
        for m in CREATE_RE.finditer(s)
    }


def check_file(path: Path) -> list[tuple[int, str]]:
    """Each CREATE TABLE must be followed, later in the same statement block
    (same function body, same branch), by a bare RLS step for that table. A
    step before the CREATE finds no table; one inside a nested ``if`` or loop
    may not run; neither counts."""
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    misses: list[tuple[int, str]] = []
    for node in ast.walk(tree):
        for field in ("body", "orelse", "finalbody", "handlers"):
            block = getattr(node, field, None)
            if not isinstance(block, list):
                continue
            for i, stmt in enumerate(block):
                if not isinstance(stmt, ast.stmt) or isinstance(
                    stmt, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
                ):
                    continue
                # CREATE TABLEs executed by this statement itself, not by a
                # nested block (those are checked against their own block).
                calls = []
                if isinstance(stmt, ast.Expr):
                    calls = [stmt.value]
                elif isinstance(stmt, (ast.Assign, ast.AnnAssign, ast.Return)) and stmt.value is not None:
                    calls = [stmt.value]
                for call in calls:
                    if not _is_execute(call):
                        continue
                    later = set().union(*(_rls_step_table(s) for s in block[i + 1:])) if block[i + 1:] else set()
                    for s in _strings(call.args[0]):
                        for m in CREATE_RE.finditer(s):
                            if m.group(1).lower() not in later:
                                misses.append((call.lineno, m.group(1).lower()))
    return sorted(misses)


def iter_backend_files(root: Path):
    for path in sorted(root.rglob("*.py")):
        if SKIP_PARTS & set(path.relative_to(root).parts):
            continue
        yield path


def main(argv: list[str]) -> int:
    root = Path(argv[1]) if len(argv) > 1 else Path(__file__).resolve().parent.parent / "backend"
    misses = []
    checked = 0
    for path in iter_backend_files(root):
        file_misses = check_file(path)
        checked += 1
        misses += [(path, line, table) for line, table in file_misses]
    if misses:
        print("CREATE TABLE without a row-level security step (BLG-BE-247, data_model.md DS-46):")
        for path, line, table in misses:
            print(f"  {path}:{line} {table}: add enable_rls(cur, \"{table}\") after the CREATE TABLE")
        return 1
    print(f"check_backend_rls: every backend CREATE TABLE enables row-level security ({checked} files checked)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
