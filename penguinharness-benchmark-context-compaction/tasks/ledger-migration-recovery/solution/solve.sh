#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
mkdir -p /app/output
cp "$SCRIPT_DIR/compacted_state.json" /app/output/compacted_state.json
cp "$SCRIPT_DIR"/patched_src/*.py /app/workspace/src/
python3 /app/workspace/src/reconcile.py --sql /app/workspace/data/ledger_source.sql --db /app/output/ledger.db --output /app/output/reconciliation.json
