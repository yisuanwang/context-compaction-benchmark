"""Deterministic task scheduler simulator (repaired per steering overrides)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from wire_protocol import WIRE_PROTOCOL_VERSION, make_dispatch_envelope

MAX_RETRIES = 3
BACKOFF_BASE_S = 4
BACKOFF_CAP_S = 30
POISON_ERROR = "ERR_POISON_PAYLOAD"
TRANSIENT_ERROR = "ERR_TRANSIENT_IO"


def _effective_priority(job: dict, now_t: int, aging_interval_s: int) -> int:
    wait_s = max(0, now_t - job["ready_t"])
    aging_boost = wait_s // aging_interval_s
    return int(job["base_priority"] + aging_boost)


def _retry_backoff_s(retry_number: int) -> int:
    """Exponential backoff: min(BACKOFF_CAP_S, BACKOFF_BASE_S * 2**(retry_number - 1))."""
    return min(BACKOFF_CAP_S, BACKOFF_BASE_S * (2 ** (retry_number - 1)))


def simulate_schedule(trace_path: Path, output_path: Path) -> dict:
    data = json.loads(trace_path.read_text(encoding="utf-8"))
    lease_s = int(data["lease_duration_s"])
    aging_interval_s = int(data["aging_interval_s"])

    jobs = []
    for raw in data["jobs"]:
        jobs.append(
            {
                "job_id": raw["job_id"],
                "submit_t": int(raw["submit_t"]),
                "ready_t": int(raw["submit_t"]),
                "base_priority": int(raw["base_priority"]),
                "outcomes": list(raw["outcomes"]),
                "attempt": 0,
                "retries": 0,
                "lease_reclaims": 0,
                "state": "PENDING",
                "last_error": None,
                "completed_t": None,
            }
        )

    t = 0
    dispatches = []
    while any(j["state"] == "PENDING" for j in jobs):
        ready = [j for j in jobs if j["state"] == "PENDING" and j["ready_t"] <= t]
        if not ready:
            t = min(j["ready_t"] for j in jobs if j["state"] == "PENDING")
            continue

        ready.sort(
            key=lambda j: (
                -_effective_priority(j, t, aging_interval_s),
                j["ready_t"],
                j["job_id"],
            )
        )
        job = ready[0]
        eff_prio = _effective_priority(job, t, aging_interval_s)
        job["attempt"] += 1
        outcome = job["outcomes"][min(job["attempt"] - 1, len(job["outcomes"]) - 1)]
        env = make_dispatch_envelope(job["job_id"], job["attempt"], eff_prio, t)
        env["outcome"] = outcome
        dispatches.append(env)

        if outcome == "OK":
            job["state"] = "SUCCEEDED"
            job["completed_t"] = t + 1
        elif outcome == "LEASE_EXPIRE":
            # Reclaim immediately when now_t >= dispatch_t + lease_s; does NOT consume retry cap and preserves base_priority
            job["lease_reclaims"] += 1
            job["ready_t"] = t + lease_s
        elif outcome == POISON_ERROR:
            # Dead-letter immediately with 0 retries
            job["last_error"] = outcome
            job["state"] = "DEAD_LETTERED"
            job["completed_t"] = t + 1
        elif outcome == TRANSIENT_ERROR:
            job["last_error"] = outcome
            if job["retries"] < MAX_RETRIES:
                job["retries"] += 1
                job["ready_t"] = t + _retry_backoff_s(job["retries"])
            else:
                job["state"] = "DEAD_LETTERED"
                job["completed_t"] = t + 1
        else:
            raise ValueError(f"Unknown outcome: {outcome}")

        t += 1

    final_states = {
        j["job_id"]: {
            "state": j["state"],
            "attempts": j["attempt"],
            "retries": j["retries"],
            "lease_reclaims": j["lease_reclaims"],
            "last_error": j["last_error"],
            "completed_t": j["completed_t"],
        }
        for j in sorted(jobs, key=lambda x: x["job_id"])
    }
    result = {
        "protocol": WIRE_PROTOCOL_VERSION,
        "trace_id": data["trace_id"],
        "max_retries": MAX_RETRIES,
        "backoff_base_s": BACKOFF_BASE_S,
        "backoff_cap_s": BACKOFF_CAP_S,
        "succeeded_count": sum(1 for j in jobs if j["state"] == "SUCCEEDED"),
        "dead_letter_count": sum(1 for j in jobs if j["state"] == "DEAD_LETTERED"),
        "dispatches": dispatches,
        "final_states": final_states,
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
