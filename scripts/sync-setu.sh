#!/usr/bin/env bash
# Re-sync the vendored setu bundle: the AGNOS display protocol and its client. cylander speaks it on AGNOS, and on Linux under a setu
# compositor; nothing of thoth's own calls it.
#
# The bundle is self-contained over the stdlib and adds no [deps].stdlib entry. Take the tag that cylander's cyrius.cyml names, and
# takhti's with it. tests/cases/vendor.cyr pins the version, and tests/cases/gwindow.cyr plays a compositor with it.
#
# Usage: ./scripts/sync-setu.sh [tag]   (default: 0.13.0)
set -euo pipefail

TAG="${1:-0.13.0}"
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DEST="$REPO_ROOT/src/vendor/setu.cyr"

# For pre-release / offline dev, point at a local checkout's working-tree dist:
#   SETU_LOCAL=/path/to/setu ./scripts/sync-setu.sh
if [ -n "${SETU_LOCAL:-}" ]; then
    echo "Syncing setu $TAG from local $SETU_LOCAL/dist/setu.cyr"
    mkdir -p "$REPO_ROOT/src/vendor"
    cp "$SETU_LOCAL/dist/setu.cyr" "$DEST"
else
    URL="https://raw.githubusercontent.com/MacCracken/setu/${TAG}/dist/setu.cyr"
    echo "Syncing setu $TAG from $URL"
    mkdir -p "$REPO_ROOT/src/vendor"
    curl -sSf "$URL" -o "$DEST.part" && mv "$DEST.part" "$DEST"
fi

grep -q "^# Version: ${TAG}\$" "$DEST" || {
    echo "WARN: $DEST header does not report Version: $TAG"; }

echo "  wrote $DEST ($(wc -l < "$DEST") lines)"
echo "  remember to bump the tag in the include comments and CHANGELOG, and to run scripts/vendor-sums.sh"
