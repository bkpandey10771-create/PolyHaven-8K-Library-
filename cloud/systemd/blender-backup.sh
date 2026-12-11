#!/usr/bin/env bash
set -Eeuo pipefail
ROOT=/opt/cloud-blender
DATA="$ROOT/persistent-data"
BACKUPS="$DATA/backups"
mkdir -p "$BACKUPS"
STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
TMP="$BACKUPS/.workspace-$STAMP.tar.gz.tmp"
OUT="$BACKUPS/workspace-$STAMP.tar.gz"
tar -czf "$TMP" -C "$DATA" workspace
mv "$TMP" "$OUT"
find "$BACKUPS" -maxdepth 1 -type f -name 'workspace-*.tar.gz' -printf '%T@ %p\n' | sort -nr | awk 'NR>7 {print $2}' | while IFS= read -r old; do rm -f -- "$old"; done
