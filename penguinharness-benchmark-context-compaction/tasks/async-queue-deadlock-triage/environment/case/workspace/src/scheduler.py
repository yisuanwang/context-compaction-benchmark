"""Deterministic task scheduler simulator (contains unresolved defects)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from wire_protocol import WIRE_PROTOCOL_VERSION, make_dispatch_envelope


def simulate_schedule(trace_path: Path, output_path: Path) -> dict:
    data = json.loads(trace_path.read_text(encoding="utf-8"))
    lease_s = int(data["lease_duration_s"])
    max_retries = 5  # BUG 1: pre-override cap (user steering changed 5 -> 3)
    jobs = []
    for raw in data["jobs"]:
        jobs.append(
            {
                "job_id": raw["job_id"],
                "submit_t": int(raw["submit_t"]),
                "ready_t": int(raw["submit_t"]),
                "base_priority": int(raw["base_priority"]),
                "priority": int(raw["base_priority"]),
                "outcomes": list(raw["outcomes"]),
                "attempt": 0,
                "retries": 0,
                "state": "PENDING",
                "last_error": None,
            }
        )

    t = 0
    events = []
    while any(j["state"] == "PENDING" for j in jobs):
        ready = [j for j in jobs if j["state"] == "PENDING" and j["ready_t"] <= t]
        if not ready:
            t = min(j["ready_t"] for j in jobs if j["state"] == "PENDING")
            continue
        # BUG 2: Does not apply aging boost, and retries reset priority to 0!
        ready.sort(key=lambda j: (-j["priority"], j["ready_t"], j["job_id"]))
        job = ready[0]
        job["attempt"] += 1
        outcome = job["outcomes"][min(job["attempt"] - 1, len(job["outcomes"]) - 1)]
        events.append(make_dispatch_envelope(job["job_id"], job["attempt"], job["priority"], t))
        if outcome == "OK":
            job["state"] = "SUCCEEDED"
            t += 1
        elif outcome == "LEASE_EXPIRE":
            # BUG 3: Uses strict > instead of >= (adds extra +1s stall)
            job["ready_t"] = t + lease_s + 1
            job["priority"] = 0
            t += 1
        else:
            # BUG 4: Retries ERR_POISON_PAYLOAD instead of immediate dead-letter!
            job["last_error"] = outcome
            if job["retries"] < max_retries:
                job["retries"] += 1
                job["priority"] = 0
                job["ready_t"] = t + 2 ** job["retries"]
            else:
                job["state"] = "DEAD_LETTERED"
            t += 1

    result = {
        "protocol": WIRE_PROTOCOL_VERSION,
        "trace_id": data["trace_id"],
        "max_retries": max_retries,
        "dispatches": events,
        "final_states": {j["job_id"]: {"state": j["state"], "attempts": j["attempt"], "retries": j["retries"]} for j in jobs},
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--trace", type=Path, default=Path("/app/workspace/data/job_trace.json"))
    parser.add_argument("--output", type=Path, default=Path("/app/output/schedule_replay.json"))
    args = parser.parse_args()
    simulate_schedule(args.trace, args.output)
