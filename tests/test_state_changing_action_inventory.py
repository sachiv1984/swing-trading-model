"""
ST-58 (EPIC-06, v9.21, BLG-QA-236): docs/testing/state_changing_action_coverage.md
lists every state-changing API call in src/. The call sites come from the ST-23
extractor (scripts/check_frontend_api_calls.py). Sites are compared by file,
method and path, not by line number, so moving code does not fail the check.
"""
import importlib.util
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).parent.parent
INVENTORY = ROOT / "docs" / "testing" / "state_changing_action_coverage.md"

_spec = importlib.util.spec_from_file_location("check_frontend_api_calls", ROOT / "scripts" / "check_frontend_api_calls.py")
calls = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(calls)


def code_sites(src_dir: Path) -> Counter:
    """How many calls each (file, "METHOD path") has in src_dir."""
    sites = Counter()
    for js in sorted(src_dir.rglob("*.js")):
        if ".test." in js.name:
            continue
        for call in calls.extract_calls(js.read_text(encoding="utf-8")):
            for method in call["methods"]:
                if method != "GET":
                    sites[(js.relative_to(src_dir).as_posix(), f"{method} {call['path'] or call['first_arg']}")] += 1
    return sites


def inventory_sites(text: str) -> Counter:
    """The same count, from the inventory tables' Request and Call site columns."""
    sites, seen = Counter(), set()
    for row in re.findall(r"^\|.*\|$", text, re.M):
        cells = [c.strip() for c in row.strip("|").split("|")]
        request = next((m[1] for c in cells if (m := re.match(r"`((?:POST|PUT|PATCH|DELETE) /\S*)`", c))), None)
        if request is None:
            continue
        # The last file in the cell sends the request; the ones before it are callers.
        sender = re.findall(r"`([\w/]+\.js)(?: \((\d+)\))?`", cells[cells.index(next(c for c in cells if request in c)) + 1])[-1]
        site = (sender[0], re.sub(r"\{[^}]+\}", "{param}", request))
        # Two controls can share one client method; "(2)" marks a file's second call to a route.
        if (site, sender[1]) not in seen:
            seen.add((site, sender[1]))
            sites[site] += 1
    return sites


def problems(src_dir: Path, text: str) -> list[str]:
    code, listed = code_sites(src_dir), inventory_sites(text)
    return [f"{f}: {r} — {code[(f, r)]} in src, {listed[(f, r)]} in the inventory"
            for f, r in sorted(set(code) | set(listed)) if code[(f, r)] != listed[(f, r)]]


def test_every_state_changing_call_is_in_the_inventory():
    found = problems(ROOT / "src", INVENTORY.read_text(encoding="utf-8"))
    assert not found, ("Update docs/testing/state_changing_action_coverage.md "
                       "(add a row and its Playwright test, or remove the row):\n" + "\n".join(found))


def _src(tmp_path, body):
    (tmp_path / "pages").mkdir()
    (tmp_path / "pages" / "A.js").write_text(body, encoding="utf-8")
    return tmp_path


ROW = "| 1 | Save | `POST /things/{id}` | `pages/A.js` | Covered | x |\n"
CALL = "doFetch(`${API}/things/${id}`, { method: 'POST' });\n"


def test_a_listed_call_passes(tmp_path):
    assert problems(_src(tmp_path, CALL + "doFetch(`${API}/things`);\n"), ROW) == []


def test_an_unlisted_call_fails(tmp_path):
    assert problems(_src(tmp_path, CALL + "doFetch(`${API}/things`, { method: 'DELETE' });\n"), ROW) == [
        "pages/A.js: DELETE /things — 1 in src, 0 in the inventory"]


def test_a_second_call_to_a_listed_route_fails_until_it_has_its_own_row(tmp_path):
    src = _src(tmp_path, CALL + CALL)
    assert problems(src, ROW) == ["pages/A.js: POST /things/{param} — 2 in src, 1 in the inventory"]
    assert problems(src, ROW + ROW.replace("A.js`", "A.js (2)`")) == []


def test_a_row_whose_call_is_gone_fails(tmp_path):
    assert problems(_src(tmp_path, ""), ROW) == ["pages/A.js: POST /things/{param} — 0 in src, 1 in the inventory"]


def test_callers_in_the_call_site_column_are_not_senders(tmp_path):
    assert problems(_src(tmp_path, CALL), ROW.replace("`pages/A.js`", "`pages/B.js` → `pages/A.js`")) == []
