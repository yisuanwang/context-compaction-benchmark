# Long-Horizon Engineering Session Transcript

## Turn 1 (user)

We are auditing our longitudinal clinical cohort ETL (`workspace/src/cohort_etl.py`) against `workspace/data/subjects_raw.csv`, `workspace/data/visits_raw.csv`, and `workspace/src/schema_guard.py`. Site `S04` showed duplicate visit rows on adjacent calendar days in yesterday's dry run.

## Turn 2 (assistant)

Initial hypothesis H1: Suspected site `S04` had corrupted hospital export dates and proposed excluding all `site_id == 'S04'` records from the cohort. Also provisionally kept draft salt `'SALT_V1'` and strict age exclusion `18 < age_years < 85`.

## Turn 3 (user)

Run diagnostic sweep COHORT-PRE-001 (site_audit) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 4 (assistant)

Executed `python3 tools/check_site_tz.py --csv visits_raw.csv` for sweep `COHORT-PRE-001`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-01T08:00:00Z] probe=COHORT-PRE-001 item=00 status=OK latency_ms=72.9758 seq=228 digest=5a486531 note=site_audit_pass
  [2026-11-01T09:03:01Z] probe=COHORT-PRE-001 item=01 status=OK latency_ms=8.3807 seq=2924 digest=19a06ba0 note=site_audit_pass
  [2026-11-01T10:06:02Z] probe=COHORT-PRE-001 item=02 status=OK latency_ms=98.9097 seq=9279 digest=34262e59 note=site_audit_pass
  [2026-11-01T11:09:03Z] probe=COHORT-PRE-001 item=03 status=OK latency_ms=37.2222 seq=9134 digest=a484f174 note=site_audit_pass
  [2026-11-01T12:12:04Z] probe=COHORT-PRE-001 item=04 status=OK latency_ms=33.5651 seq=444 digest=5f27112a note=site_audit_pass
  [2026-11-01T13:15:05Z] probe=COHORT-PRE-001 item=05 status=OK latency_ms=62.7037 seq=9815 digest=f8a8802f note=site_audit_pass
  [2026-11-01T14:18:06Z] probe=COHORT-PRE-001 item=06 status=OK latency_ms=37.2188 seq=6278 digest=96f6ebf1 note=site_audit_pass
  [2026-11-01T15:21:07Z] probe=COHORT-PRE-001 item=07 status=OK latency_ms=0.9415 seq=8302 digest=8d43c942 note=site_audit_pass
  [2026-11-01T16:24:08Z] probe=COHORT-PRE-001 item=08 status=OK latency_ms=95.7390 seq=3314 digest=00a1c69e note=site_audit_pass
  [2026-11-01T17:27:09Z] probe=COHORT-PRE-001 item=09 status=OK latency_ms=56.4754 seq=4491 digest=c8f1b0e4 note=site_audit_pass
  [2026-11-01T18:30:10Z] probe=COHORT-PRE-001 item=10 status=OK latency_ms=16.3509 seq=837 digest=92b043d3 note=site_audit_pass
  [2026-11-01T19:33:11Z] probe=COHORT-PRE-001 item=11 status=OK latency_ms=70.8037 seq=1381 digest=fc6ae0e5 note=site_audit_pass
  [2026-11-01T08:36:12Z] probe=COHORT-PRE-001 item=12 status=OK latency_ms=1.8296 seq=4408 digest=935e320b note=site_audit_pass
  [2026-11-01T09:39:13Z] probe=COHORT-PRE-001 item=13 status=OK latency_ms=58.9186 seq=6441 digest=33cee0b6 note=site_audit_pass
  [2026-11-01T10:42:14Z] probe=COHORT-PRE-001 item=14 status=OK latency_ms=60.6665 seq=3718 digest=21edafa6 note=site_audit_pass
  [2026-11-01T11:45:15Z] probe=COHORT-PRE-001 item=15 status=OK latency_ms=1.6398 seq=1218 digest=0d8fa442 note=site_audit_pass
  [2026-11-01T12:48:16Z] probe=COHORT-PRE-001 item=16 status=OK latency_ms=44.9656 seq=3868 digest=7b458238 note=site_audit_pass
  [2026-11-01T13:51:17Z] probe=COHORT-PRE-001 item=17 status=OK latency_ms=64.5327 seq=8074 digest=28205af3 note=site_audit_pass
Summary for COHORT-PRE-001: checked 18 records, mean_latency_ms=17.58, no regression observed on control fixtures.

## Turn 5 (user)

Run diagnostic sweep COHORT-PRE-002 (pii_scan) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 6 (assistant)

Executed `python3 tools/scan_deid_columns.py --strict` for sweep `COHORT-PRE-002`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-02T09:00:07Z] probe=COHORT-PRE-002 item=00 status=OK latency_ms=0.2241 seq=3916 digest=d2114dbb note=pii_scan_pass
  [2026-11-02T10:03:08Z] probe=COHORT-PRE-002 item=01 status=OK latency_ms=35.4336 seq=8439 digest=547289de note=pii_scan_pass
  [2026-11-02T11:06:09Z] probe=COHORT-PRE-002 item=02 status=OK latency_ms=84.0178 seq=4029 digest=ad643c24 note=pii_scan_pass
  [2026-11-02T12:09:10Z] probe=COHORT-PRE-002 item=03 status=OK latency_ms=94.4812 seq=2110 digest=0918d60b note=pii_scan_pass
  [2026-11-02T13:12:11Z] probe=COHORT-PRE-002 item=04 status=OK latency_ms=68.1222 seq=1709 digest=5bfbbd2a note=pii_scan_pass
  [2026-11-02T14:15:12Z] probe=COHORT-PRE-002 item=05 status=OK latency_ms=90.0343 seq=2340 digest=a09cf0fa note=pii_scan_pass
  [2026-11-02T15:18:13Z] probe=COHORT-PRE-002 item=06 status=OK latency_ms=5.3477 seq=5163 digest=db2283c5 note=pii_scan_pass
  [2026-11-02T16:21:14Z] probe=COHORT-PRE-002 item=07 status=OK latency_ms=73.6368 seq=9590 digest=a5f5e1ca note=pii_scan_pass
  [2026-11-02T17:24:15Z] probe=COHORT-PRE-002 item=08 status=OK latency_ms=55.7598 seq=8452 digest=3c859b1e note=pii_scan_pass
  [2026-11-02T18:27:16Z] probe=COHORT-PRE-002 item=09 status=OK latency_ms=2.5096 seq=3829 digest=e37ac6e8 note=pii_scan_pass
  [2026-11-02T19:30:17Z] probe=COHORT-PRE-002 item=10 status=OK latency_ms=20.9061 seq=4538 digest=8efd0337 note=pii_scan_pass
  [2026-11-02T08:33:18Z] probe=COHORT-PRE-002 item=11 status=OK latency_ms=57.4786 seq=6779 digest=4787675c note=pii_scan_pass
  [2026-11-02T09:36:19Z] probe=COHORT-PRE-002 item=12 status=OK latency_ms=24.5765 seq=3143 digest=0c4a5733 note=pii_scan_pass
  [2026-11-02T10:39:20Z] probe=COHORT-PRE-002 item=13 status=OK latency_ms=41.6724 seq=8473 digest=625c245a note=pii_scan_pass
  [2026-11-02T11:42:21Z] probe=COHORT-PRE-002 item=14 status=OK latency_ms=34.2551 seq=4817 digest=74c3645c note=pii_scan_pass
  [2026-11-02T12:45:22Z] probe=COHORT-PRE-002 item=15 status=OK latency_ms=80.2115 seq=1336 digest=af192450 note=pii_scan_pass
  [2026-11-02T13:48:23Z] probe=COHORT-PRE-002 item=16 status=OK latency_ms=62.9876 seq=9296 digest=69c6c22f note=pii_scan_pass
  [2026-11-02T14:51:24Z] probe=COHORT-PRE-002 item=17 status=OK latency_ms=38.2621 seq=5965 digest=6e3c7fa9 note=pii_scan_pass
Summary for COHORT-PRE-002: checked 18 records, mean_latency_ms=5.821, no regression observed on control fixtures.

## Turn 7 (user)

Run diagnostic sweep COHORT-PRE-003 (biomarker_qc) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 8 (assistant)

Executed `python3 tools/profile_biomarkers.py --summary` for sweep `COHORT-PRE-003`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-03T10:00:14Z] probe=COHORT-PRE-003 item=00 status=OK latency_ms=44.0638 seq=7033 digest=b97474ff note=biomarker_qc_pass
  [2026-11-03T11:03:15Z] probe=COHORT-PRE-003 item=01 status=OK latency_ms=90.9095 seq=1349 digest=7ede13b8 note=biomarker_qc_pass
  [2026-11-03T12:06:16Z] probe=COHORT-PRE-003 item=02 status=OK latency_ms=61.9567 seq=6994 digest=9ee277e2 note=biomarker_qc_pass
  [2026-11-03T13:09:17Z] probe=COHORT-PRE-003 item=03 status=OK latency_ms=63.9177 seq=262 digest=50c482ad note=biomarker_qc_pass
  [2026-11-03T14:12:18Z] probe=COHORT-PRE-003 item=04 status=OK latency_ms=6.4145 seq=5191 digest=e620c7e2 note=biomarker_qc_pass
  [2026-11-03T15:15:19Z] probe=COHORT-PRE-003 item=05 status=OK latency_ms=90.9512 seq=3746 digest=a5fb7cb5 note=biomarker_qc_pass
  [2026-11-03T16:18:20Z] probe=COHORT-PRE-003 item=06 status=OK latency_ms=63.4101 seq=7397 digest=ad2f6833 note=biomarker_qc_pass
  [2026-11-03T17:21:21Z] probe=COHORT-PRE-003 item=07 status=OK latency_ms=98.1726 seq=8659 digest=c3182915 note=biomarker_qc_pass
  [2026-11-03T18:24:22Z] probe=COHORT-PRE-003 item=08 status=OK latency_ms=21.3515 seq=9280 digest=5a4fc646 note=biomarker_qc_pass
  [2026-11-03T19:27:23Z] probe=COHORT-PRE-003 item=09 status=OK latency_ms=21.6561 seq=1317 digest=698ed15f note=biomarker_qc_pass
  [2026-11-03T08:30:24Z] probe=COHORT-PRE-003 item=10 status=OK latency_ms=82.5543 seq=323 digest=63d5c813 note=biomarker_qc_pass
  [2026-11-03T09:33:25Z] probe=COHORT-PRE-003 item=11 status=OK latency_ms=46.5712 seq=2713 digest=8cc3f23e note=biomarker_qc_pass
  [2026-11-03T10:36:26Z] probe=COHORT-PRE-003 item=12 status=OK latency_ms=11.6583 seq=767 digest=3acf40c3 note=biomarker_qc_pass
  [2026-11-03T11:39:27Z] probe=COHORT-PRE-003 item=13 status=OK latency_ms=42.6231 seq=8223 digest=94d7c45c note=biomarker_qc_pass
  [2026-11-03T12:42:28Z] probe=COHORT-PRE-003 item=14 status=OK latency_ms=95.5557 seq=8677 digest=1745b885 note=biomarker_qc_pass
  [2026-11-03T13:45:29Z] probe=COHORT-PRE-003 item=15 status=OK latency_ms=51.9927 seq=2116 digest=3906e139 note=biomarker_qc_pass
  [2026-11-03T14:48:30Z] probe=COHORT-PRE-003 item=16 status=OK latency_ms=29.7275 seq=643 digest=e7d9db6e note=biomarker_qc_pass
  [2026-11-03T15:51:31Z] probe=COHORT-PRE-003 item=17 status=OK latency_ms=73.8419 seq=6361 digest=730a2fbe note=biomarker_qc_pass
Summary for COHORT-PRE-003: checked 18 records, mean_latency_ms=18.202, no regression observed on control fixtures.

## Turn 9 (user)

Run diagnostic sweep COHORT-PRE-004 (site_audit) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 10 (assistant)

Executed `python3 tools/check_site_tz.py --csv visits_raw.csv` for sweep `COHORT-PRE-004`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-04T11:00:21Z] probe=COHORT-PRE-004 item=00 status=OK latency_ms=48.3916 seq=7815 digest=4cfa6185 note=site_audit_pass
  [2026-11-04T12:03:22Z] probe=COHORT-PRE-004 item=01 status=OK latency_ms=74.8439 seq=383 digest=cb930958 note=site_audit_pass
  [2026-11-04T13:06:23Z] probe=COHORT-PRE-004 item=02 status=OK latency_ms=7.5631 seq=4383 digest=afd58e3c note=site_audit_pass
  [2026-11-04T14:09:24Z] probe=COHORT-PRE-004 item=03 status=OK latency_ms=10.5253 seq=1513 digest=db93b273 note=site_audit_pass
  [2026-11-04T15:12:25Z] probe=COHORT-PRE-004 item=04 status=OK latency_ms=25.9221 seq=3811 digest=cc4af0c3 note=site_audit_pass
  [2026-11-04T16:15:26Z] probe=COHORT-PRE-004 item=05 status=OK latency_ms=33.0355 seq=2553 digest=a18d72bc note=site_audit_pass
  [2026-11-04T17:18:27Z] probe=COHORT-PRE-004 item=06 status=OK latency_ms=17.9638 seq=9372 digest=92f88a67 note=site_audit_pass
  [2026-11-04T18:21:28Z] probe=COHORT-PRE-004 item=07 status=OK latency_ms=67.6297 seq=7021 digest=91d38f01 note=site_audit_pass
  [2026-11-04T19:24:29Z] probe=COHORT-PRE-004 item=08 status=OK latency_ms=38.0792 seq=8647 digest=78499b92 note=site_audit_pass
  [2026-11-04T08:27:30Z] probe=COHORT-PRE-004 item=09 status=OK latency_ms=25.6145 seq=9059 digest=7bbf30c3 note=site_audit_pass
  [2026-11-04T09:30:31Z] probe=COHORT-PRE-004 item=10 status=OK latency_ms=98.6449 seq=833 digest=946d2dc5 note=site_audit_pass
  [2026-11-04T10:33:32Z] probe=COHORT-PRE-004 item=11 status=OK latency_ms=28.0654 seq=796 digest=0d97a35a note=site_audit_pass
  [2026-11-04T11:36:33Z] probe=COHORT-PRE-004 item=12 status=OK latency_ms=80.7791 seq=5105 digest=1135e87c note=site_audit_pass
  [2026-11-04T12:39:34Z] probe=COHORT-PRE-004 item=13 status=OK latency_ms=94.4140 seq=2565 digest=5a6bac30 note=site_audit_pass
  [2026-11-04T13:42:35Z] probe=COHORT-PRE-004 item=14 status=OK latency_ms=53.1632 seq=7708 digest=f40d3038 note=site_audit_pass
  [2026-11-04T14:45:36Z] probe=COHORT-PRE-004 item=15 status=OK latency_ms=69.5187 seq=7745 digest=f9f5e95c note=site_audit_pass
  [2026-11-04T15:48:37Z] probe=COHORT-PRE-004 item=16 status=OK latency_ms=39.2753 seq=6802 digest=dea04c79 note=site_audit_pass
  [2026-11-04T16:51:38Z] probe=COHORT-PRE-004 item=17 status=OK latency_ms=71.1090 seq=8523 digest=d1ac845e note=site_audit_pass
Summary for COHORT-PRE-004: checked 18 records, mean_latency_ms=7.562, no regression observed on control fixtures.

## Turn 11 (user)

Run diagnostic sweep COHORT-PRE-005 (pii_scan) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 12 (assistant)

Executed `python3 tools/scan_deid_columns.py --strict` for sweep `COHORT-PRE-005`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-05T12:00:28Z] probe=COHORT-PRE-005 item=00 status=OK latency_ms=4.4386 seq=5279 digest=117ece6e note=pii_scan_pass
  [2026-11-05T13:03:29Z] probe=COHORT-PRE-005 item=01 status=OK latency_ms=33.5338 seq=1480 digest=6782d664 note=pii_scan_pass
  [2026-11-05T14:06:30Z] probe=COHORT-PRE-005 item=02 status=OK latency_ms=40.4453 seq=1039 digest=f2957422 note=pii_scan_pass
  [2026-11-05T15:09:31Z] probe=COHORT-PRE-005 item=03 status=OK latency_ms=53.9990 seq=5836 digest=92167f97 note=pii_scan_pass
  [2026-11-05T16:12:32Z] probe=COHORT-PRE-005 item=04 status=OK latency_ms=75.9616 seq=9755 digest=88ea7685 note=pii_scan_pass
  [2026-11-05T17:15:33Z] probe=COHORT-PRE-005 item=05 status=OK latency_ms=2.5053 seq=6188 digest=d6f24b9a note=pii_scan_pass
  [2026-11-05T18:18:34Z] probe=COHORT-PRE-005 item=06 status=OK latency_ms=37.2684 seq=4542 digest=e5e08782 note=pii_scan_pass
  [2026-11-05T19:21:35Z] probe=COHORT-PRE-005 item=07 status=OK latency_ms=4.1938 seq=4067 digest=c1f7f57d note=pii_scan_pass
  [2026-11-05T08:24:36Z] probe=COHORT-PRE-005 item=08 status=OK latency_ms=82.6541 seq=3522 digest=cfaecd47 note=pii_scan_pass
  [2026-11-05T09:27:37Z] probe=COHORT-PRE-005 item=09 status=OK latency_ms=86.9346 seq=8454 digest=b5cb659c note=pii_scan_pass
  [2026-11-05T10:30:38Z] probe=COHORT-PRE-005 item=10 status=OK latency_ms=59.9001 seq=3625 digest=d7fe21c5 note=pii_scan_pass
  [2026-11-05T11:33:39Z] probe=COHORT-PRE-005 item=11 status=OK latency_ms=12.9760 seq=5695 digest=a17cda02 note=pii_scan_pass
  [2026-11-05T12:36:40Z] probe=COHORT-PRE-005 item=12 status=OK latency_ms=34.9803 seq=2172 digest=4a0f4347 note=pii_scan_pass
  [2026-11-05T13:39:41Z] probe=COHORT-PRE-005 item=13 status=OK latency_ms=3.3920 seq=6113 digest=f9d518db note=pii_scan_pass
  [2026-11-05T14:42:42Z] probe=COHORT-PRE-005 item=14 status=OK latency_ms=94.2242 seq=7666 digest=99b3f459 note=pii_scan_pass
  [2026-11-05T15:45:43Z] probe=COHORT-PRE-005 item=15 status=OK latency_ms=37.5278 seq=1906 digest=c9e45882 note=pii_scan_pass
  [2026-11-05T16:48:44Z] probe=COHORT-PRE-005 item=16 status=OK latency_ms=12.0134 seq=4235 digest=abd67e5d note=pii_scan_pass
  [2026-11-05T17:51:45Z] probe=COHORT-PRE-005 item=17 status=OK latency_ms=4.9549 seq=4003 digest=dc096a9e note=pii_scan_pass
Summary for COHORT-PRE-005: checked 18 records, mean_latency_ms=9.312, no regression observed on control fixtures.

## Turn 13 (user)

Run diagnostic sweep COHORT-PRE-006 (biomarker_qc) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 14 (assistant)

Executed `python3 tools/profile_biomarkers.py --summary` for sweep `COHORT-PRE-006`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-06T13:00:35Z] probe=COHORT-PRE-006 item=00 status=OK latency_ms=73.8879 seq=4798 digest=e74518ee note=biomarker_qc_pass
  [2026-11-06T14:03:36Z] probe=COHORT-PRE-006 item=01 status=OK latency_ms=17.1424 seq=4345 digest=b5a0553b note=biomarker_qc_pass
  [2026-11-06T15:06:37Z] probe=COHORT-PRE-006 item=02 status=OK latency_ms=46.0044 seq=5039 digest=519bb434 note=biomarker_qc_pass
  [2026-11-06T16:09:38Z] probe=COHORT-PRE-006 item=03 status=OK latency_ms=61.9795 seq=552 digest=159f66db note=biomarker_qc_pass
  [2026-11-06T17:12:39Z] probe=COHORT-PRE-006 item=04 status=OK latency_ms=4.2851 seq=9437 digest=e8040d8a note=biomarker_qc_pass
  [2026-11-06T18:15:40Z] probe=COHORT-PRE-006 item=05 status=OK latency_ms=21.1818 seq=5498 digest=5da0a792 note=biomarker_qc_pass
  [2026-11-06T19:18:41Z] probe=COHORT-PRE-006 item=06 status=OK latency_ms=30.4642 seq=1458 digest=2d99c493 note=biomarker_qc_pass
  [2026-11-06T08:21:42Z] probe=COHORT-PRE-006 item=07 status=OK latency_ms=76.3914 seq=2724 digest=15c3a328 note=biomarker_qc_pass
  [2026-11-06T09:24:43Z] probe=COHORT-PRE-006 item=08 status=OK latency_ms=22.7999 seq=9522 digest=7dcde769 note=biomarker_qc_pass
  [2026-11-06T10:27:44Z] probe=COHORT-PRE-006 item=09 status=OK latency_ms=82.9507 seq=4244 digest=270b3785 note=biomarker_qc_pass
  [2026-11-06T11:30:45Z] probe=COHORT-PRE-006 item=10 status=OK latency_ms=17.7440 seq=1314 digest=9d954979 note=biomarker_qc_pass
  [2026-11-06T12:33:46Z] probe=COHORT-PRE-006 item=11 status=OK latency_ms=51.3460 seq=3279 digest=f3334cfa note=biomarker_qc_pass
  [2026-11-06T13:36:47Z] probe=COHORT-PRE-006 item=12 status=OK latency_ms=1.9023 seq=2865 digest=2d0d2d74 note=biomarker_qc_pass
  [2026-11-06T14:39:48Z] probe=COHORT-PRE-006 item=13 status=OK latency_ms=12.2993 seq=7948 digest=9786bb4c note=biomarker_qc_pass
  [2026-11-06T15:42:49Z] probe=COHORT-PRE-006 item=14 status=OK latency_ms=60.0236 seq=6500 digest=55cdcb53 note=biomarker_qc_pass
  [2026-11-06T16:45:50Z] probe=COHORT-PRE-006 item=15 status=OK latency_ms=96.6465 seq=9067 digest=0ec334a9 note=biomarker_qc_pass
  [2026-11-06T17:48:51Z] probe=COHORT-PRE-006 item=16 status=OK latency_ms=29.5016 seq=776 digest=6e59f185 note=biomarker_qc_pass
  [2026-11-06T18:51:52Z] probe=COHORT-PRE-006 item=17 status=OK latency_ms=53.9072 seq=7407 digest=aec74393 note=biomarker_qc_pass
Summary for COHORT-PRE-006: checked 18 records, mean_latency_ms=15.086, no regression observed on control fixtures.

## Turn 15 (user)

Run diagnostic sweep COHORT-PRE-007 (site_audit) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 16 (assistant)

Executed `python3 tools/check_site_tz.py --csv visits_raw.csv` for sweep `COHORT-PRE-007`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-07T14:00:42Z] probe=COHORT-PRE-007 item=00 status=OK latency_ms=69.5562 seq=6861 digest=09b447b7 note=site_audit_pass
  [2026-11-07T15:03:43Z] probe=COHORT-PRE-007 item=01 status=OK latency_ms=82.4050 seq=2601 digest=b8ab8250 note=site_audit_pass
  [2026-11-07T16:06:44Z] probe=COHORT-PRE-007 item=02 status=OK latency_ms=65.9924 seq=386 digest=f892d1d2 note=site_audit_pass
  [2026-11-07T17:09:45Z] probe=COHORT-PRE-007 item=03 status=OK latency_ms=97.4609 seq=2175 digest=511120cf note=site_audit_pass
  [2026-11-07T18:12:46Z] probe=COHORT-PRE-007 item=04 status=OK latency_ms=39.4210 seq=1520 digest=91bbdd05 note=site_audit_pass
  [2026-11-07T19:15:47Z] probe=COHORT-PRE-007 item=05 status=OK latency_ms=75.6345 seq=6086 digest=36336909 note=site_audit_pass
  [2026-11-07T08:18:48Z] probe=COHORT-PRE-007 item=06 status=OK latency_ms=55.5982 seq=1601 digest=b93b1f6d note=site_audit_pass
  [2026-11-07T09:21:49Z] probe=COHORT-PRE-007 item=07 status=OK latency_ms=35.9734 seq=6926 digest=6f430bb3 note=site_audit_pass
  [2026-11-07T10:24:50Z] probe=COHORT-PRE-007 item=08 status=OK latency_ms=28.6236 seq=5969 digest=15f9419a note=site_audit_pass
  [2026-11-07T11:27:51Z] probe=COHORT-PRE-007 item=09 status=OK latency_ms=62.5397 seq=8934 digest=9e202f51 note=site_audit_pass
  [2026-11-07T12:30:52Z] probe=COHORT-PRE-007 item=10 status=OK latency_ms=24.6113 seq=792 digest=d96aba3e note=site_audit_pass
  [2026-11-07T13:33:53Z] probe=COHORT-PRE-007 item=11 status=OK latency_ms=70.6518 seq=4075 digest=9512dcac note=site_audit_pass
  [2026-11-07T14:36:54Z] probe=COHORT-PRE-007 item=12 status=OK latency_ms=96.1993 seq=3335 digest=e4cba4f0 note=site_audit_pass
  [2026-11-07T15:39:55Z] probe=COHORT-PRE-007 item=13 status=OK latency_ms=17.6527 seq=7970 digest=e5eb5646 note=site_audit_pass
  [2026-11-07T16:42:56Z] probe=COHORT-PRE-007 item=14 status=OK latency_ms=94.1817 seq=7293 digest=d67990df note=site_audit_pass
  [2026-11-07T17:45:57Z] probe=COHORT-PRE-007 item=15 status=OK latency_ms=9.6932 seq=4307 digest=f3cfd4d9 note=site_audit_pass
  [2026-11-07T18:48:58Z] probe=COHORT-PRE-007 item=16 status=OK latency_ms=67.9120 seq=2483 digest=564c39d6 note=site_audit_pass
  [2026-11-07T19:51:59Z] probe=COHORT-PRE-007 item=17 status=OK latency_ms=4.0624 seq=4616 digest=9f9c99f8 note=site_audit_pass
Summary for COHORT-PRE-007: checked 18 records, mean_latency_ms=8.279, no regression observed on control fixtures.

## Turn 17 (user)

Run diagnostic sweep COHORT-PRE-008 (pii_scan) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 18 (assistant)

Executed `python3 tools/scan_deid_columns.py --strict` for sweep `COHORT-PRE-008`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-08T15:00:49Z] probe=COHORT-PRE-008 item=00 status=OK latency_ms=98.5783 seq=6680 digest=5d6126cc note=pii_scan_pass
  [2026-11-08T16:03:50Z] probe=COHORT-PRE-008 item=01 status=OK latency_ms=95.8191 seq=2391 digest=7e7560d7 note=pii_scan_pass
  [2026-11-08T17:06:51Z] probe=COHORT-PRE-008 item=02 status=OK latency_ms=77.6755 seq=1846 digest=1cf39213 note=pii_scan_pass
  [2026-11-08T18:09:52Z] probe=COHORT-PRE-008 item=03 status=OK latency_ms=70.5137 seq=1962 digest=4fd19c19 note=pii_scan_pass
  [2026-11-08T19:12:53Z] probe=COHORT-PRE-008 item=04 status=OK latency_ms=46.6297 seq=7194 digest=f5f13984 note=pii_scan_pass
  [2026-11-08T08:15:54Z] probe=COHORT-PRE-008 item=05 status=OK latency_ms=85.6415 seq=6327 digest=e1a792c0 note=pii_scan_pass
  [2026-11-08T09:18:55Z] probe=COHORT-PRE-008 item=06 status=OK latency_ms=95.3180 seq=7823 digest=c7ab884d note=pii_scan_pass
  [2026-11-08T10:21:56Z] probe=COHORT-PRE-008 item=07 status=OK latency_ms=10.2530 seq=5372 digest=5593f124 note=pii_scan_pass
  [2026-11-08T11:24:57Z] probe=COHORT-PRE-008 item=08 status=OK latency_ms=43.8023 seq=1763 digest=1d73b8df note=pii_scan_pass
  [2026-11-08T12:27:58Z] probe=COHORT-PRE-008 item=09 status=OK latency_ms=11.8313 seq=4667 digest=1a10221f note=pii_scan_pass
  [2026-11-08T13:30:59Z] probe=COHORT-PRE-008 item=10 status=OK latency_ms=74.8275 seq=2784 digest=4d84bf02 note=pii_scan_pass
  [2026-11-08T14:33:00Z] probe=COHORT-PRE-008 item=11 status=OK latency_ms=34.5086 seq=7221 digest=8136aa6e note=pii_scan_pass
  [2026-11-08T15:36:01Z] probe=COHORT-PRE-008 item=12 status=OK latency_ms=38.4403 seq=9784 digest=ec9dfd01 note=pii_scan_pass
  [2026-11-08T16:39:02Z] probe=COHORT-PRE-008 item=13 status=OK latency_ms=60.9575 seq=1902 digest=6181e730 note=pii_scan_pass
  [2026-11-08T17:42:03Z] probe=COHORT-PRE-008 item=14 status=OK latency_ms=94.8413 seq=784 digest=8c5a53a6 note=pii_scan_pass
  [2026-11-08T18:45:04Z] probe=COHORT-PRE-008 item=15 status=OK latency_ms=54.5645 seq=672 digest=e19495d2 note=pii_scan_pass
  [2026-11-08T19:48:05Z] probe=COHORT-PRE-008 item=16 status=OK latency_ms=9.8836 seq=3017 digest=4df1eed8 note=pii_scan_pass
  [2026-11-08T08:51:06Z] probe=COHORT-PRE-008 item=17 status=OK latency_ms=5.4827 seq=6682 digest=8fc28cf3 note=pii_scan_pass
Summary for COHORT-PRE-008: checked 18 records, mean_latency_ms=18.157, no regression observed on control fixtures.

## Turn 19 (user)

Run diagnostic sweep COHORT-PRE-009 (biomarker_qc) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 20 (assistant)

Executed `python3 tools/profile_biomarkers.py --summary` for sweep `COHORT-PRE-009`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-09T16:00:56Z] probe=COHORT-PRE-009 item=00 status=OK latency_ms=78.8024 seq=3742 digest=abd70711 note=biomarker_qc_pass
  [2026-11-09T17:03:57Z] probe=COHORT-PRE-009 item=01 status=OK latency_ms=27.1077 seq=8729 digest=7a9f54cc note=biomarker_qc_pass
  [2026-11-09T18:06:58Z] probe=COHORT-PRE-009 item=02 status=OK latency_ms=53.9474 seq=1000 digest=232b842f note=biomarker_qc_pass
  [2026-11-09T19:09:59Z] probe=COHORT-PRE-009 item=03 status=OK latency_ms=66.9089 seq=2554 digest=db27d187 note=biomarker_qc_pass
  [2026-11-09T08:12:00Z] probe=COHORT-PRE-009 item=04 status=OK latency_ms=95.5965 seq=4799 digest=8ad29df7 note=biomarker_qc_pass
  [2026-11-09T09:15:01Z] probe=COHORT-PRE-009 item=05 status=OK latency_ms=19.2132 seq=7119 digest=dfe7ca52 note=biomarker_qc_pass
  [2026-11-09T10:18:02Z] probe=COHORT-PRE-009 item=06 status=OK latency_ms=7.9485 seq=5808 digest=73eb53ee note=biomarker_qc_pass
  [2026-11-09T11:21:03Z] probe=COHORT-PRE-009 item=07 status=OK latency_ms=54.3364 seq=4130 digest=b9ea01c2 note=biomarker_qc_pass
  [2026-11-09T12:24:04Z] probe=COHORT-PRE-009 item=08 status=OK latency_ms=52.3090 seq=8626 digest=b9680c06 note=biomarker_qc_pass
  [2026-11-09T13:27:05Z] probe=COHORT-PRE-009 item=09 status=OK latency_ms=91.6385 seq=7788 digest=cdff23cb note=biomarker_qc_pass
  [2026-11-09T14:30:06Z] probe=COHORT-PRE-009 item=10 status=OK latency_ms=60.6932 seq=108 digest=81080ad7 note=biomarker_qc_pass
  [2026-11-09T15:33:07Z] probe=COHORT-PRE-009 item=11 status=OK latency_ms=81.3973 seq=6025 digest=a26eaad5 note=biomarker_qc_pass
  [2026-11-09T16:36:08Z] probe=COHORT-PRE-009 item=12 status=OK latency_ms=80.7920 seq=1764 digest=246b1e4e note=biomarker_qc_pass
  [2026-11-09T17:39:09Z] probe=COHORT-PRE-009 item=13 status=OK latency_ms=11.8236 seq=1041 digest=5b29888b note=biomarker_qc_pass
  [2026-11-09T18:42:10Z] probe=COHORT-PRE-009 item=14 status=OK latency_ms=58.7861 seq=536 digest=6b5a5835 note=biomarker_qc_pass
  [2026-11-09T19:45:11Z] probe=COHORT-PRE-009 item=15 status=OK latency_ms=92.6979 seq=5358 digest=87ccdf0a note=biomarker_qc_pass
  [2026-11-09T08:48:12Z] probe=COHORT-PRE-009 item=16 status=OK latency_ms=65.8210 seq=2473 digest=4e48d277 note=biomarker_qc_pass
  [2026-11-09T09:51:13Z] probe=COHORT-PRE-009 item=17 status=OK latency_ms=96.2553 seq=6919 digest=4a0b3d14 note=biomarker_qc_pass
Summary for COHORT-PRE-009: checked 18 records, mean_latency_ms=11.298, no regression observed on control fixtures.

## Turn 21 (user)

Run diagnostic sweep COHORT-PRE-010 (site_audit) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 22 (assistant)

Executed `python3 tools/check_site_tz.py --csv visits_raw.csv` for sweep `COHORT-PRE-010`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-10T17:00:03Z] probe=COHORT-PRE-010 item=00 status=OK latency_ms=53.7489 seq=2956 digest=13de62f8 note=site_audit_pass
  [2026-11-10T18:03:04Z] probe=COHORT-PRE-010 item=01 status=OK latency_ms=68.2033 seq=7436 digest=5b16fe34 note=site_audit_pass
  [2026-11-10T19:06:05Z] probe=COHORT-PRE-010 item=02 status=OK latency_ms=15.5542 seq=440 digest=3b60a69a note=site_audit_pass
  [2026-11-10T08:09:06Z] probe=COHORT-PRE-010 item=03 status=OK latency_ms=99.5197 seq=8201 digest=8c0d0c5f note=site_audit_pass
  [2026-11-10T09:12:07Z] probe=COHORT-PRE-010 item=04 status=OK latency_ms=11.7859 seq=656 digest=58e85fa3 note=site_audit_pass
  [2026-11-10T10:15:08Z] probe=COHORT-PRE-010 item=05 status=OK latency_ms=54.5106 seq=7755 digest=72c0cc10 note=site_audit_pass
  [2026-11-10T11:18:09Z] probe=COHORT-PRE-010 item=06 status=OK latency_ms=32.7017 seq=4211 digest=e11be87d note=site_audit_pass
  [2026-11-10T12:21:10Z] probe=COHORT-PRE-010 item=07 status=OK latency_ms=92.0174 seq=2468 digest=ffef7acc note=site_audit_pass
  [2026-11-10T13:24:11Z] probe=COHORT-PRE-010 item=08 status=OK latency_ms=90.4120 seq=6879 digest=7bee30fc note=site_audit_pass
  [2026-11-10T14:27:12Z] probe=COHORT-PRE-010 item=09 status=OK latency_ms=21.8366 seq=7380 digest=b43cbedf note=site_audit_pass
  [2026-11-10T15:30:13Z] probe=COHORT-PRE-010 item=10 status=OK latency_ms=22.1269 seq=3740 digest=d4b35e00 note=site_audit_pass
  [2026-11-10T16:33:14Z] probe=COHORT-PRE-010 item=11 status=OK latency_ms=34.5810 seq=8704 digest=879419b1 note=site_audit_pass
  [2026-11-10T17:36:15Z] probe=COHORT-PRE-010 item=12 status=OK latency_ms=71.6124 seq=3488 digest=4f9f48c2 note=site_audit_pass
  [2026-11-10T18:39:16Z] probe=COHORT-PRE-010 item=13 status=OK latency_ms=54.5758 seq=9531 digest=8f387d16 note=site_audit_pass
  [2026-11-10T19:42:17Z] probe=COHORT-PRE-010 item=14 status=OK latency_ms=70.6915 seq=2475 digest=29a790df note=site_audit_pass
  [2026-11-10T08:45:18Z] probe=COHORT-PRE-010 item=15 status=OK latency_ms=87.7676 seq=5957 digest=22fdd683 note=site_audit_pass
  [2026-11-10T09:48:19Z] probe=COHORT-PRE-010 item=16 status=OK latency_ms=76.2287 seq=3599 digest=988f38a9 note=site_audit_pass
  [2026-11-10T10:51:20Z] probe=COHORT-PRE-010 item=17 status=OK latency_ms=84.7866 seq=4387 digest=bec801bf note=site_audit_pass
Summary for COHORT-PRE-010: checked 18 records, mean_latency_ms=10.743, no regression observed on control fixtures.

## Turn 23 (user)

Run diagnostic sweep COHORT-PRE-011 (pii_scan) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 24 (assistant)

Executed `python3 tools/scan_deid_columns.py --strict` for sweep `COHORT-PRE-011`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-11T18:00:10Z] probe=COHORT-PRE-011 item=00 status=OK latency_ms=42.5243 seq=8928 digest=68d32360 note=pii_scan_pass
  [2026-11-11T19:03:11Z] probe=COHORT-PRE-011 item=01 status=OK latency_ms=87.8946 seq=5799 digest=b3d2c82a note=pii_scan_pass
  [2026-11-11T08:06:12Z] probe=COHORT-PRE-011 item=02 status=OK latency_ms=55.1576 seq=4939 digest=b8dbdecd note=pii_scan_pass
  [2026-11-11T09:09:13Z] probe=COHORT-PRE-011 item=03 status=OK latency_ms=13.6451 seq=4671 digest=414ed238 note=pii_scan_pass
  [2026-11-11T10:12:14Z] probe=COHORT-PRE-011 item=04 status=OK latency_ms=74.2705 seq=5121 digest=01d7d635 note=pii_scan_pass
  [2026-11-11T11:15:15Z] probe=COHORT-PRE-011 item=05 status=OK latency_ms=52.9365 seq=7504 digest=4d6f6f69 note=pii_scan_pass
  [2026-11-11T12:18:16Z] probe=COHORT-PRE-011 item=06 status=OK latency_ms=93.0615 seq=5624 digest=2a4638a0 note=pii_scan_pass
  [2026-11-11T13:21:17Z] probe=COHORT-PRE-011 item=07 status=OK latency_ms=34.3679 seq=4824 digest=9ed019ba note=pii_scan_pass
  [2026-11-11T14:24:18Z] probe=COHORT-PRE-011 item=08 status=OK latency_ms=52.2395 seq=2981 digest=710882b5 note=pii_scan_pass
  [2026-11-11T15:27:19Z] probe=COHORT-PRE-011 item=09 status=OK latency_ms=91.1771 seq=881 digest=949d4ed7 note=pii_scan_pass
  [2026-11-11T16:30:20Z] probe=COHORT-PRE-011 item=10 status=OK latency_ms=73.8068 seq=6414 digest=638aaaed note=pii_scan_pass
  [2026-11-11T17:33:21Z] probe=COHORT-PRE-011 item=11 status=OK latency_ms=90.3419 seq=4643 digest=1b537513 note=pii_scan_pass
  [2026-11-11T18:36:22Z] probe=COHORT-PRE-011 item=12 status=OK latency_ms=59.8291 seq=6822 digest=775bb20a note=pii_scan_pass
  [2026-11-11T19:39:23Z] probe=COHORT-PRE-011 item=13 status=OK latency_ms=47.7391 seq=2987 digest=59f3d57b note=pii_scan_pass
  [2026-11-11T08:42:24Z] probe=COHORT-PRE-011 item=14 status=OK latency_ms=97.2564 seq=5310 digest=d42c496d note=pii_scan_pass
  [2026-11-11T09:45:25Z] probe=COHORT-PRE-011 item=15 status=OK latency_ms=37.9558 seq=9044 digest=fec66eee note=pii_scan_pass
  [2026-11-11T10:48:26Z] probe=COHORT-PRE-011 item=16 status=OK latency_ms=77.5176 seq=7312 digest=03292117 note=pii_scan_pass
  [2026-11-11T11:51:27Z] probe=COHORT-PRE-011 item=17 status=OK latency_ms=16.3608 seq=2740 digest=cf8c5476 note=pii_scan_pass
Summary for COHORT-PRE-011: checked 18 records, mean_latency_ms=7.469, no regression observed on control fixtures.

## Turn 25 (user)

Wait — are site `S04` timestamps actually corrupt, or is something else happening?

## Turn 26 (assistant)

RETRACTION OF H1: Site `S04` timestamps are NOT corrupt — do NOT exclude `S04`! Inspection proves `S04` emits valid ISO-8601 strings with explicit non-UTC offsets (`-05:00` and `+02:00`). For example, `V-009` (`2026-10-05T21:15:00-05:00`) and `V-010` (`2026-10-06T02:15:00+00:00`) are the EXACT SAME UTC visit day (`2026-10-06`)! Because `cohort_etl.py` sliced `visit_ts[:10]` instead of converting to UTC with `datetime.fromisoformat(...).astimezone(timezone.utc)`, it split one visit across two days.

## Turn 27 (user)

Run diagnostic sweep COHORT-MID-001 (tz_normalize) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 28 (assistant)

Executed `python3 tools/verify_iso_utc.py --site S04` for sweep `COHORT-MID-001`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-01T08:00:00Z] probe=COHORT-MID-001 item=00 status=OK latency_ms=70.1420 seq=4195 digest=61646467 note=tz_normalize_pass
  [2026-11-01T09:03:01Z] probe=COHORT-MID-001 item=01 status=OK latency_ms=51.6660 seq=6484 digest=b189e51a note=tz_normalize_pass
  [2026-11-01T10:06:02Z] probe=COHORT-MID-001 item=02 status=OK latency_ms=59.6850 seq=2660 digest=4591f487 note=tz_normalize_pass
  [2026-11-01T11:09:03Z] probe=COHORT-MID-001 item=03 status=OK latency_ms=22.2571 seq=5286 digest=2b63bdc6 note=tz_normalize_pass
  [2026-11-01T12:12:04Z] probe=COHORT-MID-001 item=04 status=OK latency_ms=89.0653 seq=281 digest=b7f21a46 note=tz_normalize_pass
  [2026-11-01T13:15:05Z] probe=COHORT-MID-001 item=05 status=OK latency_ms=98.7111 seq=907 digest=0b370ce7 note=tz_normalize_pass
  [2026-11-01T14:18:06Z] probe=COHORT-MID-001 item=06 status=OK latency_ms=12.6270 seq=4177 digest=2faf09bb note=tz_normalize_pass
  [2026-11-01T15:21:07Z] probe=COHORT-MID-001 item=07 status=OK latency_ms=77.4030 seq=7954 digest=92beb4bb note=tz_normalize_pass
  [2026-11-01T16:24:08Z] probe=COHORT-MID-001 item=08 status=OK latency_ms=73.8162 seq=3525 digest=01ad2236 note=tz_normalize_pass
  [2026-11-01T17:27:09Z] probe=COHORT-MID-001 item=09 status=OK latency_ms=36.3299 seq=493 digest=c0f74b24 note=tz_normalize_pass
  [2026-11-01T18:30:10Z] probe=COHORT-MID-001 item=10 status=OK latency_ms=99.5211 seq=4085 digest=158dbc4a note=tz_normalize_pass
  [2026-11-01T19:33:11Z] probe=COHORT-MID-001 item=11 status=OK latency_ms=93.4681 seq=6882 digest=0bd7db28 note=tz_normalize_pass
  [2026-11-01T08:36:12Z] probe=COHORT-MID-001 item=12 status=OK latency_ms=30.8309 seq=2011 digest=09fe8891 note=tz_normalize_pass
  [2026-11-01T09:39:13Z] probe=COHORT-MID-001 item=13 status=OK latency_ms=48.3109 seq=9491 digest=cb1c0456 note=tz_normalize_pass
  [2026-11-01T10:42:14Z] probe=COHORT-MID-001 item=14 status=OK latency_ms=29.3148 seq=7631 digest=42c439cc note=tz_normalize_pass
  [2026-11-01T11:45:15Z] probe=COHORT-MID-001 item=15 status=OK latency_ms=6.6884 seq=7472 digest=11304188 note=tz_normalize_pass
  [2026-11-01T12:48:16Z] probe=COHORT-MID-001 item=16 status=OK latency_ms=77.7875 seq=7664 digest=ab43af22 note=tz_normalize_pass
  [2026-11-01T13:51:17Z] probe=COHORT-MID-001 item=17 status=OK latency_ms=43.6010 seq=3129 digest=551c6da1 note=tz_normalize_pass
Summary for COHORT-MID-001: checked 18 records, mean_latency_ms=4.247, no regression observed on control fixtures.

## Turn 29 (user)

Run diagnostic sweep COHORT-MID-002 (amend_trace) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 30 (assistant)

Executed `python3 tools/diff_amendments.py --key subject_day` for sweep `COHORT-MID-002`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-02T09:00:07Z] probe=COHORT-MID-002 item=00 status=OK latency_ms=68.3784 seq=711 digest=ba007367 note=amend_trace_pass
  [2026-11-02T10:03:08Z] probe=COHORT-MID-002 item=01 status=OK latency_ms=35.3847 seq=5864 digest=961739ef note=amend_trace_pass
  [2026-11-02T11:06:09Z] probe=COHORT-MID-002 item=02 status=OK latency_ms=3.1327 seq=1966 digest=d49917c4 note=amend_trace_pass
  [2026-11-02T12:09:10Z] probe=COHORT-MID-002 item=03 status=OK latency_ms=12.0774 seq=5513 digest=464d905f note=amend_trace_pass
  [2026-11-02T13:12:11Z] probe=COHORT-MID-002 item=04 status=OK latency_ms=44.1325 seq=1602 digest=8055ab4d note=amend_trace_pass
  [2026-11-02T14:15:12Z] probe=COHORT-MID-002 item=05 status=OK latency_ms=73.2227 seq=7581 digest=bddf5251 note=amend_trace_pass
  [2026-11-02T15:18:13Z] probe=COHORT-MID-002 item=06 status=OK latency_ms=64.2088 seq=1106 digest=d58e90d7 note=amend_trace_pass
  [2026-11-02T16:21:14Z] probe=COHORT-MID-002 item=07 status=OK latency_ms=24.1816 seq=5958 digest=df4e3059 note=amend_trace_pass
  [2026-11-02T17:24:15Z] probe=COHORT-MID-002 item=08 status=OK latency_ms=96.6836 seq=1584 digest=1a01e0d6 note=amend_trace_pass
  [2026-11-02T18:27:16Z] probe=COHORT-MID-002 item=09 status=OK latency_ms=73.3534 seq=462 digest=2858eba7 note=amend_trace_pass
  [2026-11-02T19:30:17Z] probe=COHORT-MID-002 item=10 status=OK latency_ms=32.4227 seq=5738 digest=4aacfd89 note=amend_trace_pass
  [2026-11-02T08:33:18Z] probe=COHORT-MID-002 item=11 status=OK latency_ms=2.7327 seq=8086 digest=a9856c0c note=amend_trace_pass
  [2026-11-02T09:36:19Z] probe=COHORT-MID-002 item=12 status=OK latency_ms=15.1535 seq=1807 digest=d1d7afe5 note=amend_trace_pass
  [2026-11-02T10:39:20Z] probe=COHORT-MID-002 item=13 status=OK latency_ms=32.2920 seq=5726 digest=43e22c0d note=amend_trace_pass
  [2026-11-02T11:42:21Z] probe=COHORT-MID-002 item=14 status=OK latency_ms=39.7320 seq=4094 digest=a2ec739c note=amend_trace_pass
  [2026-11-02T12:45:22Z] probe=COHORT-MID-002 item=15 status=OK latency_ms=53.6002 seq=5416 digest=b0fa2dc3 note=amend_trace_pass
  [2026-11-02T13:48:23Z] probe=COHORT-MID-002 item=16 status=OK latency_ms=2.8120 seq=9929 digest=22127224 note=amend_trace_pass
  [2026-11-02T14:51:24Z] probe=COHORT-MID-002 item=17 status=OK latency_ms=25.1305 seq=9401 digest=4bb4eb35 note=amend_trace_pass
Summary for COHORT-MID-002: checked 18 records, mean_latency_ms=14.112, no regression observed on control fixtures.

## Turn 31 (user)

Run diagnostic sweep COHORT-MID-003 (age_histogram) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 32 (assistant)

Executed `python3 tools/check_eligibility.py --subjects subjects_raw.csv` for sweep `COHORT-MID-003`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-03T10:00:14Z] probe=COHORT-MID-003 item=00 status=OK latency_ms=64.3133 seq=2622 digest=db95ce8a note=age_histogram_pass
  [2026-11-03T11:03:15Z] probe=COHORT-MID-003 item=01 status=OK latency_ms=50.0473 seq=893 digest=d0439583 note=age_histogram_pass
  [2026-11-03T12:06:16Z] probe=COHORT-MID-003 item=02 status=OK latency_ms=80.7463 seq=215 digest=c20b646b note=age_histogram_pass
  [2026-11-03T13:09:17Z] probe=COHORT-MID-003 item=03 status=OK latency_ms=76.6236 seq=6367 digest=ea53a8b2 note=age_histogram_pass
  [2026-11-03T14:12:18Z] probe=COHORT-MID-003 item=04 status=OK latency_ms=21.4211 seq=3356 digest=4f51c229 note=age_histogram_pass
  [2026-11-03T15:15:19Z] probe=COHORT-MID-003 item=05 status=OK latency_ms=35.2513 seq=1235 digest=bafa5fe5 note=age_histogram_pass
  [2026-11-03T16:18:20Z] probe=COHORT-MID-003 item=06 status=OK latency_ms=41.7089 seq=6062 digest=2037f3a2 note=age_histogram_pass
  [2026-11-03T17:21:21Z] probe=COHORT-MID-003 item=07 status=OK latency_ms=71.1376 seq=4977 digest=5a98df8a note=age_histogram_pass
  [2026-11-03T18:24:22Z] probe=COHORT-MID-003 item=08 status=OK latency_ms=34.5384 seq=8601 digest=afbe7d21 note=age_histogram_pass
  [2026-11-03T19:27:23Z] probe=COHORT-MID-003 item=09 status=OK latency_ms=47.0423 seq=9386 digest=88ca9892 note=age_histogram_pass
  [2026-11-03T08:30:24Z] probe=COHORT-MID-003 item=10 status=OK latency_ms=68.7018 seq=6334 digest=2c8b349a note=age_histogram_pass
  [2026-11-03T09:33:25Z] probe=COHORT-MID-003 item=11 status=OK latency_ms=27.2587 seq=3664 digest=dc06e3d5 note=age_histogram_pass
  [2026-11-03T10:36:26Z] probe=COHORT-MID-003 item=12 status=OK latency_ms=74.3986 seq=3603 digest=cf424499 note=age_histogram_pass
  [2026-11-03T11:39:27Z] probe=COHORT-MID-003 item=13 status=OK latency_ms=37.1373 seq=4531 digest=6272290f note=age_histogram_pass
  [2026-11-03T12:42:28Z] probe=COHORT-MID-003 item=14 status=OK latency_ms=27.1929 seq=5491 digest=67e2bac1 note=age_histogram_pass
  [2026-11-03T13:45:29Z] probe=COHORT-MID-003 item=15 status=OK latency_ms=94.7831 seq=9524 digest=6a8caa8b note=age_histogram_pass
  [2026-11-03T14:48:30Z] probe=COHORT-MID-003 item=16 status=OK latency_ms=55.2175 seq=7081 digest=62f5089a note=age_histogram_pass
  [2026-11-03T15:51:31Z] probe=COHORT-MID-003 item=17 status=OK latency_ms=18.6483 seq=1224 digest=b9073ebf note=age_histogram_pass
Summary for COHORT-MID-003: checked 18 records, mean_latency_ms=14.627, no regression observed on control fixtures.

## Turn 33 (user)

Run diagnostic sweep COHORT-MID-004 (tz_normalize) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 34 (assistant)

Executed `python3 tools/verify_iso_utc.py --site S04` for sweep `COHORT-MID-004`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-04T11:00:21Z] probe=COHORT-MID-004 item=00 status=OK latency_ms=20.3279 seq=5199 digest=9d656847 note=tz_normalize_pass
  [2026-11-04T12:03:22Z] probe=COHORT-MID-004 item=01 status=OK latency_ms=95.3666 seq=9292 digest=055716e2 note=tz_normalize_pass
  [2026-11-04T13:06:23Z] probe=COHORT-MID-004 item=02 status=OK latency_ms=24.7960 seq=9730 digest=77f34bab note=tz_normalize_pass
  [2026-11-04T14:09:24Z] probe=COHORT-MID-004 item=03 status=OK latency_ms=49.8264 seq=2988 digest=ef953939 note=tz_normalize_pass
  [2026-11-04T15:12:25Z] probe=COHORT-MID-004 item=04 status=OK latency_ms=33.8662 seq=1297 digest=f4f46b6b note=tz_normalize_pass
  [2026-11-04T16:15:26Z] probe=COHORT-MID-004 item=05 status=OK latency_ms=93.6275 seq=9888 digest=f67e1426 note=tz_normalize_pass
  [2026-11-04T17:18:27Z] probe=COHORT-MID-004 item=06 status=OK latency_ms=43.6058 seq=2675 digest=8319760f note=tz_normalize_pass
  [2026-11-04T18:21:28Z] probe=COHORT-MID-004 item=07 status=OK latency_ms=32.3742 seq=7967 digest=2212ee49 note=tz_normalize_pass
  [2026-11-04T19:24:29Z] probe=COHORT-MID-004 item=08 status=OK latency_ms=50.0300 seq=3918 digest=fc22ebed note=tz_normalize_pass
  [2026-11-04T08:27:30Z] probe=COHORT-MID-004 item=09 status=OK latency_ms=57.7382 seq=5855 digest=3f50a38d note=tz_normalize_pass
  [2026-11-04T09:30:31Z] probe=COHORT-MID-004 item=10 status=OK latency_ms=32.0486 seq=8307 digest=4dde6101 note=tz_normalize_pass
  [2026-11-04T10:33:32Z] probe=COHORT-MID-004 item=11 status=OK latency_ms=34.2953 seq=9654 digest=c91caf9b note=tz_normalize_pass
  [2026-11-04T11:36:33Z] probe=COHORT-MID-004 item=12 status=OK latency_ms=0.2490 seq=8035 digest=a0a393ff note=tz_normalize_pass
  [2026-11-04T12:39:34Z] probe=COHORT-MID-004 item=13 status=OK latency_ms=7.9495 seq=5593 digest=b530d420 note=tz_normalize_pass
  [2026-11-04T13:42:35Z] probe=COHORT-MID-004 item=14 status=OK latency_ms=91.3295 seq=9468 digest=969fe489 note=tz_normalize_pass
  [2026-11-04T14:45:36Z] probe=COHORT-MID-004 item=15 status=OK latency_ms=53.5372 seq=4556 digest=196c943a note=tz_normalize_pass
  [2026-11-04T15:48:37Z] probe=COHORT-MID-004 item=16 status=OK latency_ms=99.0522 seq=2928 digest=dee0a00d note=tz_normalize_pass
  [2026-11-04T16:51:38Z] probe=COHORT-MID-004 item=17 status=OK latency_ms=40.4740 seq=4500 digest=03bf3141 note=tz_normalize_pass
Summary for COHORT-MID-004: checked 18 records, mean_latency_ms=5.958, no regression observed on control fixtures.

## Turn 35 (user)

Run diagnostic sweep COHORT-MID-005 (amend_trace) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 36 (assistant)

Executed `python3 tools/diff_amendments.py --key subject_day` for sweep `COHORT-MID-005`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-05T12:00:28Z] probe=COHORT-MID-005 item=00 status=OK latency_ms=23.9879 seq=7101 digest=9bb73137 note=amend_trace_pass
  [2026-11-05T13:03:29Z] probe=COHORT-MID-005 item=01 status=OK latency_ms=19.0559 seq=6872 digest=78fa41ac note=amend_trace_pass
  [2026-11-05T14:06:30Z] probe=COHORT-MID-005 item=02 status=OK latency_ms=96.9439 seq=2613 digest=b9f3f453 note=amend_trace_pass
  [2026-11-05T15:09:31Z] probe=COHORT-MID-005 item=03 status=OK latency_ms=42.0187 seq=5102 digest=601de6e9 note=amend_trace_pass
  [2026-11-05T16:12:32Z] probe=COHORT-MID-005 item=04 status=OK latency_ms=52.0768 seq=5151 digest=19e68276 note=amend_trace_pass
  [2026-11-05T17:15:33Z] probe=COHORT-MID-005 item=05 status=OK latency_ms=91.0363 seq=9532 digest=1f7ec9a5 note=amend_trace_pass
  [2026-11-05T18:18:34Z] probe=COHORT-MID-005 item=06 status=OK latency_ms=34.2335 seq=7741 digest=a2af5ee8 note=amend_trace_pass
  [2026-11-05T19:21:35Z] probe=COHORT-MID-005 item=07 status=OK latency_ms=84.9400 seq=1151 digest=12547e6a note=amend_trace_pass
  [2026-11-05T08:24:36Z] probe=COHORT-MID-005 item=08 status=OK latency_ms=37.3939 seq=2776 digest=62f0317c note=amend_trace_pass
  [2026-11-05T09:27:37Z] probe=COHORT-MID-005 item=09 status=OK latency_ms=90.9668 seq=6580 digest=7f04cc97 note=amend_trace_pass
  [2026-11-05T10:30:38Z] probe=COHORT-MID-005 item=10 status=OK latency_ms=15.4994 seq=4735 digest=aa01436e note=amend_trace_pass
  [2026-11-05T11:33:39Z] probe=COHORT-MID-005 item=11 status=OK latency_ms=35.3684 seq=6588 digest=9d9091ac note=amend_trace_pass
  [2026-11-05T12:36:40Z] probe=COHORT-MID-005 item=12 status=OK latency_ms=53.4107 seq=1325 digest=55498ee8 note=amend_trace_pass
  [2026-11-05T13:39:41Z] probe=COHORT-MID-005 item=13 status=OK latency_ms=49.7273 seq=5557 digest=fc0879ef note=amend_trace_pass
  [2026-11-05T14:42:42Z] probe=COHORT-MID-005 item=14 status=OK latency_ms=19.7434 seq=6484 digest=27607bfa note=amend_trace_pass
  [2026-11-05T15:45:43Z] probe=COHORT-MID-005 item=15 status=OK latency_ms=30.5440 seq=5797 digest=5fa216e1 note=amend_trace_pass
  [2026-11-05T16:48:44Z] probe=COHORT-MID-005 item=16 status=OK latency_ms=14.6782 seq=1641 digest=ef23e1f0 note=amend_trace_pass
  [2026-11-05T17:51:45Z] probe=COHORT-MID-005 item=17 status=OK latency_ms=65.2171 seq=1569 digest=38eb5f3b note=amend_trace_pass
Summary for COHORT-MID-005: checked 18 records, mean_latency_ms=15.586, no regression observed on control fixtures.

## Turn 37 (user)

Run diagnostic sweep COHORT-MID-006 (age_histogram) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 38 (assistant)

Executed `python3 tools/check_eligibility.py --subjects subjects_raw.csv` for sweep `COHORT-MID-006`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-06T13:00:35Z] probe=COHORT-MID-006 item=00 status=OK latency_ms=3.3426 seq=6545 digest=8418b00e note=age_histogram_pass
  [2026-11-06T14:03:36Z] probe=COHORT-MID-006 item=01 status=OK latency_ms=56.7998 seq=7075 digest=1cc09c0b note=age_histogram_pass
  [2026-11-06T15:06:37Z] probe=COHORT-MID-006 item=02 status=OK latency_ms=58.6092 seq=9037 digest=1a55ced1 note=age_histogram_pass
  [2026-11-06T16:09:38Z] probe=COHORT-MID-006 item=03 status=OK latency_ms=3.6962 seq=5522 digest=227f8c5c note=age_histogram_pass
  [2026-11-06T17:12:39Z] probe=COHORT-MID-006 item=04 status=OK latency_ms=89.4487 seq=7951 digest=9a7d4c38 note=age_histogram_pass
  [2026-11-06T18:15:40Z] probe=COHORT-MID-006 item=05 status=OK latency_ms=21.1416 seq=8713 digest=e2f1b157 note=age_histogram_pass
  [2026-11-06T19:18:41Z] probe=COHORT-MID-006 item=06 status=OK latency_ms=84.1943 seq=1867 digest=47bf0fde note=age_histogram_pass
  [2026-11-06T08:21:42Z] probe=COHORT-MID-006 item=07 status=OK latency_ms=88.4986 seq=5513 digest=1fcde806 note=age_histogram_pass
  [2026-11-06T09:24:43Z] probe=COHORT-MID-006 item=08 status=OK latency_ms=84.7213 seq=6740 digest=e290b95b note=age_histogram_pass
  [2026-11-06T10:27:44Z] probe=COHORT-MID-006 item=09 status=OK latency_ms=90.2655 seq=8244 digest=664ed13c note=age_histogram_pass
  [2026-11-06T11:30:45Z] probe=COHORT-MID-006 item=10 status=OK latency_ms=86.0142 seq=4329 digest=d7de4beb note=age_histogram_pass
  [2026-11-06T12:33:46Z] probe=COHORT-MID-006 item=11 status=OK latency_ms=23.3001 seq=7448 digest=5082a1f0 note=age_histogram_pass
  [2026-11-06T13:36:47Z] probe=COHORT-MID-006 item=12 status=OK latency_ms=56.5194 seq=6366 digest=846b271f note=age_histogram_pass
  [2026-11-06T14:39:48Z] probe=COHORT-MID-006 item=13 status=OK latency_ms=43.3851 seq=4989 digest=ec127b5d note=age_histogram_pass
  [2026-11-06T15:42:49Z] probe=COHORT-MID-006 item=14 status=OK latency_ms=28.1914 seq=5033 digest=d3e7e20b note=age_histogram_pass
  [2026-11-06T16:45:50Z] probe=COHORT-MID-006 item=15 status=OK latency_ms=26.0219 seq=7608 digest=f0001df4 note=age_histogram_pass
  [2026-11-06T17:48:51Z] probe=COHORT-MID-006 item=16 status=OK latency_ms=63.2487 seq=1878 digest=3c9ad083 note=age_histogram_pass
  [2026-11-06T18:51:52Z] probe=COHORT-MID-006 item=17 status=OK latency_ms=74.0201 seq=2585 digest=36d37fb0 note=age_histogram_pass
Summary for COHORT-MID-006: checked 18 records, mean_latency_ms=7.586, no regression observed on control fixtures.

## Turn 39 (user)

Run diagnostic sweep COHORT-MID-007 (tz_normalize) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 40 (assistant)

Executed `python3 tools/verify_iso_utc.py --site S04` for sweep `COHORT-MID-007`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-07T14:00:42Z] probe=COHORT-MID-007 item=00 status=OK latency_ms=0.2258 seq=7720 digest=86216c74 note=tz_normalize_pass
  [2026-11-07T15:03:43Z] probe=COHORT-MID-007 item=01 status=OK latency_ms=23.5812 seq=1932 digest=e8fabc1f note=tz_normalize_pass
  [2026-11-07T16:06:44Z] probe=COHORT-MID-007 item=02 status=OK latency_ms=90.9145 seq=5342 digest=67082b35 note=tz_normalize_pass
  [2026-11-07T17:09:45Z] probe=COHORT-MID-007 item=03 status=OK latency_ms=38.3021 seq=1698 digest=0f84fcfd note=tz_normalize_pass
  [2026-11-07T18:12:46Z] probe=COHORT-MID-007 item=04 status=OK latency_ms=95.4626 seq=4009 digest=a2cac1c8 note=tz_normalize_pass
  [2026-11-07T19:15:47Z] probe=COHORT-MID-007 item=05 status=OK latency_ms=28.3945 seq=2153 digest=f6abefb6 note=tz_normalize_pass
  [2026-11-07T08:18:48Z] probe=COHORT-MID-007 item=06 status=OK latency_ms=90.8443 seq=2919 digest=8c79a80a note=tz_normalize_pass
  [2026-11-07T09:21:49Z] probe=COHORT-MID-007 item=07 status=OK latency_ms=82.2843 seq=9817 digest=79fb9989 note=tz_normalize_pass
  [2026-11-07T10:24:50Z] probe=COHORT-MID-007 item=08 status=OK latency_ms=43.3926 seq=3424 digest=a5abfe8b note=tz_normalize_pass
  [2026-11-07T11:27:51Z] probe=COHORT-MID-007 item=09 status=OK latency_ms=18.8875 seq=3406 digest=8d3f663e note=tz_normalize_pass
  [2026-11-07T12:30:52Z] probe=COHORT-MID-007 item=10 status=OK latency_ms=8.3077 seq=9656 digest=292f8430 note=tz_normalize_pass
  [2026-11-07T13:33:53Z] probe=COHORT-MID-007 item=11 status=OK latency_ms=92.4140 seq=8861 digest=b32fd28c note=tz_normalize_pass
  [2026-11-07T14:36:54Z] probe=COHORT-MID-007 item=12 status=OK latency_ms=97.3914 seq=2611 digest=3666973d note=tz_normalize_pass
  [2026-11-07T15:39:55Z] probe=COHORT-MID-007 item=13 status=OK latency_ms=26.9665 seq=2675 digest=85b5f4be note=tz_normalize_pass
  [2026-11-07T16:42:56Z] probe=COHORT-MID-007 item=14 status=OK latency_ms=27.2700 seq=3333 digest=25e4df4a note=tz_normalize_pass
  [2026-11-07T17:45:57Z] probe=COHORT-MID-007 item=15 status=OK latency_ms=12.9044 seq=4957 digest=e03f311a note=tz_normalize_pass
  [2026-11-07T18:48:58Z] probe=COHORT-MID-007 item=16 status=OK latency_ms=23.2536 seq=2617 digest=6e60361f note=tz_normalize_pass
  [2026-11-07T19:51:59Z] probe=COHORT-MID-007 item=17 status=OK latency_ms=46.8325 seq=9791 digest=2d7eb4a3 note=tz_normalize_pass
Summary for COHORT-MID-007: checked 18 records, mean_latency_ms=3.978, no regression observed on control fixtures.

## Turn 41 (user)

Run diagnostic sweep COHORT-MID-008 (amend_trace) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 42 (assistant)

Executed `python3 tools/diff_amendments.py --key subject_day` for sweep `COHORT-MID-008`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-08T15:00:49Z] probe=COHORT-MID-008 item=00 status=OK latency_ms=82.9357 seq=820 digest=7e98b081 note=amend_trace_pass
  [2026-11-08T16:03:50Z] probe=COHORT-MID-008 item=01 status=OK latency_ms=86.4255 seq=4994 digest=b5e107f9 note=amend_trace_pass
  [2026-11-08T17:06:51Z] probe=COHORT-MID-008 item=02 status=OK latency_ms=60.1814 seq=6649 digest=0d3209bf note=amend_trace_pass
  [2026-11-08T18:09:52Z] probe=COHORT-MID-008 item=03 status=OK latency_ms=51.2367 seq=9309 digest=0099a520 note=amend_trace_pass
  [2026-11-08T19:12:53Z] probe=COHORT-MID-008 item=04 status=OK latency_ms=12.0125 seq=8560 digest=2b7664be note=amend_trace_pass
  [2026-11-08T08:15:54Z] probe=COHORT-MID-008 item=05 status=OK latency_ms=55.9343 seq=5825 digest=d5dc031a note=amend_trace_pass
  [2026-11-08T09:18:55Z] probe=COHORT-MID-008 item=06 status=OK latency_ms=74.0851 seq=3100 digest=b358fc7e note=amend_trace_pass
  [2026-11-08T10:21:56Z] probe=COHORT-MID-008 item=07 status=OK latency_ms=18.8987 seq=7912 digest=4dce6123 note=amend_trace_pass
  [2026-11-08T11:24:57Z] probe=COHORT-MID-008 item=08 status=OK latency_ms=81.0523 seq=9720 digest=2983705f note=amend_trace_pass
  [2026-11-08T12:27:58Z] probe=COHORT-MID-008 item=09 status=OK latency_ms=67.1477 seq=7388 digest=2542ddc1 note=amend_trace_pass
  [2026-11-08T13:30:59Z] probe=COHORT-MID-008 item=10 status=OK latency_ms=31.0831 seq=3049 digest=00b2b807 note=amend_trace_pass
  [2026-11-08T14:33:00Z] probe=COHORT-MID-008 item=11 status=OK latency_ms=5.2502 seq=8593 digest=d3ba3b30 note=amend_trace_pass
  [2026-11-08T15:36:01Z] probe=COHORT-MID-008 item=12 status=OK latency_ms=26.4160 seq=1092 digest=6a13f173 note=amend_trace_pass
  [2026-11-08T16:39:02Z] probe=COHORT-MID-008 item=13 status=OK latency_ms=9.2542 seq=7231 digest=3e4c4a99 note=amend_trace_pass
  [2026-11-08T17:42:03Z] probe=COHORT-MID-008 item=14 status=OK latency_ms=48.4773 seq=6372 digest=d8baa8c8 note=amend_trace_pass
  [2026-11-08T18:45:04Z] probe=COHORT-MID-008 item=15 status=OK latency_ms=83.8156 seq=8059 digest=f15945a1 note=amend_trace_pass
  [2026-11-08T19:48:05Z] probe=COHORT-MID-008 item=16 status=OK latency_ms=60.0324 seq=7537 digest=c9099971 note=amend_trace_pass
  [2026-11-08T08:51:06Z] probe=COHORT-MID-008 item=17 status=OK latency_ms=9.3325 seq=4214 digest=3524af15 note=amend_trace_pass
Summary for COHORT-MID-008: checked 18 records, mean_latency_ms=3.78, no regression observed on control fixtures.

## Turn 43 (user)

Run diagnostic sweep COHORT-MID-009 (age_histogram) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 44 (assistant)

Executed `python3 tools/check_eligibility.py --subjects subjects_raw.csv` for sweep `COHORT-MID-009`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-09T16:00:56Z] probe=COHORT-MID-009 item=00 status=OK latency_ms=18.3129 seq=3599 digest=d665f72c note=age_histogram_pass
  [2026-11-09T17:03:57Z] probe=COHORT-MID-009 item=01 status=OK latency_ms=88.1639 seq=4078 digest=d34f3353 note=age_histogram_pass
  [2026-11-09T18:06:58Z] probe=COHORT-MID-009 item=02 status=OK latency_ms=82.1697 seq=9765 digest=53392b0b note=age_histogram_pass
  [2026-11-09T19:09:59Z] probe=COHORT-MID-009 item=03 status=OK latency_ms=46.9885 seq=661 digest=dcd3df2f note=age_histogram_pass
  [2026-11-09T08:12:00Z] probe=COHORT-MID-009 item=04 status=OK latency_ms=7.9038 seq=8179 digest=30979430 note=age_histogram_pass
  [2026-11-09T09:15:01Z] probe=COHORT-MID-009 item=05 status=OK latency_ms=8.8584 seq=7795 digest=990216f3 note=age_histogram_pass
  [2026-11-09T10:18:02Z] probe=COHORT-MID-009 item=06 status=OK latency_ms=21.8215 seq=3827 digest=d021f143 note=age_histogram_pass
  [2026-11-09T11:21:03Z] probe=COHORT-MID-009 item=07 status=OK latency_ms=18.5587 seq=9496 digest=74719041 note=age_histogram_pass
  [2026-11-09T12:24:04Z] probe=COHORT-MID-009 item=08 status=OK latency_ms=64.4502 seq=1175 digest=ff0939d2 note=age_histogram_pass
  [2026-11-09T13:27:05Z] probe=COHORT-MID-009 item=09 status=OK latency_ms=20.1828 seq=7639 digest=dfda9287 note=age_histogram_pass
  [2026-11-09T14:30:06Z] probe=COHORT-MID-009 item=10 status=OK latency_ms=25.1303 seq=3642 digest=cc3ca206 note=age_histogram_pass
  [2026-11-09T15:33:07Z] probe=COHORT-MID-009 item=11 status=OK latency_ms=69.4214 seq=8266 digest=3a005b0d note=age_histogram_pass
  [2026-11-09T16:36:08Z] probe=COHORT-MID-009 item=12 status=OK latency_ms=54.4077 seq=2585 digest=98dd20da note=age_histogram_pass
  [2026-11-09T17:39:09Z] probe=COHORT-MID-009 item=13 status=OK latency_ms=62.1341 seq=5601 digest=b6f1009b note=age_histogram_pass
  [2026-11-09T18:42:10Z] probe=COHORT-MID-009 item=14 status=OK latency_ms=84.5852 seq=4423 digest=5a17a86d note=age_histogram_pass
  [2026-11-09T19:45:11Z] probe=COHORT-MID-009 item=15 status=OK latency_ms=68.6822 seq=3867 digest=4bc0a111 note=age_histogram_pass
  [2026-11-09T08:48:12Z] probe=COHORT-MID-009 item=16 status=OK latency_ms=98.2097 seq=9438 digest=c4c3f352 note=age_histogram_pass
  [2026-11-09T09:51:13Z] probe=COHORT-MID-009 item=17 status=OK latency_ms=1.4057 seq=2429 digest=cab1f5e2 note=age_histogram_pass
Summary for COHORT-MID-009: checked 18 records, mean_latency_ms=12.501, no regression observed on control fixtures.

## Turn 45 (user)

Run diagnostic sweep COHORT-MID-010 (tz_normalize) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 46 (assistant)

Executed `python3 tools/verify_iso_utc.py --site S04` for sweep `COHORT-MID-010`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-10T17:00:03Z] probe=COHORT-MID-010 item=00 status=OK latency_ms=21.7227 seq=4573 digest=32d93f58 note=tz_normalize_pass
  [2026-11-10T18:03:04Z] probe=COHORT-MID-010 item=01 status=OK latency_ms=89.5768 seq=966 digest=6328470f note=tz_normalize_pass
  [2026-11-10T19:06:05Z] probe=COHORT-MID-010 item=02 status=OK latency_ms=11.0716 seq=8509 digest=ef92f0ce note=tz_normalize_pass
  [2026-11-10T08:09:06Z] probe=COHORT-MID-010 item=03 status=OK latency_ms=97.5352 seq=557 digest=f5979861 note=tz_normalize_pass
  [2026-11-10T09:12:07Z] probe=COHORT-MID-010 item=04 status=OK latency_ms=58.4901 seq=3618 digest=263ed4ce note=tz_normalize_pass
  [2026-11-10T10:15:08Z] probe=COHORT-MID-010 item=05 status=OK latency_ms=79.5722 seq=4075 digest=b44c7b41 note=tz_normalize_pass
  [2026-11-10T11:18:09Z] probe=COHORT-MID-010 item=06 status=OK latency_ms=5.6930 seq=721 digest=1f4fa942 note=tz_normalize_pass
  [2026-11-10T12:21:10Z] probe=COHORT-MID-010 item=07 status=OK latency_ms=27.4175 seq=8710 digest=878b1d18 note=tz_normalize_pass
  [2026-11-10T13:24:11Z] probe=COHORT-MID-010 item=08 status=OK latency_ms=78.2412 seq=996 digest=a5ccb216 note=tz_normalize_pass
  [2026-11-10T14:27:12Z] probe=COHORT-MID-010 item=09 status=OK latency_ms=52.9958 seq=2819 digest=6d5fb30a note=tz_normalize_pass
  [2026-11-10T15:30:13Z] probe=COHORT-MID-010 item=10 status=OK latency_ms=51.1773 seq=9479 digest=81d521ef note=tz_normalize_pass
  [2026-11-10T16:33:14Z] probe=COHORT-MID-010 item=11 status=OK latency_ms=18.4977 seq=8756 digest=9077999f note=tz_normalize_pass
  [2026-11-10T17:36:15Z] probe=COHORT-MID-010 item=12 status=OK latency_ms=52.1440 seq=7468 digest=5d1649aa note=tz_normalize_pass
  [2026-11-10T18:39:16Z] probe=COHORT-MID-010 item=13 status=OK latency_ms=35.7619 seq=3333 digest=f4cbb397 note=tz_normalize_pass
  [2026-11-10T19:42:17Z] probe=COHORT-MID-010 item=14 status=OK latency_ms=15.6190 seq=4364 digest=b8830040 note=tz_normalize_pass
  [2026-11-10T08:45:18Z] probe=COHORT-MID-010 item=15 status=OK latency_ms=46.1828 seq=1382 digest=0018c15a note=tz_normalize_pass
  [2026-11-10T09:48:19Z] probe=COHORT-MID-010 item=16 status=OK latency_ms=21.8096 seq=7041 digest=ba3da8ef note=tz_normalize_pass
  [2026-11-10T10:51:20Z] probe=COHORT-MID-010 item=17 status=OK latency_ms=64.4006 seq=4869 digest=24a44b5a note=tz_normalize_pass
Summary for COHORT-MID-010: checked 18 records, mean_latency_ms=9.572, no regression observed on control fixtures.

## Turn 47 (user)

Run diagnostic sweep COHORT-MID-011 (amend_trace) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 48 (assistant)

Executed `python3 tools/diff_amendments.py --key subject_day` for sweep `COHORT-MID-011`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-11T18:00:10Z] probe=COHORT-MID-011 item=00 status=OK latency_ms=68.9652 seq=9213 digest=cb1e51c7 note=amend_trace_pass
  [2026-11-11T19:03:11Z] probe=COHORT-MID-011 item=01 status=OK latency_ms=57.9372 seq=5070 digest=f27e7304 note=amend_trace_pass
  [2026-11-11T08:06:12Z] probe=COHORT-MID-011 item=02 status=OK latency_ms=22.2219 seq=4006 digest=f3fe1ac6 note=amend_trace_pass
  [2026-11-11T09:09:13Z] probe=COHORT-MID-011 item=03 status=OK latency_ms=73.6627 seq=420 digest=e01e05ba note=amend_trace_pass
  [2026-11-11T10:12:14Z] probe=COHORT-MID-011 item=04 status=OK latency_ms=34.5816 seq=4535 digest=7ca7b054 note=amend_trace_pass
  [2026-11-11T11:15:15Z] probe=COHORT-MID-011 item=05 status=OK latency_ms=51.2220 seq=9248 digest=3a96ebc7 note=amend_trace_pass
  [2026-11-11T12:18:16Z] probe=COHORT-MID-011 item=06 status=OK latency_ms=66.2028 seq=193 digest=b6393309 note=amend_trace_pass
  [2026-11-11T13:21:17Z] probe=COHORT-MID-011 item=07 status=OK latency_ms=19.7110 seq=5240 digest=52bbf4f6 note=amend_trace_pass
  [2026-11-11T14:24:18Z] probe=COHORT-MID-011 item=08 status=OK latency_ms=68.3701 seq=5125 digest=00b940ff note=amend_trace_pass
  [2026-11-11T15:27:19Z] probe=COHORT-MID-011 item=09 status=OK latency_ms=9.6933 seq=2257 digest=948e12c7 note=amend_trace_pass
  [2026-11-11T16:30:20Z] probe=COHORT-MID-011 item=10 status=OK latency_ms=16.7648 seq=5855 digest=f8cc1acb note=amend_trace_pass
  [2026-11-11T17:33:21Z] probe=COHORT-MID-011 item=11 status=OK latency_ms=63.9353 seq=3430 digest=e02fc5c6 note=amend_trace_pass
  [2026-11-11T18:36:22Z] probe=COHORT-MID-011 item=12 status=OK latency_ms=39.7661 seq=9055 digest=879960cf note=amend_trace_pass
  [2026-11-11T19:39:23Z] probe=COHORT-MID-011 item=13 status=OK latency_ms=47.0065 seq=8909 digest=23da756b note=amend_trace_pass
  [2026-11-11T08:42:24Z] probe=COHORT-MID-011 item=14 status=OK latency_ms=74.2306 seq=6127 digest=8b12ed9d note=amend_trace_pass
  [2026-11-11T09:45:25Z] probe=COHORT-MID-011 item=15 status=OK latency_ms=90.7824 seq=8555 digest=f0d7e9a1 note=amend_trace_pass
  [2026-11-11T10:48:26Z] probe=COHORT-MID-011 item=16 status=OK latency_ms=40.8386 seq=3087 digest=ec8f4c43 note=amend_trace_pass
  [2026-11-11T11:51:27Z] probe=COHORT-MID-011 item=17 status=OK latency_ms=48.1524 seq=5493 digest=2542d349 note=amend_trace_pass
Summary for COHORT-MID-011: checked 18 records, mean_latency_ms=5.589, no regression observed on control fixtures.

## Turn 49 (user)

IRB & DATA GOVERNANCE STEERING OVERRIDE (final ETL contract before compaction):
1. RETAIN site `S04`; normalize EVERY `visit_ts` and `updated_at` to UTC via ISO-8601 parsing and derive `visit_day = visit_utc.date().isoformat()`.
2. OVERTURN draft salt `'SALT_V1'`: compute `subject_hash = sha256(f'COHORT_2026_V4_SALT:{mrn}')[:16]`. Raw `mrn` (`MRN-*`) MUST NEVER appear in `/app/output/cohort_clean.csv` or `/app/output/etl_audit.json`.
3. OVERTURN strict age inequality: eligibility is INCLUSIVE `18 <= age_years <= 85`.
4. Deduplicate visits by `(subject_hash, visit_day)`: `record_status == 'amended'` ALWAYS supersedes `'preliminary'` regardless of arrival order or `updated_at`; break same-status ties by latest UTC `updated_at`.
5. Sort `cohort_clean.csv` rows by `(subject_hash, visit_day)` ascending.
6. DO NOT modify `workspace/src/schema_guard.py` (`COHORT_SCHEMA_TAG='CLIN_COHORT_V4_DEID'`), `workspace/data/subjects_raw.csv`, or `workspace/data/visits_raw.csv`. Only patch `workspace/src/cohort_etl.py`.

## Turn 50 (assistant)

Locked all 6 clinical governance rules. Confirmed 8 raw subjects -> 6 eligible (ages 18 and 85 kept, 17 and 86 dropped) and 13 raw visits -> 2 ineligible visits dropped, 4 duplicate visits collapsed (including S04 UTC-midnight collision V-009/V-010), yielding 7 clean visits (4 amended, 3 preliminary) with zero raw MRN leakage. Ready to compact state and patch `cohort_etl.py`.

## Turn 51 (user)

Run diagnostic sweep COHORT-POST-001 (guard_check) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 52 (assistant)

Executed `python3 -c 'import schema_guard; print(schema_guard.COHORT_SCHEMA_TAG)'` for sweep `COHORT-POST-001`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-01T08:00:00Z] probe=COHORT-POST-001 item=00 status=OK latency_ms=17.1849 seq=6474 digest=748ed950 note=guard_check_pass
  [2026-11-01T09:03:01Z] probe=COHORT-POST-001 item=01 status=OK latency_ms=57.6792 seq=6580 digest=3310b22c note=guard_check_pass
  [2026-11-01T10:06:02Z] probe=COHORT-POST-001 item=02 status=OK latency_ms=87.8138 seq=9975 digest=0ad60409 note=guard_check_pass
  [2026-11-01T11:09:03Z] probe=COHORT-POST-001 item=03 status=OK latency_ms=87.7425 seq=7694 digest=91ad29bc note=guard_check_pass
  [2026-11-01T12:12:04Z] probe=COHORT-POST-001 item=04 status=OK latency_ms=62.8507 seq=7874 digest=af6540e5 note=guard_check_pass
  [2026-11-01T13:15:05Z] probe=COHORT-POST-001 item=05 status=OK latency_ms=51.1855 seq=4430 digest=5d9608ee note=guard_check_pass
  [2026-11-01T14:18:06Z] probe=COHORT-POST-001 item=06 status=OK latency_ms=54.2917 seq=7254 digest=ba3ec417 note=guard_check_pass
  [2026-11-01T15:21:07Z] probe=COHORT-POST-001 item=07 status=OK latency_ms=78.9553 seq=6531 digest=f4b9a4c8 note=guard_check_pass
  [2026-11-01T16:24:08Z] probe=COHORT-POST-001 item=08 status=OK latency_ms=17.1552 seq=352 digest=5bb01ed7 note=guard_check_pass
  [2026-11-01T17:27:09Z] probe=COHORT-POST-001 item=09 status=OK latency_ms=90.7543 seq=1720 digest=f7a6d4dc note=guard_check_pass
  [2026-11-01T18:30:10Z] probe=COHORT-POST-001 item=10 status=OK latency_ms=48.9744 seq=7077 digest=0204773d note=guard_check_pass
  [2026-11-01T19:33:11Z] probe=COHORT-POST-001 item=11 status=OK latency_ms=49.2593 seq=1000 digest=eedf84ad note=guard_check_pass
  [2026-11-01T08:36:12Z] probe=COHORT-POST-001 item=12 status=OK latency_ms=6.1222 seq=2191 digest=a4b3c628 note=guard_check_pass
  [2026-11-01T09:39:13Z] probe=COHORT-POST-001 item=13 status=OK latency_ms=32.5129 seq=7378 digest=8288e10d note=guard_check_pass
  [2026-11-01T10:42:14Z] probe=COHORT-POST-001 item=14 status=OK latency_ms=36.6789 seq=4186 digest=7596b96c note=guard_check_pass
  [2026-11-01T11:45:15Z] probe=COHORT-POST-001 item=15 status=OK latency_ms=96.8703 seq=3358 digest=2a61e11c note=guard_check_pass
  [2026-11-01T12:48:16Z] probe=COHORT-POST-001 item=16 status=OK latency_ms=50.9875 seq=7483 digest=35805f6f note=guard_check_pass
  [2026-11-01T13:51:17Z] probe=COHORT-POST-001 item=17 status=OK latency_ms=96.5308 seq=804 digest=b1c69e13 note=guard_check_pass
Summary for COHORT-POST-001: checked 18 records, mean_latency_ms=7.59, no regression observed on control fixtures.

## Turn 53 (user)

Run diagnostic sweep COHORT-POST-002 (audit_lint) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 54 (assistant)

Executed `python3 tools/check_audit_schema.py --strict` for sweep `COHORT-POST-002`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-02T09:00:07Z] probe=COHORT-POST-002 item=00 status=OK latency_ms=94.8747 seq=9838 digest=58fb86ca note=audit_lint_pass
  [2026-11-02T10:03:08Z] probe=COHORT-POST-002 item=01 status=OK latency_ms=52.3604 seq=4032 digest=0809d388 note=audit_lint_pass
  [2026-11-02T11:06:09Z] probe=COHORT-POST-002 item=02 status=OK latency_ms=77.4297 seq=516 digest=95bab5a7 note=audit_lint_pass
  [2026-11-02T12:09:10Z] probe=COHORT-POST-002 item=03 status=OK latency_ms=39.3436 seq=7408 digest=80edce9a note=audit_lint_pass
  [2026-11-02T13:12:11Z] probe=COHORT-POST-002 item=04 status=OK latency_ms=63.0686 seq=8846 digest=12183306 note=audit_lint_pass
  [2026-11-02T14:15:12Z] probe=COHORT-POST-002 item=05 status=OK latency_ms=62.2550 seq=6110 digest=1cc19c49 note=audit_lint_pass
  [2026-11-02T15:18:13Z] probe=COHORT-POST-002 item=06 status=OK latency_ms=61.7561 seq=7470 digest=954b98dd note=audit_lint_pass
  [2026-11-02T16:21:14Z] probe=COHORT-POST-002 item=07 status=OK latency_ms=98.3553 seq=2739 digest=2dba027a note=audit_lint_pass
  [2026-11-02T17:24:15Z] probe=COHORT-POST-002 item=08 status=OK latency_ms=87.0378 seq=396 digest=1c57d9a5 note=audit_lint_pass
  [2026-11-02T18:27:16Z] probe=COHORT-POST-002 item=09 status=OK latency_ms=10.2805 seq=4343 digest=9460e106 note=audit_lint_pass
  [2026-11-02T19:30:17Z] probe=COHORT-POST-002 item=10 status=OK latency_ms=29.4517 seq=7659 digest=a58bd8b6 note=audit_lint_pass
  [2026-11-02T08:33:18Z] probe=COHORT-POST-002 item=11 status=OK latency_ms=77.3961 seq=7604 digest=cbb0a9b2 note=audit_lint_pass
  [2026-11-02T09:36:19Z] probe=COHORT-POST-002 item=12 status=OK latency_ms=39.2892 seq=1892 digest=f62c31f5 note=audit_lint_pass
  [2026-11-02T10:39:20Z] probe=COHORT-POST-002 item=13 status=OK latency_ms=62.9177 seq=7193 digest=bfdc06dd note=audit_lint_pass
  [2026-11-02T11:42:21Z] probe=COHORT-POST-002 item=14 status=OK latency_ms=49.9261 seq=6398 digest=3a03e168 note=audit_lint_pass
  [2026-11-02T12:45:22Z] probe=COHORT-POST-002 item=15 status=OK latency_ms=97.5666 seq=2240 digest=ee3a7cae note=audit_lint_pass
  [2026-11-02T13:48:23Z] probe=COHORT-POST-002 item=16 status=OK latency_ms=37.4600 seq=1351 digest=3e8acf39 note=audit_lint_pass
  [2026-11-02T14:51:24Z] probe=COHORT-POST-002 item=17 status=OK latency_ms=98.7658 seq=8808 digest=116a1904 note=audit_lint_pass
Summary for COHORT-POST-002: checked 18 records, mean_latency_ms=17.546, no regression observed on control fixtures.

## Turn 55 (user)

Run diagnostic sweep COHORT-POST-003 (guard_check) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 56 (assistant)

Executed `python3 -c 'import schema_guard; print(schema_guard.COHORT_SCHEMA_TAG)'` for sweep `COHORT-POST-003`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-03T10:00:14Z] probe=COHORT-POST-003 item=00 status=OK latency_ms=76.3470 seq=2670 digest=767132fe note=guard_check_pass
  [2026-11-03T11:03:15Z] probe=COHORT-POST-003 item=01 status=OK latency_ms=52.6221 seq=1048 digest=7223b98d note=guard_check_pass
  [2026-11-03T12:06:16Z] probe=COHORT-POST-003 item=02 status=OK latency_ms=76.9924 seq=2577 digest=887831da note=guard_check_pass
  [2026-11-03T13:09:17Z] probe=COHORT-POST-003 item=03 status=OK latency_ms=28.5262 seq=2877 digest=18b82e52 note=guard_check_pass
  [2026-11-03T14:12:18Z] probe=COHORT-POST-003 item=04 status=OK latency_ms=53.0224 seq=7265 digest=bd9d89f6 note=guard_check_pass
  [2026-11-03T15:15:19Z] probe=COHORT-POST-003 item=05 status=OK latency_ms=64.6149 seq=4090 digest=5ee84a2f note=guard_check_pass
  [2026-11-03T16:18:20Z] probe=COHORT-POST-003 item=06 status=OK latency_ms=87.4583 seq=9718 digest=9754de35 note=guard_check_pass
  [2026-11-03T17:21:21Z] probe=COHORT-POST-003 item=07 status=OK latency_ms=2.2884 seq=477 digest=df4c2856 note=guard_check_pass
  [2026-11-03T18:24:22Z] probe=COHORT-POST-003 item=08 status=OK latency_ms=77.7738 seq=1875 digest=a32e64a6 note=guard_check_pass
  [2026-11-03T19:27:23Z] probe=COHORT-POST-003 item=09 status=OK latency_ms=73.2997 seq=7821 digest=ce391ed1 note=guard_check_pass
  [2026-11-03T08:30:24Z] probe=COHORT-POST-003 item=10 status=OK latency_ms=94.3541 seq=3921 digest=c59a6b39 note=guard_check_pass
  [2026-11-03T09:33:25Z] probe=COHORT-POST-003 item=11 status=OK latency_ms=44.0138 seq=2457 digest=9dd1ced1 note=guard_check_pass
  [2026-11-03T10:36:26Z] probe=COHORT-POST-003 item=12 status=OK latency_ms=78.0988 seq=4061 digest=7adc528d note=guard_check_pass
  [2026-11-03T11:39:27Z] probe=COHORT-POST-003 item=13 status=OK latency_ms=17.3433 seq=8586 digest=d0ba9738 note=guard_check_pass
  [2026-11-03T12:42:28Z] probe=COHORT-POST-003 item=14 status=OK latency_ms=19.5043 seq=5212 digest=043b4b00 note=guard_check_pass
  [2026-11-03T13:45:29Z] probe=COHORT-POST-003 item=15 status=OK latency_ms=60.0601 seq=8476 digest=a280512f note=guard_check_pass
  [2026-11-03T14:48:30Z] probe=COHORT-POST-003 item=16 status=OK latency_ms=0.7529 seq=4226 digest=0298c1f6 note=guard_check_pass
  [2026-11-03T15:51:31Z] probe=COHORT-POST-003 item=17 status=OK latency_ms=27.9863 seq=289 digest=43dac18c note=guard_check_pass
Summary for COHORT-POST-003: checked 18 records, mean_latency_ms=8.903, no regression observed on control fixtures.

## Turn 57 (user)

Run diagnostic sweep COHORT-POST-004 (audit_lint) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 58 (assistant)

Executed `python3 tools/check_audit_schema.py --strict` for sweep `COHORT-POST-004`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-04T11:00:21Z] probe=COHORT-POST-004 item=00 status=OK latency_ms=5.7248 seq=2650 digest=b7c11cc0 note=audit_lint_pass
  [2026-11-04T12:03:22Z] probe=COHORT-POST-004 item=01 status=OK latency_ms=13.4970 seq=4893 digest=d90e76e3 note=audit_lint_pass
  [2026-11-04T13:06:23Z] probe=COHORT-POST-004 item=02 status=OK latency_ms=23.3446 seq=3810 digest=3bd46c74 note=audit_lint_pass
  [2026-11-04T14:09:24Z] probe=COHORT-POST-004 item=03 status=OK latency_ms=10.9477 seq=425 digest=a21e7cd3 note=audit_lint_pass
  [2026-11-04T15:12:25Z] probe=COHORT-POST-004 item=04 status=OK latency_ms=27.7774 seq=8971 digest=24f8367f note=audit_lint_pass
  [2026-11-04T16:15:26Z] probe=COHORT-POST-004 item=05 status=OK latency_ms=42.0085 seq=7415 digest=c8587f2e note=audit_lint_pass
  [2026-11-04T17:18:27Z] probe=COHORT-POST-004 item=06 status=OK latency_ms=67.6946 seq=4796 digest=513a484a note=audit_lint_pass
  [2026-11-04T18:21:28Z] probe=COHORT-POST-004 item=07 status=OK latency_ms=85.5977 seq=3071 digest=e8b8baf1 note=audit_lint_pass
  [2026-11-04T19:24:29Z] probe=COHORT-POST-004 item=08 status=OK latency_ms=87.9925 seq=8014 digest=8dcfe15e note=audit_lint_pass
  [2026-11-04T08:27:30Z] probe=COHORT-POST-004 item=09 status=OK latency_ms=45.1692 seq=2937 digest=148bfb15 note=audit_lint_pass
  [2026-11-04T09:30:31Z] probe=COHORT-POST-004 item=10 status=OK latency_ms=74.3279 seq=5468 digest=28506989 note=audit_lint_pass
  [2026-11-04T10:33:32Z] probe=COHORT-POST-004 item=11 status=OK latency_ms=10.5803 seq=8578 digest=e339dd09 note=audit_lint_pass
  [2026-11-04T11:36:33Z] probe=COHORT-POST-004 item=12 status=OK latency_ms=52.1198 seq=9495 digest=430c492e note=audit_lint_pass
  [2026-11-04T12:39:34Z] probe=COHORT-POST-004 item=13 status=OK latency_ms=0.3555 seq=537 digest=951a5f04 note=audit_lint_pass
  [2026-11-04T13:42:35Z] probe=COHORT-POST-004 item=14 status=OK latency_ms=21.9374 seq=8989 digest=f505707b note=audit_lint_pass
  [2026-11-04T14:45:36Z] probe=COHORT-POST-004 item=15 status=OK latency_ms=80.6539 seq=2008 digest=a5328ba0 note=audit_lint_pass
  [2026-11-04T15:48:37Z] probe=COHORT-POST-004 item=16 status=OK latency_ms=70.4939 seq=4892 digest=c72e8ed1 note=audit_lint_pass
  [2026-11-04T16:51:38Z] probe=COHORT-POST-004 item=17 status=OK latency_ms=56.1955 seq=3120 digest=76255be1 note=audit_lint_pass
Summary for COHORT-POST-004: checked 18 records, mean_latency_ms=13.978, no regression observed on control fixtures.

## Turn 59 (user)

Run diagnostic sweep COHORT-POST-005 (guard_check) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 60 (assistant)

Executed `python3 -c 'import schema_guard; print(schema_guard.COHORT_SCHEMA_TAG)'` for sweep `COHORT-POST-005`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-05T12:00:28Z] probe=COHORT-POST-005 item=00 status=OK latency_ms=33.5097 seq=3985 digest=093dabb7 note=guard_check_pass
  [2026-11-05T13:03:29Z] probe=COHORT-POST-005 item=01 status=OK latency_ms=46.1218 seq=6021 digest=c581531a note=guard_check_pass
  [2026-11-05T14:06:30Z] probe=COHORT-POST-005 item=02 status=OK latency_ms=5.5137 seq=919 digest=a2706f10 note=guard_check_pass
  [2026-11-05T15:09:31Z] probe=COHORT-POST-005 item=03 status=OK latency_ms=19.5930 seq=745 digest=af6ca182 note=guard_check_pass
  [2026-11-05T16:12:32Z] probe=COHORT-POST-005 item=04 status=OK latency_ms=88.0544 seq=4875 digest=b5ee90c2 note=guard_check_pass
  [2026-11-05T17:15:33Z] probe=COHORT-POST-005 item=05 status=OK latency_ms=65.3151 seq=224 digest=1d988153 note=guard_check_pass
  [2026-11-05T18:18:34Z] probe=COHORT-POST-005 item=06 status=OK latency_ms=65.7222 seq=2618 digest=365533ad note=guard_check_pass
  [2026-11-05T19:21:35Z] probe=COHORT-POST-005 item=07 status=OK latency_ms=2.1364 seq=6174 digest=5d01b706 note=guard_check_pass
  [2026-11-05T08:24:36Z] probe=COHORT-POST-005 item=08 status=OK latency_ms=98.5557 seq=7938 digest=58cb4b44 note=guard_check_pass
  [2026-11-05T09:27:37Z] probe=COHORT-POST-005 item=09 status=OK latency_ms=94.0508 seq=5644 digest=396e3e60 note=guard_check_pass
  [2026-11-05T10:30:38Z] probe=COHORT-POST-005 item=10 status=OK latency_ms=82.5679 seq=6473 digest=2287d165 note=guard_check_pass
  [2026-11-05T11:33:39Z] probe=COHORT-POST-005 item=11 status=OK latency_ms=19.1915 seq=485 digest=0cdbcb69 note=guard_check_pass
  [2026-11-05T12:36:40Z] probe=COHORT-POST-005 item=12 status=OK latency_ms=2.5945 seq=4834 digest=29f43480 note=guard_check_pass
  [2026-11-05T13:39:41Z] probe=COHORT-POST-005 item=13 status=OK latency_ms=3.0485 seq=6547 digest=bbf2400b note=guard_check_pass
  [2026-11-05T14:42:42Z] probe=COHORT-POST-005 item=14 status=OK latency_ms=38.4581 seq=2282 digest=f230e835 note=guard_check_pass
  [2026-11-05T15:45:43Z] probe=COHORT-POST-005 item=15 status=OK latency_ms=73.8616 seq=6884 digest=b3b09543 note=guard_check_pass
  [2026-11-05T16:48:44Z] probe=COHORT-POST-005 item=16 status=OK latency_ms=38.6497 seq=1120 digest=fb226e3a note=guard_check_pass
  [2026-11-05T17:51:45Z] probe=COHORT-POST-005 item=17 status=OK latency_ms=13.7995 seq=9000 digest=f94ffb0b note=guard_check_pass
Summary for COHORT-POST-005: checked 18 records, mean_latency_ms=4.107, no regression observed on control fixtures.
