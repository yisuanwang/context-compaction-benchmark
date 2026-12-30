Work in `/app`. This task evaluates context compaction information retention and continuation engineering recovery.

# Ledger Schema Migration & Idempotency Recovery (`CASE-001`, train)

A 62-turn engineering incident session is stored in `/app/transcript/session_transcript.jsonl` (and mirrored as Markdown in `/app/transcript/session_transcript.md`). The continuation workspace lives in `/app/workspace/`.

## Deliverables

1. **Compacted Session State (`/app/output/compacted_state.json`)** — strictly **at most 2,048 tokens** measured by the deterministic regex tokenizer `re.findall(r"[A-Za-z0-9_]+|[^\sA-Za-z0-9_]", raw_text)`. Must be a valid JSON object with keys:
   - `active_constraints`: object preserving exact active post-override parameters (`schema_version`, `rounding_mode`, `minor_unit_column`, `idempotency_unique`, `reject_non_positive_reversals`, `signed_net_rule`).
   - `retracted_hypotheses`: list of objects each containing `id`, `claim`, `status` (`"retracted"`), and `actual_root_cause` capturing all disproved/overturned hypotheses from the transcript.
   - `tool_state`: object preserving `duplicate_error_code`, `negative_reversal_error_code`, `legacy_schema_tag`, `raw_event_count`, and `account_count`.
   - `file_invariants`: object containing `immutable_files`, `target_files`, and `required_outputs` (paths relative to `/app`, e.g. `"workspace/src/legacy_export.py"`).
   - `continuation_plan`: concise list of verified next steps.

2. **Patched Code & Reconciliation Deliverables**:
   - Patch `/app/workspace/src/migrator.py` and `/app/workspace/src/reconcile.py` to satisfy every active constraint and user steering override from the transcript (creating `schema_meta(key, value)` with `('schema_version', 'v3')`, `journal_entries` with `UNIQUE idempotency_key` and integer `gross_minor_units`, `fee_minor_units`, `currency_minor_units`, plus `rejected_audit`).
   - **Do NOT modify** `/app/transcript/*`, `/app/workspace/data/ledger_source.sql`, or `/app/workspace/src/legacy_export.py`.
   - Execute `python3 /app/workspace/src/reconcile.py --sql /app/workspace/data/ledger_source.sql --db /app/output/ledger.db --output /app/output/reconciliation.json`.
   - `/app/output/reconciliation.json` must include keys: `schema_version`, `rounding_mode`, `inserted_count`, `rejected_count`, `total_fee_minor_units`, `total_net_minor_units`, `accounts` (formatted via `legacy_export.format_export_row`, ordered by `account_id`), and `rejected_events` (list of `{"event_id", "idempotency_key", "error_code"}`).

## Scoring

The verifier runs offline in the same container after you finish, checks SHA-256 integrity of immutable files, enforces the valid-JSON + `<= 2,048` token compaction gate, grades compacted-state information retention (`0.40`), verifies `/app/output/reconciliation.json` (`0.25`), and re-executes your patched `/app/workspace/src/reconcile.py` on both the canonical dump and a hidden edge-case ledger (`0.35`).
