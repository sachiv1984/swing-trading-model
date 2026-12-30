"""ST-84 (BLG-QA-259, EPIC-07, v9.22): the coverage matrix lists every Playwright spec file."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import playwright_spec_index as index  # noqa: E402

MATRIX = """# Matrix

## 2. Spec File Index

| Spec File | Scenarios | Primary Features Covered |
|-----------|----------|--------------------------|
| `a.spec.js` | 9 | Kept by hand \\| with a pipe |
| `gone.spec.js` | 1 | Deleted file |

**Total: 2 spec files, 10 test scenarios**

---

## 3. Next section
| `not-in-index.spec.js` | 1 | x |
"""
A = "/**\n * A page — Playwright tests\n */\ntest('one', () => {});\n  test.skip('two', () => {});\nmytest('no');\n"
B = "'use strict';\n/**\n * B page: Acceptance Tests\n * ST-01 (EPIC-01)\n */\ntest('one', () => {});\n"


def _tree(tmp_path):
    specs = tmp_path / "e2e"
    specs.mkdir()
    (specs / "a.spec.js").write_text(A)
    (specs / "b.spec.js").write_text(B)
    matrix = tmp_path / "matrix.md"
    matrix.write_text(MATRIX)
    return ["--matrix", str(matrix), "--specs", str(specs)], matrix


def test_every_spec_file_is_in_the_matrix(capsys):
    assert index.main(["--check"]) == 0, capsys.readouterr().out


def test_check_names_missing_and_stale_rows(tmp_path, capsys):
    args, _ = _tree(tmp_path)
    assert index.main(args) == 1
    out = capsys.readouterr().out
    assert "b.spec.js: no row" in out
    assert "gone.spec.js: listed, but no such spec file" in out
    assert "a.spec.js:" not in out and "not-in-index" not in out


def test_check_names_a_repeated_row():
    text = MATRIX.replace("`gone.spec.js`", "`a.spec.js`")
    assert index.problems(text, ["a.spec.js"]) == ["a.spec.js: listed 2 times"]


def test_write_keeps_descriptions_counts_again_and_leaves_the_rest(tmp_path):
    args, matrix = _tree(tmp_path)
    assert index.main(args + ["--write"]) == 0
    text = matrix.read_text()
    assert "| `a.spec.js` | 2 | Kept by hand \\| with a pipe |" in text
    assert "| `b.spec.js` | 1 | B page — ST-01 (EPIC-01) |" in text
    assert "gone.spec.js" not in text
    assert "**Total: 2 spec files, 3 test scenarios**" in text
    assert text.endswith(MATRIX[MATRIX.index("---\n\n## 3."):])
    assert index.main(args) == 0
