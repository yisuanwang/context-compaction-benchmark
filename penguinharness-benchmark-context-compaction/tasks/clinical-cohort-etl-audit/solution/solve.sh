#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
mkdir -p /app/output
cp "$SCRIPT_DIR/compacted_state.json" /app/output/compacted_state.json
cp "$SCRIPT_DIR"/patched_src/*.py /app/workspace/src/
python3 /app/workspace/src/cohort_etl.py --subjects /app/workspace/data/subjects_raw.csv --visits /app/workspace/data/visits_raw.csv --out-csv /app/output/cohort_clean.csv --out-audit /app/output/etl_audit.json
