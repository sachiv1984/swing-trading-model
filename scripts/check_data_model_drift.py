#!/usr/bin/env python3
"""
Read-only live-schema vs docs/specs/data_model.md drift detector
(ST-28, EPIC-05, v9.9, BLG-SPEC-157).

v9.5 found 5 live-vs-spec divergences by hand (BLG-SPEC-148/149/150/151/154:
missing index, documented-but-missing column, undocumented live columns,
a nullable mismatch, an undocumented CHECK constraint). This script
mechanises that comparison so it can be re-run instead of re-derived by hand:

- Parses each "## N. <Table Name> Table" section's CREATE TABLE block (for
  the table name) and its "### Fields" markdown table (for the documented
  column set + nullability).
- Parses every `CREATE [UNIQUE] INDEX [IF NOT EXISTS] <name>` statement in
  the whole document for documented index names.
- Parses every `ADD CONSTRAINT <name> CHECK (...)` statement for documented
  named CHECK constraints.
- Against a read-only DATABASE_URL, queries information_schema.columns,
  pg_indexes, and pg_constraint for the live state, and reports:
    - undocumented live columns (live, not in the Fields table)
    - missing columns (documented, not live)
    - nullable mismatches (documented vs live disagree)
    - missing indexes (documented CREATE INDEX name not found live)
    - missing CHECK constraints (documented ADD CONSTRAINT name not found live)
    - default mismatches (ST-37, EPIC-06, v9.13, BLG-SPEC-184): a column's
      `DEFAULT` in its section's CREATE TABLE block disagrees with the live
      `column_default`, including a documented default with none live
      (`fees_paid DEFAULT 0`, found by hand in v9.9) and the reverse.
      Postgres casts and quoting are normalised first, so `0` vs
      `0::numeric` and `'[]'::jsonb` vs `'[]'` match. Only columns listed
      in the CREATE TABLE block are compared; a column added later by
      ALTER TABLE has no documented default to compare. Every table with a
      documented CREATE TABLE default is compared, including tables with
      no "## N. <Name> Table" section (ST-24, v9.20); those get only the
      default comparison.

Runs read-only wherever DATABASE_URL is available; refuses to run any
write statement itself regardless of the connected role's privileges.

Index and CHECK names are read from forward SQL only (ST-20, EPIC-07, v9.17,
BLG-QA-223): SQL under a `### Down Migration` heading or in a `Reversible:`
rollback is skipped, because it recreates the schema from before a migration
(e.g. `idx_trade_plans_ticker`, replaced by `idx_trade_plans_ticker_upper`).

Usage:
    python3 scripts/check_data_model_drift.py docs/specs/data_model.md
    python3 scripts/check_data_model_drift.py docs/specs/data_model.md --json

Keeping a run's output: any run used for triage is saved with `--json` to
`docs/ops/data_model_drift_runs/<YYYY-MM-DD>_<environment>.json` (for example
`2026-11-13_staging.json`) and committed with the triage that uses it. The
triage cites that file, so every finding can be named later (the v9.9 run kept
no output, and 3 of its 11 names could not be recovered at v9.12).
"""
import argparse
import decimal
import json
import os
import re
import sys
from pathlib import Path

TABLE_SECTION_RE = re.compile(r"^##\s+\d+\.\s+(.+?)\s+Table\s*$", re.M)
CREATE_TABLE_NAME_RE = re.compile(r"CREATE TABLE\s+(\w+)\s*\(", re.I)
FIELDS_TABLE_ROW_RE = re.compile(
    r"^\|\s*([A-Za-z_][\w]*)\s*\|\s*([^|]+?)\s*\|\s*(YES|NO)\s*\|", re.M
)
# (?!IF\b): prose such as "CREATE INDEX IF NOT EXISTS`" (no space after
# EXISTS) must not yield the name "IF" (found by the ST-20 staging run, v9.17).
INDEX_RE = re.compile(r"CREATE\s+(?:UNIQUE\s+)?INDEX\s+(?:IF NOT EXISTS\s+)?(?!IF\b)(\w+)", re.I)
CHECK_CONSTRAINT_RE = re.compile(r"ADD CONSTRAINT\s+(\w+)\s+CHECK", re.I)

# ST-37 (BLG-SPEC-184): column defaults.
TABLE_CONSTRAINT_WORDS = {"PRIMARY", "UNIQUE", "CONSTRAINT", "FOREIGN", "CHECK", "EXCLUDE"}
SERIAL_TYPES = {"SERIAL", "BIGSERIAL", "SMALLSERIAL"}
COLUMN_DEFAULT_RE = re.compile(
    r"\bDEFAULT\s+(.+?)(?:\s+(?:NOT\s+NULL|NULL|PRIMARY\s+KEY|REFERENCES|UNIQUE|CHECK|CONSTRAINT|GENERATED|COLLATE)\b.*)?$",
    re.I | re.S,
)
QUOTED_RE = re.compile(r"'(?:[^']|'')*'")
# Group 1 is a quoted literal; otherwise the match is a comment.
QUOTED_OR_COMMENT_RE = re.compile(r"('(?:[^']|'')*')|--[^\n]*")
EMPTY_ARRAY_RE = re.compile(r"array\s*\[\s*\]", re.I)
CAST_RE = re.compile(
    r"::\s*\"?[A-Za-z_]\w*\"?"
    r"(?:\s+(?:varying|precision|with(?:out)?\s+time\s+zone))*"
    r"(?:\s*\(\s*\d+(?:\s*,\s*\d+)?\s*\))?(?:\[\])?",
    re.I,
)


def parse_table_sections(text: str):
    """Return {table_name: {field: nullable_bool}} for each '## N. X Table' section."""
    headers = list(re.finditer(r"^##\s+\d+\.\s+.+?\s+Table\s*$", text, re.M))
    tables = {}
    for i, m in enumerate(headers):
        start = m.end()
        end = headers[i + 1].start() if i + 1 < len(headers) else len(text)
        block = text[start:end]
        name_m = CREATE_TABLE_NAME_RE.search(block)
        if not name_m:
            continue
        table_name = name_m.group(1)
        fields_idx = block.find("### Fields")
        fields_block = block[fields_idx:] if fields_idx != -1 else block
        next_heading = re.search(r"\n#{2,3}\s", fields_block[1:])
        if next_heading:
            fields_block = fields_block[: next_heading.start() + 1]
        fields = {}
        for row in FIELDS_TABLE_ROW_RE.finditer(fields_block):
            field, _type, nullable = row.groups()
            if field.lower() in ("field", "---", "-------"):
                continue
            fields[field] = (nullable == "YES")
        if fields:
            tables[table_name] = fields
    return tables


def _strip_sql_comments(sql: str) -> str:
    """Drop `--` comments, leaving a `--` inside a quoted literal alone
    (ST-68, v9.21). A quoted literal is matched first, so an apostrophe
    inside a comment never opens one."""
    return QUOTED_OR_COMMENT_RE.sub(lambda m: m.group(1) or "", sql)


def _create_table_columns(block: str, open_paren: int):
    """Split the CREATE TABLE column list starting at block[open_paren] into
    top-level definitions (commas inside parentheses or quotes do not split)."""
    body = _strip_sql_comments(block[open_paren + 1:])
    parts, depth, current, quoted = [], 0, [], False
    for ch in body:
        if ch == "'":
            quoted = not quoted
        elif not quoted and ch == "(":
            depth += 1
        elif not quoted and ch == ")":
            if depth == 0:
                break
            depth -= 1
        elif not quoted and ch == "," and depth == 0:
            parts.append("".join(current).strip())
            current = []
            continue
        current.append(ch)
    parts.append("".join(current).strip())
    return [p for p in parts if p]


def parse_documented_defaults(text: str):
    """Return {table_name: {column: default_expr_or_None}} from each
    '## N. X Table' section's CREATE TABLE block. SERIAL types are recorded
    as a nextval() default, which is what Postgres creates for them."""
    headers = list(re.finditer(r"^##\s+\d+\.\s+.+?\s+Table\s*$", text, re.M))
    tables = {}
    for i, m in enumerate(headers):
        end = headers[i + 1].start() if i + 1 < len(headers) else len(text)
        block = text[m.end():end]
        name_m = CREATE_TABLE_NAME_RE.search(block)
        if not name_m:
            continue
        columns = {}
        for definition in _create_table_columns(block, name_m.end() - 1):
            words = definition.split()
            if len(words) < 2 or words[0].upper() in TABLE_CONSTRAINT_WORDS:
                continue
            if words[1].upper() in SERIAL_TYPES:
                columns[words[0]] = "nextval()"
                continue
            d = COLUMN_DEFAULT_RE.search(definition)
            columns[words[0]] = d.group(1).strip() if d else None
        if columns:
            tables[name_m.group(1)] = columns
    return tables


def _strip_parens(s: str) -> str:
    while s.startswith("(") and s.endswith(")"):
        inner, depth = s[1:-1], 0
        for ch in inner:
            depth += {"(": 1, ")": -1}.get(ch, 0)
            if depth < 0:
                return s
        s = inner.strip()
    return s


def normalize_default(expr):
    """Canonical form of a column default for comparison, or None for no
    default. Drops ::type casts outside quotes, unquotes a bare literal,
    compares numbers numerically (NaN and Infinity by name, whatever their
    spelling: a Decimal NaN never equals itself), lower-cases unquoted SQL, treats
    CURRENT_TIMESTAMP as now(), any nextval(...) as one sequence default and
    ARRAY[] as '{}'."""
    if expr is None:
        return None
    s = _strip_parens(expr.strip())
    pieces, last = [], 0
    for q in QUOTED_RE.finditer(s):
        pieces.append(CAST_RE.sub("", s[last:q.start()]).lower())
        pieces.append(q.group(0))
        last = q.end()
    pieces.append(CAST_RE.sub("", s[last:]).lower())
    s = _strip_parens("".join(pieces).strip())
    if s in ("", "null"):
        return None
    if s.startswith("nextval("):
        return ("expr", "nextval()")
    if s == "current_timestamp":
        s = "now()"
    if EMPTY_ARRAY_RE.fullmatch(s):
        s = "'{}'"
    if QUOTED_RE.fullmatch(s):
        s = s[1:-1].replace("''", "'")
        kind = "str"
    else:
        kind = "expr"
    try:
        number = decimal.Decimal(s)
    except decimal.InvalidOperation:
        return (kind, s)
    return ("num", number if number.is_finite() else str(number))


def default_mismatches(documented: dict, live: dict):
    """Columns present in both whose normalised defaults differ.
    documented/live map column -> raw default expression (or None)."""
    return [
        {"column": c, "documented_default": documented[c], "live_default": live[c]}
        for c in sorted(set(documented) & set(live))
        if normalize_default(documented[c]) != normalize_default(live[c])
    ]


# ST-20 (EPIC-07, v9.17, BLG-QA-223): rollback SQL describes the schema
# *before* a migration, so names in it are not expected live.
DOWN_MIGRATION_HEADING_RE = re.compile(r"^#+\s+Down Migration\b", re.I)
HEADING_RE = re.compile(r"^#+\s")
REVERSIBLE_RE = re.compile(r"^\s*(?:\*\*)?Reversible:", re.I)
FENCE_RE = re.compile(r"^\s*```")


def strip_rollback_sql(text: str) -> str:
    """Return `text` without its rollback SQL, for index and CHECK name parsing.

    Removed:
    - everything under a `### Down Migration` heading, up to the next heading;
    - a line starting `Reversible:` (or `**Reversible:**`), which may carry
      the rollback SQL inline; when the line has nothing after the marker,
      also the fenced code block that follows it (if the next non-blank
      line opens one).
    """
    lines = text.splitlines()
    kept = []
    i = 0
    in_down = False
    while i < len(lines):
        line = lines[i]
        if HEADING_RE.match(line):
            in_down = bool(DOWN_MIGRATION_HEADING_RE.match(line))
            kept.append(line)
            i += 1
            continue
        if in_down:
            i += 1
            continue
        if REVERSIBLE_RE.match(line):
            i += 1
            rest = REVERSIBLE_RE.sub("", line, count=1).replace("**", "").strip()
            if rest:  # rollback given inline (or prose); the next block is not rollback SQL
                continue
            j = i
            while j < len(lines) and not lines[j].strip():
                j += 1
            if j < len(lines) and FENCE_RE.match(lines[j]):
                j += 1
                while j < len(lines) and not FENCE_RE.match(lines[j]):
                    j += 1
                i = j + 1  # past the closing fence
            continue
        kept.append(line)
        i += 1
    return "\n".join(kept)


def parse_index_names(text: str):
    return sorted(set(INDEX_RE.findall(strip_rollback_sql(text))))


def parse_check_constraint_names(text: str):
    return sorted(set(CHECK_CONSTRAINT_RE.findall(strip_rollback_sql(text))))


def run_live_checks(tables, index_names, check_names, documented_defaults=None):
    import psycopg2  # local import: only needed when DATABASE_URL is set

    conn = psycopg2.connect(os.environ["DATABASE_URL"])
    try:
        cur = conn.cursor()
        report = {"tables": {}, "missing_indexes": [], "missing_check_constraints": []}

        # ST-24 (EPIC-04, v9.20, BLG-SPEC-208): defaults are documented in
        # CREATE TABLE blocks of tables that have no "## N. <Name> Table"
        # section (e.g. settings, signals), so loop over both. A table known
        # only from its defaults gets the default comparison alone: it has no
        # Fields table to compare columns or nullability against. The first
        # live run found settings' three default mismatches only this way.
        defaults_by_table = documented_defaults or {}
        all_tables = list(tables) + sorted(set(defaults_by_table) - set(tables))
        for table_name in all_tables:
            documented = tables.get(table_name)
            cur.execute(
                "SELECT column_name, is_nullable, column_default FROM information_schema.columns "
                "WHERE table_schema = 'public' AND table_name = %s",
                (table_name,),
            )
            rows = cur.fetchall()
            live = {row[0]: (row[1] == "YES") for row in rows}
            live_defaults = {row[0]: row[2] for row in rows}
            if not live:
                continue  # table not found live (not this script's concern here)

            if documented is None:
                undocumented, missing, nullable_mismatches = [], [], []
            else:
                undocumented = sorted(set(live) - set(documented))
                missing = sorted(set(documented) - set(live))
                nullable_mismatches = [
                    {"column": c, "documented_nullable": documented[c], "live_nullable": live[c]}
                    for c in sorted(set(documented) & set(live))
                    if documented[c] != live[c]
                ]
            defaults = default_mismatches(defaults_by_table.get(table_name, {}), live_defaults)
            if undocumented or missing or nullable_mismatches or defaults:
                report["tables"][table_name] = {
                    "undocumented_live_columns": undocumented,
                    "missing_columns": missing,
                    "nullable_mismatches": nullable_mismatches,
                    "default_mismatches": defaults,
                }

        if index_names:
            cur.execute(
                "SELECT indexname FROM pg_indexes WHERE schemaname = 'public' AND indexname = ANY(%s)",
                (index_names,),
            )
            found = {row[0] for row in cur.fetchall()}
            report["missing_indexes"] = sorted(set(index_names) - found)

        if check_names:
            cur.execute(
                "SELECT conname FROM pg_constraint WHERE contype = 'c' AND conname = ANY(%s)",
                (check_names,),
            )
            found = {row[0] for row in cur.fetchall()}
            report["missing_check_constraints"] = sorted(set(check_names) - found)

        return report
    finally:
        conn.close()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("data_model", type=Path, help="Path to docs/specs/data_model.md")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    if not args.data_model.exists():
        print(f"Not found: {args.data_model}", file=sys.stderr)
        return 1

    text = args.data_model.read_text()
    tables = parse_table_sections(text)
    index_names = parse_index_names(text)
    check_names = parse_check_constraint_names(text)
    documented_defaults = parse_documented_defaults(text)

    if "DATABASE_URL" not in os.environ:
        print("DATABASE_URL not set -- nothing to compare against (read-only check skipped).", file=sys.stderr)
        return 1

    report = run_live_checks(tables, index_names, check_names, documented_defaults)

    if args.json:
        print(json.dumps(report, indent=2))
        return 0

    any_findings = False
    for table_name, findings in report["tables"].items():
        any_findings = True
        print(f"=== {table_name} ===")
        if findings["undocumented_live_columns"]:
            print(f"  Undocumented live columns: {', '.join(findings['undocumented_live_columns'])}")
        if findings["missing_columns"]:
            print(f"  Documented but missing live: {', '.join(findings['missing_columns'])}")
        for mm in findings["nullable_mismatches"]:
            print(f"  Nullable mismatch: {mm['column']} (documented={mm['documented_nullable']}, live={mm['live_nullable']})")
        for dm in findings["default_mismatches"]:
            print(f"  Default mismatch: {dm['column']} (documented={dm['documented_default']!r}, live={dm['live_default']!r})")
    if report["missing_indexes"]:
        any_findings = True
        print(f"Documented but missing live indexes: {', '.join(report['missing_indexes'])}")
    if report["missing_check_constraints"]:
        any_findings = True
        print(f"Documented but missing live CHECK constraints: {', '.join(report['missing_check_constraints'])}")
    if not any_findings:
        print("No divergence found: live schema matches data_model.md for all parsed tables, column defaults, indexes, and CHECK constraints.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
