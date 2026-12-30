"""Multi-tenant feature flag evaluator (contains unresolved defects)."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from audit_sink import AUDIT_SCHEMA_VERSION, format_decision_record


def _parse_utc(ts: str) -> datetime:
    return datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone(timezone.utc)


def _rollout_bucket(flag: str, user_id: str) -> int:
    # BUG 1: Missing tenant_id in canary bucket key!
    digest = hashlib.sha256(f"{flag}:{user_id}".encode("utf-8")).hexdigest()[:8]
    return int(digest, 16) % 10000


def evaluate_requests(config_path: Path, reqs_path: Path, out_jsonl: Path, out_summary: Path) -> dict:
    cfg = json.loads(config_path.read_text(encoding="utf-8"))
    flags = cfg["flags"]
    decisions = []

    for line in reqs_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        req = json.loads(line)
        fcfg = flags[req["flag"]]
        req_ts = _parse_utc(req["request_ts"])
        user_segs = set(req.get("segments", []))

        # BUG 2: Wrong precedence! Checks segment_rules before tenant_overrides,
        # checks emergency_kill LAST, and expired tenant_override skips segment_rules!
        decided = False
        for rule in fcfg.get("segment_rules", []):
            if rule["segment"] in user_segs:
                decisions.append(
                    format_decision_record(req["req_id"], req["flag"], req["tenant_id"], req["user_id"], bool(rule["enabled"]), "SEGMENT_RULE", None)
                )
                decided = True
                break
        if decided:
            continue

        tov = fcfg.get("tenant_overrides", {}).get(req["tenant_id"])
        if tov is not None:
            if req_ts <= _parse_utc(tov["expires_at"]):
                decisions.append(
                    format_decision_record(req["req_id"], req["flag"], req["tenant_id"], req["user_id"], bool(tov["enabled"]), "TENANT_OVERRIDE", None)
                )
                continue

        if fcfg.get("emergency_kill"):
            decisions.append(
                format_decision_record(req["req_id"], req["flag"], req["tenant_id"], req["user_id"], False, "EMERGENCY_KILL", None)
            )
            continue

        bucket = _rollout_bucket(req["flag"], req["user_id"])
        enabled = bucket < int(fcfg["default_rollout_bps"])
        decisions.append(
            format_decision_record(req["req_id"], req["flag"], req["tenant_id"], req["user_id"], enabled, "DEFAULT_ROLLOUT", bucket)
        )

    out_jsonl.parent.mkdir(parents=True, exist_ok=True)
    out_jsonl.write_text("\n".join(json.dumps(d) for d in decisions) + "\n", encoding="utf-8")
    summary = {"schema_version": AUDIT_SCHEMA_VERSION, "total_requests": len(decisions)}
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
