#!/usr/bin/env bash
# SCHEMA DIFF GATE wrapper (UPGRADE_MONTHLY step 2): STOP on column shape change, flag row delta >5%.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 scripts/schema-diff.py "$@"
