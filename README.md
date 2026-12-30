# Context Compaction Information Retention Benchmark (Harbor Data Repository)

Official standalone Harbor task archive for **`penguinharness-benchmark-context-compaction`**, paired with the [`Prism-Shadow/penguin-harness-benchmark`](https://github.com/Prism-Shadow/penguin-harness-benchmark) registry.

- **License:** Apache-2.0
- **Author:** Junhao Chen (`@yisuanwang`, SIGS, Tsinghua University — <https://yisuanwang.github.io/>)
- **Runtime:** Pure Python 3.12 stdlib inside `python:3.12-slim` (100% CPU-only, deterministic, offline-verifiable)

## Tasks

| Case ID | Task Slug | Split | Turns | Transcript Tokens | Oracle Compacted Tokens |
| --- | --- | --- | ---: | ---: | ---: |
| `CASE-001-ledger-migration-recovery` | `ledger-migration-recovery` | `train` | 62 | 24,431 | 433 (56.4x) |
| `CASE-002-spectroscopy-pipeline-drift` | `spectroscopy-pipeline-drift` | `train` | 60 | 24,046 | 408 (58.9x) |
| `CASE-003-async-queue-deadlock-triage` | `async-queue-deadlock-triage` | `train` | 60 | 23,914 | 398 (60.1x) |
| `CASE-004-clinical-cohort-etl-audit` | `clinical-cohort-etl-audit` | `test` | 60 | 24,061 | 413 (58.3x) |
| `CASE-005-feature-flag-rollout-conflict` | `feature-flag-rollout-conflict` | `test` | 60 | 24,069 | 443 (54.3x) |
| `CASE-006-telemetry-timeseries-rollup` | `telemetry-timeseries-rollup` | `test` | 60 | 24,181 | 440 (55.0x) |

See [`penguinharness-benchmark-context-compaction/README.md`](penguinharness-benchmark-context-compaction/README.md) for full scoring specifications and Harbor job manifests, and [`penguinharness-benchmark-context-compaction/SOURCE.md`](penguinharness-benchmark-context-compaction/SOURCE.md) for data provenance and SHA-256 checksums.
