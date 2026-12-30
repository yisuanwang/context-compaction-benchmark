# Data Provenance & Integrity Checksums (`penguinharness-benchmark-context-compaction`)

## Provenance & Licensing

All 6 benchmark tasks (`CASE-001` through `CASE-006`), including their multi-turn engineering session transcripts, synthetic datasets, starter workspaces, frozen contract modules, oracle patches, and offline verification scripts, are **100% original synthetic assets** authored specifically for this benchmark by **Junhao Chen** (`junhao-c24@mails.tsinghua.edu.cn`, SIGS, Tsinghua University) and released under the **Apache License 2.0**.

No proprietary logs, real patient records (all clinical MRNs in `CASE-004` are synthetic `MRN-1001..1008` placeholders), real financial accounts, or third-party benchmark datasets were copied or derived.

## Split Isolation

- **Train (`CASE-001`..`CASE-003`):** Financial SQLite ledger migration, optical spectroscopy calibration, and deterministic job scheduler simulation.
- **Test (`CASE-004`..`CASE-006`):** Clinical cohort ETL & de-identification, multi-tenant feature flag precedence evaluation, and IoT sensor streaming window rollups.

Zero transcripts, schemas, constraints, bug patterns, or hidden verifier fixtures are shared between `train` and `test`.

## Immutable File SHA-256 Manifest

Every task verifies these exact SHA-256 hashes inside `tests/data.sha256` before grading.

### `CASE-001-ledger-migration-recovery` (`tasks/ledger-migration-recovery`, split: `train`)

- Turns: **62**, JSONL tokens: **24,431**, Oracle compacted tokens: **433** (56.4x compression)

| Immutable File (relative to `/app`) | SHA-256 | Bytes |
| --- | --- | ---: |
| `transcript/session_transcript.jsonl` | `a5cf9b501ee50c1f09c647c331ee7c5c9cd7be550a17f651c95d24f8bd6430c1` | 83,113 |
| `transcript/session_transcript.md` | `fcfb29760acc558328fc54f0c273083a90ac0bb7ff35f61ee0e363055d3a38ba` | 81,176 |
| `workspace/data/ledger_source.sql` | `26163e74cdd7c6d4d43c02fcefa6c921cb6bc0f3827974ea191cf7ac44d69caa` | 1,859 |
| `workspace/src/legacy_export.py` | `813bd59e8ee0471f91c6acf696189d4637e254091435a2b908c01a1323318f48` | 484 |

### `CASE-002-spectroscopy-pipeline-drift` (`tasks/spectroscopy-pipeline-drift`, split: `train`)

- Turns: **60**, JSONL tokens: **24,046**, Oracle compacted tokens: **408** (58.9x compression)

| Immutable File (relative to `/app`) | SHA-256 | Bytes |
| --- | --- | ---: |
| `transcript/session_transcript.jsonl` | `29949296e743fb7f1ebcb2538b4ebe773f062f9de0ac85503d942b0341883802` | 80,566 |
| `transcript/session_transcript.md` | `b6e3b9c19f377ebe2c53e2ffe31bb13094eccf36b4e551d2aa4d9bb4d73ea79a` | 78,685 |
| `workspace/data/raw_spectra.csv` | `adc1df9403e10648b399197eecba688f1dff6f508392105d7d0750a8d64610be` | 2,583 |
| `workspace/data/lamp_calibration.json` | `c4a45f680cd4171a1c1273b07ee93cfd7fd8c788119ff54475625b3438270e37` | 210 |
| `workspace/src/io_contract.py` | `681a28f682fc7e0caf5178ce4b2cf021d8163ccca12f1412c1c01c8aaf68bfa7` | 253 |

### `CASE-003-async-queue-deadlock-triage` (`tasks/async-queue-deadlock-triage`, split: `train`)

- Turns: **60**, JSONL tokens: **23,914**, Oracle compacted tokens: **398** (60.1x compression)

| Immutable File (relative to `/app`) | SHA-256 | Bytes |
| --- | --- | ---: |
| `transcript/session_transcript.jsonl` | `fe1ae22e8acc3782cd811e674424b8f78e46786f2831caba1586559ea436e2c9` | 80,544 |
| `transcript/session_transcript.md` | `771efeaf8be6612b07cef334f2f4a0ec014e24b38f2a6710e5121295777cf0d5` | 78,661 |
| `workspace/data/job_trace.json` | `911dda460d07d187aff95d88216bda74fc5de1e8517fc975ccb471d5680c7921` | 1,053 |
| `workspace/src/wire_protocol.py` | `eff88cddb1c8e145118a27a1bbd0b895ea8c59c183471c0b66ac4f2e732bfdfe` | 493 |

### `CASE-004-clinical-cohort-etl-audit` (`tasks/clinical-cohort-etl-audit`, split: `test`)

- Turns: **60**, JSONL tokens: **24,061**, Oracle compacted tokens: **413** (58.3x compression)

| Immutable File (relative to `/app`) | SHA-256 | Bytes |
| --- | --- | ---: |
| `transcript/session_transcript.jsonl` | `8857b0f08a8642715862fcf82afedcb35191e244d0498957abdb5c724b97ec08` | 81,109 |
| `transcript/session_transcript.md` | `88100be51e6fe07e2b17c377077484724af4da21651d73d55d5f248f7a299443` | 79,229 |
| `workspace/data/subjects_raw.csv` | `3f96802bf4b55bed71ef7e0ecc55172c0c7f6e60e06170cb380d12f654b33360` | 235 |
| `workspace/data/visits_raw.csv` | `ad86fc5393a9b37b15f6af6a6e1cba9f6432de55228b85110e3c17cce2532e0a` | 1,201 |
| `workspace/src/schema_guard.py` | `678c32186f799792a27b0a958b4115dfe943fde17a315ad41394cc95cf879cae` | 515 |

### `CASE-005-feature-flag-rollout-conflict` (`tasks/feature-flag-rollout-conflict`, split: `test`)

- Turns: **60**, JSONL tokens: **24,069**, Oracle compacted tokens: **443** (54.3x compression)

| Immutable File (relative to `/app`) | SHA-256 | Bytes |
| --- | --- | ---: |
| `transcript/session_transcript.jsonl` | `037fa4f719052ce24960e7f3c04745df187590f6f89a0cafc48e49181021352b` | 80,969 |
| `transcript/session_transcript.md` | `cff13d92331ad06c13ecc67552d4f00c7b900494c891a908722ae534123419e4` | 79,089 |
| `workspace/data/flag_config.json` | `7c85fe47086101205fc18022e20936157d43782f33e13f70aaae70910df6f19d` | 1,385 |
| `workspace/data/eval_requests.jsonl` | `d5dc17373f7ca97264d6f70840238721702c198acce02ccb8e431c050d8b41dc` | 1,833 |
| `workspace/src/audit_sink.py` | `85bdbdbf6b526dc3a28389557bedba9aa149bcae445f55bfe83d5e45c8778446` | 732 |

### `CASE-006-telemetry-timeseries-rollup` (`tasks/telemetry-timeseries-rollup`, split: `test`)

- Turns: **60**, JSONL tokens: **24,181**, Oracle compacted tokens: **440** (55.0x compression)

| Immutable File (relative to `/app`) | SHA-256 | Bytes |
| --- | --- | ---: |
| `transcript/session_transcript.jsonl` | `c70d84a6ff6bdfb8014138b38141e7f83684ce912efc1f3f827050cc62e8fe0c` | 80,031 |
| `transcript/session_transcript.md` | `86c16f1645b16ed92cef4a2577ee518bc0bc9475a56ce4a276ae2554ad6741a5` | 78,152 |
| `workspace/data/sensor_registry.json` | `3c5d975b7e4c77c36475acfe62ffb6ec1c2ff6f6a1ac3195c72a8691f3cf21d3` | 394 |
| `workspace/data/telemetry_events.jsonl` | `88b0edd1d1fa6956e88bbb534c7c118a3e081c9342bde75497539de2213a9575` | 2,238 |
| `workspace/src/window_contract.py` | `48bc3a0b827c0fc9b95b58984d8937b81dc769f8b62e1f2bef9b7b32be69021a` | 553 |
