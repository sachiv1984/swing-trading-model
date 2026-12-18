"""Row-level security for every table the backend creates (BLG-BE-247, ST-11,
EPIC-02, v9.20; decision recorded in docs/specs/data_model.md DS-46).

Supabase serves every ``public`` table through its REST API under the
project's ``anon`` and ``authenticated`` roles. A table with row-level
security (RLS) off is readable and writable there with the project's public
key. With RLS on and no policies, those roles get nothing. The backend
connects as the table owner (``postgres``), which bypasses RLS because it is
not ``FORCE``d, so the app itself is unaffected.

Every runtime ``CREATE TABLE`` in ``backend/`` calls :func:`enable_rls` for
the same table straight after it, on the same cursor and in the same
transaction. ``scripts/check_backend_rls.py`` fails CI when one does not.

This module imports nothing from ``database`` on purpose: ``tests/conftest.py``
replaces every name imported from ``database`` with a stub, and the helper must
stay real in the scratch-Postgres test.
"""

import re

_IDENTIFIER = re.compile(r"^[a-z_][a-z0-9_]*$")


def enable_rls(cur, table: str) -> None:
    """Turn on RLS for ``table`` if it is off. Idempotent.

    Reads ``pg_class.relrowsecurity`` first and runs ``ALTER TABLE ... ENABLE
    ROW LEVEL SECURITY`` only when it is false. Some ``ensure_*`` functions run
    on request paths, and ``ALTER TABLE`` takes an ACCESS EXCLUSIVE lock, so
    the steady state (RLS already on) must not take that lock.
    """
    if not _IDENTIFIER.match(table):
        raise ValueError(f"enable_rls: not a plain table name: {table!r}")
    cur.execute(
        "SELECT relrowsecurity FROM pg_class WHERE oid = to_regclass(%s)",
        (table,),
    )
    row = cur.fetchone()
    if row is None:
        # The table does not exist (the CREATE before this call failed or was
        # rolled back); nothing to enable.
        return
    try:
        enabled = row[0]  # tuple cursor
    except (KeyError, IndexError, TypeError):
        enabled = next(iter(row.values()), None)  # RealDictCursor
    if enabled is True:
        return
    cur.execute(f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY")
