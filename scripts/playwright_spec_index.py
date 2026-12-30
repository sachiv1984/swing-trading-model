#!/usr/bin/env python3
"""
Keep the Spec File Index (§2) of docs/qa/playwright_coverage_matrix.md in step
with tests/e2e/*.spec.js (ST-84, BLG-QA-259, EPIC-07, v9.22).

  --check  (default) exit 1 when a spec file has no row, a row names no file, or
           a file is listed twice. tests/test_playwright_spec_index.py runs this
           on the real tree, so CI Pytest fails on a spec added without its row.
           Scenario counts are not checked: adding a test to a listed file is not drift.
  --write  rewrite the table: one row per file, A–Z. Counts are read again. An
           existing description is kept; a new one comes from the file's header.

A scenario is one `test(`, `test.only(`, `test.skip(` or `test.fixme(` call at
the start of a line. A call inside a loop counts once, so a run can report more.
"""
import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MATRIX = ROOT / "docs" / "qa" / "playwright_coverage_matrix.md"
SPECS = ROOT / "tests" / "e2e"

SECTION = re.compile(r"^## 2\. Spec File Index\n.*?(?=^---$)", re.MULTILINE | re.DOTALL)
ROW = re.compile(r"^\| `([^`]+\.spec\.js)` \| [^|]* \| (.*) \|$", re.MULTILINE)
SCENARIO = re.compile(r"^\s*test(?:\.(?:only|skip|fixme))?\(", re.MULTILINE)
HEADER = re.compile(r"/\*\*(.*?)\*/", re.DOTALL)
FILLER = re.compile(r"(?:\s+[—-]|:)\s+(?:Playwright (?:E2E )?|Acceptance )?tests?\b(?=\s*(?:—|\(|$))", re.IGNORECASE)


def section(text):
    m = SECTION.search(text)
    if not m:
        raise ValueError("no '## 2. Spec File Index' section ending in '---'")
    return m


def rows(text):
    """[(file, description)] of the index table, in order."""
    return ROW.findall(section(text).group(0))


def describe(source):
    """First line of the file's header comment; the next one too when only it names the story."""
    m = HEADER.search(source)
    lines = [ln.strip().lstrip("*").strip() for ln in m.group(1).splitlines()] if m else []
    lines = [ln for ln in lines if ln]
    if not lines:
        return "(no header comment)"
    text = FILLER.sub("", lines[0])
    if "ST-" not in text and len(lines) > 1 and "ST-" in lines[1]:
        story = lines[1]
        text += " — " + (story[1:].rstrip(")") if story.startswith("(") else story)
    return re.sub(r"\s+", " ", text).rstrip(" .,:;—").replace("|", "\\|")


def problems(text, files):
    listed = [name for name, _ in rows(text)]
    out = [f"{name}: no row in the Spec File Index" for name in sorted(set(files) - set(listed))]
    out += [f"{name}: listed, but no such spec file" for name in sorted(set(listed) - set(files))]
    out += [f"{name}: listed {listed.count(name)} times" for name in sorted(set(listed)) if listed.count(name) > 1]
    return out


def render(text, sources):
    kept = dict(rows(text))
    counts = {name: len(SCENARIO.findall(src)) for name, src in sources.items()}
    table = "\n".join(f"| `{n}` | {counts[n]} | {kept.get(n) or describe(sources[n])} |" for n in sorted(sources))
    body = (
        "## 2. Spec File Index\n\n"
        "Written by `python3 scripts/playwright_spec_index.py --write`. Run it in the same commit that adds, "
        "renames or removes a spec file: `tests/test_playwright_spec_index.py` fails in CI when a file has no row. "
        "A description may be edited by hand and is kept.\n\n"
        "| Spec File | Scenarios | Primary Features Covered |\n"
        "|-----------|----------|--------------------------|\n"
        f"{table}\n\n"
        f"**Total: {len(sources)} spec files, {sum(counts.values())} test scenarios** "
        "(`test(` calls; one inside a loop counts once).\n\n"
    )
    m = section(text)
    return text[:m.start()] + body + text[m.end():]


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check or rewrite the Playwright Spec File Index")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="the default")
    mode.add_argument("--write", action="store_true")
    parser.add_argument("--matrix", type=Path, default=MATRIX)
    parser.add_argument("--specs", type=Path, default=SPECS)
    args = parser.parse_args(argv)
    sources = {p.name: p.read_text(encoding="utf-8") for p in args.specs.glob("*.spec.js")}
    text = args.matrix.read_text(encoding="utf-8")
    if args.write:
        args.matrix.write_text(render(text, sources), encoding="utf-8")
        print(f"Wrote {len(sources)} rows to {args.matrix}")
        return 0
    found = problems(text, sources)
    if found:
        print("\n".join(found))
        print("\nRun: python3 scripts/playwright_spec_index.py --write", file=sys.stderr)
        return 1
    print(f"OK: all {len(sources)} spec files are in the index")
    return 0


if __name__ == "__main__":
    sys.exit(main())
