#!/usr/bin/env bash
# Re-sync the vendored takhti bundle: the clipboard of aethersafha, which cylander calls. thoth's window does not copy or paste yet.
#
# Take the tag that cylander's cyrius.cyml names. tests/cases/vendor.cyr pins the version.
#
# Usage: ./scripts/sync-takhti.sh [tag]   (default: 0.1.0)
set -euo pipefail

TAG="${1:-0.1.0}"
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DEST="$REPO_ROOT/src/vendor/takhti.cyr"

# For pre-release / offline dev, point at a local checkout's working-tree dist:
#   TAKHTI_LOCAL=/path/to/takhti ./scripts/sync-takhti.sh
if [ -n "${TAKHTI_LOCAL:-}" ]; then
    echo "Syncing takhti $TAG from local $TAKHTI_LOCAL/dist/takhti.cyr"
    mkdir -p "$REPO_ROOT/src/vendor"
    cp "$TAKHTI_LOCAL/dist/takhti.cyr" "$DEST"
else
    URL="https://raw.githubusercontent.com/MacCracken/takhti/${TAG}/dist/takhti.cyr"
    echo "Syncing takhti $TAG from $URL"
    mkdir -p "$REPO_ROOT/src/vendor"
    curl -sSf "$URL" -o "$DEST.part" && mv "$DEST.part" "$DEST"
fi

grep -q "^# Version: ${TAG}\$" "$DEST" || {
    echo "WARN: $DEST header does not report Version: $TAG"; }

echo "  wrote $DEST ($(wc -l < "$DEST") lines)"
echo "  remember to bump the tag in the include comments and CHANGELOG, and to run scripts/vendor-sums.sh"
