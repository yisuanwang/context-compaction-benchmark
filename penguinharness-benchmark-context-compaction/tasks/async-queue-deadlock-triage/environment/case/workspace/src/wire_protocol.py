"""Immutable wire protocol constants for worker-scheduler RPC contract."""

WIRE_PROTOCOL_VERSION = "SCHED_RPC_V4_LOCKED"
TERMINAL_STATES = ("SUCCEEDED", "DEAD_LETTERED")


def make_dispatch_envelope(job_id: str, attempt: int, effective_priority: int, dispatch_t: int) -> dict:
    return {
        "protocol": WIRE_PROTOCOL_VERSION,
        "job_id": job_id,
        "attempt": int(attempt),
        "effective_priority": int(effective_priority),
        "dispatch_t": int(dispatch_t),
    }
