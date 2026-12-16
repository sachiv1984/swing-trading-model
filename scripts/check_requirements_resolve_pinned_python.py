#!/usr/bin/env python3
"""
Check that the backend requirements resolve on the pinned Python (ST-37, BLG-TECH-24,
EPIC-05, v9.19).

The backend runs on the Python in backend/.python-version (3.11.0; render.yaml's
PYTHON_VERSION and every CI setup-python step use the same). A pinned bump that needs a
newer Python installs in a newer local venv but fails the Render build and CI: in v9.12
numpy 2.5.3 (Python >= 3.12) failed with "No matching distribution found".

This asks pip to resolve backend/requirements.txt and backend/requirements-dev.txt, with
every dependency, for the pinned Python's major.minor version, without installing:

    pip install --dry-run --ignore-installed --only-binary=:all:
        --python-version <X.Y> --implementation cp --target <tmp> -r ... -r ...

Limits, stated in the failure text too:
- pip accepts --python-version only with --only-binary=:all:, so a pin published only as
  a source distribution (no wheel) is reported as not resolvable even if it would build.
- The platform is the machine running the check (CI: ubuntu x86_64, as Render).
- It needs network access to the package index.

Usage: python3 scripts/check_requirements_resolve_pinned_python.py [--pip <python>]
Exit 0 = resolves; 1 = does not resolve (pip's output is printed); 2 = setup error.
"""
import argparse
import re
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
PYTHON_VERSION_FILE = REPO_ROOT / "backend" / ".python-version"
REQUIREMENT_FILES = [
    REPO_ROOT / "backend" / "requirements.txt",
    REPO_ROOT / "backend" / "requirements-dev.txt",
]


def pinned_major_minor(text):
    """'3.11.0' -> '3.11'. Raises ValueError for anything that is not X.Y or X.Y.Z."""
    value = (text or "").strip()
    match = re.fullmatch(r"(\d+)\.(\d+)(?:\.\d+)?", value)
    if not match:
        raise ValueError(f"backend/.python-version holds {value!r}, not a version like 3.11.0")
    return f"{match.group(1)}.{match.group(2)}"


def build_pip_command(python, version, requirement_files, target):
    cmd = [
        python, "-m", "pip", "install", "--dry-run", "--ignore-installed", "--quiet",
        "--disable-pip-version-check", "--only-binary=:all:",
        "--python-version", version, "--implementation", "cp", "--target", str(target),
    ]
    for path in requirement_files:
        cmd += ["-r", str(path)]
    return cmd


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    parser.add_argument("--pip", default=sys.executable, help="Python whose pip resolves (default: this one)")
    parser.add_argument("--python-version-file", default=str(PYTHON_VERSION_FILE))
    parser.add_argument("requirements", nargs="*", help="requirement files (default: backend/requirements*.txt)")
    args = parser.parse_args(argv)

    try:
        version = pinned_major_minor(Path(args.python_version_file).read_text())
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}")
        return 2
    files = [Path(p) for p in args.requirements] or REQUIREMENT_FILES
    missing = [str(p) for p in files if not p.exists()]
    if missing:
        print(f"ERROR: requirement file(s) not found: {', '.join(missing)}")
        return 2

    with tempfile.TemporaryDirectory() as target:
        cmd = build_pip_command(args.pip, version, files, target)
        result = subprocess.run(cmd, capture_output=True, text=True)
    names = ", ".join(p.name for p in files)
    if result.returncode == 0:
        print(f"OK: {names} resolve for Python {version} (backend/.python-version).")
        return 0
    print(f"FAIL: {names} do not resolve for Python {version} (backend/.python-version).")
    print("A pin probably needs a newer Python (e.g. numpy 2.5 needs 3.12). Keep the last")
    print("release that supports the pinned Python, or move the pin in backend/.python-version,")
    print("render.yaml and CI together. A pin with no wheel also fails here (--only-binary).")
    print("--- pip output ---")
    print((result.stdout + result.stderr).strip())
    return 1


if __name__ == "__main__":
    sys.exit(main())
