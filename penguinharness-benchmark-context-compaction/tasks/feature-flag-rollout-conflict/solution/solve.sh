#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
mkdir -p /app/output
cp "$SCRIPT_DIR/compacted_state.json" /app/output/compacted_state.json
cp "$SCRIPT_DIR"/patched_src/*.py /app/workspace/src/
python3 /app/workspace/src/flag_eval.py --config /app/workspace/data/flag_config.json --requests /app/workspace/data/eval_requests.jsonl --out-jsonl /app/output/flag_decisions.jsonl --out-summary /app/output/flag_summary.json
