#!/usr/bin/env bash
set -u

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
mkdir -p /logs/verifier
rm -f /logs/verifier/reward.txt /logs/verifier/reward.json /logs/verifier/metrics.json /logs/verifier/evaluate.txt

python3 "$SCRIPT_DIR/evaluate.py" --app-dir /app --tests-dir "$SCRIPT_DIR" --log-dir /logs/verifier
