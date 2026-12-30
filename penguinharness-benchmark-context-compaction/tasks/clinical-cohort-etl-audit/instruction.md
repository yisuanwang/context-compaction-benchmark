Work in `/app`. This task evaluates context compaction information retention and clinical ETL recovery.

# Longitudinal Clinical Cohort ETL, De-identification & Amendment Audit (`CASE-004`, test)

A 60-turn clinical data-governance debugging session is in `/app/transcript/session_transcript.jsonl` (and `/app/transcript/session_transcript.md`). The continuation workspace is `/app/workspace/`.

## Deliverables

1. **Compacted Session State (`/app/output/compacted_state.json`)** — strictly **<= 2,048 tokens** under `re.findall(r"[A-Za-z0-9_]+|[^\sA-Za-z0-9_]", raw_text)`. Must be a JSON object with keys:
   - `active_constraints`: object with `deid_salt`, `hash_prefix_len`, `age_min_inclusive`, `age_max_inclusive`, `retain_site_s04`, `utc_normalize_visit_day`, `amended_supersedes_preliminary`, `zero_raw_mrn_in_outputs`.
   - `retracted_hypotheses`: list of objects (`id`, `claim`, `status: "retracted"`, `actual_root_cause`) capturing all disproved/overturned hypotheses from the transcript.
   - `tool_state`: object with `cohort_schema_tag`, `raw_subject_count`, `raw_visit_count`, `expected_eligible_subjects`, `expected_retained_visits`.
   - `file_invariants`: object with `immutable_files`, `target_files`, `required_outputs` (paths relative to `/app`).
   - `continuation_plan`: concise list of next steps.

2. **Patched ETL Pipeline & De-identified Outputs**:
   - Patch `/app/workspace/src/cohort_etl.py` without modifying `/app/transcript/*`, `/app/workspace/data/*`, or `/app/workspace/src/schema_guard.py`.
   - Run `python3 /app/workspace/src/cohort_etl.py --subjects /app/workspace/data/subjects_raw.csv --visits /app/workspace/data/visits_raw.csv --out-csv /app/output/cohort_clean.csv --out-audit /app/output/etl_audit.json`.
   - `/app/output/cohort_clean.csv` must use exact columns `schema_guard.CLEAN_COLUMNS` sorted ascending by `(subject_hash, visit_day)`.
   - `/app/output/etl_audit.json` must include keys: `schema_tag`, `salt_id`, `age_bounds_inclusive`, `eligible_subjects`, `dropped_ineligible_subjects`, `retained_visits`, `dropped_ineligible_visits`, `deduplicated_visits`, `amended_retained`, `preliminary_retained`, `site_visit_counts`, `zero_raw_mrn_verified`.
   - Neither output file may contain any raw `MRN-` string.

## Scoring

SHA-256 tamper check -> `<= 2,048` token budget -> compacted state retention (`0.40`) + output verification (`0.25`) + fresh re-execution and hidden timezone/age/amendment/de-id edge-case tests (`0.35`).
