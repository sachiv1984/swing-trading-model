#!/usr/bin/env bash
# Encrypt a database dump to the owner's public key, then delete the plain dump (BLG-SEC-52).
#
# Usage: encrypt_backup.sh <dump.sql> <out.age> [<check-key-file>]
#
# With <check-key-file>, a one-off key is created there and the file is encrypted
# to it as well, so the same run can prove the encrypted file restores without
# the owner's private key. The caller deletes that key; it must never be uploaded.
# Without a valid public key this stops, so a plain dump is never uploaded.
set -euo pipefail

DUMP=$1 OUT=$2 CHECK_KEY=${3:-}
RECIPIENTS=${BACKUP_RECIPIENTS_FILE:-"$(dirname "$0")/../../.github/backup-recipients.txt"}

if ! grep -qE '^age1[02-9ac-hj-np-z]{58}$' "$RECIPIENTS"; then
  echo "::error::no backup public key in $RECIPIENTS; the backup was not encrypted and must not be uploaded"
  exit 1
fi

ARGS=(-R "$RECIPIENTS")
if [ -n "$CHECK_KEY" ]; then
  (umask 077; age-keygen -o "$CHECK_KEY" 2>/dev/null)
  ARGS+=(-r "$(age-keygen -y "$CHECK_KEY")")
fi
age "${ARGS[@]}" -o "$OUT" "$DUMP"

if [ "$(head -c 21 "$OUT")" != "age-encryption.org/v1" ]; then
  echo "::error::$OUT is not an encrypted age file"
  exit 1
fi
rm -f "$DUMP"
echo "Encrypted: $OUT ($(stat -c%s "$OUT") bytes)"
