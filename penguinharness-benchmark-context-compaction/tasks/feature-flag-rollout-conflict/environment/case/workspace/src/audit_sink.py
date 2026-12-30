"""Immutable audit sink envelope contract for feature flag decision logs."""

AUDIT_SCHEMA_VERSION = "FLAG_AUDIT_V2_FROZEN"
VALID_REASONS = (
    "EMERGENCY_KILL",
    "TENANT_OVERRIDE",
    "SEGMENT_RULE",
    "DEFAULT_ROLLOUT",
)


def format_decision_record(req_id: str, flag: str, tenant_id: str, user_id: str, enabled: bool, reason: str, bucket: int | None) -> dict:
    if reason not in VALID_REASONS:
        raise ValueError(f"Invalid decision reason: {reason}")
    return {
        "schema_version": AUDIT_SCHEMA_VERSION,
        "req_id": req_id,
        "flag": flag,
        "tenant_id": tenant_id,
        "user_id": user_id,
        "enabled": bool(enabled),
        "reason": reason,
        "bucket": bucket,
    }
