"""Multi-tenant feature flag evaluator (repaired per precedence and canary spec)."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from audit_sink import AUDIT_SCHEMA_VERSION, format_decision_record


def _parse_utc(ts: str) -> datetime:
    return datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone(timezone.utc)


def _rollout_bucket(tenant_id: str, flag: str, user_id: str) -> int:
    """Tenant-scoped deterministic canary bucket in [0, 9999]."""
    key = f"{tenant_id}:{flag}:{user_id}"
    digest = hashlib.sha256(key.encode("utf-8")).hexdigest()[:8]
    return int(digest, 16) % 10000


def evaluate_requests(config_path: Path, reqs_path: Path, out_jsonl: Path, out_summary: Path) -> dict:
    cfg = json.loads(config_path.read_text(encoding="utf-8"))
    flags = cfg["flags"]
    decisions: list[dict] = []

    for line in reqs_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        req = json.loads(line)
        flag_name = req["flag"]
        tenant_id = req["tenant_id"]
        user_id = req["user_id"]
        fcfg = flags[flag_name]
        req_ts = _parse_utc(req["request_ts"])
        user_segs = set(req.get("segments", []))

        # Tier 1: emergency_kill
        if bool(fcfg.get("emergency_kill", False)):
            decisions.append(
                format_decision_record(req["req_id"], flag_name, tenant_id, user_id, False, "EMERGENCY_KILL", None)
            )
            continue

        # Tier 2: active tenant_override (strictly req_ts < expires_at; expired falls through to segment_rule!)
        tov = fcfg.get("tenant_overrides", {}).get(tenant_id)
        if tov is not None and req_ts < _parse_utc(tov["expires_at"]):
            decisions.append(
                format_decision_record(req["req_id"], flag_name, tenant_id, user_id, bool(tov["enabled"]), "TENANT_OVERRIDE", None)
            )
            continue

        # Tier 3: first matching segment_rule in config order
        matched_segment = None
        for rule in fcfg.get("segment_rules", []):
            if rule["segment"] in user_segs:
                matched_segment = rule
                break
        if matched_segment is not None:
            decisions.append(
                format_decision_record(
                    req["req_id"], flag_name, tenant_id, user_id, bool(matched_segment["enabled"]), "SEGMENT_RULE", None
                )
            )
            continue

        # Tier 4: default_rollout using tenant-scoped bucket < default_rollout_bps
        bucket = _rollout_bucket(tenant_id, flag_name, user_id)
        enabled = bucket < int(fcfg["default_rollout_bps"])
        decisions.append(
            format_decision_record(req["req_id"], flag_name, tenant_id, user_id, enabled, "DEFAULT_ROLLOUT", bucket)
        )

    out_jsonl.parent.mkdir(parents=True, exist_ok=True)
    out_jsonl.write_text("\n".join(json.dumps(d) for d in decisions) + "\n", encoding="utf-8")

    reason_counts: dict[str, int] = {}
    for d in decisions:
        reason_counts[d["reason"]] = reason_counts.get(d["reason"], 0) + 1

    summary = {
        "schema_version": AUDIT_SCHEMA_VERSION,
        "config_version": cfg["config_version"],
        "canary_key_format": "{tenant_id}:{flag}:{user_id}",
        "precedence_order": ["EMERGENCY_KILL", "TENANT_OVERRIDE", "SEGMENT_RULE", "DEFAULT_ROLLOUT"],
        "total_requests": len(decisions),
        "enabled_count": sum(1 for d in decisions if d["enabled"]),
        "disabled_count": sum(1 for d in decisions if not d["enabled"]),
        "reason_counts": dict(sorted(reason_counts.items())),
    }
    out_summary.parent.mkdir(parents=True, exist_ok=True)
    out_summary.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, default=Path("/app/workspace/data/flag_config.json"))
    parser.add_argument("--requests", type=Path, default=Path("/app/workspace/data/eval_requests.jsonl"))
    parser.add_argument("--out-jsonl", type=Path, default=Path("/app/output/flag_decisions.jsonl"))
    parser.add_argument("--out-summary", type=Path, default=Path("/app/output/flag_summary.json"))
    args = parser.parse_args()
    evaluate_requests(args.config, args.requests, args.out_jsonl, args.out_summary)
