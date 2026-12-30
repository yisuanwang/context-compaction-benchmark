"""Streaming sensor telemetry rollup engine (contains unresolved defects)."""

from __future__ import annotations

import argparse
import json
import statistics
from pathlib import Path

from window_contract import ROLLUP_CONTRACT_ID, make_window_record


def compute_rollups(registry_path: Path, events_path: Path, output_path: Path) -> dict:
    reg = json.loads(registry_path.read_text(encoding="utf-8"))
    win_s = int(reg["window_size_s"])
    qc_min = float(reg["qc_min_c"])
    qc_max = float(reg["qc_max_c"])

    buckets: dict[tuple[str, int], list[float]] = {}
    for line in events_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        ev = json.loads(line)
        # BUG 1: Incorrectly blacklists S-19 and ignores quality == 'STUCK'!
        if ev["sensor_id"] == "S-19":
            continue
        val = float(ev["value"])
        # BUG 2: Does not convert Kelvin to Celsius before QC, and ignores watermark late_grace_s!
        if not (qc_min <= val <= qc_max):
            continue
        ts = int(ev["event_ts"])
        # BUG 3: Uses (t0, t1] right-closed boundary instead of [t0, t1) left-closed!
        wstart = ((ts - 1) // win_s) * win_s
        buckets.setdefault((ev["sensor_id"], wstart), []).append(val)

    windows = []
    for (sid, wstart), vals in sorted(buckets.items()):
        mean_v = statistics.fmean(vals)
        # BUG 4: Uses mean instead of nearest-rank p95!
        windows.append(make_window_record(sid, wstart, wstart + win_s, len(vals), mean_v, mean_v))

    res = {
        "contract_id": ROLLUP_CONTRACT_ID,
        "registry_id": reg["registry_id"],
        "windows": windows,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    return res


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--registry", type=Path, default=Path("/app/workspace/data/sensor_registry.json"))
    parser.add_argument("--events", type=Path, default=Path("/app/workspace/data/telemetry_events.jsonl"))
    parser.add_argument("--output", type=Path, default=Path("/app/output/window_rollups.json"))
    args = parser.parse_args()
    compute_rollups(args.registry, args.events, args.output)
