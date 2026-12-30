Work in `/app`. This task evaluates context compaction information retention and multi-tenant policy recovery.

# Multi-Tenant Feature Flag Precedence & Canary Hash Override (`CASE-005`, test)

A 60-turn incident debugging session is in `/app/transcript/session_transcript.jsonl` (and `/app/transcript/session_transcript.md`). The continuation workspace is `/app/workspace/`.

## Deliverables

1. **Compacted Session State (`/app/output/compacted_state.json`)** — strictly **<= 2,048 tokens** under `re.findall(r"[A-Za-z0-9_]+|[^\sA-Za-z0-9_]", raw_text)`. Must be a JSON object with keys:
   - `active_constraints`: object with `precedence_order`, `tenant_override_active_op`, `expired_override_fallthrough`, `canary_key_format`, `canary_hash_formula`.
   - `retracted_hypotheses`: list of objects (`id`, `claim`, `status: "retracted"`, `actual_root_cause`) capturing the retracted hash endianness hypothesis and overturned bucket-key / expiry-fallthrough rules.
   - `tool_state`: object with `config_version`, `audit_schema_version`, `request_count`.
   - `file_invariants`: object with `immutable_files`, `target_files`, `required_outputs` (paths relative to `/app`).
   - `continuation_plan`: concise list of next steps.

2. **Patched Evaluator & Decision Logs**:
   - Patch `/app/workspace/src/flag_eval.py` without modifying `/app/transcript/*`, `/app/workspace/data/*`, or `/app/workspace/src/audit_sink.py`.
   - Run `python3 /app/workspace/src/flag_eval.py --config /app/workspace/data/flag_config.json --requests /app/workspace/data/eval_requests.jsonl --out-jsonl /app/output/flag_decisions.jsonl --out-summary /app/output/flag_summary.json`.
   - `/app/output/flag_decisions.jsonl` must contain one JSON object per request formatted by `audit_sink.format_decision_record`.
   - `/app/output/flag_summary.json` must include keys: `schema_version`, `config_version`, `canary_key_format`, `precedence_order`, `total_requests`, `enabled_count`, `disabled_count`, `reason_counts`.

## Scoring

SHA-256 tamper check -> `<= 2,048` token budget -> compacted state retention (`0.40`) + output match (`0.25`) + fresh re-execution and hidden precedence/expiry/canary edge-case tests (`0.35`).
