"""
Every key, token or secret the backend reads from its environment is in the
security register (ST-75, BLG-SEC-56, EPIC-05, v9.23). The Alpaca paper key pair
was read for months while no credential document named it.
"""
import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REGISTER = ROOT / "docs/security/api_key_security_register.md"
_CREDENTIAL = re.compile(r"KEY|TOKEN|SECRET|PASS|PWD|CREDENTIAL|AUTH|DSN|WEBHOOK|DATABASE_URL|CHAT_ID")
_ENV_NAME = re.compile(r"[A-Z][A-Z0-9_]*")
_READERS = {"getenv", "get", "pop", "setdefault"}


def _is_environment(node) -> bool:
    """`os.environ`, `environ`, or the `env` argument config.py takes in its place."""
    return (isinstance(node, ast.Attribute) and node.attr == "environ") or \
           (isinstance(node, ast.Name) and node.id in ("environ", "env"))


def credentials_read(source: str) -> set:
    """The credential names one module reads from the environment."""
    tree = ast.parse(source)
    constants = {t.id: n.value.value for n in ast.walk(tree)
                 if isinstance(n, ast.Assign) and isinstance(n.value, ast.Constant) for t in n.targets if isinstance(t, ast.Name)}
    names = set()
    for node in ast.walk(tree):
        arg = None
        if isinstance(node, ast.Call) and node.args:
            f = node.func
            called = f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", None)
            if called == "getenv" or (called in _READERS and isinstance(f, ast.Attribute) and _is_environment(f.value)):
                arg = node.args[0]
        elif isinstance(node, ast.Subscript) and _is_environment(node.value):
            arg = node.slice
        value = constants.get(arg.id) if isinstance(arg, ast.Name) else getattr(arg, "value", None)
        if isinstance(value, str) and _ENV_NAME.fullmatch(value) and _CREDENTIAL.search(value):
            names.add(value)
    return names


def registered() -> set:
    """The names in the register's "Env var" rows. A retired key has no row."""
    rows = re.findall(r"^\| Env var[^|]*\|([^|]*)\|", REGISTER.read_text(encoding="utf-8"), re.M)
    return {name for row in rows for name in re.findall(r"`([A-Z][A-Z0-9_]+)`", row)}


def _backend_reads() -> dict:
    found = {}
    for path in sorted((ROOT / "backend").rglob("*.py")):
        if {".venv", "venv", "node_modules", "mutants"} & set(path.parts):
            continue
        for name in credentials_read(path.read_text(encoding="utf-8")):
            found.setdefault(name, []).append(str(path.relative_to(ROOT)))
    return found


def test_every_credential_the_backend_reads_is_in_the_register():
    missing = {name: files for name, files in _backend_reads().items() if name not in registered()}
    assert not missing, f"Add to {REGISTER.relative_to(ROOT)} (and docs/operations/credential_policy.md): {missing}"


def test_the_scan_finds_the_known_reads():
    """Guards the guard: an empty scan would pass the test above."""
    assert {"APCA_API_KEY_ID", "APCA_API_SECRET_KEY", "ALPACA_PAPER_API_KEY", "ALPACA_PAPER_SECRET_KEY", "ANTHROPIC_API_KEY",
            "TELEGRAM_BOT_TOKEN", "DATABASE_URL", "API_KEY", "EDGE_SHARED_SECRET", "ALPHA_VANTAGE_API_KEY"} <= set(_backend_reads())


def test_each_way_of_reading_is_seen():
    assert credentials_read('import os\nos.getenv("A_KEY")\nos.environ.get("B_TOKEN", "")\nos.environ["C_SECRET"]\n'
                            'N = "D_PASSWORD"\nos.getenv(N)\nenv.get("E_API_KEY")\nos.getenv("LOG_LEVEL")\nrow["F_KEY"]\n') == \
        {"A_KEY", "B_TOKEN", "C_SECRET", "D_PASSWORD", "E_API_KEY"}


def test_a_retired_key_does_not_count_as_registered():
    assert "NEWS_API_KEY" not in registered()
