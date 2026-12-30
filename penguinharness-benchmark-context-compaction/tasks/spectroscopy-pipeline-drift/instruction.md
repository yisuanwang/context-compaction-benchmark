Work in `/app`. This task evaluates context compaction information retention and scientific pipeline recovery.

# Optical Spectroscopy Calibration Pipeline & Retracted Drift Bug (`CASE-002`, train)

A 60-turn scientific debugging session is in `/app/transcript/session_transcript.jsonl` (and `/app/transcript/session_transcript.md`). The workspace is `/app/workspace/`.

## Deliverables

1. **Compacted Session State (`/app/output/compacted_state.json`)** — strictly **<= 2,048 tokens** under `re.findall(r"[A-Za-z0-9_]+|[^\sA-Za-z0-9_]", raw_text)`. Must be a valid JSON object with keys:
   - `active_constraints`: object with `drop_quality_mask_hex`, `keep_edge_warning_0x02`, `single_edlen_conversion_both_bands`, `divide_by_flat_gain`, `continuum_window`, `sigma_clip`, `mad_scale`.
   - `retracted_hypotheses`: list of objects (`id`, `claim`, `status: "retracted"`, `actual_root_cause`) capturing the retracted dark-current hypothesis and overturned `0x02` filter.
   - `tool_state`: object with `calibration_id`, `spectra_schema_id`, `edlen_refractive_scale`, `raw_pixel_count`, `expected_dropped_pixels`, `expected_retained_pixels`.
   - `file_invariants`: object with `immutable_files`, `target_files`, `required_outputs` (paths relative to `/app`).
   - `continuation_plan`: concise list of next steps.

2. **Patched Pipeline & Calibrated Outputs**:
   - Patch `/app/workspace/src/flux_cal.py` without modifying `/app/transcript/*`, `/app/workspace/data/*`, or `/app/workspace/src/io_contract.py`.
   - Run `python3 /app/workspace/src/flux_cal.py --raw /app/workspace/data/raw_spectra.csv --cal /app/workspace/data/lamp_calibration.json --out-csv /app/output/calibrated_spectra.csv --out-summary /app/output/calibration_summary.json`.
   - `/app/output/calibrated_spectra.csv` must use columns `io_contract.REQUIRED_COLUMNS` sorted by `(band, pixel_id)`.
   - `/app/output/calibration_summary.json` must include keys: `schema_id`, `calibration_id`, `drop_quality_mask_hex`, `keep_edge_warning_flag`, `continuum_window`, `sigma_clip`, `retained_pixels`, `dropped_pixels`, `edge_warning_retained`, and `band_stats`.

## Scoring

SHA-256 tamper check -> valid-JSON + `<= 2,048` token budget gate -> compacted state retention (`0.40`) + calibrated outputs (`0.25`) + fresh re-execution and hidden synthetic band-B/outlier test (`0.35`).
