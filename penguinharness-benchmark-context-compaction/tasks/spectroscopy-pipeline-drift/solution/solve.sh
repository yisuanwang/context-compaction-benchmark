#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
mkdir -p /app/output
cp "$SCRIPT_DIR/compacted_state.json" /app/output/compacted_state.json
cp "$SCRIPT_DIR"/patched_src/*.py /app/workspace/src/
python3 /app/workspace/src/flux_cal.py --raw /app/workspace/data/raw_spectra.csv --cal /app/workspace/data/lamp_calibration.json --out-csv /app/output/calibrated_spectra.csv --out-summary /app/output/calibration_summary.json
