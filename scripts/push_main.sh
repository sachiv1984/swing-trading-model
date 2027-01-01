#!/usr/bin/env bash
# Send the commits on the local main branch to GitHub as one pull request.
#
# main takes changes only through a pull request with passing checks (CLAUDE.md §2), and
# .githooks/pre-push refuses a direct push. Routines still commit on the local main; where
# one says "push", run this. Run it again to add later commits to the same pull request.
# It never merges: the user does, with "Create a merge commit", so that `git pull` on
# main afterwards is a fast-forward.
#
# Usage: scripts/push_main.sh ["[GOVERNANCE] <title>"]   (default: the newest commit's subject)
set -euo pipefail

BRANCH=governance/main-updates
cd "$(git rev-parse --show-toplevel)"

if [ "$(git rev-parse --abbrev-ref HEAD)" != main ]; then
  echo "Not on main: push this branch as usual." >&2
  exit 1
fi
git fetch -q origin main
if [ -z "$(git log origin/main..HEAD --format=%H)" ]; then
  echo "Nothing to send: main has no commits that GitHub lacks."
  exit 0
fi
if ! git merge-base --is-ancestor origin/main HEAD; then
  echo "GitHub's main has commits this one lacks. Run 'git merge --no-edit origin/main', then this again." >&2
  exit 1
fi

TITLE=${1:-$(git log -1 --no-merges --format=%s)}
case "$TITLE" in "[GOVERNANCE] "*) ;; *) TITLE="[GOVERNANCE] $TITLE" ;; esac

"${SECRET_SCAN:-scripts/pre_pr_secret_scan.sh}"

# No force: if another session's commits are waiting there, this fails instead of losing them.
git push -q origin "HEAD:refs/heads/$BRANCH"

BODY=$(printf 'Commits made on the local `main`:\n\n%s\n\n🤖 Generated with [Claude Code](https://claude.com/claude-code)\n' \
  "$(git log origin/main..HEAD --no-merges --reverse --format='- %s (%h)')")
URL=$(gh pr list --head "$BRANCH" --state open --json url --jq '.[0].url // empty')
if [ -n "$URL" ]; then
  gh pr edit "$URL" --body "$BODY" > /dev/null || echo "Could not refresh the description; the commits are there." >&2
else
  URL=$(gh pr create --base main --head "$BRANCH" --title "$TITLE" --body "$BODY")
fi
echo "Waiting for the user to merge: $URL"
