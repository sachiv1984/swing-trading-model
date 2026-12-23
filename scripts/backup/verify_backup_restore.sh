#!/usr/bin/env bash
# Restore an encrypted backup into an empty scratch database and check it (BLG-SEC-52, BLG-OPS-127).
#
# Usage: verify_backup_restore.sh <backup.age> <key-file> <scratch-database-url>
#
# Never point this at production or staging. Database errors can quote stored rows,
# so only the line number and error code are printed.
set -euo pipefail

BACKUP=$1 KEY=$2 SCRATCH_URL=$3
PSQL=${PSQL:-psql}
WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT

age -d -i "$KEY" -o "$WORK/dump.sql" "$BACKUP"

# Strip what exists only inside Supabase's own Postgres image: the CREATE/COMMENT
# ON EXTENSION statements, and whole COPY ... \. data blocks in those extensions'
# schemas (e.g. vault.secrets), which would fail with "relation does not exist".
# A real recovery restores into another Supabase project, which has them. Extensions
# bundled with vanilla Postgres (pgcrypto, uuid-ossp, pg_stat_statements) stay in.
awk '
  BEGIN { skip = 0 }
  /^COPY (vault|cron|graphql|net|pgsodium)\./ { skip = 1; next }
  skip && /^\\\.$/ { skip = 0; next }
  skip { next }
  /CREATE EXTENSION IF NOT EXISTS "?(supabase_vault|pg_graphql|pgjwt|pgsodium|pg_net|pg_cron)"?/ { next }
  /COMMENT ON EXTENSION "?(supabase_vault|pg_graphql|pgjwt|pgsodium|pg_net|pg_cron)"?/ { next }
  { print }
' "$WORK/dump.sql" > "$WORK/filtered.sql"

# ON_ERROR_STOP is required: psql otherwise continues past a failure and exits 0.
if ! "$PSQL" "$SCRATCH_URL" -X -q -v ON_ERROR_STOP=1 -v VERBOSITY=sqlstate \
    -f "$WORK/filtered.sql" > /dev/null 2> "$WORK/errors.txt"; then
  echo "::error::the backup did not restore (dump line and Postgres error code below)"
  grep -oE ':[0-9]+: (ERROR|FATAL|PANIC): +[0-9A-Z]{5}' "$WORK/errors.txt" | head -5 || echo "no error code reported"
  exit 1
fi

COUNT=$("$PSQL" "$SCRATCH_URL" -X -t -A -c "SELECT COUNT(*) FROM public.portfolios;" 2>/dev/null) || COUNT=0
if [ "$COUNT" -lt 1 ]; then
  echo "::error::the restored portfolios table is missing or empty"
  exit 1
fi
echo "Restore verified: the encrypted backup restores and portfolios has $COUNT row(s)."
