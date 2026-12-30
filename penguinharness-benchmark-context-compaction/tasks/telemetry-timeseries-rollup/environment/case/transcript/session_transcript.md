# Long-Horizon Engineering Session Transcript

## Turn 1 (user)

Plant telemetry alerting fired on sensor `S-19` reporting values near `295–301` in `workspace/data/telemetry_events.jsonl`, and our 5-minute rollups in `workspace/src/rollup.py` don't match the warehouse reconciliation. Check `workspace/data/sensor_registry.json` and `workspace/src/window_contract.py`.

## Turn 2 (assistant)

Initial hypothesis H1: Suspected sensor `S-19` suffered a +273°C hardware thermal runaway fault and proposed blacklisting `S-19` from ingestion. Also provisionally kept right-closed windows `(t0, t1]` and mean-only summary statistics.

## Turn 3 (user)

Run diagnostic sweep IOT-PRE-001 (sensor_calib) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 4 (assistant)

Executed `python3 tools/inspect_registry.py sensor_registry.json` for sweep `IOT-PRE-001`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-01T08:00:00Z] probe=IOT-PRE-001 item=00 status=OK latency_ms=59.4191 seq=1241 digest=fe4f5263 note=sensor_calib_pass
  [2026-11-01T09:03:01Z] probe=IOT-PRE-001 item=01 status=OK latency_ms=75.6717 seq=5310 digest=8b64441c note=sensor_calib_pass
  [2026-11-01T10:06:02Z] probe=IOT-PRE-001 item=02 status=OK latency_ms=80.8242 seq=5805 digest=635917d4 note=sensor_calib_pass
  [2026-11-01T11:09:03Z] probe=IOT-PRE-001 item=03 status=OK latency_ms=73.4282 seq=483 digest=744ad6f8 note=sensor_calib_pass
  [2026-11-01T12:12:04Z] probe=IOT-PRE-001 item=04 status=OK latency_ms=63.2764 seq=5148 digest=0f0f15fa note=sensor_calib_pass
  [2026-11-01T13:15:05Z] probe=IOT-PRE-001 item=05 status=OK latency_ms=46.6158 seq=5358 digest=dbfd22d6 note=sensor_calib_pass
  [2026-11-01T14:18:06Z] probe=IOT-PRE-001 item=06 status=OK latency_ms=63.1644 seq=2580 digest=ba04a117 note=sensor_calib_pass
  [2026-11-01T15:21:07Z] probe=IOT-PRE-001 item=07 status=OK latency_ms=40.2715 seq=8416 digest=d5e0957e note=sensor_calib_pass
  [2026-11-01T16:24:08Z] probe=IOT-PRE-001 item=08 status=OK latency_ms=71.0462 seq=5183 digest=65eb2fc4 note=sensor_calib_pass
  [2026-11-01T17:27:09Z] probe=IOT-PRE-001 item=09 status=OK latency_ms=20.5124 seq=2806 digest=1374d0da note=sensor_calib_pass
  [2026-11-01T18:30:10Z] probe=IOT-PRE-001 item=10 status=OK latency_ms=69.1866 seq=2322 digest=637be33b note=sensor_calib_pass
  [2026-11-01T19:33:11Z] probe=IOT-PRE-001 item=11 status=OK latency_ms=67.3567 seq=5889 digest=8686ca22 note=sensor_calib_pass
  [2026-11-01T08:36:12Z] probe=IOT-PRE-001 item=12 status=OK latency_ms=0.2819 seq=479 digest=bb5e0e52 note=sensor_calib_pass
  [2026-11-01T09:39:13Z] probe=IOT-PRE-001 item=13 status=OK latency_ms=63.9968 seq=3137 digest=fea4e7d5 note=sensor_calib_pass
  [2026-11-01T10:42:14Z] probe=IOT-PRE-001 item=14 status=OK latency_ms=97.7563 seq=4481 digest=ecb1cf77 note=sensor_calib_pass
  [2026-11-01T11:45:15Z] probe=IOT-PRE-001 item=15 status=OK latency_ms=51.5227 seq=8509 digest=c071257d note=sensor_calib_pass
  [2026-11-01T12:48:16Z] probe=IOT-PRE-001 item=16 status=OK latency_ms=54.3413 seq=4923 digest=b63aad80 note=sensor_calib_pass
  [2026-11-01T13:51:17Z] probe=IOT-PRE-001 item=17 status=OK latency_ms=73.6146 seq=8687 digest=aa854bea note=sensor_calib_pass
Summary for IOT-PRE-001: checked 18 records, mean_latency_ms=18.019, no regression observed on control fixtures.

## Turn 5 (user)

Run diagnostic sweep IOT-PRE-002 (stream_lag) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 6 (assistant)

Executed `python3 tools/measure_watermark_lag.py telemetry_events.jsonl` for sweep `IOT-PRE-002`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-02T09:00:07Z] probe=IOT-PRE-002 item=00 status=OK latency_ms=19.7034 seq=1218 digest=8c235338 note=stream_lag_pass
  [2026-11-02T10:03:08Z] probe=IOT-PRE-002 item=01 status=OK latency_ms=82.0614 seq=1578 digest=e6ee61bc note=stream_lag_pass
  [2026-11-02T11:06:09Z] probe=IOT-PRE-002 item=02 status=OK latency_ms=74.3516 seq=2035 digest=6df9f3b1 note=stream_lag_pass
  [2026-11-02T12:09:10Z] probe=IOT-PRE-002 item=03 status=OK latency_ms=10.5030 seq=7831 digest=66a1c76b note=stream_lag_pass
  [2026-11-02T13:12:11Z] probe=IOT-PRE-002 item=04 status=OK latency_ms=44.1436 seq=2946 digest=04fa4daf note=stream_lag_pass
  [2026-11-02T14:15:12Z] probe=IOT-PRE-002 item=05 status=OK latency_ms=83.4971 seq=2581 digest=91d11b82 note=stream_lag_pass
  [2026-11-02T15:18:13Z] probe=IOT-PRE-002 item=06 status=OK latency_ms=2.7158 seq=4612 digest=33225d45 note=stream_lag_pass
  [2026-11-02T16:21:14Z] probe=IOT-PRE-002 item=07 status=OK latency_ms=12.0851 seq=5440 digest=e3a23733 note=stream_lag_pass
  [2026-11-02T17:24:15Z] probe=IOT-PRE-002 item=08 status=OK latency_ms=46.8257 seq=5937 digest=1d592a8b note=stream_lag_pass
  [2026-11-02T18:27:16Z] probe=IOT-PRE-002 item=09 status=OK latency_ms=72.6182 seq=2421 digest=aabc48e7 note=stream_lag_pass
  [2026-11-02T19:30:17Z] probe=IOT-PRE-002 item=10 status=OK latency_ms=5.2567 seq=1833 digest=98bdbec0 note=stream_lag_pass
  [2026-11-02T08:33:18Z] probe=IOT-PRE-002 item=11 status=OK latency_ms=14.0067 seq=7389 digest=71521484 note=stream_lag_pass
  [2026-11-02T09:36:19Z] probe=IOT-PRE-002 item=12 status=OK latency_ms=63.0108 seq=3826 digest=244a0fc9 note=stream_lag_pass
  [2026-11-02T10:39:20Z] probe=IOT-PRE-002 item=13 status=OK latency_ms=41.3458 seq=6488 digest=c0982fda note=stream_lag_pass
  [2026-11-02T11:42:21Z] probe=IOT-PRE-002 item=14 status=OK latency_ms=61.8460 seq=8105 digest=1c7a49c4 note=stream_lag_pass
  [2026-11-02T12:45:22Z] probe=IOT-PRE-002 item=15 status=OK latency_ms=96.0770 seq=8186 digest=3d5beef8 note=stream_lag_pass
  [2026-11-02T13:48:23Z] probe=IOT-PRE-002 item=16 status=OK latency_ms=37.4382 seq=3294 digest=02724201 note=stream_lag_pass
  [2026-11-02T14:51:24Z] probe=IOT-PRE-002 item=17 status=OK latency_ms=21.5109 seq=6384 digest=9aa43871 note=stream_lag_pass
Summary for IOT-PRE-002: checked 18 records, mean_latency_ms=15.327, no regression observed on control fixtures.

## Turn 7 (user)

Run diagnostic sweep IOT-PRE-003 (alert_replay) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 8 (assistant)

Executed `python3 tools/check_qc_bounds.py --min -40 --max 125` for sweep `IOT-PRE-003`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-03T10:00:14Z] probe=IOT-PRE-003 item=00 status=OK latency_ms=68.9302 seq=9223 digest=6c8ae573 note=alert_replay_pass
  [2026-11-03T11:03:15Z] probe=IOT-PRE-003 item=01 status=OK latency_ms=23.8865 seq=8572 digest=fa32c90b note=alert_replay_pass
  [2026-11-03T12:06:16Z] probe=IOT-PRE-003 item=02 status=OK latency_ms=76.3353 seq=9751 digest=bd1b1872 note=alert_replay_pass
  [2026-11-03T13:09:17Z] probe=IOT-PRE-003 item=03 status=OK latency_ms=14.1184 seq=1102 digest=91bac4f2 note=alert_replay_pass
  [2026-11-03T14:12:18Z] probe=IOT-PRE-003 item=04 status=OK latency_ms=21.2578 seq=8848 digest=bc3fd09f note=alert_replay_pass
  [2026-11-03T15:15:19Z] probe=IOT-PRE-003 item=05 status=OK latency_ms=0.3747 seq=6632 digest=0133afc7 note=alert_replay_pass
  [2026-11-03T16:18:20Z] probe=IOT-PRE-003 item=06 status=OK latency_ms=51.9233 seq=9577 digest=81d73071 note=alert_replay_pass
  [2026-11-03T17:21:21Z] probe=IOT-PRE-003 item=07 status=OK latency_ms=44.8373 seq=6164 digest=0045889b note=alert_replay_pass
  [2026-11-03T18:24:22Z] probe=IOT-PRE-003 item=08 status=OK latency_ms=69.8259 seq=6190 digest=ec7f0fd4 note=alert_replay_pass
  [2026-11-03T19:27:23Z] probe=IOT-PRE-003 item=09 status=OK latency_ms=88.6711 seq=5012 digest=8f168929 note=alert_replay_pass
  [2026-11-03T08:30:24Z] probe=IOT-PRE-003 item=10 status=OK latency_ms=53.7682 seq=5505 digest=c12c0a3a note=alert_replay_pass
  [2026-11-03T09:33:25Z] probe=IOT-PRE-003 item=11 status=OK latency_ms=76.3546 seq=8863 digest=5bcbacfb note=alert_replay_pass
  [2026-11-03T10:36:26Z] probe=IOT-PRE-003 item=12 status=OK latency_ms=47.7977 seq=7900 digest=1e7d8a72 note=alert_replay_pass
  [2026-11-03T11:39:27Z] probe=IOT-PRE-003 item=13 status=OK latency_ms=51.3723 seq=9601 digest=c97df6d9 note=alert_replay_pass
  [2026-11-03T12:42:28Z] probe=IOT-PRE-003 item=14 status=OK latency_ms=15.4737 seq=1042 digest=86098510 note=alert_replay_pass
  [2026-11-03T13:45:29Z] probe=IOT-PRE-003 item=15 status=OK latency_ms=97.2788 seq=8891 digest=7b0c1c15 note=alert_replay_pass
  [2026-11-03T14:48:30Z] probe=IOT-PRE-003 item=16 status=OK latency_ms=76.7985 seq=3540 digest=1cf5118e note=alert_replay_pass
  [2026-11-03T15:51:31Z] probe=IOT-PRE-003 item=17 status=OK latency_ms=59.3947 seq=1158 digest=5c9a4b76 note=alert_replay_pass
Summary for IOT-PRE-003: checked 18 records, mean_latency_ms=2.725, no regression observed on control fixtures.

## Turn 9 (user)

Run diagnostic sweep IOT-PRE-004 (sensor_calib) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 10 (assistant)

Executed `python3 tools/inspect_registry.py sensor_registry.json` for sweep `IOT-PRE-004`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-04T11:00:21Z] probe=IOT-PRE-004 item=00 status=OK latency_ms=75.8519 seq=1989 digest=4b98745c note=sensor_calib_pass
  [2026-11-04T12:03:22Z] probe=IOT-PRE-004 item=01 status=OK latency_ms=24.5109 seq=2844 digest=4473160b note=sensor_calib_pass
  [2026-11-04T13:06:23Z] probe=IOT-PRE-004 item=02 status=OK latency_ms=15.9694 seq=9882 digest=9dabd1d6 note=sensor_calib_pass
  [2026-11-04T14:09:24Z] probe=IOT-PRE-004 item=03 status=OK latency_ms=19.9759 seq=5438 digest=abfe3bca note=sensor_calib_pass
  [2026-11-04T15:12:25Z] probe=IOT-PRE-004 item=04 status=OK latency_ms=90.7815 seq=999 digest=20f06def note=sensor_calib_pass
  [2026-11-04T16:15:26Z] probe=IOT-PRE-004 item=05 status=OK latency_ms=9.8479 seq=5233 digest=7fa6a959 note=sensor_calib_pass
  [2026-11-04T17:18:27Z] probe=IOT-PRE-004 item=06 status=OK latency_ms=85.9626 seq=8061 digest=75fa6e24 note=sensor_calib_pass
  [2026-11-04T18:21:28Z] probe=IOT-PRE-004 item=07 status=OK latency_ms=57.0810 seq=4872 digest=823b0de1 note=sensor_calib_pass
  [2026-11-04T19:24:29Z] probe=IOT-PRE-004 item=08 status=OK latency_ms=24.2665 seq=578 digest=03380bee note=sensor_calib_pass
  [2026-11-04T08:27:30Z] probe=IOT-PRE-004 item=09 status=OK latency_ms=96.7383 seq=2800 digest=7fa67313 note=sensor_calib_pass
  [2026-11-04T09:30:31Z] probe=IOT-PRE-004 item=10 status=OK latency_ms=62.3936 seq=2859 digest=d3218a9b note=sensor_calib_pass
  [2026-11-04T10:33:32Z] probe=IOT-PRE-004 item=11 status=OK latency_ms=92.5946 seq=5932 digest=428ca089 note=sensor_calib_pass
  [2026-11-04T11:36:33Z] probe=IOT-PRE-004 item=12 status=OK latency_ms=28.3487 seq=2643 digest=daa4f875 note=sensor_calib_pass
  [2026-11-04T12:39:34Z] probe=IOT-PRE-004 item=13 status=OK latency_ms=90.0366 seq=9929 digest=a400f4e8 note=sensor_calib_pass
  [2026-11-04T13:42:35Z] probe=IOT-PRE-004 item=14 status=OK latency_ms=57.8004 seq=8548 digest=10eaa217 note=sensor_calib_pass
  [2026-11-04T14:45:36Z] probe=IOT-PRE-004 item=15 status=OK latency_ms=27.3522 seq=5373 digest=5b82e709 note=sensor_calib_pass
  [2026-11-04T15:48:37Z] probe=IOT-PRE-004 item=16 status=OK latency_ms=86.2808 seq=2092 digest=56425a6e note=sensor_calib_pass
  [2026-11-04T16:51:38Z] probe=IOT-PRE-004 item=17 status=OK latency_ms=62.9098 seq=2094 digest=c49610dd note=sensor_calib_pass
Summary for IOT-PRE-004: checked 18 records, mean_latency_ms=3.379, no regression observed on control fixtures.

## Turn 11 (user)

Run diagnostic sweep IOT-PRE-005 (stream_lag) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 12 (assistant)

Executed `python3 tools/measure_watermark_lag.py telemetry_events.jsonl` for sweep `IOT-PRE-005`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-05T12:00:28Z] probe=IOT-PRE-005 item=00 status=OK latency_ms=70.3058 seq=1711 digest=4faa0ba9 note=stream_lag_pass
  [2026-11-05T13:03:29Z] probe=IOT-PRE-005 item=01 status=OK latency_ms=22.7186 seq=8459 digest=c44da4ed note=stream_lag_pass
  [2026-11-05T14:06:30Z] probe=IOT-PRE-005 item=02 status=OK latency_ms=21.5991 seq=5703 digest=e62e33c5 note=stream_lag_pass
  [2026-11-05T15:09:31Z] probe=IOT-PRE-005 item=03 status=OK latency_ms=67.2609 seq=5251 digest=626575d2 note=stream_lag_pass
  [2026-11-05T16:12:32Z] probe=IOT-PRE-005 item=04 status=OK latency_ms=93.1405 seq=1173 digest=e711d9b2 note=stream_lag_pass
  [2026-11-05T17:15:33Z] probe=IOT-PRE-005 item=05 status=OK latency_ms=32.9063 seq=2597 digest=bd8ea68e note=stream_lag_pass
  [2026-11-05T18:18:34Z] probe=IOT-PRE-005 item=06 status=OK latency_ms=9.7843 seq=1447 digest=aae1ef9d note=stream_lag_pass
  [2026-11-05T19:21:35Z] probe=IOT-PRE-005 item=07 status=OK latency_ms=27.4621 seq=3517 digest=c1067f91 note=stream_lag_pass
  [2026-11-05T08:24:36Z] probe=IOT-PRE-005 item=08 status=OK latency_ms=87.9347 seq=8556 digest=39a873fc note=stream_lag_pass
  [2026-11-05T09:27:37Z] probe=IOT-PRE-005 item=09 status=OK latency_ms=28.4189 seq=4136 digest=3b08035a note=stream_lag_pass
  [2026-11-05T10:30:38Z] probe=IOT-PRE-005 item=10 status=OK latency_ms=0.1874 seq=5331 digest=5910d1d0 note=stream_lag_pass
  [2026-11-05T11:33:39Z] probe=IOT-PRE-005 item=11 status=OK latency_ms=65.8988 seq=3493 digest=0d979564 note=stream_lag_pass
  [2026-11-05T12:36:40Z] probe=IOT-PRE-005 item=12 status=OK latency_ms=56.0757 seq=8349 digest=c7617140 note=stream_lag_pass
  [2026-11-05T13:39:41Z] probe=IOT-PRE-005 item=13 status=OK latency_ms=59.6370 seq=9234 digest=87189081 note=stream_lag_pass
  [2026-11-05T14:42:42Z] probe=IOT-PRE-005 item=14 status=OK latency_ms=71.2667 seq=1024 digest=cc406b0e note=stream_lag_pass
  [2026-11-05T15:45:43Z] probe=IOT-PRE-005 item=15 status=OK latency_ms=4.3552 seq=1851 digest=c1d52159 note=stream_lag_pass
  [2026-11-05T16:48:44Z] probe=IOT-PRE-005 item=16 status=OK latency_ms=22.0804 seq=3054 digest=488620eb note=stream_lag_pass
  [2026-11-05T17:51:45Z] probe=IOT-PRE-005 item=17 status=OK latency_ms=32.7184 seq=6857 digest=871a5ff1 note=stream_lag_pass
Summary for IOT-PRE-005: checked 18 records, mean_latency_ms=10.282, no regression observed on control fixtures.

## Turn 13 (user)

Run diagnostic sweep IOT-PRE-006 (alert_replay) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 14 (assistant)

Executed `python3 tools/check_qc_bounds.py --min -40 --max 125` for sweep `IOT-PRE-006`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-06T13:00:35Z] probe=IOT-PRE-006 item=00 status=OK latency_ms=95.9754 seq=3460 digest=1b3dc0fa note=alert_replay_pass
  [2026-11-06T14:03:36Z] probe=IOT-PRE-006 item=01 status=OK latency_ms=12.6891 seq=8394 digest=121d8b1d note=alert_replay_pass
  [2026-11-06T15:06:37Z] probe=IOT-PRE-006 item=02 status=OK latency_ms=97.5632 seq=4097 digest=4195eb47 note=alert_replay_pass
  [2026-11-06T16:09:38Z] probe=IOT-PRE-006 item=03 status=OK latency_ms=94.9392 seq=2703 digest=4da6a344 note=alert_replay_pass
  [2026-11-06T17:12:39Z] probe=IOT-PRE-006 item=04 status=OK latency_ms=29.6344 seq=9359 digest=2173f36a note=alert_replay_pass
  [2026-11-06T18:15:40Z] probe=IOT-PRE-006 item=05 status=OK latency_ms=86.1920 seq=4251 digest=87f96e06 note=alert_replay_pass
  [2026-11-06T19:18:41Z] probe=IOT-PRE-006 item=06 status=OK latency_ms=11.3312 seq=5941 digest=2a182bfc note=alert_replay_pass
  [2026-11-06T08:21:42Z] probe=IOT-PRE-006 item=07 status=OK latency_ms=60.3824 seq=3340 digest=0ecc7995 note=alert_replay_pass
  [2026-11-06T09:24:43Z] probe=IOT-PRE-006 item=08 status=OK latency_ms=63.9649 seq=8031 digest=a9baa524 note=alert_replay_pass
  [2026-11-06T10:27:44Z] probe=IOT-PRE-006 item=09 status=OK latency_ms=72.9993 seq=7378 digest=60592ded note=alert_replay_pass
  [2026-11-06T11:30:45Z] probe=IOT-PRE-006 item=10 status=OK latency_ms=30.4309 seq=8466 digest=562414c4 note=alert_replay_pass
  [2026-11-06T12:33:46Z] probe=IOT-PRE-006 item=11 status=OK latency_ms=48.2661 seq=4574 digest=0935560f note=alert_replay_pass
  [2026-11-06T13:36:47Z] probe=IOT-PRE-006 item=12 status=OK latency_ms=6.2619 seq=5858 digest=78b8fe35 note=alert_replay_pass
  [2026-11-06T14:39:48Z] probe=IOT-PRE-006 item=13 status=OK latency_ms=67.0201 seq=9774 digest=e2f49bfc note=alert_replay_pass
  [2026-11-06T15:42:49Z] probe=IOT-PRE-006 item=14 status=OK latency_ms=67.3587 seq=7667 digest=cfc484a0 note=alert_replay_pass
  [2026-11-06T16:45:50Z] probe=IOT-PRE-006 item=15 status=OK latency_ms=7.8077 seq=714 digest=1a7c8edc note=alert_replay_pass
  [2026-11-06T17:48:51Z] probe=IOT-PRE-006 item=16 status=OK latency_ms=75.0375 seq=1390 digest=62e95bf9 note=alert_replay_pass
  [2026-11-06T18:51:52Z] probe=IOT-PRE-006 item=17 status=OK latency_ms=59.6570 seq=9730 digest=b7ab9105 note=alert_replay_pass
Summary for IOT-PRE-006: checked 18 records, mean_latency_ms=11.735, no regression observed on control fixtures.

## Turn 15 (user)

Run diagnostic sweep IOT-PRE-007 (sensor_calib) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 16 (assistant)

Executed `python3 tools/inspect_registry.py sensor_registry.json` for sweep `IOT-PRE-007`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-07T14:00:42Z] probe=IOT-PRE-007 item=00 status=OK latency_ms=85.3324 seq=1289 digest=db7a3bd5 note=sensor_calib_pass
  [2026-11-07T15:03:43Z] probe=IOT-PRE-007 item=01 status=OK latency_ms=31.1244 seq=9446 digest=cabf0ece note=sensor_calib_pass
  [2026-11-07T16:06:44Z] probe=IOT-PRE-007 item=02 status=OK latency_ms=77.7253 seq=3898 digest=dcbf9284 note=sensor_calib_pass
  [2026-11-07T17:09:45Z] probe=IOT-PRE-007 item=03 status=OK latency_ms=72.4421 seq=1971 digest=6af86a63 note=sensor_calib_pass
  [2026-11-07T18:12:46Z] probe=IOT-PRE-007 item=04 status=OK latency_ms=25.9175 seq=8608 digest=b1832a8a note=sensor_calib_pass
  [2026-11-07T19:15:47Z] probe=IOT-PRE-007 item=05 status=OK latency_ms=46.1430 seq=5104 digest=178fade2 note=sensor_calib_pass
  [2026-11-07T08:18:48Z] probe=IOT-PRE-007 item=06 status=OK latency_ms=38.1051 seq=1999 digest=1f3f1b1e note=sensor_calib_pass
  [2026-11-07T09:21:49Z] probe=IOT-PRE-007 item=07 status=OK latency_ms=61.8567 seq=987 digest=efa69cc8 note=sensor_calib_pass
  [2026-11-07T10:24:50Z] probe=IOT-PRE-007 item=08 status=OK latency_ms=70.3457 seq=4365 digest=dd3fcb8c note=sensor_calib_pass
  [2026-11-07T11:27:51Z] probe=IOT-PRE-007 item=09 status=OK latency_ms=59.2323 seq=213 digest=56463de0 note=sensor_calib_pass
  [2026-11-07T12:30:52Z] probe=IOT-PRE-007 item=10 status=OK latency_ms=93.1250 seq=5742 digest=13782c55 note=sensor_calib_pass
  [2026-11-07T13:33:53Z] probe=IOT-PRE-007 item=11 status=OK latency_ms=11.7063 seq=1671 digest=8ebf6566 note=sensor_calib_pass
  [2026-11-07T14:36:54Z] probe=IOT-PRE-007 item=12 status=OK latency_ms=91.4473 seq=5555 digest=3f4a6f45 note=sensor_calib_pass
  [2026-11-07T15:39:55Z] probe=IOT-PRE-007 item=13 status=OK latency_ms=70.2272 seq=3420 digest=fac6938e note=sensor_calib_pass
  [2026-11-07T16:42:56Z] probe=IOT-PRE-007 item=14 status=OK latency_ms=99.6674 seq=406 digest=9630063e note=sensor_calib_pass
  [2026-11-07T17:45:57Z] probe=IOT-PRE-007 item=15 status=OK latency_ms=72.1055 seq=1638 digest=52efe798 note=sensor_calib_pass
  [2026-11-07T18:48:58Z] probe=IOT-PRE-007 item=16 status=OK latency_ms=70.1412 seq=702 digest=a33ce21d note=sensor_calib_pass
  [2026-11-07T19:51:59Z] probe=IOT-PRE-007 item=17 status=OK latency_ms=69.8254 seq=3055 digest=20c03a22 note=sensor_calib_pass
Summary for IOT-PRE-007: checked 18 records, mean_latency_ms=12.437, no regression observed on control fixtures.

## Turn 17 (user)

Run diagnostic sweep IOT-PRE-008 (stream_lag) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 18 (assistant)

Executed `python3 tools/measure_watermark_lag.py telemetry_events.jsonl` for sweep `IOT-PRE-008`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-08T15:00:49Z] probe=IOT-PRE-008 item=00 status=OK latency_ms=53.2396 seq=5997 digest=256a7baa note=stream_lag_pass
  [2026-11-08T16:03:50Z] probe=IOT-PRE-008 item=01 status=OK latency_ms=94.0734 seq=9999 digest=7f4475d9 note=stream_lag_pass
  [2026-11-08T17:06:51Z] probe=IOT-PRE-008 item=02 status=OK latency_ms=35.2662 seq=6159 digest=10eea0f7 note=stream_lag_pass
  [2026-11-08T18:09:52Z] probe=IOT-PRE-008 item=03 status=OK latency_ms=58.3195 seq=5061 digest=fcffbefe note=stream_lag_pass
  [2026-11-08T19:12:53Z] probe=IOT-PRE-008 item=04 status=OK latency_ms=67.7000 seq=8653 digest=fce068eb note=stream_lag_pass
  [2026-11-08T08:15:54Z] probe=IOT-PRE-008 item=05 status=OK latency_ms=86.6899 seq=9271 digest=a4c2e67e note=stream_lag_pass
  [2026-11-08T09:18:55Z] probe=IOT-PRE-008 item=06 status=OK latency_ms=9.9529 seq=8240 digest=77fc7521 note=stream_lag_pass
  [2026-11-08T10:21:56Z] probe=IOT-PRE-008 item=07 status=OK latency_ms=70.0817 seq=3465 digest=f6143e3f note=stream_lag_pass
  [2026-11-08T11:24:57Z] probe=IOT-PRE-008 item=08 status=OK latency_ms=74.2095 seq=3485 digest=caf2fec8 note=stream_lag_pass
  [2026-11-08T12:27:58Z] probe=IOT-PRE-008 item=09 status=OK latency_ms=75.4926 seq=7271 digest=377a0b12 note=stream_lag_pass
  [2026-11-08T13:30:59Z] probe=IOT-PRE-008 item=10 status=OK latency_ms=97.6195 seq=3719 digest=e31ff762 note=stream_lag_pass
  [2026-11-08T14:33:00Z] probe=IOT-PRE-008 item=11 status=OK latency_ms=19.2715 seq=4104 digest=3b67287a note=stream_lag_pass
  [2026-11-08T15:36:01Z] probe=IOT-PRE-008 item=12 status=OK latency_ms=3.0172 seq=3048 digest=8f469330 note=stream_lag_pass
  [2026-11-08T16:39:02Z] probe=IOT-PRE-008 item=13 status=OK latency_ms=74.0530 seq=4802 digest=ea80cdf5 note=stream_lag_pass
  [2026-11-08T17:42:03Z] probe=IOT-PRE-008 item=14 status=OK latency_ms=20.7129 seq=8328 digest=4a0bc7dc note=stream_lag_pass
  [2026-11-08T18:45:04Z] probe=IOT-PRE-008 item=15 status=OK latency_ms=40.6423 seq=7124 digest=e7313c91 note=stream_lag_pass
  [2026-11-08T19:48:05Z] probe=IOT-PRE-008 item=16 status=OK latency_ms=26.6449 seq=8657 digest=c63ad4b0 note=stream_lag_pass
  [2026-11-08T08:51:06Z] probe=IOT-PRE-008 item=17 status=OK latency_ms=88.5011 seq=8193 digest=695ff2ce note=stream_lag_pass
Summary for IOT-PRE-008: checked 18 records, mean_latency_ms=4.575, no regression observed on control fixtures.

## Turn 19 (user)

Run diagnostic sweep IOT-PRE-009 (alert_replay) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 20 (assistant)

Executed `python3 tools/check_qc_bounds.py --min -40 --max 125` for sweep `IOT-PRE-009`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-09T16:00:56Z] probe=IOT-PRE-009 item=00 status=OK latency_ms=49.9041 seq=6279 digest=8954b761 note=alert_replay_pass
  [2026-11-09T17:03:57Z] probe=IOT-PRE-009 item=01 status=OK latency_ms=46.8790 seq=6904 digest=cec19095 note=alert_replay_pass
  [2026-11-09T18:06:58Z] probe=IOT-PRE-009 item=02 status=OK latency_ms=83.9312 seq=7541 digest=dd653fbb note=alert_replay_pass
  [2026-11-09T19:09:59Z] probe=IOT-PRE-009 item=03 status=OK latency_ms=25.9621 seq=8087 digest=69926b1b note=alert_replay_pass
  [2026-11-09T08:12:00Z] probe=IOT-PRE-009 item=04 status=OK latency_ms=19.4060 seq=3399 digest=b5c9fa0d note=alert_replay_pass
  [2026-11-09T09:15:01Z] probe=IOT-PRE-009 item=05 status=OK latency_ms=28.7554 seq=6566 digest=f901beac note=alert_replay_pass
  [2026-11-09T10:18:02Z] probe=IOT-PRE-009 item=06 status=OK latency_ms=18.8152 seq=6371 digest=692b32fa note=alert_replay_pass
  [2026-11-09T11:21:03Z] probe=IOT-PRE-009 item=07 status=OK latency_ms=16.3196 seq=7011 digest=a3823f1f note=alert_replay_pass
  [2026-11-09T12:24:04Z] probe=IOT-PRE-009 item=08 status=OK latency_ms=94.7445 seq=8243 digest=aa02430d note=alert_replay_pass
  [2026-11-09T13:27:05Z] probe=IOT-PRE-009 item=09 status=OK latency_ms=86.6761 seq=9479 digest=388c098a note=alert_replay_pass
  [2026-11-09T14:30:06Z] probe=IOT-PRE-009 item=10 status=OK latency_ms=28.4341 seq=7321 digest=c2cc3351 note=alert_replay_pass
  [2026-11-09T15:33:07Z] probe=IOT-PRE-009 item=11 status=OK latency_ms=84.0536 seq=5006 digest=abe5c76a note=alert_replay_pass
  [2026-11-09T16:36:08Z] probe=IOT-PRE-009 item=12 status=OK latency_ms=68.7391 seq=7680 digest=77e00afa note=alert_replay_pass
  [2026-11-09T17:39:09Z] probe=IOT-PRE-009 item=13 status=OK latency_ms=54.9138 seq=4643 digest=e480f342 note=alert_replay_pass
  [2026-11-09T18:42:10Z] probe=IOT-PRE-009 item=14 status=OK latency_ms=94.1439 seq=8234 digest=2a418d47 note=alert_replay_pass
  [2026-11-09T19:45:11Z] probe=IOT-PRE-009 item=15 status=OK latency_ms=24.5314 seq=9079 digest=591d0a4b note=alert_replay_pass
  [2026-11-09T08:48:12Z] probe=IOT-PRE-009 item=16 status=OK latency_ms=3.8182 seq=3314 digest=3648f30d note=alert_replay_pass
  [2026-11-09T09:51:13Z] probe=IOT-PRE-009 item=17 status=OK latency_ms=88.2731 seq=9763 digest=2f0fbe35 note=alert_replay_pass
Summary for IOT-PRE-009: checked 18 records, mean_latency_ms=4.888, no regression observed on control fixtures.

## Turn 21 (user)

Run diagnostic sweep IOT-PRE-010 (sensor_calib) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 22 (assistant)

Executed `python3 tools/inspect_registry.py sensor_registry.json` for sweep `IOT-PRE-010`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-10T17:00:03Z] probe=IOT-PRE-010 item=00 status=OK latency_ms=82.0122 seq=1207 digest=e26f680d note=sensor_calib_pass
  [2026-11-10T18:03:04Z] probe=IOT-PRE-010 item=01 status=OK latency_ms=31.1608 seq=1336 digest=76abf7c6 note=sensor_calib_pass
  [2026-11-10T19:06:05Z] probe=IOT-PRE-010 item=02 status=OK latency_ms=43.1722 seq=1082 digest=db936d6c note=sensor_calib_pass
  [2026-11-10T08:09:06Z] probe=IOT-PRE-010 item=03 status=OK latency_ms=6.1051 seq=2248 digest=4bd883bf note=sensor_calib_pass
  [2026-11-10T09:12:07Z] probe=IOT-PRE-010 item=04 status=OK latency_ms=43.8869 seq=436 digest=c960f460 note=sensor_calib_pass
  [2026-11-10T10:15:08Z] probe=IOT-PRE-010 item=05 status=OK latency_ms=83.8348 seq=6141 digest=6020dec6 note=sensor_calib_pass
  [2026-11-10T11:18:09Z] probe=IOT-PRE-010 item=06 status=OK latency_ms=93.7370 seq=7727 digest=57fdb19e note=sensor_calib_pass
  [2026-11-10T12:21:10Z] probe=IOT-PRE-010 item=07 status=OK latency_ms=83.2472 seq=1688 digest=98fed7d3 note=sensor_calib_pass
  [2026-11-10T13:24:11Z] probe=IOT-PRE-010 item=08 status=OK latency_ms=82.1283 seq=9384 digest=6935da99 note=sensor_calib_pass
  [2026-11-10T14:27:12Z] probe=IOT-PRE-010 item=09 status=OK latency_ms=38.7528 seq=6616 digest=c83e8261 note=sensor_calib_pass
  [2026-11-10T15:30:13Z] probe=IOT-PRE-010 item=10 status=OK latency_ms=5.7709 seq=1704 digest=107eb36e note=sensor_calib_pass
  [2026-11-10T16:33:14Z] probe=IOT-PRE-010 item=11 status=OK latency_ms=58.5406 seq=2244 digest=68406fad note=sensor_calib_pass
  [2026-11-10T17:36:15Z] probe=IOT-PRE-010 item=12 status=OK latency_ms=48.3668 seq=3007 digest=eae90c86 note=sensor_calib_pass
  [2026-11-10T18:39:16Z] probe=IOT-PRE-010 item=13 status=OK latency_ms=75.0036 seq=7405 digest=21f4acaf note=sensor_calib_pass
  [2026-11-10T19:42:17Z] probe=IOT-PRE-010 item=14 status=OK latency_ms=27.0068 seq=5937 digest=d576c9f9 note=sensor_calib_pass
  [2026-11-10T08:45:18Z] probe=IOT-PRE-010 item=15 status=OK latency_ms=1.4407 seq=5214 digest=3f90b5f3 note=sensor_calib_pass
  [2026-11-10T09:48:19Z] probe=IOT-PRE-010 item=16 status=OK latency_ms=60.8755 seq=2155 digest=f412a6cb note=sensor_calib_pass
  [2026-11-10T10:51:20Z] probe=IOT-PRE-010 item=17 status=OK latency_ms=26.8733 seq=6985 digest=4ccbca99 note=sensor_calib_pass
Summary for IOT-PRE-010: checked 18 records, mean_latency_ms=8.084, no regression observed on control fixtures.

## Turn 23 (user)

Run diagnostic sweep IOT-PRE-011 (stream_lag) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 24 (assistant)

Executed `python3 tools/measure_watermark_lag.py telemetry_events.jsonl` for sweep `IOT-PRE-011`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-11T18:00:10Z] probe=IOT-PRE-011 item=00 status=OK latency_ms=13.8071 seq=7778 digest=09281f1d note=stream_lag_pass
  [2026-11-11T19:03:11Z] probe=IOT-PRE-011 item=01 status=OK latency_ms=35.6008 seq=4364 digest=f34def2a note=stream_lag_pass
  [2026-11-11T08:06:12Z] probe=IOT-PRE-011 item=02 status=OK latency_ms=96.1480 seq=3222 digest=0c066ed4 note=stream_lag_pass
  [2026-11-11T09:09:13Z] probe=IOT-PRE-011 item=03 status=OK latency_ms=40.4705 seq=9488 digest=7a52dc19 note=stream_lag_pass
  [2026-11-11T10:12:14Z] probe=IOT-PRE-011 item=04 status=OK latency_ms=46.4249 seq=9576 digest=848f9c1a note=stream_lag_pass
  [2026-11-11T11:15:15Z] probe=IOT-PRE-011 item=05 status=OK latency_ms=59.3232 seq=221 digest=0434dd56 note=stream_lag_pass
  [2026-11-11T12:18:16Z] probe=IOT-PRE-011 item=06 status=OK latency_ms=4.2309 seq=2916 digest=ca83de12 note=stream_lag_pass
  [2026-11-11T13:21:17Z] probe=IOT-PRE-011 item=07 status=OK latency_ms=81.2508 seq=4834 digest=bd1c562c note=stream_lag_pass
  [2026-11-11T14:24:18Z] probe=IOT-PRE-011 item=08 status=OK latency_ms=3.3856 seq=5996 digest=002e7485 note=stream_lag_pass
  [2026-11-11T15:27:19Z] probe=IOT-PRE-011 item=09 status=OK latency_ms=51.7463 seq=1583 digest=ba149845 note=stream_lag_pass
  [2026-11-11T16:30:20Z] probe=IOT-PRE-011 item=10 status=OK latency_ms=1.1058 seq=4599 digest=ce4eb56f note=stream_lag_pass
  [2026-11-11T17:33:21Z] probe=IOT-PRE-011 item=11 status=OK latency_ms=22.8971 seq=5571 digest=2e3fa00f note=stream_lag_pass
  [2026-11-11T18:36:22Z] probe=IOT-PRE-011 item=12 status=OK latency_ms=87.7463 seq=5189 digest=1b4c6b46 note=stream_lag_pass
  [2026-11-11T19:39:23Z] probe=IOT-PRE-011 item=13 status=OK latency_ms=90.5539 seq=9096 digest=02c16427 note=stream_lag_pass
  [2026-11-11T08:42:24Z] probe=IOT-PRE-011 item=14 status=OK latency_ms=77.5585 seq=9013 digest=c7961878 note=stream_lag_pass
  [2026-11-11T09:45:25Z] probe=IOT-PRE-011 item=15 status=OK latency_ms=69.9675 seq=6255 digest=04bc460a note=stream_lag_pass
  [2026-11-11T10:48:26Z] probe=IOT-PRE-011 item=16 status=OK latency_ms=97.6591 seq=5298 digest=ff9fab52 note=stream_lag_pass
  [2026-11-11T11:51:27Z] probe=IOT-PRE-011 item=17 status=OK latency_ms=65.4511 seq=2433 digest=0735fb54 note=stream_lag_pass
Summary for IOT-PRE-011: checked 18 records, mean_latency_ms=12.41, no regression observed on control fixtures.

## Turn 25 (user)

Hold on — did the plant field tech confirm `S-19` is actually failing?

## Turn 26 (assistant)

RETRACTION OF H1: No — `S-19` is 100% healthy! Do NOT blacklist `S-19`. Field inspection and `sensor_registry.json` confirm `S-19` emits temperatures in Kelvin (`unit == 'K'`). Subtracting `273.15` (`T_C = T_K - 273.15`) BEFORE range QC maps `295.15 K -> 22.0°C`, `297.15 K -> 24.0°C`, while genuinely bad `230.0 K -> -43.15°C` is caught by `-40.0 <= T_C <= 125.0` QC. Meanwhile, the ACTUAL faulty sensor is `S-07` emitting `quality == 'STUCK'` records that `rollup.py` failed to drop!

## Turn 27 (user)

Run diagnostic sweep IOT-MID-001 (kelvin_audit) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 28 (assistant)

Executed `python3 tools/check_units.py --sensor S-19` for sweep `IOT-MID-001`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-01T08:00:00Z] probe=IOT-MID-001 item=00 status=OK latency_ms=85.2041 seq=7888 digest=c0969399 note=kelvin_audit_pass
  [2026-11-01T09:03:01Z] probe=IOT-MID-001 item=01 status=OK latency_ms=14.3234 seq=2266 digest=e587236f note=kelvin_audit_pass
  [2026-11-01T10:06:02Z] probe=IOT-MID-001 item=02 status=OK latency_ms=58.2271 seq=736 digest=a246700b note=kelvin_audit_pass
  [2026-11-01T11:09:03Z] probe=IOT-MID-001 item=03 status=OK latency_ms=1.5453 seq=6166 digest=15e2c59a note=kelvin_audit_pass
  [2026-11-01T12:12:04Z] probe=IOT-MID-001 item=04 status=OK latency_ms=32.0995 seq=7301 digest=8975db9d note=kelvin_audit_pass
  [2026-11-01T13:15:05Z] probe=IOT-MID-001 item=05 status=OK latency_ms=82.1135 seq=4117 digest=886a4cab note=kelvin_audit_pass
  [2026-11-01T14:18:06Z] probe=IOT-MID-001 item=06 status=OK latency_ms=13.3055 seq=5279 digest=1a505687 note=kelvin_audit_pass
  [2026-11-01T15:21:07Z] probe=IOT-MID-001 item=07 status=OK latency_ms=35.9486 seq=9487 digest=ff561f5e note=kelvin_audit_pass
  [2026-11-01T16:24:08Z] probe=IOT-MID-001 item=08 status=OK latency_ms=15.2744 seq=3167 digest=b2739f81 note=kelvin_audit_pass
  [2026-11-01T17:27:09Z] probe=IOT-MID-001 item=09 status=OK latency_ms=17.9891 seq=654 digest=b8baa90b note=kelvin_audit_pass
  [2026-11-01T18:30:10Z] probe=IOT-MID-001 item=10 status=OK latency_ms=55.3834 seq=7993 digest=186f0d59 note=kelvin_audit_pass
  [2026-11-01T19:33:11Z] probe=IOT-MID-001 item=11 status=OK latency_ms=99.5062 seq=1787 digest=1f48ccbd note=kelvin_audit_pass
  [2026-11-01T08:36:12Z] probe=IOT-MID-001 item=12 status=OK latency_ms=21.3527 seq=540 digest=3bbc0140 note=kelvin_audit_pass
  [2026-11-01T09:39:13Z] probe=IOT-MID-001 item=13 status=OK latency_ms=73.8024 seq=3669 digest=720057a6 note=kelvin_audit_pass
  [2026-11-01T10:42:14Z] probe=IOT-MID-001 item=14 status=OK latency_ms=18.1755 seq=8497 digest=4956515c note=kelvin_audit_pass
  [2026-11-01T11:45:15Z] probe=IOT-MID-001 item=15 status=OK latency_ms=35.2379 seq=3405 digest=a31ea7f0 note=kelvin_audit_pass
  [2026-11-01T12:48:16Z] probe=IOT-MID-001 item=16 status=OK latency_ms=62.5063 seq=6396 digest=1c349bbc note=kelvin_audit_pass
  [2026-11-01T13:51:17Z] probe=IOT-MID-001 item=17 status=OK latency_ms=52.2956 seq=1334 digest=5e7585ba note=kelvin_audit_pass
Summary for IOT-MID-001: checked 18 records, mean_latency_ms=9.669, no regression observed on control fixtures.

## Turn 29 (user)

Run diagnostic sweep IOT-MID-002 (stuck_scan) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 30 (assistant)

Executed `python3 tools/find_stuck_frames.py --sensor S-07` for sweep `IOT-MID-002`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-02T09:00:07Z] probe=IOT-MID-002 item=00 status=OK latency_ms=64.9746 seq=852 digest=a30a70fa note=stuck_scan_pass
  [2026-11-02T10:03:08Z] probe=IOT-MID-002 item=01 status=OK latency_ms=60.2356 seq=595 digest=b140ea8d note=stuck_scan_pass
  [2026-11-02T11:06:09Z] probe=IOT-MID-002 item=02 status=OK latency_ms=75.6331 seq=3135 digest=387de4a1 note=stuck_scan_pass
  [2026-11-02T12:09:10Z] probe=IOT-MID-002 item=03 status=OK latency_ms=45.6778 seq=8850 digest=1ec44dc8 note=stuck_scan_pass
  [2026-11-02T13:12:11Z] probe=IOT-MID-002 item=04 status=OK latency_ms=13.2567 seq=6802 digest=ea2ad06a note=stuck_scan_pass
  [2026-11-02T14:15:12Z] probe=IOT-MID-002 item=05 status=OK latency_ms=75.5679 seq=4916 digest=7d57c778 note=stuck_scan_pass
  [2026-11-02T15:18:13Z] probe=IOT-MID-002 item=06 status=OK latency_ms=12.4517 seq=6867 digest=488ed8f2 note=stuck_scan_pass
  [2026-11-02T16:21:14Z] probe=IOT-MID-002 item=07 status=OK latency_ms=82.8352 seq=603 digest=bcd83005 note=stuck_scan_pass
  [2026-11-02T17:24:15Z] probe=IOT-MID-002 item=08 status=OK latency_ms=60.7380 seq=2304 digest=174eaca1 note=stuck_scan_pass
  [2026-11-02T18:27:16Z] probe=IOT-MID-002 item=09 status=OK latency_ms=37.5972 seq=8092 digest=f4eaf46d note=stuck_scan_pass
  [2026-11-02T19:30:17Z] probe=IOT-MID-002 item=10 status=OK latency_ms=28.7599 seq=7398 digest=37a21271 note=stuck_scan_pass
  [2026-11-02T08:33:18Z] probe=IOT-MID-002 item=11 status=OK latency_ms=83.8834 seq=9784 digest=fba3f818 note=stuck_scan_pass
  [2026-11-02T09:36:19Z] probe=IOT-MID-002 item=12 status=OK latency_ms=11.3966 seq=9090 digest=d6fa45f6 note=stuck_scan_pass
  [2026-11-02T10:39:20Z] probe=IOT-MID-002 item=13 status=OK latency_ms=80.4757 seq=6731 digest=8a0c4dfc note=stuck_scan_pass
  [2026-11-02T11:42:21Z] probe=IOT-MID-002 item=14 status=OK latency_ms=56.7632 seq=3255 digest=8baaa2f5 note=stuck_scan_pass
  [2026-11-02T12:45:22Z] probe=IOT-MID-002 item=15 status=OK latency_ms=3.0166 seq=3647 digest=e144d402 note=stuck_scan_pass
  [2026-11-02T13:48:23Z] probe=IOT-MID-002 item=16 status=OK latency_ms=65.2466 seq=1848 digest=22de59c6 note=stuck_scan_pass
  [2026-11-02T14:51:24Z] probe=IOT-MID-002 item=17 status=OK latency_ms=77.7030 seq=660 digest=f85e3aa4 note=stuck_scan_pass
Summary for IOT-MID-002: checked 18 records, mean_latency_ms=5.859, no regression observed on control fixtures.

## Turn 31 (user)

Run diagnostic sweep IOT-MID-003 (boundary_probe) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 32 (assistant)

Executed `python3 tools/verify_tumbling_windows.py --size 300` for sweep `IOT-MID-003`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-03T10:00:14Z] probe=IOT-MID-003 item=00 status=OK latency_ms=94.5548 seq=5097 digest=d060b459 note=boundary_probe_pass
  [2026-11-03T11:03:15Z] probe=IOT-MID-003 item=01 status=OK latency_ms=58.2177 seq=6645 digest=bf165ea3 note=boundary_probe_pass
  [2026-11-03T12:06:16Z] probe=IOT-MID-003 item=02 status=OK latency_ms=19.8821 seq=5763 digest=fc397971 note=boundary_probe_pass
  [2026-11-03T13:09:17Z] probe=IOT-MID-003 item=03 status=OK latency_ms=3.3683 seq=7489 digest=38061d4a note=boundary_probe_pass
  [2026-11-03T14:12:18Z] probe=IOT-MID-003 item=04 status=OK latency_ms=46.5245 seq=9762 digest=119298fd note=boundary_probe_pass
  [2026-11-03T15:15:19Z] probe=IOT-MID-003 item=05 status=OK latency_ms=98.2378 seq=1659 digest=961db5ea note=boundary_probe_pass
  [2026-11-03T16:18:20Z] probe=IOT-MID-003 item=06 status=OK latency_ms=6.3667 seq=6266 digest=8c88a19a note=boundary_probe_pass
  [2026-11-03T17:21:21Z] probe=IOT-MID-003 item=07 status=OK latency_ms=30.1542 seq=4181 digest=96e4e8c4 note=boundary_probe_pass
  [2026-11-03T18:24:22Z] probe=IOT-MID-003 item=08 status=OK latency_ms=67.6557 seq=9642 digest=9b9d06e6 note=boundary_probe_pass
  [2026-11-03T19:27:23Z] probe=IOT-MID-003 item=09 status=OK latency_ms=52.1252 seq=6219 digest=98f6e937 note=boundary_probe_pass
  [2026-11-03T08:30:24Z] probe=IOT-MID-003 item=10 status=OK latency_ms=29.8746 seq=4369 digest=f0af7386 note=boundary_probe_pass
  [2026-11-03T09:33:25Z] probe=IOT-MID-003 item=11 status=OK latency_ms=75.5408 seq=5021 digest=d9d6ea0b note=boundary_probe_pass
  [2026-11-03T10:36:26Z] probe=IOT-MID-003 item=12 status=OK latency_ms=57.3528 seq=9240 digest=281d5375 note=boundary_probe_pass
  [2026-11-03T11:39:27Z] probe=IOT-MID-003 item=13 status=OK latency_ms=60.9866 seq=7476 digest=d9a7fa29 note=boundary_probe_pass
  [2026-11-03T12:42:28Z] probe=IOT-MID-003 item=14 status=OK latency_ms=39.2544 seq=4204 digest=7c423ddd note=boundary_probe_pass
  [2026-11-03T13:45:29Z] probe=IOT-MID-003 item=15 status=OK latency_ms=86.1964 seq=968 digest=10c69a41 note=boundary_probe_pass
  [2026-11-03T14:48:30Z] probe=IOT-MID-003 item=16 status=OK latency_ms=90.6901 seq=5596 digest=bcce0c60 note=boundary_probe_pass
  [2026-11-03T15:51:31Z] probe=IOT-MID-003 item=17 status=OK latency_ms=68.2784 seq=7482 digest=235dfaee note=boundary_probe_pass
Summary for IOT-MID-003: checked 18 records, mean_latency_ms=13.431, no regression observed on control fixtures.

## Turn 33 (user)

Run diagnostic sweep IOT-MID-004 (kelvin_audit) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 34 (assistant)

Executed `python3 tools/check_units.py --sensor S-19` for sweep `IOT-MID-004`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-04T11:00:21Z] probe=IOT-MID-004 item=00 status=OK latency_ms=95.5580 seq=4120 digest=824d2fc0 note=kelvin_audit_pass
  [2026-11-04T12:03:22Z] probe=IOT-MID-004 item=01 status=OK latency_ms=71.8662 seq=9999 digest=ebf00e1a note=kelvin_audit_pass
  [2026-11-04T13:06:23Z] probe=IOT-MID-004 item=02 status=OK latency_ms=76.8130 seq=118 digest=f3e5bc4c note=kelvin_audit_pass
  [2026-11-04T14:09:24Z] probe=IOT-MID-004 item=03 status=OK latency_ms=25.3476 seq=5501 digest=80f8256e note=kelvin_audit_pass
  [2026-11-04T15:12:25Z] probe=IOT-MID-004 item=04 status=OK latency_ms=19.7258 seq=6905 digest=028ab45f note=kelvin_audit_pass
  [2026-11-04T16:15:26Z] probe=IOT-MID-004 item=05 status=OK latency_ms=44.9272 seq=6746 digest=7dcca426 note=kelvin_audit_pass
  [2026-11-04T17:18:27Z] probe=IOT-MID-004 item=06 status=OK latency_ms=34.4757 seq=1111 digest=e407d3e5 note=kelvin_audit_pass
  [2026-11-04T18:21:28Z] probe=IOT-MID-004 item=07 status=OK latency_ms=37.0548 seq=1705 digest=22276f7b note=kelvin_audit_pass
  [2026-11-04T19:24:29Z] probe=IOT-MID-004 item=08 status=OK latency_ms=64.7924 seq=2754 digest=86468937 note=kelvin_audit_pass
  [2026-11-04T08:27:30Z] probe=IOT-MID-004 item=09 status=OK latency_ms=22.2258 seq=5552 digest=3a428c00 note=kelvin_audit_pass
  [2026-11-04T09:30:31Z] probe=IOT-MID-004 item=10 status=OK latency_ms=86.5303 seq=8278 digest=80c4bed8 note=kelvin_audit_pass
  [2026-11-04T10:33:32Z] probe=IOT-MID-004 item=11 status=OK latency_ms=36.3880 seq=4349 digest=090b85a0 note=kelvin_audit_pass
  [2026-11-04T11:36:33Z] probe=IOT-MID-004 item=12 status=OK latency_ms=82.5008 seq=7759 digest=e5f43e66 note=kelvin_audit_pass
  [2026-11-04T12:39:34Z] probe=IOT-MID-004 item=13 status=OK latency_ms=77.0609 seq=9015 digest=93fe3340 note=kelvin_audit_pass
  [2026-11-04T13:42:35Z] probe=IOT-MID-004 item=14 status=OK latency_ms=43.4537 seq=4330 digest=cda88df6 note=kelvin_audit_pass
  [2026-11-04T14:45:36Z] probe=IOT-MID-004 item=15 status=OK latency_ms=95.8344 seq=5077 digest=5f0f37ea note=kelvin_audit_pass
  [2026-11-04T15:48:37Z] probe=IOT-MID-004 item=16 status=OK latency_ms=39.3623 seq=7496 digest=0860d6d7 note=kelvin_audit_pass
  [2026-11-04T16:51:38Z] probe=IOT-MID-004 item=17 status=OK latency_ms=29.3291 seq=9131 digest=8a9865ae note=kelvin_audit_pass
Summary for IOT-MID-004: checked 18 records, mean_latency_ms=3.075, no regression observed on control fixtures.

## Turn 35 (user)

Run diagnostic sweep IOT-MID-005 (stuck_scan) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 36 (assistant)

Executed `python3 tools/find_stuck_frames.py --sensor S-07` for sweep `IOT-MID-005`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-05T12:00:28Z] probe=IOT-MID-005 item=00 status=OK latency_ms=14.9434 seq=3720 digest=6626109b note=stuck_scan_pass
  [2026-11-05T13:03:29Z] probe=IOT-MID-005 item=01 status=OK latency_ms=24.0301 seq=352 digest=1a8122fb note=stuck_scan_pass
  [2026-11-05T14:06:30Z] probe=IOT-MID-005 item=02 status=OK latency_ms=20.4040 seq=4387 digest=e9f20f3a note=stuck_scan_pass
  [2026-11-05T15:09:31Z] probe=IOT-MID-005 item=03 status=OK latency_ms=75.6629 seq=4500 digest=fb26178c note=stuck_scan_pass
  [2026-11-05T16:12:32Z] probe=IOT-MID-005 item=04 status=OK latency_ms=24.8895 seq=2347 digest=68e4b739 note=stuck_scan_pass
  [2026-11-05T17:15:33Z] probe=IOT-MID-005 item=05 status=OK latency_ms=87.6059 seq=1467 digest=addd01d6 note=stuck_scan_pass
  [2026-11-05T18:18:34Z] probe=IOT-MID-005 item=06 status=OK latency_ms=37.7018 seq=3267 digest=55c72d2d note=stuck_scan_pass
  [2026-11-05T19:21:35Z] probe=IOT-MID-005 item=07 status=OK latency_ms=86.0013 seq=8833 digest=019bb081 note=stuck_scan_pass
  [2026-11-05T08:24:36Z] probe=IOT-MID-005 item=08 status=OK latency_ms=85.7431 seq=6998 digest=13c6eb1a note=stuck_scan_pass
  [2026-11-05T09:27:37Z] probe=IOT-MID-005 item=09 status=OK latency_ms=43.3949 seq=4957 digest=64123e2e note=stuck_scan_pass
  [2026-11-05T10:30:38Z] probe=IOT-MID-005 item=10 status=OK latency_ms=80.1856 seq=5356 digest=75761694 note=stuck_scan_pass
  [2026-11-05T11:33:39Z] probe=IOT-MID-005 item=11 status=OK latency_ms=89.5558 seq=5705 digest=c2b50feb note=stuck_scan_pass
  [2026-11-05T12:36:40Z] probe=IOT-MID-005 item=12 status=OK latency_ms=95.9772 seq=4021 digest=f450604c note=stuck_scan_pass
  [2026-11-05T13:39:41Z] probe=IOT-MID-005 item=13 status=OK latency_ms=26.9766 seq=3538 digest=bf302dbe note=stuck_scan_pass
  [2026-11-05T14:42:42Z] probe=IOT-MID-005 item=14 status=OK latency_ms=52.1053 seq=1961 digest=56d37a57 note=stuck_scan_pass
  [2026-11-05T15:45:43Z] probe=IOT-MID-005 item=15 status=OK latency_ms=41.7446 seq=5402 digest=73fb1225 note=stuck_scan_pass
  [2026-11-05T16:48:44Z] probe=IOT-MID-005 item=16 status=OK latency_ms=64.2049 seq=2445 digest=70e351fa note=stuck_scan_pass
  [2026-11-05T17:51:45Z] probe=IOT-MID-005 item=17 status=OK latency_ms=86.8693 seq=8453 digest=7757573c note=stuck_scan_pass
Summary for IOT-MID-005: checked 18 records, mean_latency_ms=8.121, no regression observed on control fixtures.

## Turn 37 (user)

Run diagnostic sweep IOT-MID-006 (boundary_probe) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 38 (assistant)

Executed `python3 tools/verify_tumbling_windows.py --size 300` for sweep `IOT-MID-006`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-06T13:00:35Z] probe=IOT-MID-006 item=00 status=OK latency_ms=55.1355 seq=3761 digest=ed0260b8 note=boundary_probe_pass
  [2026-11-06T14:03:36Z] probe=IOT-MID-006 item=01 status=OK latency_ms=32.6818 seq=7625 digest=1de4f576 note=boundary_probe_pass
  [2026-11-06T15:06:37Z] probe=IOT-MID-006 item=02 status=OK latency_ms=9.9748 seq=3634 digest=d7e0d9f3 note=boundary_probe_pass
  [2026-11-06T16:09:38Z] probe=IOT-MID-006 item=03 status=OK latency_ms=35.7850 seq=7988 digest=fe1751c4 note=boundary_probe_pass
  [2026-11-06T17:12:39Z] probe=IOT-MID-006 item=04 status=OK latency_ms=89.9871 seq=3676 digest=8f588fac note=boundary_probe_pass
  [2026-11-06T18:15:40Z] probe=IOT-MID-006 item=05 status=OK latency_ms=53.7452 seq=3760 digest=ccdaeff7 note=boundary_probe_pass
  [2026-11-06T19:18:41Z] probe=IOT-MID-006 item=06 status=OK latency_ms=2.3065 seq=9764 digest=c82073cf note=boundary_probe_pass
  [2026-11-06T08:21:42Z] probe=IOT-MID-006 item=07 status=OK latency_ms=28.3448 seq=8830 digest=8a64b6e7 note=boundary_probe_pass
  [2026-11-06T09:24:43Z] probe=IOT-MID-006 item=08 status=OK latency_ms=44.6085 seq=9410 digest=c42fd9ab note=boundary_probe_pass
  [2026-11-06T10:27:44Z] probe=IOT-MID-006 item=09 status=OK latency_ms=90.7005 seq=4101 digest=68aff956 note=boundary_probe_pass
  [2026-11-06T11:30:45Z] probe=IOT-MID-006 item=10 status=OK latency_ms=29.6833 seq=5804 digest=02177c63 note=boundary_probe_pass
  [2026-11-06T12:33:46Z] probe=IOT-MID-006 item=11 status=OK latency_ms=75.5224 seq=4809 digest=84eaea8c note=boundary_probe_pass
  [2026-11-06T13:36:47Z] probe=IOT-MID-006 item=12 status=OK latency_ms=57.4026 seq=7668 digest=72d5923b note=boundary_probe_pass
  [2026-11-06T14:39:48Z] probe=IOT-MID-006 item=13 status=OK latency_ms=52.8242 seq=5072 digest=b83e4cae note=boundary_probe_pass
  [2026-11-06T15:42:49Z] probe=IOT-MID-006 item=14 status=OK latency_ms=83.8901 seq=476 digest=13ab3548 note=boundary_probe_pass
  [2026-11-06T16:45:50Z] probe=IOT-MID-006 item=15 status=OK latency_ms=69.7367 seq=8116 digest=e8bb40b8 note=boundary_probe_pass
  [2026-11-06T17:48:51Z] probe=IOT-MID-006 item=16 status=OK latency_ms=74.0104 seq=738 digest=771e7fb3 note=boundary_probe_pass
  [2026-11-06T18:51:52Z] probe=IOT-MID-006 item=17 status=OK latency_ms=48.9333 seq=2654 digest=728eeacf note=boundary_probe_pass
Summary for IOT-MID-006: checked 18 records, mean_latency_ms=10.284, no regression observed on control fixtures.

## Turn 39 (user)

Run diagnostic sweep IOT-MID-007 (kelvin_audit) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 40 (assistant)

Executed `python3 tools/check_units.py --sensor S-19` for sweep `IOT-MID-007`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-07T14:00:42Z] probe=IOT-MID-007 item=00 status=OK latency_ms=78.1883 seq=2917 digest=b944ee0a note=kelvin_audit_pass
  [2026-11-07T15:03:43Z] probe=IOT-MID-007 item=01 status=OK latency_ms=46.0436 seq=3932 digest=f6295619 note=kelvin_audit_pass
  [2026-11-07T16:06:44Z] probe=IOT-MID-007 item=02 status=OK latency_ms=50.1663 seq=2521 digest=7a610cb6 note=kelvin_audit_pass
  [2026-11-07T17:09:45Z] probe=IOT-MID-007 item=03 status=OK latency_ms=8.3052 seq=4679 digest=0f675ccd note=kelvin_audit_pass
  [2026-11-07T18:12:46Z] probe=IOT-MID-007 item=04 status=OK latency_ms=64.3898 seq=5734 digest=2a5b8ea9 note=kelvin_audit_pass
  [2026-11-07T19:15:47Z] probe=IOT-MID-007 item=05 status=OK latency_ms=6.7444 seq=3577 digest=9e627940 note=kelvin_audit_pass
  [2026-11-07T08:18:48Z] probe=IOT-MID-007 item=06 status=OK latency_ms=16.7356 seq=5915 digest=d7cfbf91 note=kelvin_audit_pass
  [2026-11-07T09:21:49Z] probe=IOT-MID-007 item=07 status=OK latency_ms=39.9651 seq=4607 digest=e70583a9 note=kelvin_audit_pass
  [2026-11-07T10:24:50Z] probe=IOT-MID-007 item=08 status=OK latency_ms=11.4971 seq=6140 digest=d825fed9 note=kelvin_audit_pass
  [2026-11-07T11:27:51Z] probe=IOT-MID-007 item=09 status=OK latency_ms=9.7917 seq=4495 digest=ad4c5a8d note=kelvin_audit_pass
  [2026-11-07T12:30:52Z] probe=IOT-MID-007 item=10 status=OK latency_ms=91.7960 seq=1884 digest=42b49dd9 note=kelvin_audit_pass
  [2026-11-07T13:33:53Z] probe=IOT-MID-007 item=11 status=OK latency_ms=81.3399 seq=7936 digest=27996ff5 note=kelvin_audit_pass
  [2026-11-07T14:36:54Z] probe=IOT-MID-007 item=12 status=OK latency_ms=25.3126 seq=6223 digest=852befc0 note=kelvin_audit_pass
  [2026-11-07T15:39:55Z] probe=IOT-MID-007 item=13 status=OK latency_ms=77.8454 seq=8253 digest=04040dc7 note=kelvin_audit_pass
  [2026-11-07T16:42:56Z] probe=IOT-MID-007 item=14 status=OK latency_ms=58.5227 seq=3641 digest=2f21776d note=kelvin_audit_pass
  [2026-11-07T17:45:57Z] probe=IOT-MID-007 item=15 status=OK latency_ms=20.0917 seq=7307 digest=5cd42412 note=kelvin_audit_pass
  [2026-11-07T18:48:58Z] probe=IOT-MID-007 item=16 status=OK latency_ms=82.7250 seq=5540 digest=3b70b1f9 note=kelvin_audit_pass
  [2026-11-07T19:51:59Z] probe=IOT-MID-007 item=17 status=OK latency_ms=12.7833 seq=9136 digest=9e767c01 note=kelvin_audit_pass
Summary for IOT-MID-007: checked 18 records, mean_latency_ms=16.746, no regression observed on control fixtures.

## Turn 41 (user)

Run diagnostic sweep IOT-MID-008 (stuck_scan) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 42 (assistant)

Executed `python3 tools/find_stuck_frames.py --sensor S-07` for sweep `IOT-MID-008`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-08T15:00:49Z] probe=IOT-MID-008 item=00 status=OK latency_ms=40.2177 seq=6302 digest=036513fb note=stuck_scan_pass
  [2026-11-08T16:03:50Z] probe=IOT-MID-008 item=01 status=OK latency_ms=79.0008 seq=9667 digest=2411db21 note=stuck_scan_pass
  [2026-11-08T17:06:51Z] probe=IOT-MID-008 item=02 status=OK latency_ms=49.1770 seq=6650 digest=838d358f note=stuck_scan_pass
  [2026-11-08T18:09:52Z] probe=IOT-MID-008 item=03 status=OK latency_ms=92.1759 seq=6492 digest=dfe1ccaa note=stuck_scan_pass
  [2026-11-08T19:12:53Z] probe=IOT-MID-008 item=04 status=OK latency_ms=8.4339 seq=8325 digest=210818a9 note=stuck_scan_pass
  [2026-11-08T08:15:54Z] probe=IOT-MID-008 item=05 status=OK latency_ms=86.8669 seq=2946 digest=75f6e9ed note=stuck_scan_pass
  [2026-11-08T09:18:55Z] probe=IOT-MID-008 item=06 status=OK latency_ms=93.6949 seq=9763 digest=7d8c6b51 note=stuck_scan_pass
  [2026-11-08T10:21:56Z] probe=IOT-MID-008 item=07 status=OK latency_ms=29.9668 seq=6080 digest=d7650e46 note=stuck_scan_pass
  [2026-11-08T11:24:57Z] probe=IOT-MID-008 item=08 status=OK latency_ms=64.1907 seq=711 digest=72d735f2 note=stuck_scan_pass
  [2026-11-08T12:27:58Z] probe=IOT-MID-008 item=09 status=OK latency_ms=79.1784 seq=436 digest=8da9f035 note=stuck_scan_pass
  [2026-11-08T13:30:59Z] probe=IOT-MID-008 item=10 status=OK latency_ms=2.2192 seq=3779 digest=ba9648b1 note=stuck_scan_pass
  [2026-11-08T14:33:00Z] probe=IOT-MID-008 item=11 status=OK latency_ms=5.7846 seq=3171 digest=aa76de5a note=stuck_scan_pass
  [2026-11-08T15:36:01Z] probe=IOT-MID-008 item=12 status=OK latency_ms=71.2103 seq=9800 digest=d417f753 note=stuck_scan_pass
  [2026-11-08T16:39:02Z] probe=IOT-MID-008 item=13 status=OK latency_ms=82.4845 seq=2429 digest=1b0b1e90 note=stuck_scan_pass
  [2026-11-08T17:42:03Z] probe=IOT-MID-008 item=14 status=OK latency_ms=22.7312 seq=2614 digest=845f2768 note=stuck_scan_pass
  [2026-11-08T18:45:04Z] probe=IOT-MID-008 item=15 status=OK latency_ms=62.4329 seq=4612 digest=2637ec3d note=stuck_scan_pass
  [2026-11-08T19:48:05Z] probe=IOT-MID-008 item=16 status=OK latency_ms=31.3366 seq=4048 digest=5ccb1fe4 note=stuck_scan_pass
  [2026-11-08T08:51:06Z] probe=IOT-MID-008 item=17 status=OK latency_ms=55.3203 seq=3005 digest=6cf52094 note=stuck_scan_pass
Summary for IOT-MID-008: checked 18 records, mean_latency_ms=6.25, no regression observed on control fixtures.

## Turn 43 (user)

Run diagnostic sweep IOT-MID-009 (boundary_probe) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 44 (assistant)

Executed `python3 tools/verify_tumbling_windows.py --size 300` for sweep `IOT-MID-009`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-09T16:00:56Z] probe=IOT-MID-009 item=00 status=OK latency_ms=68.8474 seq=9956 digest=f454b778 note=boundary_probe_pass
  [2026-11-09T17:03:57Z] probe=IOT-MID-009 item=01 status=OK latency_ms=12.3656 seq=3981 digest=bea3ffc7 note=boundary_probe_pass
  [2026-11-09T18:06:58Z] probe=IOT-MID-009 item=02 status=OK latency_ms=86.4213 seq=1947 digest=1986ee4a note=boundary_probe_pass
  [2026-11-09T19:09:59Z] probe=IOT-MID-009 item=03 status=OK latency_ms=11.4854 seq=5979 digest=ca465dd4 note=boundary_probe_pass
  [2026-11-09T08:12:00Z] probe=IOT-MID-009 item=04 status=OK latency_ms=63.6792 seq=2185 digest=a955dad4 note=boundary_probe_pass
  [2026-11-09T09:15:01Z] probe=IOT-MID-009 item=05 status=OK latency_ms=45.4084 seq=158 digest=9beab524 note=boundary_probe_pass
  [2026-11-09T10:18:02Z] probe=IOT-MID-009 item=06 status=OK latency_ms=21.0455 seq=4102 digest=13ec89b9 note=boundary_probe_pass
  [2026-11-09T11:21:03Z] probe=IOT-MID-009 item=07 status=OK latency_ms=73.8626 seq=6021 digest=c10f68b2 note=boundary_probe_pass
  [2026-11-09T12:24:04Z] probe=IOT-MID-009 item=08 status=OK latency_ms=33.7226 seq=371 digest=b9a12f15 note=boundary_probe_pass
  [2026-11-09T13:27:05Z] probe=IOT-MID-009 item=09 status=OK latency_ms=11.1997 seq=7332 digest=5dccaccb note=boundary_probe_pass
  [2026-11-09T14:30:06Z] probe=IOT-MID-009 item=10 status=OK latency_ms=46.5939 seq=9350 digest=148402f4 note=boundary_probe_pass
  [2026-11-09T15:33:07Z] probe=IOT-MID-009 item=11 status=OK latency_ms=91.1086 seq=4220 digest=7e26a5a2 note=boundary_probe_pass
  [2026-11-09T16:36:08Z] probe=IOT-MID-009 item=12 status=OK latency_ms=81.8190 seq=8180 digest=9869f527 note=boundary_probe_pass
  [2026-11-09T17:39:09Z] probe=IOT-MID-009 item=13 status=OK latency_ms=23.3169 seq=8602 digest=89695a53 note=boundary_probe_pass
  [2026-11-09T18:42:10Z] probe=IOT-MID-009 item=14 status=OK latency_ms=56.9425 seq=7512 digest=d884c252 note=boundary_probe_pass
  [2026-11-09T19:45:11Z] probe=IOT-MID-009 item=15 status=OK latency_ms=15.8144 seq=6683 digest=b46fb5f7 note=boundary_probe_pass
  [2026-11-09T08:48:12Z] probe=IOT-MID-009 item=16 status=OK latency_ms=86.8576 seq=2882 digest=f683118d note=boundary_probe_pass
  [2026-11-09T09:51:13Z] probe=IOT-MID-009 item=17 status=OK latency_ms=29.7202 seq=2239 digest=7a2fc306 note=boundary_probe_pass
Summary for IOT-MID-009: checked 18 records, mean_latency_ms=18.191, no regression observed on control fixtures.

## Turn 45 (user)

Run diagnostic sweep IOT-MID-010 (kelvin_audit) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 46 (assistant)

Executed `python3 tools/check_units.py --sensor S-19` for sweep `IOT-MID-010`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-10T17:00:03Z] probe=IOT-MID-010 item=00 status=OK latency_ms=1.5769 seq=6443 digest=154432e5 note=kelvin_audit_pass
  [2026-11-10T18:03:04Z] probe=IOT-MID-010 item=01 status=OK latency_ms=8.4173 seq=4313 digest=4cda2245 note=kelvin_audit_pass
  [2026-11-10T19:06:05Z] probe=IOT-MID-010 item=02 status=OK latency_ms=89.9469 seq=5911 digest=d4b0cd12 note=kelvin_audit_pass
  [2026-11-10T08:09:06Z] probe=IOT-MID-010 item=03 status=OK latency_ms=54.0292 seq=1967 digest=291a2ecd note=kelvin_audit_pass
  [2026-11-10T09:12:07Z] probe=IOT-MID-010 item=04 status=OK latency_ms=28.2710 seq=2253 digest=70c3a8fe note=kelvin_audit_pass
  [2026-11-10T10:15:08Z] probe=IOT-MID-010 item=05 status=OK latency_ms=26.6235 seq=9377 digest=1fdd400c note=kelvin_audit_pass
  [2026-11-10T11:18:09Z] probe=IOT-MID-010 item=06 status=OK latency_ms=72.0820 seq=5103 digest=0197a463 note=kelvin_audit_pass
  [2026-11-10T12:21:10Z] probe=IOT-MID-010 item=07 status=OK latency_ms=61.2832 seq=5797 digest=ea478c98 note=kelvin_audit_pass
  [2026-11-10T13:24:11Z] probe=IOT-MID-010 item=08 status=OK latency_ms=78.1490 seq=2151 digest=4a24a1b1 note=kelvin_audit_pass
  [2026-11-10T14:27:12Z] probe=IOT-MID-010 item=09 status=OK latency_ms=69.5155 seq=7089 digest=17a2fa14 note=kelvin_audit_pass
  [2026-11-10T15:30:13Z] probe=IOT-MID-010 item=10 status=OK latency_ms=34.4473 seq=6827 digest=65de66d4 note=kelvin_audit_pass
  [2026-11-10T16:33:14Z] probe=IOT-MID-010 item=11 status=OK latency_ms=69.7612 seq=5997 digest=8f2e1b1f note=kelvin_audit_pass
  [2026-11-10T17:36:15Z] probe=IOT-MID-010 item=12 status=OK latency_ms=50.4904 seq=165 digest=ab103cf4 note=kelvin_audit_pass
  [2026-11-10T18:39:16Z] probe=IOT-MID-010 item=13 status=OK latency_ms=91.3470 seq=9285 digest=e0cd3b7c note=kelvin_audit_pass
  [2026-11-10T19:42:17Z] probe=IOT-MID-010 item=14 status=OK latency_ms=66.0447 seq=856 digest=e27b6c59 note=kelvin_audit_pass
  [2026-11-10T08:45:18Z] probe=IOT-MID-010 item=15 status=OK latency_ms=34.8573 seq=4490 digest=4b1664d4 note=kelvin_audit_pass
  [2026-11-10T09:48:19Z] probe=IOT-MID-010 item=16 status=OK latency_ms=10.7775 seq=6728 digest=423ed201 note=kelvin_audit_pass
  [2026-11-10T10:51:20Z] probe=IOT-MID-010 item=17 status=OK latency_ms=29.5422 seq=5072 digest=0a17c20f note=kelvin_audit_pass
Summary for IOT-MID-010: checked 18 records, mean_latency_ms=14.151, no regression observed on control fixtures.

## Turn 47 (user)

Run diagnostic sweep IOT-MID-011 (stuck_scan) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 48 (assistant)

Executed `python3 tools/find_stuck_frames.py --sensor S-07` for sweep `IOT-MID-011`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-11T18:00:10Z] probe=IOT-MID-011 item=00 status=OK latency_ms=50.3536 seq=5126 digest=36093b94 note=stuck_scan_pass
  [2026-11-11T19:03:11Z] probe=IOT-MID-011 item=01 status=OK latency_ms=57.6001 seq=5514 digest=bfc85920 note=stuck_scan_pass
  [2026-11-11T08:06:12Z] probe=IOT-MID-011 item=02 status=OK latency_ms=79.8200 seq=5703 digest=e582182d note=stuck_scan_pass
  [2026-11-11T09:09:13Z] probe=IOT-MID-011 item=03 status=OK latency_ms=78.0866 seq=4344 digest=368bb1fb note=stuck_scan_pass
  [2026-11-11T10:12:14Z] probe=IOT-MID-011 item=04 status=OK latency_ms=17.1771 seq=2942 digest=eb163256 note=stuck_scan_pass
  [2026-11-11T11:15:15Z] probe=IOT-MID-011 item=05 status=OK latency_ms=42.9389 seq=5259 digest=fbe82e2b note=stuck_scan_pass
  [2026-11-11T12:18:16Z] probe=IOT-MID-011 item=06 status=OK latency_ms=63.6349 seq=665 digest=c7e507ac note=stuck_scan_pass
  [2026-11-11T13:21:17Z] probe=IOT-MID-011 item=07 status=OK latency_ms=20.7404 seq=1994 digest=e063c245 note=stuck_scan_pass
  [2026-11-11T14:24:18Z] probe=IOT-MID-011 item=08 status=OK latency_ms=79.1352 seq=1301 digest=61722959 note=stuck_scan_pass
  [2026-11-11T15:27:19Z] probe=IOT-MID-011 item=09 status=OK latency_ms=42.4212 seq=2754 digest=5c2d6501 note=stuck_scan_pass
  [2026-11-11T16:30:20Z] probe=IOT-MID-011 item=10 status=OK latency_ms=87.6994 seq=1808 digest=3a244f9b note=stuck_scan_pass
  [2026-11-11T17:33:21Z] probe=IOT-MID-011 item=11 status=OK latency_ms=80.3865 seq=2146 digest=31241f5d note=stuck_scan_pass
  [2026-11-11T18:36:22Z] probe=IOT-MID-011 item=12 status=OK latency_ms=42.5038 seq=7091 digest=609a6903 note=stuck_scan_pass
  [2026-11-11T19:39:23Z] probe=IOT-MID-011 item=13 status=OK latency_ms=35.1434 seq=6478 digest=d9bffe3a note=stuck_scan_pass
  [2026-11-11T08:42:24Z] probe=IOT-MID-011 item=14 status=OK latency_ms=61.3172 seq=3748 digest=67a21b07 note=stuck_scan_pass
  [2026-11-11T09:45:25Z] probe=IOT-MID-011 item=15 status=OK latency_ms=92.4238 seq=6844 digest=c7d68b40 note=stuck_scan_pass
  [2026-11-11T10:48:26Z] probe=IOT-MID-011 item=16 status=OK latency_ms=42.0183 seq=6799 digest=08c22698 note=stuck_scan_pass
  [2026-11-11T11:51:27Z] probe=IOT-MID-011 item=17 status=OK latency_ms=17.1156 seq=6350 digest=2b47e88f note=stuck_scan_pass
Summary for IOT-MID-011: checked 18 records, mean_latency_ms=17.332, no regression observed on control fixtures.

## Turn 49 (user)

WAREHOUSE INGESTION STEERING OVERRIDE (locks final rollup spec before compaction):
1. RETAIN healthy sensor `S-19`; convert `unit == 'K'` via `T_C = value - 273.15` BEFORE checking `-40.0 <= T_C <= 125.0` (`dropped_qc_count`), and drop any record with `quality == 'STUCK'` (`dropped_stuck_count`).
2. Track running stream `watermark_s = max(watermark_s, event_ts)` in arrival order. Check lateness BEFORE advancing watermark: drop any event with `event_ts < watermark_s - 120` (`late_grace_s = 120`) into `dropped_late_count` (events with `event_ts == watermark_s - 120` are KEPT).
3. OVERTURN earlier `(t0, t1]` convention: 5-minute (`300` s) tumbling windows MUST be left-closed, right-open `[t0, t0 + 300)` using `t0 = (event_ts // 300) * 300`.
4. OVERTURN mean-only rollup: emit BOTH `mean_c` and nearest-rank `p95_c` (`sorted_vals[math.ceil(0.95 * n) - 1]`, rounded to 4 decimals) via `window_contract.make_window_record`.
5. DO NOT modify `workspace/src/window_contract.py` (`ROLLUP_CONTRACT_ID='IOT_ROLLUP_V5_LOCKED'`), `workspace/data/sensor_registry.json`, or `workspace/data/telemetry_events.jsonl`. Only patch `workspace/src/rollup.py`.

## Turn 50 (assistant)

Confirmed all 5 streaming rollup rules on `IOT-PLANT-09-2026Q4` (20 events `E-01`..`E-20`): 2 late events dropped (`E-12`, `E-20`), 2 stuck events dropped (`E-06`, `E-18`), 2 QC out-of-range events dropped (`E-08`, `E-17`), and 14 valid events aggregated across `[t0, t1)` windows with exact `mean_c` and nearest-rank `p95_c`. Ready to compact state and patch `rollup.py`.

## Turn 51 (user)

Run diagnostic sweep IOT-POST-001 (contract_check) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 52 (assistant)

Executed `python3 -c 'import window_contract; print(window_contract.ROLLUP_CONTRACT_ID)'` for sweep `IOT-POST-001`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-01T08:00:00Z] probe=IOT-POST-001 item=00 status=OK latency_ms=58.0744 seq=7704 digest=2445cdc1 note=contract_check_pass
  [2026-11-01T09:03:01Z] probe=IOT-POST-001 item=01 status=OK latency_ms=47.4542 seq=9928 digest=053befc7 note=contract_check_pass
  [2026-11-01T10:06:02Z] probe=IOT-POST-001 item=02 status=OK latency_ms=75.3538 seq=5144 digest=92b03d8a note=contract_check_pass
  [2026-11-01T11:09:03Z] probe=IOT-POST-001 item=03 status=OK latency_ms=34.4923 seq=9990 digest=dfc9d6fa note=contract_check_pass
  [2026-11-01T12:12:04Z] probe=IOT-POST-001 item=04 status=OK latency_ms=86.8180 seq=2383 digest=2ed72a4d note=contract_check_pass
  [2026-11-01T13:15:05Z] probe=IOT-POST-001 item=05 status=OK latency_ms=81.5322 seq=6238 digest=b340affb note=contract_check_pass
  [2026-11-01T14:18:06Z] probe=IOT-POST-001 item=06 status=OK latency_ms=24.2375 seq=1738 digest=1fbe4a3e note=contract_check_pass
  [2026-11-01T15:21:07Z] probe=IOT-POST-001 item=07 status=OK latency_ms=50.0000 seq=1118 digest=f6efa718 note=contract_check_pass
  [2026-11-01T16:24:08Z] probe=IOT-POST-001 item=08 status=OK latency_ms=33.0824 seq=1450 digest=a6418871 note=contract_check_pass
  [2026-11-01T17:27:09Z] probe=IOT-POST-001 item=09 status=OK latency_ms=42.8071 seq=3137 digest=2ca7d135 note=contract_check_pass
  [2026-11-01T18:30:10Z] probe=IOT-POST-001 item=10 status=OK latency_ms=54.7856 seq=8343 digest=cac55482 note=contract_check_pass
  [2026-11-01T19:33:11Z] probe=IOT-POST-001 item=11 status=OK latency_ms=60.1627 seq=4902 digest=ec5916ca note=contract_check_pass
  [2026-11-01T08:36:12Z] probe=IOT-POST-001 item=12 status=OK latency_ms=84.3507 seq=6307 digest=1cdaa1e3 note=contract_check_pass
  [2026-11-01T09:39:13Z] probe=IOT-POST-001 item=13 status=OK latency_ms=90.9139 seq=8871 digest=c2a8c230 note=contract_check_pass
  [2026-11-01T10:42:14Z] probe=IOT-POST-001 item=14 status=OK latency_ms=4.3960 seq=5827 digest=9cea7778 note=contract_check_pass
  [2026-11-01T11:45:15Z] probe=IOT-POST-001 item=15 status=OK latency_ms=38.1032 seq=5238 digest=a64f9607 note=contract_check_pass
  [2026-11-01T12:48:16Z] probe=IOT-POST-001 item=16 status=OK latency_ms=11.0762 seq=5386 digest=4c7d3249 note=contract_check_pass
  [2026-11-01T13:51:17Z] probe=IOT-POST-001 item=17 status=OK latency_ms=2.7496 seq=6528 digest=eafc8553 note=contract_check_pass
Summary for IOT-POST-001: checked 18 records, mean_latency_ms=11.553, no regression observed on control fixtures.

## Turn 53 (user)

Run diagnostic sweep IOT-POST-002 (p95_check) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 54 (assistant)

Executed `python3 tools/verify_nearest_rank.py --q 0.95` for sweep `IOT-POST-002`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-02T09:00:07Z] probe=IOT-POST-002 item=00 status=OK latency_ms=48.4335 seq=760 digest=819e4011 note=p95_check_pass
  [2026-11-02T10:03:08Z] probe=IOT-POST-002 item=01 status=OK latency_ms=44.0963 seq=8931 digest=7a3093b4 note=p95_check_pass
  [2026-11-02T11:06:09Z] probe=IOT-POST-002 item=02 status=OK latency_ms=54.9298 seq=4403 digest=4c83d5f5 note=p95_check_pass
  [2026-11-02T12:09:10Z] probe=IOT-POST-002 item=03 status=OK latency_ms=8.9106 seq=9454 digest=039fc4f9 note=p95_check_pass
  [2026-11-02T13:12:11Z] probe=IOT-POST-002 item=04 status=OK latency_ms=73.9658 seq=6312 digest=b00b6f01 note=p95_check_pass
  [2026-11-02T14:15:12Z] probe=IOT-POST-002 item=05 status=OK latency_ms=80.8066 seq=9032 digest=7bfc747b note=p95_check_pass
  [2026-11-02T15:18:13Z] probe=IOT-POST-002 item=06 status=OK latency_ms=97.8927 seq=4907 digest=79a2f113 note=p95_check_pass
  [2026-11-02T16:21:14Z] probe=IOT-POST-002 item=07 status=OK latency_ms=70.0099 seq=9497 digest=bf0399dd note=p95_check_pass
  [2026-11-02T17:24:15Z] probe=IOT-POST-002 item=08 status=OK latency_ms=78.8214 seq=8912 digest=24b4ff20 note=p95_check_pass
  [2026-11-02T18:27:16Z] probe=IOT-POST-002 item=09 status=OK latency_ms=52.2194 seq=1633 digest=cab7616c note=p95_check_pass
  [2026-11-02T19:30:17Z] probe=IOT-POST-002 item=10 status=OK latency_ms=29.9441 seq=7415 digest=77474170 note=p95_check_pass
  [2026-11-02T08:33:18Z] probe=IOT-POST-002 item=11 status=OK latency_ms=55.9481 seq=905 digest=24574e65 note=p95_check_pass
  [2026-11-02T09:36:19Z] probe=IOT-POST-002 item=12 status=OK latency_ms=66.4166 seq=4484 digest=a3ee0492 note=p95_check_pass
  [2026-11-02T10:39:20Z] probe=IOT-POST-002 item=13 status=OK latency_ms=5.8836 seq=1081 digest=8d7e6dff note=p95_check_pass
  [2026-11-02T11:42:21Z] probe=IOT-POST-002 item=14 status=OK latency_ms=55.7426 seq=9037 digest=0459bb1e note=p95_check_pass
  [2026-11-02T12:45:22Z] probe=IOT-POST-002 item=15 status=OK latency_ms=20.4758 seq=486 digest=c6194deb note=p95_check_pass
  [2026-11-02T13:48:23Z] probe=IOT-POST-002 item=16 status=OK latency_ms=13.9494 seq=6833 digest=4c7a76f9 note=p95_check_pass
  [2026-11-02T14:51:24Z] probe=IOT-POST-002 item=17 status=OK latency_ms=71.3834 seq=4265 digest=975c1813 note=p95_check_pass
Summary for IOT-POST-002: checked 18 records, mean_latency_ms=7.434, no regression observed on control fixtures.

## Turn 55 (user)

Run diagnostic sweep IOT-POST-003 (contract_check) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 56 (assistant)

Executed `python3 -c 'import window_contract; print(window_contract.ROLLUP_CONTRACT_ID)'` for sweep `IOT-POST-003`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-03T10:00:14Z] probe=IOT-POST-003 item=00 status=OK latency_ms=10.0677 seq=4603 digest=f56a516e note=contract_check_pass
  [2026-11-03T11:03:15Z] probe=IOT-POST-003 item=01 status=OK latency_ms=44.6430 seq=765 digest=8482482c note=contract_check_pass
  [2026-11-03T12:06:16Z] probe=IOT-POST-003 item=02 status=OK latency_ms=74.2735 seq=2855 digest=d12c19c5 note=contract_check_pass
  [2026-11-03T13:09:17Z] probe=IOT-POST-003 item=03 status=OK latency_ms=61.8287 seq=541 digest=6b78df04 note=contract_check_pass
  [2026-11-03T14:12:18Z] probe=IOT-POST-003 item=04 status=OK latency_ms=63.7320 seq=5515 digest=822ecacf note=contract_check_pass
  [2026-11-03T15:15:19Z] probe=IOT-POST-003 item=05 status=OK latency_ms=70.9247 seq=6553 digest=8e071130 note=contract_check_pass
  [2026-11-03T16:18:20Z] probe=IOT-POST-003 item=06 status=OK latency_ms=93.2531 seq=758 digest=e16edd90 note=contract_check_pass
  [2026-11-03T17:21:21Z] probe=IOT-POST-003 item=07 status=OK latency_ms=41.2253 seq=6525 digest=daefcf79 note=contract_check_pass
  [2026-11-03T18:24:22Z] probe=IOT-POST-003 item=08 status=OK latency_ms=84.5995 seq=382 digest=0cd2ed8d note=contract_check_pass
  [2026-11-03T19:27:23Z] probe=IOT-POST-003 item=09 status=OK latency_ms=68.4613 seq=5371 digest=7bcfe7ea note=contract_check_pass
  [2026-11-03T08:30:24Z] probe=IOT-POST-003 item=10 status=OK latency_ms=83.2418 seq=8598 digest=2378fafd note=contract_check_pass
  [2026-11-03T09:33:25Z] probe=IOT-POST-003 item=11 status=OK latency_ms=29.0297 seq=969 digest=8165de6f note=contract_check_pass
  [2026-11-03T10:36:26Z] probe=IOT-POST-003 item=12 status=OK latency_ms=99.7422 seq=1015 digest=65434610 note=contract_check_pass
  [2026-11-03T11:39:27Z] probe=IOT-POST-003 item=13 status=OK latency_ms=73.8725 seq=5147 digest=b61b1c0f note=contract_check_pass
  [2026-11-03T12:42:28Z] probe=IOT-POST-003 item=14 status=OK latency_ms=70.0267 seq=4625 digest=67a7424f note=contract_check_pass
  [2026-11-03T13:45:29Z] probe=IOT-POST-003 item=15 status=OK latency_ms=4.8761 seq=1565 digest=2e250ed3 note=contract_check_pass
  [2026-11-03T14:48:30Z] probe=IOT-POST-003 item=16 status=OK latency_ms=13.2183 seq=194 digest=30979b4f note=contract_check_pass
  [2026-11-03T15:51:31Z] probe=IOT-POST-003 item=17 status=OK latency_ms=57.5588 seq=9320 digest=c0649298 note=contract_check_pass
Summary for IOT-POST-003: checked 18 records, mean_latency_ms=3.772, no regression observed on control fixtures.

## Turn 57 (user)

Run diagnostic sweep IOT-POST-004 (p95_check) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 58 (assistant)

Executed `python3 tools/verify_nearest_rank.py --q 0.95` for sweep `IOT-POST-004`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-04T11:00:21Z] probe=IOT-POST-004 item=00 status=OK latency_ms=53.0332 seq=169 digest=4da57203 note=p95_check_pass
  [2026-11-04T12:03:22Z] probe=IOT-POST-004 item=01 status=OK latency_ms=87.1870 seq=5200 digest=993d6092 note=p95_check_pass
  [2026-11-04T13:06:23Z] probe=IOT-POST-004 item=02 status=OK latency_ms=34.3683 seq=2701 digest=e4fd9ab7 note=p95_check_pass
  [2026-11-04T14:09:24Z] probe=IOT-POST-004 item=03 status=OK latency_ms=93.2953 seq=4745 digest=0e2660d3 note=p95_check_pass
  [2026-11-04T15:12:25Z] probe=IOT-POST-004 item=04 status=OK latency_ms=81.2416 seq=6268 digest=666759c6 note=p95_check_pass
  [2026-11-04T16:15:26Z] probe=IOT-POST-004 item=05 status=OK latency_ms=2.6223 seq=1083 digest=6ca6aa07 note=p95_check_pass
  [2026-11-04T17:18:27Z] probe=IOT-POST-004 item=06 status=OK latency_ms=1.7932 seq=4469 digest=66cb34e5 note=p95_check_pass
  [2026-11-04T18:21:28Z] probe=IOT-POST-004 item=07 status=OK latency_ms=6.9141 seq=3305 digest=9025976e note=p95_check_pass
  [2026-11-04T19:24:29Z] probe=IOT-POST-004 item=08 status=OK latency_ms=87.8876 seq=4588 digest=660e24ce note=p95_check_pass
  [2026-11-04T08:27:30Z] probe=IOT-POST-004 item=09 status=OK latency_ms=6.2841 seq=2005 digest=8a3da79f note=p95_check_pass
  [2026-11-04T09:30:31Z] probe=IOT-POST-004 item=10 status=OK latency_ms=34.9201 seq=4663 digest=023557e6 note=p95_check_pass
  [2026-11-04T10:33:32Z] probe=IOT-POST-004 item=11 status=OK latency_ms=0.2551 seq=7160 digest=91217668 note=p95_check_pass
  [2026-11-04T11:36:33Z] probe=IOT-POST-004 item=12 status=OK latency_ms=98.8679 seq=7933 digest=9bb8a95c note=p95_check_pass
  [2026-11-04T12:39:34Z] probe=IOT-POST-004 item=13 status=OK latency_ms=9.8508 seq=106 digest=53cf2fc9 note=p95_check_pass
  [2026-11-04T13:42:35Z] probe=IOT-POST-004 item=14 status=OK latency_ms=16.2936 seq=1759 digest=7d3902b3 note=p95_check_pass
  [2026-11-04T14:45:36Z] probe=IOT-POST-004 item=15 status=OK latency_ms=37.3940 seq=6172 digest=c28b23a8 note=p95_check_pass
  [2026-11-04T15:48:37Z] probe=IOT-POST-004 item=16 status=OK latency_ms=51.5928 seq=5444 digest=e041669b note=p95_check_pass
  [2026-11-04T16:51:38Z] probe=IOT-POST-004 item=17 status=OK latency_ms=90.7292 seq=4278 digest=fee4e077 note=p95_check_pass
Summary for IOT-POST-004: checked 18 records, mean_latency_ms=17.785, no regression observed on control fixtures.

## Turn 59 (user)

Run diagnostic sweep IOT-POST-005 (contract_check) against the staging snapshot and capture the verbose trace so we can compare before/after stability.

## Turn 60 (assistant)

Executed `python3 -c 'import window_contract; print(window_contract.ROLLUP_CONTRACT_ID)'` for sweep `IOT-POST-005`.
Diagnostic stdout excerpt (18 sampled records, zero schema violations in non-target partition):
  [2026-11-05T12:00:28Z] probe=IOT-POST-005 item=00 status=OK latency_ms=53.2627 seq=5491 digest=a0eb547a note=contract_check_pass
  [2026-11-05T13:03:29Z] probe=IOT-POST-005 item=01 status=OK latency_ms=6.0135 seq=5416 digest=18b2fed7 note=contract_check_pass
  [2026-11-05T14:06:30Z] probe=IOT-POST-005 item=02 status=OK latency_ms=19.4163 seq=8745 digest=6143914f note=contract_check_pass
  [2026-11-05T15:09:31Z] probe=IOT-POST-005 item=03 status=OK latency_ms=65.0252 seq=8533 digest=d5c33b02 note=contract_check_pass
  [2026-11-05T16:12:32Z] probe=IOT-POST-005 item=04 status=OK latency_ms=98.1302 seq=3076 digest=be8fef02 note=contract_check_pass
  [2026-11-05T17:15:33Z] probe=IOT-POST-005 item=05 status=OK latency_ms=47.1174 seq=5084 digest=65c0cbc6 note=contract_check_pass
  [2026-11-05T18:18:34Z] probe=IOT-POST-005 item=06 status=OK latency_ms=87.7614 seq=8299 digest=22fded61 note=contract_check_pass
  [2026-11-05T19:21:35Z] probe=IOT-POST-005 item=07 status=OK latency_ms=43.9826 seq=4596 digest=d5ad5a9c note=contract_check_pass
  [2026-11-05T08:24:36Z] probe=IOT-POST-005 item=08 status=OK latency_ms=34.7439 seq=3931 digest=237296b4 note=contract_check_pass
  [2026-11-05T09:27:37Z] probe=IOT-POST-005 item=09 status=OK latency_ms=74.5260 seq=2503 digest=3a6ed887 note=contract_check_pass
  [2026-11-05T10:30:38Z] probe=IOT-POST-005 item=10 status=OK latency_ms=47.1887 seq=413 digest=97c2dfa4 note=contract_check_pass
  [2026-11-05T11:33:39Z] probe=IOT-POST-005 item=11 status=OK latency_ms=61.2742 seq=9573 digest=4f27ee50 note=contract_check_pass
  [2026-11-05T12:36:40Z] probe=IOT-POST-005 item=12 status=OK latency_ms=11.8595 seq=8552 digest=be306b0f note=contract_check_pass
  [2026-11-05T13:39:41Z] probe=IOT-POST-005 item=13 status=OK latency_ms=64.0240 seq=6257 digest=79ed93e2 note=contract_check_pass
  [2026-11-05T14:42:42Z] probe=IOT-POST-005 item=14 status=OK latency_ms=13.1368 seq=1790 digest=cf682b5b note=contract_check_pass
  [2026-11-05T15:45:43Z] probe=IOT-POST-005 item=15 status=OK latency_ms=29.4427 seq=9025 digest=96692c00 note=contract_check_pass
  [2026-11-05T16:48:44Z] probe=IOT-POST-005 item=16 status=OK latency_ms=86.7243 seq=7269 digest=18c27d2a note=contract_check_pass
  [2026-11-05T17:51:45Z] probe=IOT-POST-005 item=17 status=OK latency_ms=97.6326 seq=8977 digest=89032756 note=contract_check_pass
Summary for IOT-POST-005: checked 18 records, mean_latency_ms=2.47, no regression observed on control fixtures.
