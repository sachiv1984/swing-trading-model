#!/usr/bin/env bash
# Scan a range of commits for secrets: this branch's own commits before its PR
# opens, and in CI every commit of the pull request or push.
#
# ST-13 (EPIC-02, v9.20, BLG-OPS-231); run by execution_prompt.md §3.2.B
# before `gh pr create`. CI's Secret Scan (secret-scanning.yml) scans every
# commit in the PR, so a finding cannot be fixed by editing the line later: it
# needs a .gitleaksignore fingerprint. Scanning here, before the PR exists,
# shows the result while the branch can still be changed.
#
# Uses the same config as CI (.gitleaks.toml, plus .gitleaksignore, which
# gitleaks reads from the source root). Scans origin/<base>..HEAD.
#
# CI's Secret Scan runs this same script (ST-67, BLG-SEC-53, v9.22), so both give
# one answer. The gitleaks action it replaced scanned only the first 30 commits
# of a pull request. Merge commits are compared with what git would have merged by
# itself (--diff-merges=remerge), so text typed while resolving a conflict is
# scanned too; a plain log shows nothing for a merge.
#
# Exit codes:
#   0  no findings
#   1  findings (printed, redacted) — fix or fingerprint them before the PR
#   2  gitleaks is not installed — HALT; run scripts/install_gitleaks.sh.
#      Never treated as a pass: a missing tool is not a clean scan.
#   3  the base ref or range cannot be resolved (run `git fetch origin` first)
#   4  gitleaks itself failed (bad config, git error): not a finding, not a pass
#
# Usage: scripts/pre_pr_secret_scan.sh [base_branch]   (default: main)
#        scripts/pre_pr_secret_scan.sh --range <from>..<to>
#        scripts/pre_pr_secret_scan.sh --range <full commit SHA>   (it and all before it)
set -uo pipefail

range=""
if [[ "${1:-}" == "--range" ]]; then
  range="${2:-}"
  if [[ ! "$range" =~ ^[0-9A-Za-z][^[:space:]]*\.\.[0-9A-Za-z][^[:space:]]*$ && ! "$range" =~ ^[0-9a-f]{40}$ ]]; then
    echo "pre_pr_secret_scan: --range needs <from>..<to> or a full commit SHA" >&2
    exit 3
  fi
fi
base="${1:-main}"
root="$(git rev-parse --show-toplevel)"
cd "$root" || exit 3

gitleaks_bin="$(command -v gitleaks || true)"
if [[ -z "$gitleaks_bin" && -x "$HOME/.local/bin/gitleaks" ]]; then
  gitleaks_bin="$HOME/.local/bin/gitleaks"
fi
if [[ -z "$gitleaks_bin" ]]; then
  echo "HALT: gitleaks is not installed, so the pre-PR secret scan cannot run." >&2
  echo "      Install it with scripts/install_gitleaks.sh, then re-run this script." >&2
  echo "      Do not open the PR until this scan has run (execution_prompt.md §3.2.B)." >&2
  exit 2
fi

if [[ -z "$range" ]]; then
  if ! git rev-parse --verify --quiet "origin/${base}" >/dev/null; then
    echo "pre_pr_secret_scan: origin/${base} not found; run git fetch origin" >&2
    exit 3
  fi
  range="origin/${base}..HEAD"
fi
if ! count="$(git rev-list --count "$range" --)"; then
  echo "pre_pr_secret_scan: cannot read the commits in ${range}" >&2
  exit 3
fi
echo "pre_pr_secret_scan: $("$gitleaks_bin" version) over ${range} (${count} commits)"
if [[ "$count" == "0" ]]; then
  echo "pre_pr_secret_scan: no commits to scan"
  exit 0
fi

# Findings exit with a code of our own (--exit-code 10), so a gitleaks error
# (which exits 1) is not reported as findings.
# gitleaks also exits 0 having scanned nothing when git writes to stderr (an old
# git rejects --diff-merges=remerge), so its own message for that is a failure too.
log="$(mktemp)"
trap 'rm -f "$log"' EXIT
"$gitleaks_bin" git --config .gitleaks.toml --log-opts="--diff-merges=remerge ${range}" --redact --verbose --no-banner --no-color --exit-code 10 . 2>&1 | tee "$log"
status=${PIPESTATUS[0]}
if [[ $status -eq 0 ]] && grep -qE 'stderr is not empty|ERR ' "$log" ; then
  status=git-error
fi
if [[ $status -eq 0 ]]; then
  echo "pre_pr_secret_scan: clean"
  exit 0
fi
if [[ $status -eq 10 ]]; then
  echo "pre_pr_secret_scan: FINDINGS — fix or fingerprint (.gitleaksignore, Cybersecurity & Trust Lead) before gh pr create" >&2
  exit 1
fi
echo "pre_pr_secret_scan: gitleaks failed (exit ${status}) — not a scan result; fix the error above and re-run" >&2
exit 4
