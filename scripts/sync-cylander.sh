#!/usr/bin/env bash
# Re-sync the vendored cylander bundle: the window, on Wayland and on aethersafha (src/gui/gwindow.cyr, ADR-0031).
#
# It calls setu and takhti, so both are vendored beside it, at the tags its own cyrius.cyml names: run their scripts with it. It adds
# `mmap` to what the stdlib list has to hold.
#
# On a new tag, read its CHANGELOG and run the window live: scripts/gui-live.sh on Wayland, scripts/live/setu-drive.py against a setu
# compositor that misbehaves, scripts/agnos-run.sh --gui on AGNOS. tests/cases/vendor.cyr pins the version.
#
# Usage: ./scripts/sync-cylander.sh [tag]   (default: 0.2.1)
set -euo pipefail

TAG="${1:-0.2.1}"
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DEST="$REPO_ROOT/src/vendor/cylander.cyr"

# For pre-release / offline dev, point at a local checkout's working-tree dist:
#   CYLANDER_LOCAL=/path/to/cylander ./scripts/sync-cylander.sh
if [ -n "${CYLANDER_LOCAL:-}" ]; then
    echo "Syncing cylander $TAG from local $CYLANDER_LOCAL/dist/cylander.cyr"
    mkdir -p "$REPO_ROOT/src/vendor"
    cp "$CYLANDER_LOCAL/dist/cylander.cyr" "$DEST"
else
    URL="https://raw.githubusercontent.com/MacCracken/cylander/${TAG}/dist/cylander.cyr"
    echo "Syncing cylander $TAG from $URL"
    mkdir -p "$REPO_ROOT/src/vendor"
    curl -sSf "$URL" -o "$DEST.part" && mv "$DEST.part" "$DEST"
fi

grep -q "^# Version: ${TAG}\$" "$DEST" || {
    echo "WARN: $DEST header does not report Version: $TAG"; }

echo "  wrote $DEST ($(wc -l < "$DEST") lines)"
echo "  remember to bump the tag in the include comments and CHANGELOG, and to run scripts/vendor-sums.sh"
