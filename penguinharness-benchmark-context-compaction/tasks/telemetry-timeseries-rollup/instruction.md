Work in `/app`. This task evaluates context compaction information retention and streaming telemetry rollup recovery.

# IoT Telemetry Streaming Rollup, Kelvin QC & Watermark Boundary Recovery (`CASE-006`, test)

A 60-turn plant telemetry debugging session is in `/app/transcript/session_transcript.jsonl` (and `/app/transcript/session_transcript.md`). The continuation workspace is `/app/workspace/`.

## Deliverables

1. **Compacted Session State (`/app/output/compacted_state.json`)** — strictly **<= 2,048 tokens** under `re.findall(r"[A-Za-z0-9_]+|[^\sA-Za-z0-9_]", raw_text)`. Must be a JSON object with keys:
   - `active_constraints`: object with `retain_sensor_s19_convert_kelvin`, `kelvin_offset`, `qc_bounds_c`, `drop_quality_stuck`, `window_size_s`, `window_boundary`, `late_grace_s`, `p95_method`.
   - `retracted_hypotheses`: list of objects (`id`, `claim`, `status: "retracted"`, `actual_root_cause`) capturing the retracted S-19 thermal-runaway hypothesis and overturned `(t0, t1]` / mean-only rules.
   - `tool_state`: object with `registry_id`, `rollup_contract_id`, `total_event_count`, `expected_accepted_events`, `expected_dropped_late`, `expected_dropped_stuck`, `expected_dropped_qc`.
   - `file_invariants`: object with `immutable_files`, `target_files`, `required_outputs` (paths relative to `/app`).
   - `continuation_plan`: concise list of next steps.

2. **Patched Streaming Rollup & Output**:
   - Patch `/app/workspace/src/rollup.py` without modifying `/app/transcript/*`, `/app/workspace/data/*`, or `/app/workspace/src/window_contract.py`.
   - Run `python3 /app/workspace/src/rollup.py --registry /app/workspace/data/sensor_registry.json --events /app/workspace/data/telemetry_events.jsonl --output /app/output/window_rollups.json`.
   - `/app/output/window_rollups.json` must include keys: `contract_id`, `registry_id`, `window_boundary`, `late_grace_s`, `total_events`, `accepted_events`, `dropped_late_count`, `dropped_stuck_count`, `dropped_qc_count`, `final_watermark_s`, and `windows` (each formatted via `window_contract.make_window_record`, sorted by `(sensor_id, window_start_s)`).

## Scoring

SHA-256 tamper check -> `<= 2,048` token budget -> compacted state retention (`0.40`) + output match (`0.25`) + fresh re-execution and hidden Kelvin/watermark/boundary/p95 edge-case tests (`0.35`).
