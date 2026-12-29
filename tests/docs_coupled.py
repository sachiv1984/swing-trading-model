"""
Docs-coupled test selection for governance-only and docs-only CI runs.

ST-31 (EPIC-05, v9.15, BLG-OPS-191; Product Owner ruling ESC-EXEC-20261105-05).
On a push or PR that changes only `claude/**` and `docs/**`, the CI Pytest
suite's Phase A runs `pytest tests/ --docs-coupled-only` instead of its usual
module list, and the other code-test suites skip. This module decides which
test files are "docs-coupled": any file whose source could read a file under
`claude/` or `docs/`, so a governance-only change still runs the tests that
check governance and documentation content (for example
`test_strategy_version_registry.py` against `strategy_rules.md`).

The rule is a static scan, re-derived on every run, so a new test that reads a
document is picked up without a list to maintain (the same approach as
`conftest.py`'s database-stub scan, BLG-QA-73). It errs towards including a
file: a false positive only costs run time.

A file is docs-coupled if its source has any of:
  - `claude` or `docs` as a quoted string or a path component
    ("claude/...", 'docs', / "docs" /, Path(...) / "claude");
  - a quoted `.md` file name;
  - a reference to the repository's `scripts` directory (most scripts there
    read governance or spec files);
  - the name of a backend module that reads a document at run time, or the path
    of an endpoint that module serves (ST-63, v9.22, BLG-QA-253). Both are
    derived by scanning backend/, so a test that reaches the reader only through
    TestClient is selected.
"""

import ast
import functools
import re
from pathlib import Path

_PATTERN = re.compile(
    r"""(["'/])(claude|docs)(["'/])"""   # "claude/", 'docs', /docs/
    r"""|\.md["']"""                     # "backlog.md", 'data_model.md'
    r"""|\bscripts[/."']""",             # scripts/x.py, scripts.x, "scripts"
)

BACKEND = Path(__file__).parent.parent / "backend"
_SKIP_DIRS = {".venv", "venv", "site-packages", "node_modules", "__pycache__", "mutants", "mutmut_pilot_tests"}
_DOCUMENT_ROOT = re.compile(r"(?:^|/)(?:docs|claude)(?:/|$)")
_ROUTE_METHODS = {"get", "post", "put", "delete", "patch"}

_cache = {}


def _strings_in_use(tree) -> set:
    """String constants the code can use: everything but bare-string statements
    (docstrings), which only mention documents."""
    prose = {id(n.value) for n in ast.walk(tree) if isinstance(n, ast.Expr)}
    return {n.value for n in ast.walk(tree)
            if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in prose}


def _imported_modules(node) -> set:
    """Last name part of every module, and every name, imported anywhere in `node`."""
    names = set()
    for n in ast.walk(node):
        if isinstance(n, ast.Import):
            names |= {a.name.split(".")[-1] for a in n.names}
        elif isinstance(n, ast.ImportFrom):
            names |= {(n.module or "").split(".")[-1]} | {a.name for a in n.names}
    return names


def _names_bound_from(tree, modules) -> set:
    """Module-level names bound by importing any of `modules`, or from them."""
    bound = set()
    for n in tree.body:
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            source = (getattr(n, "module", None) or "").split(".")[-1]
            bound |= {(a.asname or a.name).split(".")[-1] for a in n.names
                      if source in modules or a.name.split(".")[-1] in modules}
    return bound


@functools.lru_cache(maxsize=None)
def runtime_readers(backend: Path = BACKEND) -> tuple[frozenset, frozenset]:
    """(modules, route paths): the backend modules that read a file under docs/ or
    claude/, or import one that does, and the endpoints whose handler uses them."""
    trees = {}
    for path in backend.rglob("*.py"):
        if _SKIP_DIRS.isdisjoint(path.relative_to(backend).parts):
            trees[path] = ast.parse(path.read_text(encoding="utf-8"))

    def handlers(tree):
        for fn in ast.walk(tree):
            if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
                routes = [d.args[0].value for d in fn.decorator_list
                          if isinstance(d, ast.Call) and isinstance(d.func, ast.Attribute)
                          and d.func.attr in _ROUTE_METHODS and d.args and isinstance(d.args[0], ast.Constant)]
                if routes:
                    yield fn, routes

    served = {p for p, tree in trees.items() if next(handlers(tree), None)}
    readers = {p.stem for p, tree in trees.items()
               if any(_DOCUMENT_ROOT.search(s) for s in _strings_in_use(tree))}
    while True:  # a service that imports a reader is one too; a router is handled per endpoint
        more = {p.stem for p, tree in trees.items()
                if p not in served and p.stem not in readers | {"__init__"} and _imported_modules(tree) & readers}
        if not more:
            break
        readers |= more

    routes = set()
    for path in served:
        bound = _names_bound_from(trees[path], readers)
        for fn, paths in handlers(trees[path]):
            used = {n.id for n in ast.walk(fn) if isinstance(n, ast.Name)}
            if path.stem in readers or used & bound or _imported_modules(fn) & readers:
                routes |= set(paths)
    return frozenset(readers), frozenset(routes)


def _reaches_a_runtime_reader(source: str) -> bool:
    modules, routes = runtime_readers()
    # A route is matched by its tail, since a router prefix is added elsewhere;
    # {parameters} match any one segment.
    tails = [re.sub(r"\\\{[^}]*\\\}", "[^/\"']+", re.escape(r)) for r in routes if r.strip("/")]
    return (any(re.search(rf"\b{m}\b", source) for m in modules)
            or any(re.search(rf"{t}(?=[\"'?])", source) for t in tails))


def is_docs_coupled(path) -> bool:
    """True if the test file at `path` may read a file under claude/ or docs/."""
    path = Path(path)
    key = str(path)
    if key not in _cache:
        try:
            source = path.read_text(encoding="utf-8")
        except OSError:
            source = ""
        _cache[key] = bool(_PATTERN.search(source)) or _reaches_a_runtime_reader(source)
    return _cache[key]
