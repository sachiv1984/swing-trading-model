#!/usr/bin/env python3
"""Report gzipped JS bundle sizes against performance_budget.md §3.3.

ST-06 (BLG-QA-271, EPIC-01, v9.18); per-route budget ST-13 (BLG-FE-315,
EPIC-02, v9.19 — revised budget approved by the Head of Engineering 2026-12-11).
Reads every *.js file in <build>/static/js (the CRA output; *.map and
*.LICENSE.txt are not .js and are skipped), gzips each at level 9 in memory, and
compares against the §3.3 budget (1 KB = 1024 bytes):

  main bundle (main.*.js)                         <= 200 KB
  each app chunk (*.chunk.js with app code)       <= 80 KB
  each vendor chunk (only node_modules code)      reported, exempt
  JS one route loads (main + the route's chunks)  <= 450 KB
  total of all JS                                 reported, no limit

Route and vendor figures need webpack's stats (`react-scripts build --stats`
writes <build>/bundle-stats.json; pass it with --stats). A route is a named
chunk group "page-<Key>" (src/pages.config.js, src/App.js): its JS assets plus
the main entry's. A vendor chunk is a non-main chunk none of whose modules come
from ./src/; a page's own named chunk (page-<Key>) is never vendor, even when
webpack has moved that page's code into a chunk it shares with another page. Without --stats, every non-main file is an app chunk and no route
line is printed (the table says so).

Report only by default (exit 0), per §3.5. Pass --enforce to exit 1 on any
over-budget line. Exits 2 if no JS is found, so a broken build path never
reports an empty, passing table, and if --stats is given but is missing,
unreadable, has no modules list, or names no page-* chunk group (routes not
split, or the wrong file).

Limits: measures gzip, not brotli (GitHub Pages serves gzip); does not see CSS,
images or fonts; a file named main.*.js is the main bundle. A route's figure is
what its first visit downloads from a cold cache; a later route reuses chunks
already loaded, so it downloads less.

Usage: python3 scripts/perf/check_bundle_size.py [build_dir] [--stats FILE] [--summary FILE] [--json FILE] [--enforce]
"""

import argparse
import gzip
import json
import sys
from pathlib import Path

KB = 1024
LIMITS = {"main": 200 * KB, "chunk": 80 * KB, "vendor": None, "route": 450 * KB}


def measure(build_dir: Path, vendor_files=frozenset()):
    js_dir = build_dir / "static" / "js"
    files = sorted(p for p in js_dir.glob("*.js")) if js_dir.is_dir() else []
    rows = []
    for p in files:
        raw = p.read_bytes()
        if p.name.startswith("main."):
            kind = "main"
        elif p.name in vendor_files:
            kind = "vendor"
        else:
            kind = "chunk"
        rows.append({"file": p.name, "kind": kind, "raw": len(raw), "gzip": len(gzip.compress(raw, compresslevel=9))})
    return rows


def _asset_names(assets):
    """webpack 5 lists chunk-group assets as {name, size}; older stats as plain strings."""
    names = []
    for a in assets or []:
        name = a.get("name") if isinstance(a, dict) else a
        if name and name.endswith(".js"):
            names.append(Path(name).name)
    return names


def read_stats(stats_path: Path):
    """Return (vendor file names, {route: [js file names]}) from webpack stats JSON.

    Routes is None when the stats have no modules list (e.g. written with
    modules: false): app and vendor chunks cannot then be told apart.
    """
    stats = json.loads(Path(stats_path).read_text(encoding="utf-8"))
    if not stats.get("modules"):
        # Without modules every page chunk would look like a vendor chunk and
        # skip the app-chunk limit; main() exits 2 on this.
        return frozenset(), None
    has_app_code = set()
    for module in stats.get("modules", []):
        parts = module.get("modules") or [module]  # concatenated modules list their parts
        if any("./src/" in (part.get("name") or "") for part in parts):
            has_app_code.update(module.get("chunks", []))
    vendor = set()
    for chunk in stats.get("chunks", []):
        if chunk.get("initial") or chunk.get("id") in has_app_code:
            continue
        if any(str(n).startswith("page-") for n in chunk.get("names") or []):
            continue  # a page's own chunk is an app chunk even if webpack moved its code to a shared one
        vendor.update(Path(f).name for f in chunk.get("files", []) if f.endswith(".js"))
    entry = _asset_names(stats.get("entrypoints", {}).get("main", {}).get("assets"))
    routes = {}
    for name, group in sorted(stats.get("namedChunkGroups", {}).items()):
        if name.startswith("page-"):
            routes[name[len("page-"):]] = sorted(set(entry) | set(_asset_names(group.get("assets"))))
    return frozenset(vendor), routes


def evaluate(rows, routes=None):
    """Return (rows with an 'over' flag, total gzip, route rows, over-budget messages)."""
    over = []
    for r in rows:
        limit = LIMITS[r["kind"]]
        r["limit"] = limit
        r["over"] = limit is not None and r["gzip"] > limit
        if r["over"]:
            over.append(f"{r['file']}: {r['gzip'] / KB:.1f} KB gzip > {limit / KB:.0f} KB ({r['kind']} budget)")
    total = sum(r["gzip"] for r in rows)
    size = {r["file"]: r["gzip"] for r in rows}
    route_rows = []
    for route, files in (routes or {}).items():
        missing = [f for f in files if f not in size]
        if missing:
            over.append(f"route {route}: stats name {', '.join(missing)}, not in the build (stale stats file?)")
        gz = sum(size.get(f, 0) for f in files)
        bad = gz > LIMITS["route"]
        route_rows.append({"route": route, "files": files, "gzip": gz, "limit": LIMITS["route"], "over": bad})
        if bad:
            over.append(f"route {route}: {gz / KB:.1f} KB gzip > {LIMITS['route'] / KB:.0f} KB (route budget)")
    route_rows.sort(key=lambda r: -r["gzip"])
    return rows, total, route_rows, over


def markdown(rows, total, route_rows, have_stats):
    mark = lambda bad: "⚠️ over" if bad else "✅"  # noqa: E731
    fmt_limit = lambda limit: "exempt" if limit is None else f"{limit / KB:.0f}"  # noqa: E731
    lines = [
        "### JS bundle size (gzip -9; performance_budget.md §3.3, report only)",
        "",
        "| File | Kind | Raw KB | Gzip KB | Budget KB | |",
        "|------|------|--------|---------|-----------|---|",
    ]
    for r in rows:
        lines.append(
            f"| {r['file']} | {r['kind']} | {r['raw'] / KB:.1f} | {r['gzip'] / KB:.1f} | {fmt_limit(r['limit'])} | {mark(r['over'])} |"
        )
    lines.append(f"| **Total (all files)** | | | **{total / KB:.1f}** | no limit | |")
    lines.append("")
    if not have_stats:
        lines.append("Route figures and vendor chunks need `--stats` (webpack stats from `react-scripts build --stats`).")
        lines.append("")
        return "\n".join(lines)
    lines += [
        "#### JS one route loads (main + its chunks, cold cache)",
        "",
        "| Route | Files | Gzip KB | Budget KB | |",
        "|-------|-------|---------|-----------|---|",
    ]
    for r in route_rows:
        lines.append(f"| {r['route']} | {len(r['files'])} | {r['gzip'] / KB:.1f} | {r['limit'] / KB:.0f} | {mark(r['over'])} |")
    lines.append("")
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("build_dir", nargs="?", default="build")
    ap.add_argument("--stats", help="webpack stats JSON (react-scripts build --stats → <build>/bundle-stats.json)")
    ap.add_argument("--summary")
    ap.add_argument("--json")
    ap.add_argument("--enforce", action="store_true")
    a = ap.parse_args(argv)

    vendor, routes = frozenset(), None
    if a.stats:
        try:
            vendor, routes = read_stats(Path(a.stats))
        except (OSError, ValueError) as exc:
            print(f"ERROR: cannot read {a.stats} ({exc}) — build with `react-scripts build --stats`", file=sys.stderr)
            return 2
        if routes is None:
            print(f"ERROR: {a.stats} has no modules list, so app and vendor chunks cannot be told apart", file=sys.stderr)
            return 2
        if not routes:
            print(f"ERROR: {a.stats} names no page-* chunk group — routes not split, or the wrong stats file", file=sys.stderr)
            return 2
    rows = measure(Path(a.build_dir), vendor)
    if not rows:
        print(f"ERROR: no .js files under {a.build_dir}/static/js — build missing or path wrong", file=sys.stderr)
        return 2
    rows, total, route_rows, over = evaluate(rows, routes)
    md = markdown(rows, total, route_rows, bool(a.stats))
    print(md)
    if a.summary:
        with open(a.summary, "a", encoding="utf-8") as fh:
            fh.write(md + "\n")
    if a.json:
        Path(a.json).write_text(
            json.dumps({"files": rows, "total_gzip": total, "routes": route_rows, "over_budget": over}, indent=2)
        )
    for msg in over:
        # GitHub annotation; visible on the PR without failing the job.
        print(f"::warning title=Bundle over budget::{msg}")
    return 1 if (a.enforce and over) else 0


if __name__ == "__main__":
    sys.exit(main())
