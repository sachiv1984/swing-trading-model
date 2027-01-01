#!/usr/bin/env python3
"""
Keep one GitHub issue in step with a list of problems: open it when there are
some, rewrite it when they change, close it when there are none.

Usage: python3 scripts/reconcile_issue.py --label <label> --title <title> --body-file <file> [--notify]
An empty file means no problems. --notify also sends the text to Telegram whenever
there are problems. Needs `gh` signed in with permission to write issues.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from telegram_notify import send_telegram  # noqa: E402


def gh(*args, text=None):
    return subprocess.run(["gh", *args], input=text, capture_output=True, text=True, check=True, timeout=60).stdout


def reconcile(label, title, body, run=gh):
    """What was done: opened, updated, unchanged, closed or nothing."""
    body = body.strip()
    found = json.loads(run("issue", "list", "--label", label, "--state", "open", "--json", "number,body", "--limit", "5") or "[]")
    if not body:
        for issue in found:
            run("issue", "close", str(issue["number"]), "--comment", "All clear on the latest check.")
        return "closed" if found else "nothing"
    if not found:
        run("label", "create", label, "--force", "--color", "b60205", "--description", "Kept up to date by a workflow")
        run("issue", "create", "--title", title, "--label", label, "--body-file", "-", text=body)
        return "opened"
    if found[0]["body"].replace("\r\n", "\n").strip() == body:
        return "unchanged"
    run("issue", "edit", str(found[0]["number"]), "--body-file", "-", text=body)
    return "updated"


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    for name in ("--label", "--title", "--body-file"):
        parser.add_argument(name, required=True)
    parser.add_argument("--notify", action="store_true")
    args = parser.parse_args()
    body = Path(args.body_file).read_text(encoding="utf-8")
    print(f"{args.label}: {reconcile(args.label, args.title, body)}")
    if args.notify and body.strip():
        send_telegram(f"{args.title}\n\n{body.strip()[:3500]}")


if __name__ == "__main__":
    main()
