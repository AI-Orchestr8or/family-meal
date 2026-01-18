#!/bin/bash
BACKUP_DIR="/home/pi/familymeal/backups"
DB_PATH="/home/pi/familymeal/data/familymeal.db"
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="$BACKUP_DIR/familymeal_$DATE.db"

mkdir -p $BACKUP_DIR

if [ -f "$DB_PATH" ]; then
    cp "$DB_PATH" "$BACKUP_FILE"
    echo "Backup created: $BACKUP_FILE"
    
    ls -t $BACKUP_DIR/familymeal_*.db | tail -n +8 | xargs -r rm
    echo "Old backups cleaned up (keeping last 7)"
else
    echo "Database not found: $DB_PATH"
    exit 1
fi
