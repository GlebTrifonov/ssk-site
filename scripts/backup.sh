#!/bin/sh
# Daily backup of the database and photos. Run by cron, see docs/deploy.md
set -eu
umask 077

BACKUP_DIR="$HOME/backups"
STAMP="$(date +%F-%H%M)"
DB_FILE="$BACKUP_DIR/ssk-$STAMP.dump"
MEDIA_FILE="$BACKUP_DIR/ssk-media-$STAMP.tar.gz"

cd "$(dirname "$0")/.."
mkdir -p "$BACKUP_DIR"

# Write to temporary files first: a failed backup must not look like a good one
trap 'rm -f "$DB_FILE.tmp" "$MEDIA_FILE.tmp"' EXIT
docker compose exec -T db sh -c 'pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" -Fc' > "$DB_FILE.tmp"
mv "$DB_FILE.tmp" "$DB_FILE"
docker compose exec -T web tar -czf - -C /app media > "$MEDIA_FILE.tmp"
mv "$MEDIA_FILE.tmp" "$MEDIA_FILE"

# Old copies are removed only after both new ones are ready
find "$BACKUP_DIR" \( -name 'ssk-*.dump' -o -name 'ssk-media-*.tar.gz' \) -mtime +7 -delete
