"""ST-06 (BLG-QA-271, EPIC-01, v9.18): scripts/perf/check_bundle_size.py.
Per-route budget: ST-13 (BLG-FE-315, EPIC-02, v9.19; Head of Engineering
approval 2026-12-11).

The checker reports gzipped JS against performance_budget.md §3.3. Each
over-budget form it claims to catch has a deliberately bad sample here (main
bundle, an app chunk, a route), plus the inputs that must not pass silently
(no build directory; a directory with only .map files; a stats file with no
routes or naming files the build does not have). The stats fixtures copy the
shape webpack 5 writes (`react-scripts build --stats`): chunk-group assets as
{name, size}, concatenated modules listing their parts, ids in `chunks`.
"""

import importlib.util
import os
import sys
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "check_bundle_size", Path(__file__).parent.parent / "scripts" / "perf" / "check_bundle_size.py"
)
cbs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cbs)

KB = 1024


def _write_js(js_dir: Path, name: str, gzip_target_kb: float):
    """Write incompressible bytes so gzip size ~= the target (random data barely compresses)."""
    js_dir.mkdir(parents=True, exist_ok=True)
    (js_dir / name).write_bytes(os.urandom(int(gzip_target_kb * KB)))


def _build(tmp_path, files):
    js = tmp_path / "build" / "static" / "js"
    for name, kb in files:
        _write_js(js, name, kb)
    return tmp_path / "build"


def test_within_budget_reports_no_overage(tmp_path, capsys):
    build = _build(tmp_path, [("main.abc.js", 150), ("12.def.chunk.js", 40)])
    assert cbs.main([str(build)]) == 0
    out = capsys.readouterr().out
    assert "::warning" not in out
    assert "| main.abc.js | main |" in out
    assert "| 12.def.chunk.js | chunk |" in out


def test_main_over_budget_is_reported_not_failed_by_default(tmp_path, capsys):
    build = _build(tmp_path, [("main.abc.js", 210)])
    assert cbs.main([str(build)]) == 0
    out = capsys.readouterr().out
    assert "::warning title=Bundle over budget::main.abc.js" in out
    assert "(main budget)" in out


def test_chunk_over_budget_is_reported(tmp_path, capsys):
    build = _build(tmp_path, [("main.abc.js", 50), ("7.x.chunk.js", 85)])
    cbs.main([str(build)])
    out = capsys.readouterr().out
    assert "7.x.chunk.js" in out and "(chunk budget)" in out


def test_total_is_reported_without_a_limit(tmp_path, capsys):
    # §3.3 v2.2: the sum of all files has no limit once routes are split; a
    # route's own figure is the budget (needs --stats).
    build = _build(tmp_path, [("main.abc.js", 190)] + [(f"{i}.c.chunk.js", 70) for i in range(5)])
    assert cbs.main([str(build), "--enforce"]) == 0
    out = capsys.readouterr().out
    assert "| **Total (all files)** | | | **" in out and "no limit" in out
    assert "::warning" not in out
    assert "need `--stats`" in out


def test_enforce_fails_on_any_overage(tmp_path):
    build = _build(tmp_path, [("main.abc.js", 210)])
    assert cbs.main([str(build), "--enforce"]) == 1
    ok = _build(tmp_path / "ok", [("main.abc.js", 10)])
    assert cbs.main([str(ok), "--enforce"]) == 0


def test_missing_build_dir_exits_2(tmp_path):
    assert cbs.main([str(tmp_path / "nope")]) == 2


def test_only_map_files_exits_2(tmp_path):
    js = tmp_path / "build" / "static" / "js"
    js.mkdir(parents=True)
    (js / "main.abc.js.map").write_text("{}")
    (js / "main.abc.js.LICENSE.txt").write_text("MIT")
    assert cbs.main([str(tmp_path / "build")]) == 2


def test_summary_and_json_outputs(tmp_path):
    build = _build(tmp_path, [("main.abc.js", 210)])
    summary = tmp_path / "summary.md"
    js_out = tmp_path / "bundle.json"
    summary.write_text("existing\n")
    cbs.main([str(build), "--summary", str(summary), "--json", str(js_out)])
    text = summary.read_text()
    assert text.startswith("existing\n")  # appended, not overwritten
    assert "### JS bundle size" in text and "**Total (all files)**" in text
    import json
    data = json.loads(js_out.read_text())
    assert data["files"][0]["over"] is True
    assert data["total_gzip"] > 200 * KB


# --- --stats: vendor chunks and per-route figures (ST-13, v9.19) ---


def _stats(tmp_path, *, groups, modules, chunks, entry=("static/js/main.abc.js",)):
    import json
    data = {
        "entrypoints": {"main": {"assets": [{"name": n, "size": 1} for n in entry]}},
        "namedChunkGroups": {
            name: {"assets": [{"name": f"static/js/{f}", "size": 1} for f in files]} for name, files in groups.items()
        },
        "modules": modules,
        "chunks": chunks,
    }
    path = tmp_path / "bundle-stats.json"
    path.write_text(json.dumps(data))
    return path


def _routed_build(tmp_path, page_kb=60, vendor_kb=100):
    build = _build(
        tmp_path,
        [("main.abc.js", 190), ("8.v.chunk.js", vendor_kb), ("page-Perf.p.chunk.js", page_kb), ("page-Help.h.chunk.js", 5)],
    )
    stats = _stats(
        tmp_path,
        groups={"page-Perf": ["8.v.chunk.js", "page-Perf.p.chunk.js"], "page-Help": ["page-Help.h.chunk.js"], "other": []},
        modules=[
            {"name": "./src/App.js", "chunks": [179]},
            {"name": "./node_modules/recharts/lib/index.js + 400 modules", "chunks": [8],
             "modules": [{"name": "./node_modules/recharts/lib/index.js"}, {"name": "./node_modules/d3-scale/src/linear.js"}]},
            {"name": "./src/pages/Performance.js + 3 modules", "chunks": [301],
             "modules": [{"name": "./src/pages/Performance.js"}, {"name": "./node_modules/clsx/dist/clsx.mjs"}]},
            {"name": "./src/pages/Help.js", "chunks": [302]},
        ],
        chunks=[
            {"id": 179, "initial": True, "files": ["static/js/main.abc.js"]},
            {"id": 8, "initial": False, "files": ["static/js/8.v.chunk.js"]},
            {"id": 301, "initial": False, "files": ["static/js/page-Perf.p.chunk.js"]},
            {"id": 302, "initial": False, "files": ["static/js/page-Help.h.chunk.js"]},
        ],
    )
    return build, stats


def test_stats_marks_node_modules_only_chunk_as_exempt_vendor(tmp_path, capsys):
    build, stats = _routed_build(tmp_path, vendor_kb=100)  # over the 80 KB app-chunk limit
    assert cbs.main([str(build), "--stats", str(stats), "--enforce"]) == 0
    out = capsys.readouterr().out
    assert "| 8.v.chunk.js | vendor |" in out and "| exempt |" in out
    # a chunk with app code mixed with node_modules code is still an app chunk
    assert "| page-Perf.p.chunk.js | chunk |" in out


def test_stats_route_is_main_plus_its_chunks(tmp_path, capsys):
    build, stats = _routed_build(tmp_path, page_kb=60, vendor_kb=100)
    import json
    out_json = tmp_path / "b.json"
    cbs.main([str(build), "--stats", str(stats), "--json", str(out_json)])
    routes = {r["route"]: r for r in json.loads(out_json.read_text())["routes"]}
    assert set(routes) == {"Perf", "Help"}  # "other" is not a page-* group
    assert routes["Perf"]["files"] == ["8.v.chunk.js", "main.abc.js", "page-Perf.p.chunk.js"]
    # random bytes gzip to about their size: 190 + 100 + 60 = 350 KB, under 450
    assert 340 * KB < routes["Perf"]["gzip"] < 360 * KB
    assert routes["Perf"]["over"] is False
    out = capsys.readouterr().out
    assert out.index("| Perf |") < out.index("| Help |")  # heaviest route first


def test_stats_route_over_budget_is_reported_and_enforced(tmp_path, capsys):
    build, stats = _routed_build(tmp_path, page_kb=75, vendor_kb=200)  # 190 + 200 + 75 = 465 KB
    assert cbs.main([str(build), "--stats", str(stats)]) == 0
    out = capsys.readouterr().out
    assert "::warning title=Bundle over budget::route Perf:" in out and "(route budget)" in out
    assert "route Help" not in out.split("::warning")[-1]
    assert cbs.main([str(build), "--stats", str(stats), "--enforce"]) == 1


def test_stats_naming_a_file_the_build_lacks_is_reported(tmp_path, capsys):
    build, stats = _routed_build(tmp_path)
    (build / "static" / "js" / "8.v.chunk.js").unlink()  # stats from an older build
    assert cbs.main([str(build), "--stats", str(stats), "--enforce"]) == 1
    assert "not in the build (stale stats file?)" in capsys.readouterr().out


def test_stats_with_no_page_groups_exits_2(tmp_path, capsys):
    build = _build(tmp_path, [("main.abc.js", 150)])
    stats = _stats(tmp_path, groups={"main": []}, modules=[{"name": "./src/App.js", "chunks": [179]}], chunks=[])
    assert cbs.main([str(build), "--stats", str(stats)]) == 2
    assert "names no page-* chunk group" in capsys.readouterr().err


def test_stats_missing_or_unreadable_exits_2(tmp_path, capsys):
    build = _build(tmp_path, [("main.abc.js", 150)])
    assert cbs.main([str(build), "--stats", str(tmp_path / "nope.json")]) == 2
    assert "cannot read" in capsys.readouterr().err
    bad = tmp_path / "bad.json"
    bad.write_text("{not json")
    assert cbs.main([str(build), "--stats", str(bad)]) == 2
    assert "cannot read" in capsys.readouterr().err


def test_stats_without_modules_exits_2_not_all_vendor(tmp_path, capsys):
    # A stats file written with modules: false would otherwise mark every page
    # chunk vendor (exempt) and skip the 80 KB app-chunk limit.
    build, stats = _routed_build(tmp_path, page_kb=120)
    import json
    data = json.loads(stats.read_text())
    data["modules"] = []
    stats.write_text(json.dumps(data))
    assert cbs.main([str(build), "--stats", str(stats)]) == 2
    assert "no modules list" in capsys.readouterr().err


def test_page_chunk_with_only_library_code_is_not_vendor(tmp_path):
    # v9.19 ST-13 stats build: page-TradePlans held only lucide/Radix modules
    # (its own code sat in a chunk shared with TradePlan). It must still be an
    # app chunk under the 80 KB limit, not an exempt vendor chunk.
    build, stats = _routed_build(tmp_path)
    import json
    data = json.loads(stats.read_text())
    data["chunks"][3]["names"] = ["page-Help"]
    data["modules"] = [m for m in data["modules"] if m["name"] != "./src/pages/Help.js"]
    data["modules"].append({"name": "./node_modules/lucide-react/dist/esm/icons/plus.js", "chunks": [302]})
    stats.write_text(json.dumps(data))
    vendor, _routes = cbs.read_stats(stats)
    assert "page-Help.h.chunk.js" not in vendor
    assert "8.v.chunk.js" in vendor
