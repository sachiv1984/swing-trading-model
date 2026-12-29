#!/usr/bin/env python3
"""
Alert when the repository stops being public (ST-57, BLG-OPS-245, v9.22).

GitHub does not bill Actions minutes or artifact storage on a public repository.
On a private one the free plan includes 2,000 minutes and 500 MB, far below what
CI uses (docs/ops/scheduled_workflows_inventory.md, "If the repository becomes
private"). When the allowance runs out GitHub stops every workflow, including
the stop update, the alerts and the database backup. This check sends a Telegram
message on each daily run while the repository is not public.

Uses the `gh` CLI (GH_TOKEN), GITHUB_REPOSITORY, TELEGRAM_BOT_TOKEN and
TELEGRAM_CHAT_ID.

Exit 0: public. Exit 1: not public (message sent), or the visibility could not be
read or the message not sent, so the failed run is itself the notice.
"""
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from telegram_notify import send_telegram  # noqa: E402


def read_visibility(repo):
    result = subprocess.run(["gh", "api", f"repos/{repo}", "--jq", ".visibility"],
                            capture_output=True, text=True, timeout=60)
    value = result.stdout.strip()
    if result.returncode != 0 or value not in ("public", "private", "internal"):
        raise RuntimeError(f"Could not read the visibility of {repo}: {result.stderr.strip()[:200] or value!r}")
    return value


def build_message(repo, visibility):
    return (
        f"{repo} is now {visibility}. GitHub Actions minutes and storage are limited while it is, and CI uses "
        "more than the free allowance. When it runs out, the nightly stop update, the alerts and the database "
        "backup stop. Follow \"If the repository becomes private\" in docs/ops/scheduled_workflows_inventory.md."
    )


def main():
    repo = os.environ["GITHUB_REPOSITORY"]
    try:
        visibility = read_visibility(repo)
        if visibility == "public":
            print(f"{repo} is public: Actions minutes and storage are not billed.")
            return 0
        message = build_message(repo, visibility)
        print(f"::error::{message}")
        send_telegram(message)
    except Exception as exc:
        print(f"::error::{exc}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
