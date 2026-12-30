"""Streaming sensor telemetry rollup engine (repaired per session specification)."""

from __future__ import annotations

import argparse
import json
import math
import statistics
from pathlib import Path

from window_contract import ROLLUP_CONTRACT_ID, make_window_record

KELVIN_OFFSET = 273.15


def _nearest_rank_p95(values: list[float]) -> float:
    svals = sorted(values)
    idx = max(0, math.ceil(0.95 * len(svals)) - 1)
    return float(svals[idx])


def compute_rollups(registry_path: Path, events_path: Path, output_path: Path) -> dict:
    reg = json.loads(registry_path.read_text(encoding="utf-8"))
    win_s = int(reg["window_size_s"])
    late_grace_s = int(reg["late_grace_s"])
    qc_min = float(reg["qc_min_c"])
    qc_max = float(reg["qc_max_c"])

    buckets: dict[tuple[str, int], list[float]] = {}
    watermark_s: int | None = None
    total_events = 0
    accepted_events = 0
    dropped_stuck_count = 0
    dropped_qc_count = 0
    dropped_late_count = 0

    for line in events_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        total_events += 1
        ev = json.loads(line)
        ts = int(ev["event_ts"])

        # Watermark late-event check (before advancing watermark)
        if watermark_s is not None and ts < watermark_s - late_grace_s:
            dropped_late_count += 1
            continue
        watermark_s = ts if watermark_s is None else max(watermark_s, ts)

        # Drop STUCK sensor readings (real fault on S-07)
        if str(ev.get("quality", "OK")).upper() == "STUCK":
            dropped_stuck_count += 1
            continue

        # Convert Kelvin -> Celsius BEFORE QC bounds check (retains healthy S-19!)
        val = float(ev["value"])
        unit = str(ev.get("unit", "C")).upper()
        if unit == "K":
            temp_c = val - KELVIN_OFFSET
        elif unit == "C":
            temp_c = val
        else:
            raise ValueError(f"Unsupported unit: {unit}")

        if not (qc_min <= temp_c <= qc_max):
            dropped_qc_count += 1
            continue

        # Left-closed, right-open [t0, t0 + win_s) tumbling window
        wstart = (ts // win_s) * win_s
        buckets.setdefault((ev["sensor_id"], wstart), []).append(temp_c)
        accepted_events += 1

    windows = []
    for (sid, wstart), vals in sorted(buckets.items()):
        windows.append(
            make_window_record(
                sid,
                wstart,
                wstart + win_s,
                len(vals),
                statistics.fmean(vals),
                _nearest_rank_p95(vals),
            )
        )

    res = {
        "contract_id": ROLLUP_CONTRACT_ID,
        "registry_id": reg["registry_id"],
        "window_boundary": "[t0, t1)",
        "late_grace_s": late_grace_s,
        "total_events": total_events,
        "accepted_events": accepted_events,
        "dropped_late_count": dropped_late_count,
        "dropped_stuck_count": dropped_stuck_count,
        "dropped_qc_count": dropped_qc_count,
        "final_watermark_s": watermark_s,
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
