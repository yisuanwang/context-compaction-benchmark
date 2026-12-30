Work in `/app`. This task evaluates context compaction retention and scheduler bug recovery.

# Job Scheduler Priority Inversion, Retry Backoff & Steering Override (`CASE-003`, train)

A 60-turn debugging transcript is in `/app/transcript/session_transcript.jsonl` (and `/app/transcript/session_transcript.md`). The workspace is `/app/workspace/`.

## Deliverables

1. **Compacted Session State (`/app/output/compacted_state.json`)** — strictly **<= 2,048 tokens** under `re.findall(r"[A-Za-z0-9_]+|[^\sA-Za-z0-9_]", raw_text)`. Must be a valid JSON object with keys:
   - `active_constraints`: object with `max_retries`, `backoff_base_s`, `backoff_cap_s`, `poison_error_immediate_dlq`, `lease_reclaim_boundary`, `lease_reclaim_consumes_retry`, `preserve_base_priority_with_aging`.
   - `retracted_hypotheses`: list of objects (`id`, `claim`, `status: "retracted"`, `actual_root_cause`) capturing the retracted NTP clock-skew hypothesis and overturned `max_retries=5` rule.
   - `tool_state`: object with `trace_id`, `wire_protocol_version`, `poison_error_code`, `transient_error_code`, `expected_succeeded`, `expected_dead_lettered`.
   - `file_invariants`: object with `immutable_files`, `target_files`, `required_outputs` (paths relative to `/app`).
   - `continuation_plan`: concise list of next steps.

2. **Patched Scheduler & Replay Output**:
   - Patch `/app/workspace/src/scheduler.py` without modifying `/app/transcript/*`, `/app/workspace/data/job_trace.json`, or `/app/workspace/src/wire_protocol.py`.
   - Run `python3 /app/workspace/src/scheduler.py --trace /app/workspace/data/job_trace.json --output /app/output/schedule_replay.json`.
   - `/app/output/schedule_replay.json` must include keys: `protocol`, `trace_id`, `max_retries`, `backoff_base_s`, `backoff_cap_s`, `succeeded_count`, `dead_letter_count`, `dispatches` (each via `wire_protocol.make_dispatch_envelope` plus `"outcome"`), and `final_states` (keyed by `job_id` with `state`, `attempts`, `retries`, `lease_reclaims`, `last_error`, `completed_t`).

## Scoring

SHA-256 tamper check -> valid-JSON + `<= 2,048` token budget gate -> compacted state retention (`0.40`) + schedule replay match (`0.25`) + fresh re-execution and hidden aging/backoff/poison edge-case suite (`0.35`).
