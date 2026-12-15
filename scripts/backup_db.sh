#!/bin/sh
# Daily database backup. Run by cron, see docs/deploy.md
set -eu
umask 077

BACKUP_DIR="$HOME/backups"
FILE="$BACKUP_DIR/ssk-$(date +%F-%H%M).dump"

cd "$(dirname "$0")/.."
mkdir -p "$BACKUP_DIR"

# Write to a temporary file first: a failed dump must not look like a good one
trap 'rm -f "$FILE.tmp"' EXIT
docker compose exec -T db sh -c 'pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" -Fc' > "$FILE.tmp"
mv "$FILE.tmp" "$FILE"

# Old copies are removed only after a new one is ready
find "$BACKUP_DIR" -name 'ssk-*.dump' -mtime +7 -delete
