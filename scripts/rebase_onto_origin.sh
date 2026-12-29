#!/usr/bin/env bash
# Rebase the checked-out branch onto any commit pushed to it while a job ran.
# Used by .github/workflows/update-visual-snapshots.yml; tested by
# tests/test_rebase_onto_origin.py (ST-64, BLG-OPS-225, v9.22).
#
# Files the run left modified are stashed around the rebase (--autostash) and are
# not committed. Fetches only this branch. On failure nothing is left half done,
# and the message says which of the three things went wrong.
#
# Usage: scripts/rebase_onto_origin.sh <branch>
set -uo pipefail
branch="$1"
echo "Working tree before the rebase (not committed):"
git status --short

if ! git fetch origin "$branch"; then
  echo "::error::Could not fetch origin/$branch. Nothing was pushed."
  exit 1
fi
if git rebase --autostash FETCH_HEAD; then
  exit 0
fi
if [ -d "$(git rev-parse --git-path rebase-merge)" ] || [ -d "$(git rev-parse --git-path rebase-apply)" ]; then
  echo "Conflicting files:"
  git diff --name-only --diff-filter=U
  git rebase --abort
  echo "::error::Rebase onto origin/$branch conflicted: the branch's baselines changed during this run. Nothing was pushed; the regenerated PNGs are in the updated-visual-snapshots artifact."
else
  echo "::error::Git refused to start the rebase onto origin/$branch (see its message above). This is not a conflict with the branch. Nothing was pushed; the regenerated PNGs are in the updated-visual-snapshots artifact."
fi
exit 1
