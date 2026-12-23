#!/usr/bin/env bash
# Deploys the access-layer Worker (ST-27, EPIC-03, v9.21, BLG-OPS-234). Run by
# .github/workflows/deploy.yml from edge/, after `npm ci`.
#
# 1. Refuses to deploy unless EDGE_SHARED_SECRET is stored on the Worker as a
#    Secret. `wrangler deploy` replaces plain-text variables with the config's,
#    so a plain-text EDGE_SHARED_SECRET is deleted by the deploy and the Worker
#    then refuses every request (what happened on 2026-12-21).
# 2. Keeps wrangler's full output out of the log. After a dashboard edit,
#    wrangler prints a diff that includes plain-text variable values, and this
#    repository's run logs may be public. Only lines that cannot hold a value are
#    printed: a line this script does not recognise is counted, not shown.
#
# Tests: edge/deploy.test.mjs. Runbook: docs/ops/access_control_runbook.md.
set -euo pipefail

RUNBOOK="docs/ops/access_control_runbook.md §3 Part A step 6"

for v in CLOUDFLARE_API_TOKEN CLOUDFLARE_ACCOUNT_ID API_ORIGIN ACCESS_TEAM_DOMAIN ACCESS_AUD; do
  if [ -z "${!v:-}" ]; then echo "::error::$v is not set (docs/ops/access_control_runbook.md)"; exit 1; fi
done

umask 077
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT

# Names and types only: Cloudflare never returns a secret's value.
if ! npx wrangler secret list --format json >"$work/secrets.json" 2>"$work/secrets.err"; then
  cat "$work/secrets.err" "$work/secrets.json"
  echo "::error::Could not list the Worker's secrets, so EDGE_SHARED_SECRET was not confirmed. Nothing was deployed. See $RUNBOOK."
  exit 1
fi
if ! node -e '
  const list = JSON.parse(require("fs").readFileSync(process.argv[1], "utf8"));
  const ok = Array.isArray(list) && list.some((s) => s.name === "EDGE_SHARED_SECRET" && s.type === "secret_text");
  process.exit(ok ? 0 : 1);
' "$work/secrets.json" 2>/dev/null; then
  echo "::error::EDGE_SHARED_SECRET is not stored on the Worker as type Secret (missing, or added as plain text). Nothing was deployed: a deploy would leave the Worker refusing every request. Fix it with $RUNBOOK, then re-run this workflow."
  exit 1
fi
echo "EDGE_SHARED_SECRET is stored on the Worker as a Secret."

status=0
npx wrangler deploy \
  --var "API_ORIGIN:${API_ORIGIN}" \
  --var "ACCESS_TEAM_DOMAIN:${ACCESS_TEAM_DOMAIN}" \
  --var "ACCESS_AUD:${ACCESS_AUD}" >"$work/deploy.log" 2>&1 || status=$?

# Warning and error headlines are shown; a config diff's values are on the
# lines after its headline.
safe='wrangler [0-9]+\.[0-9]+\.[0-9]+|\[(WARNING|ERROR)\]|^Total Upload: |^Uploaded |^Deployed |^ +https://[a-z0-9.-]+\.workers\.dev$|^Current Version ID: '
# wrangler colours its headlines even when writing to a file.
sed $'s/\x1b\\[[0-9;]*m//g' "$work/deploy.log" >"$work/plain.log"
grep -E "$safe" "$work/plain.log" || true
hidden=$(grep -vE "$safe" "$work/plain.log" | grep -c '[^[:space:]]' || true)
echo "(${hidden} other wrangler output lines not shown: they can include variable values.)"

if [ "$status" -ne 0 ]; then
  echo "::error::wrangler deploy failed (exit $status). To read its full output, run edge/deploy.sh's wrangler command from your own machine."
  exit "$status"
fi
