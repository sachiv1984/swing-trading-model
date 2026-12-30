"""scripts/check_page_size.py (ST-17, BLG-TECH-35, EPIC-01, v9.22): a non-blocking
warning naming each page or component file over 1,000 lines."""
import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("check_page_size", ROOT / "scripts" / "check_page_size.py")
check = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(check)


@pytest.fixture
def repo(tmp_path):
    def write(path, lines):
        target = tmp_path / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("x\n" * lines, encoding="utf-8")
    write("src/pages/Small.js", 1000)
    write("src/components/a/b/Deep.jsx", 1001)
    write("src/pages/Big.js", 1500)
    write("src/pages/Big.test.js", 2000)
    write("src/pages/data.json", 2000)
    write("src/lib/Other.js", 2000)
    return tmp_path


def test_names_only_page_and_component_files_over_the_limit(repo):
    assert check.oversized(repo) == [("src/pages/Big.js", 1500), ("src/components/a/b/Deep.jsx", 1001)]


def test_warns_in_ci_and_never_fails(repo, monkeypatch, capsys):
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    assert check.main(repo) == 0
    out = capsys.readouterr().out
    assert "::warning file=src/pages/Big.js,title=Large page file::src/pages/Big.js has 1,500 lines" in out
    assert "Small.js" not in out


def test_nothing_over_the_limit(tmp_path, capsys):
    assert check.main(tmp_path) == 0
    assert capsys.readouterr().out == "page size: 0 file(s) over 1,000 lines\n"


def test_the_workflow_runs_it():
    workflow = (ROOT / ".github" / "workflows" / "frontend-unit-tests.yml").read_text(encoding="utf-8")
    assert "python3 scripts/check_page_size.py" in workflow
    assert workflow.count("'scripts/check_page_size.py'") == 2
    assert "node scripts/check_grace_predicate_lint.mjs" in workflow
    assert workflow.count("'eslint.config.mjs'") == 2
