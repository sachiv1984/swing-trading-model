"""
ST-11 (EPIC-02, v9.20, BLG-BE-247): scripts/check_backend_rls.py fails on a
backend CREATE TABLE with no row-level security step and passes on the
current backend (data_model.md DS-46).
"""
import importlib.util
import subprocess
import sys
import textwrap
from pathlib import Path

ROOT = Path(__file__).parent.parent
SCRIPT = ROOT / "scripts" / "check_backend_rls.py"

_spec = importlib.util.spec_from_file_location("check_backend_rls_unit", SCRIPT)
check = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(check)


def _write(tmp_path, rel, body):
    path = tmp_path / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(textwrap.dedent(body))
    return path


def _run(root):
    return subprocess.run([sys.executable, str(SCRIPT), str(root)], capture_output=True, text=True)


def test_passes_on_the_current_backend():
    result = _run(ROOT / "backend")
    assert result.returncode == 0, result.stdout + result.stderr


def test_fails_on_a_deliberately_added_create_table_without_rls(tmp_path):
    _write(tmp_path, "services/new_service.py", '''
        def ensure_new_table():
            with get_db() as conn:
                with conn.cursor() as cur:
                    cur.execute("""
                        CREATE TABLE IF NOT EXISTS brand_new_table (id SERIAL PRIMARY KEY)
                    """)
    ''')
    result = _run(tmp_path)
    assert result.returncode == 1
    assert "new_service.py:5 brand_new_table" in result.stdout


def test_passes_with_enable_rls_or_an_alter_in_the_same_function(tmp_path):
    _write(tmp_path, "a.py", '''
        from db_rls import enable_rls
        def ensure_a(cur):
            cur.execute("CREATE TABLE IF NOT EXISTS a_table (id INT)")
            enable_rls(cur, "a_table")
        def ensure_b(cursor):
            cursor.execute("CREATE TABLE b_table (id INT)")
            cursor.execute("ALTER TABLE b_table ENABLE ROW LEVEL SECURITY")
    ''')
    assert _run(tmp_path).returncode == 0


def test_rls_step_in_a_different_function_does_not_count(tmp_path):
    _write(tmp_path, "a.py", '''
        def ensure_a(cur):
            cur.execute("CREATE TABLE IF NOT EXISTS a_table (id INT)")
        def other(cur):
            enable_rls(cur, "a_table")
    ''')
    assert check.check_file(tmp_path / "a.py") == [(3, "a_table")]


def test_rls_step_for_another_table_does_not_count(tmp_path):
    _write(tmp_path, "a.py", '''
        def ensure(cur):
            cur.execute("CREATE TABLE IF NOT EXISTS a_table (id INT)")
            cur.execute("CREATE TABLE IF NOT EXISTS b_table (id INT)")
            enable_rls(cur, "a_table")
    ''')
    assert check.check_file(tmp_path / "a.py") == [(4, "b_table")]


def test_skips_mutants_tests_temp_tables_and_comments(tmp_path):
    bad = '''
        def ensure(cur):
            cur.execute("CREATE TABLE IF NOT EXISTS a_table (id INT)")
    '''
    _write(tmp_path, "mutants/services/x.py", bad)
    _write(tmp_path, "tests/test_x.py", bad)
    _write(tmp_path, "y.py", '''
        # CREATE TABLE IF NOT EXISTS commented_table (id INT)
        NOTE = "CREATE TABLE not_executed (id INT)"
        def ensure(cur):
            cur.execute("CREATE TEMP TABLE tmp_rows (id INT)")
            cur.execute("CREATE TEMPORARY TABLE tmp_rows2 (id INT)")
    ''')
    assert _run(tmp_path).returncode == 0


def test_created_tables_lists_only_executed_creates(tmp_path):
    path = _write(tmp_path, "a.py", '''
        # (two concurrent `CREATE TABLE IF NOT EXISTS` calls)
        def ensure(cur):
            cur.execute("""CREATE TABLE IF NOT EXISTS Mixed_Case (id INT)""")
    ''')
    assert check.created_tables(path) == {"mixed_case"}


def test_enable_rls_rejects_a_name_that_is_not_a_plain_identifier():
    sys.path.insert(0, str(ROOT / "backend"))
    from db_rls import enable_rls

    class Cur:
        def execute(self, *a):
            raise AssertionError("must not run SQL")

    for bad in ("a; DROP TABLE x", "public.a", "A", ""):
        try:
            enable_rls(Cur(), bad)
        except ValueError:
            continue
        raise AssertionError(f"accepted {bad!r}")


def test_enable_rls_alters_only_when_off():
    sys.path.insert(0, str(ROOT / "backend"))
    from db_rls import enable_rls

    class Cur:
        def __init__(self, row):
            self.row, self.sql = row, []

        def execute(self, sql, params=None):
            self.sql.append(sql)

        def fetchone(self):
            return self.row

    for row, alters in (((True,), False), ({"relrowsecurity": True}, False),
                        ((False,), True), ({"relrowsecurity": False}, True), (None, False)):
        cur = Cur(row)
        enable_rls(cur, "t")
        assert any("ALTER TABLE t ENABLE ROW LEVEL SECURITY" in s for s in cur.sql) is alters, row


def test_rls_step_before_the_create_does_not_count(tmp_path):
    # PR review finding (code-review high, 2026-12-18): before the CREATE,
    # enable_rls finds no table and returns, so the table starts with RLS off.
    _write(tmp_path, "a.py", '''
        def ensure(cur):
            enable_rls(cur, "a_table")
            cur.execute("CREATE TABLE IF NOT EXISTS a_table (id INT)")
    ''')
    assert check.check_file(tmp_path / "a.py") == [(4, "a_table")]


def test_rls_step_in_a_branch_that_may_not_run_does_not_count(tmp_path):
    _write(tmp_path, "a.py", '''
        def ensure(cur, flag):
            cur.execute("CREATE TABLE IF NOT EXISTS a_table (id INT)")
            if flag:
                enable_rls(cur, "a_table")
            for _ in range(0):
                cur.execute("ALTER TABLE a_table ENABLE ROW LEVEL SECURITY")
    ''')
    assert check.check_file(tmp_path / "a.py") == [(3, "a_table")]


def test_create_inside_a_with_or_try_block_needs_its_step_in_that_block(tmp_path):
    _write(tmp_path, "a.py", '''
        def ensure(conn):
            with conn.cursor() as cur:
                cur.execute("CREATE TABLE IF NOT EXISTS ok_table (id INT)")
                enable_rls(cur, "ok_table")
            try:
                cur.execute("CREATE TABLE IF NOT EXISTS bad_table (id INT)")
            except Exception:
                pass
            enable_rls(cur, "bad_table")
    ''')
    assert check.check_file(tmp_path / "a.py") == [(7, "bad_table")]
