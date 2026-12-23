#!/usr/bin/env python3
"""Remind the owner of monthly CI usage reports that have no pull request.

ST-20 (BLG-OPS-210, EPIC-02, v9.21). ci-usage-report.yml pushes each report
to its own branch, ci-usage-report/<YYYY-MM>, and the owner opens the pull
request by hand (ruling 2026-12-22, docs/ops/scheduled_workflows_inventory.md).
This script lists every such branch with no open or merged pull request to
main and sends one Telegram message with a link to open each. A pull request
closed without merging does not count, nor does one merged before the report
was regenerated; delete the branch to drop a report.

Uses the `gh` CLI (GH_TOKEN, read access to contents and pull requests), and
GITHUB_REPOSITORY, TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID.

Exit 0: nothing outstanding, or the reminder was sent.
Exit 1: GitHub could not be read or the reminder could not be sent, so the
failed run is itself the notice.
"""
import json
import os
import re
import subprocess
import sys
import urllib.parse
import urllib.request

PREFIX = "ci-usage-report/"
SERVER = "https://github.com"


def gh_json(*args):
    result = subprocess.run(["gh", *args], capture_output=True, text=True, timeout=60)
    if result.returncode != 0:
        raise RuntimeError(f"gh {args[0]} failed: {result.stderr.strip()}")
    return json.loads(result.stdout)


def report_branches(repo, fetch=gh_json):
    """{branch: current commit SHA}, oldest month first."""
    refs = fetch("api", f"repos/{repo}/git/matching-refs/heads/{PREFIX}")
    found = {r["ref"].removeprefix("refs/heads/"): r["object"]["sha"] for r in refs}
    return {n: found[n] for n in sorted(found) if re.fullmatch(re.escape(PREFIX) + r"\d{4}-\d{2}", n)}


def has_live_pr(repo, branch, sha, fetch=gh_json):
    """An open pull request, or a merged one that carried the branch's current
    commit: a report regenerated after its merge needs a new one. A fork's
    branch of the same name does not count (this repository is public)."""
    prs = fetch("pr", "list", "--repo", repo, "--base", "main", "--head", branch,
                "--state", "all", "--json", "state,headRefOid,isCrossRepository")
    return any(
        p["state"] == "OPEN" or (p["state"] == "MERGED" and p["headRefOid"] == sha)
        for p in prs if not p["isCrossRepository"]
    )


def open_pr_link(repo, branch):
    title = f"[GOVERNANCE] Add monthly CI usage report {branch.removeprefix(PREFIX)}"
    return f"{SERVER}/{repo}/compare/main...{branch}?expand=1&title={urllib.parse.quote(title)}"


def build_message(repo, branches):
    lines = [f"CI usage report: {len(branches)} waiting for a pull request. Open each link and create the PR:"]
    lines += [f"{b.removeprefix(PREFIX)}: {open_pr_link(repo, b)}" for b in branches]
    return "\n".join(lines)


def send_telegram(message):
    token, chat = os.environ.get("TELEGRAM_BOT_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    if not token or not chat:
        raise RuntimeError("TELEGRAM_BOT_TOKEN/TELEGRAM_CHAT_ID not configured")
    data = urllib.parse.urlencode(
        {"chat_id": chat, "text": message, "disable_web_page_preview": "true"}
    ).encode()
    try:
        with urllib.request.urlopen(
            f"https://api.telegram.org/bot{token}/sendMessage", data=data, timeout=30
        ) as response:
            response.read()
    except Exception as exc:
        # The class only: the URL holds the bot token.
        raise RuntimeError(f"Telegram send failed ({type(exc).__name__})") from None


def main():
    repo = os.environ["GITHUB_REPOSITORY"]
    try:
        waiting = [b for b, sha in report_branches(repo).items() if not has_live_pr(repo, b, sha)]
        if not waiting:
            print("Every report branch has an open or merged pull request.")
            return 0
        message = build_message(repo, waiting)
        print(message)
        send_telegram(message)
    except Exception as exc:
        print(f"::error::{exc}")
        return 1
    print(f"Reminder sent for {len(waiting)} report(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
