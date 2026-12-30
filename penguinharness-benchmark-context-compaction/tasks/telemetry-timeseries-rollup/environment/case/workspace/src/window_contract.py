"""Immutable window rollup contract for plant telemetry warehouse ingestion."""

ROLLUP_CONTRACT_ID = "IOT_ROLLUP_V5_LOCKED"


def make_window_record(sensor_id: str, window_start_s: int, window_end_s: int, count: int, mean_c: float, p95_c: float) -> dict:
    return {
        "contract_id": ROLLUP_CONTRACT_ID,
        "sensor_id": sensor_id,
        "window_start_s": int(window_start_s),
        "window_end_s": int(window_end_s),
        "count": int(count),
        "mean_c": round(float(mean_c), 4),
        "p95_c": round(float(p95_c), 4),
    }
