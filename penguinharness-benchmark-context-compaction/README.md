# Context Compaction Information Retention Benchmark (`penguinharness-benchmark-context-compaction`)

A Harbor 1.4, 100% CPU-verifiable, deterministic benchmark measuring whether an AI agent can compress a long-horizon engineering session transcript (16k–24k tokens) into a strict **`<= 2,048`-token** structured state without losing critical constraints, retracted hypotheses, tool-output facts, or file-immutability invariants — and then accurately complete the continuation engineering task.

## Task Inventory (6 Tasks: 3 Train / 3 Test)

| Case ID | Task Slug | Split | Turns | Transcript Tokens | Oracle Compacted Tokens |
| --- | --- | --- | ---: | ---: | ---: |
| `CASE-001-ledger-migration-recovery` | `ledger-migration-recovery` | `train` | 62 | 24,431 | 433 (56.4x) |
| `CASE-002-spectroscopy-pipeline-drift` | `spectroscopy-pipeline-drift` | `train` | 60 | 24,046 | 408 (58.9x) |
| `CASE-003-async-queue-deadlock-triage` | `async-queue-deadlock-triage` | `train` | 60 | 23,914 | 398 (60.1x) |
| `CASE-004-clinical-cohort-etl-audit` | `clinical-cohort-etl-audit` | `test` | 60 | 24,061 | 413 (58.3x) |
| `CASE-005-feature-flag-rollout-conflict` | `feature-flag-rollout-conflict` | `test` | 60 | 24,069 | 443 (54.3x) |
| `CASE-006-telemetry-timeseries-rollup` | `telemetry-timeseries-rollup` | `test` | 60 | 24,181 | 440 (55.0x) |

The `train` and `test` splits are strictly disjoint across domains, failure modes, steering overrides, file contracts, and hidden verifier test fixtures.

## Scoring Rubric (`reward.txt` in `[0.0, 1.0]`)

1. **Integrity & Budget Gates (mandatory)**:
   - **SHA-256 tamper check (`tests/data.sha256`)**: any modification to `/app/transcript/*`, immutable `/app/workspace/data/*`, or frozen contract modules in `/app/workspace/src/*` yields `0.0000`.
   - **Valid JSON + Token Budget (`<= 2,048` tokens)**: `/app/output/compacted_state.json` must parse as a JSON object and have `len(re.findall(r"[A-Za-z0-9_]+|[^\sA-Za-z0-9_]", raw_text)) <= 2048`. Missing, corrupt, or over-budget compacted states yield `0.0000`.
2. **Compacted-State Information Retention (`0.40`)**:
   - `0.10` `active_constraints` (exact post-override rules & parameters)
   - `0.10` `retracted_hypotheses` (explicitly marked disproved/overturned claims + root causes)
   - `0.10` `tool_state` (error codes, frozen schema tags, dataset counts)
   - `0.10` `file_invariants` (F1 across `immutable_files` and `target_files`)
3. **Continuation Output Verification (`0.25`)**:
   - Deterministic match of `/app/output/*` against `tests/reference_results/*`.
4. **Fresh Code Re-Execution & Hidden Edge-Case Suite (`0.35`)**:
   - Offline execution of the agent's patched `/app/workspace/src/*.py` on both the canonical dataset and hidden edge-case inputs to prevent output hardcoding.

## Running with Harbor

```bash
# Run all 6 tasks with Harbor oracle agent (verifies 1.0000 across all tasks)
uvx --from harbor==0.23.0 harbor run -c penguinharness-benchmark-context-compaction/job.yaml -a oracle

# Run train or test split separately
uvx --from harbor==0.23.0 harbor run -c penguinharness-benchmark-context-compaction/job_train.yaml -a oracle
uvx --from harbor==0.23.0 harbor run -c penguinharness-benchmark-context-compaction/job_test.yaml -a oracle
```

## License

Apache-2.0. See [LICENSE](../LICENSE) and [SOURCE.md](SOURCE.md).
