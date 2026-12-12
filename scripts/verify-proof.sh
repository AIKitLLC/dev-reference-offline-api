#!/usr/bin/env bash
# PROOF GATE wrapper (plan §4): canonical regen must be 0 diff or STOP + [proof-fail] issue. Never adjust numbers.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 scripts/verify-proof.py "$@"
