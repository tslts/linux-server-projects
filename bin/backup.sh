#!/bin/bash

set -u

SOURCE="/var/www/production"
DEST_USER="almalinux"
DEST_HOST="192.168.1.180"
DEST_DIR="/srv/backups/html"
TIMESTAMP=$(date +%Y-%m-%d_%H-%M-%S)
BACKUP_NAME="html-${TIMESTAMP}.tar.gz"
LOG="$HOME/backup-html.log"

log() {
    echo "$(date '+%Y-%m-%d %H:%M:%S') $*" >> "$LOG"
}
#create archive (-c for new archive, -z zip in gzip format, -C navigate first to directory and -f sends archive next command)
#umask 077 modifies default permissions and cat > writes temp file to destination and after success is renamed to actual backup 
if ! /usr/bin/tar -czf - -C /var/www html |
    /usr/bin/ssh "${DEST_USER}@${DEST_HOST}" \
    "umask 077; cat > '${DEST_DIR}/${BACKUP_NAME}.tmp' &&
     mv '${DEST_DIR}/${BACKUP_NAME}.tmp' '${DEST_DIR}/${BACKUP_NAME}'"
then
    log "FAILURE backup=${BACKUP_NAME}"
    exit 1
fi

log "SUCCESS backup=${BACKUP_NAME}"

#keep two most recent backups
/usr/bin/ssh "${DEST_USER}@${DEST_HOST}" \
    "cd '${DEST_DIR}' &&
     ls -1t html-*.tar.gz 2>/dev/null | tail -n +3 | xargs -r rm -f --"

exit 0
