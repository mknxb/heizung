#!/bin/sh
# Holt die aktuelle index.html aus GitHub (Branch main) in den Web-Station-Ordner.
# DSM Aufgabenplaner: stündlich, Benutzer root (oder ein Benutzer mit Schreibrecht auf /volume1/web/heizung).
set -eu
DEST="${ETA_WEB_DIR:-/volume1/web/heizung}"
URL="https://raw.githubusercontent.com/mknxb/heizung/main/index.html"
mkdir -p "$DEST/data"
TMP="$DEST/.index.html.tmp"
if curl -fsS --max-time 30 -o "$TMP" "$URL" && grep -q "Heizung" "$TMP"; then
  chmod 644 "$TMP"
  mv -f "$TMP" "$DEST/index.html"
else
  rm -f "$TMP"
  echo "index.html konnte nicht geladen werden" >&2
  exit 1
fi
