#!/usr/bin/env bash
# BUMP VERSION wrapper: writes snapshots/<source>/<version>/manifest.json + CHANGELOG entry.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 scripts/bump-version.py "$@"
