#!/usr/bin/env bash
# Scan this branch's own commits for secrets before its PR opens.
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
# Exit codes:
#   0  no findings
#   1  findings (printed, redacted) — fix or fingerprint them before the PR
#   2  gitleaks is not installed — HALT; run scripts/install_gitleaks.sh.
#      Never treated as a pass: a missing tool is not a clean scan.
#   3  the base ref cannot be resolved (run `git fetch origin` first)
#   4  gitleaks itself failed (bad config, git error): not a finding, not a pass
#
# Usage: scripts/pre_pr_secret_scan.sh [base_branch]   (default: main)
set -uo pipefail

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

if ! git rev-parse --verify --quiet "origin/${base}" >/dev/null; then
  echo "pre_pr_secret_scan: origin/${base} not found; run git fetch origin" >&2
  exit 3
fi

range="origin/${base}..HEAD"
count="$(git rev-list --count "$range")"
echo "pre_pr_secret_scan: $("$gitleaks_bin" version) over ${range} (${count} commits)"
if [[ "$count" == "0" ]]; then
  echo "pre_pr_secret_scan: no commits to scan"
  exit 0
fi

# Findings exit with a code of our own (--exit-code 10), so a gitleaks error
# (which exits 1) is not reported as findings.
"$gitleaks_bin" git --config .gitleaks.toml --log-opts="${range}" --redact --verbose --no-banner --exit-code 10 .
status=$?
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
