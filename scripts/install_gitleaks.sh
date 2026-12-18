#!/usr/bin/env bash
# Install a pinned gitleaks into a local tools folder, checksum-verified.
#
# ST-13 (EPIC-02, v9.20, BLG-OPS-231). The agent execution environment has no
# gitleaks, so .githooks/pre-commit skipped the secret scan and a finding (for
# example a made-up UUID in a spec example) first showed in CI's Secret Scan
# after the PR opened. scripts/pre_pr_secret_scan.sh runs the scan before
# `gh pr create` (execution_prompt.md §3.2.B) and halts when gitleaks is
# missing; this script is how the engine gets it.
#
# The version and SHA-256 sums are pinned here (from the release's own
# checksums file) so a moved or replaced release asset fails the install.
# To upgrade: change GITLEAKS_VERSION and the three sums together, from
# https://github.com/gitleaks/gitleaks/releases/download/v<ver>/gitleaks_<ver>_checksums.txt
#
# Usage: scripts/install_gitleaks.sh [install_dir]
#   install_dir defaults to $HOME/.local/bin. Prints the installed path.
set -euo pipefail

GITLEAKS_VERSION="8.30.1"
declare -A SHA256=(
  [linux_x64]="551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb"
  [darwin_x64]="dfe101a4db2255fc85120ac7f3d25e4342c3c20cf749f2c20a18081af1952709"
  [darwin_arm64]="b40ab0ae55c505963e365f271a8d3846efbc170aa17f2607f13df610a9aeb6a5"
)

dest="${1:-$HOME/.local/bin}"

os="$(uname -s | tr '[:upper:]' '[:lower:]')"
arch="$(uname -m)"
case "$arch" in
  x86_64|amd64) arch=x64 ;;
  arm64|aarch64) arch=arm64 ;;
esac
platform="${os}_${arch}"
expected="${SHA256[$platform]:-}"
if [[ -z "$expected" ]]; then
  echo "install_gitleaks: no pinned checksum for platform ${platform}" >&2
  exit 1
fi

if [[ -x "$dest/gitleaks" ]] && "$dest/gitleaks" version 2>/dev/null | grep -qx "v\?${GITLEAKS_VERSION}"; then
  echo "$dest/gitleaks"
  exit 0
fi

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
asset="gitleaks_${GITLEAKS_VERSION}_${platform}.tar.gz"
curl -sSfL -o "$tmp/$asset" \
  "https://github.com/gitleaks/gitleaks/releases/download/v${GITLEAKS_VERSION}/${asset}"
actual="$(sha256sum "$tmp/$asset" 2>/dev/null | cut -d' ' -f1 || shasum -a 256 "$tmp/$asset" | cut -d' ' -f1)"
if [[ "$actual" != "$expected" ]]; then
  echo "install_gitleaks: checksum mismatch for ${asset} (expected ${expected}, got ${actual})" >&2
  exit 1
fi
tar -xzf "$tmp/$asset" -C "$tmp" gitleaks
mkdir -p "$dest"
install -m 0755 "$tmp/gitleaks" "$dest/gitleaks"
echo "$dest/gitleaks"
