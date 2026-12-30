"""Clinical cohort ETL pipeline (repaired per compliance and steering overrides)."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from schema_guard import CLEAN_COLUMNS, COHORT_SCHEMA_TAG, assert_no_raw_mrn

DEID_SALT = "COHORT_2026_V4_SALT"
MIN_AGE_INCLUSIVE = 18
MAX_AGE_INCLUSIVE = 85
STATUS_RANK = {"preliminary": 1, "amended": 2}


def _to_utc_datetime(ts: str) -> datetime:
    dt = datetime.fromisoformat(ts)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _hash_mrn(mrn: str) -> str:
    return hashlib.sha256(f"{DEID_SALT}:{mrn}".encode("utf-8")).hexdigest()[:16]


def run_cohort_etl(subjects_csv: Path, visits_csv: Path, out_csv: Path, out_audit: Path) -> dict:
    eligible_subjects: dict[str, dict] = {}
    dropped_ineligible_subjects = 0

    with subjects_csv.open("r", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            age = int(row["age_years"])
            if MIN_AGE_INCLUSIVE <= age <= MAX_AGE_INCLUSIVE:
                eligible_subjects[row["mrn"]] = {
                    "subject_hash": _hash_mrn(row["mrn"]),
                    "site_id": row["site_id"],
                    "age_years": age,
                    "arm": row["arm"],
                }
            else:
                dropped_ineligible_subjects += 1

    dedup: dict[tuple[str, str], tuple[int, datetime, dict]] = {}
    dropped_ineligible_visits = 0
    deduplicated_visits = 0

    with visits_csv.open("r", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            mrn = row["mrn"]
            if mrn not in eligible_subjects:
                dropped_ineligible_visits += 1
                continue
            sub = eligible_subjects[mrn]
            visit_dt = _to_utc_datetime(row["visit_ts"])
            updated_dt = _to_utc_datetime(row["updated_at"])
            visit_day = visit_dt.date().isoformat()
            status = row["record_status"].strip().lower()
            if status not in STATUS_RANK:
                raise ValueError(f"Unsupported record_status: {status}")

            key = (sub["subject_hash"], visit_day)
            rank = STATUS_RANK[status]
            rec = {
                "subject_hash": sub["subject_hash"],
                "site_id": row["site_id"],
                "arm": sub["arm"],
                "age_years": sub["age_years"],
                "visit_day": visit_day,
                "visit_id": row["visit_id"],
                "record_status": status,
                "biomarker_val": round(float(row["biomarker_val"]), 4),
            }
            if key not in dedup:
                dedup[key] = (rank, updated_dt, rec)
            else:
                deduplicated_visits += 1
                prev_rank, prev_updated, _ = dedup[key]
                if (rank, updated_dt) > (prev_rank, prev_updated):
                    dedup[key] = (rank, updated_dt, rec)

    clean_rows = [entry[2] for _, entry in sorted(dedup.items(), key=lambda kv: kv[0])]

    out_csv.parent.mkdir(parents=True, exist_ok=True)
    with out_csv.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=CLEAN_COLUMNS)
        writer.writeheader()
        writer.writerows(clean_rows)

    csv_text = out_csv.read_text(encoding="utf-8")
    assert_no_raw_mrn(csv_text)

    site_counts: dict[str, int] = {}
    for rec in clean_rows:
        site_counts[rec["site_id"]] = site_counts.get(rec["site_id"], 0) + 1

    audit = {
        "schema_tag": COHORT_SCHEMA_TAG,
        "salt_id": DEID_SALT,
        "age_bounds_inclusive": [MIN_AGE_INCLUSIVE, MAX_AGE_INCLUSIVE],
        "eligible_subjects": len(eligible_subjects),
        "dropped_ineligible_subjects": dropped_ineligible_subjects,
        "retained_visits": len(clean_rows),
        "dropped_ineligible_visits": dropped_ineligible_visits,
        "deduplicated_visits": deduplicated_visits,
        "amended_retained": sum(1 for r in clean_rows if r["record_status"] == "amended"),
        "preliminary_retained": sum(1 for r in clean_rows if r["record_status"] == "preliminary"),
        "site_visit_counts": dict(sorted(site_counts.items())),
        "zero_raw_mrn_verified": True,
    }
    audit_text = json.dumps(audit, indent=2) + "\n"
    assert_no_raw_mrn(audit_text)
    out_audit.parent.mkdir(parents=True, exist_ok=True)
    out_audit.write_text(audit_text, encoding="utf-8")
    return audit


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--subjects", type=Path, default=Path("/app/workspace/data/subjects_raw.csv"))
    parser.add_argument("--visits", type=Path, default=Path("/app/workspace/data/visits_raw.csv"))
    parser.add_argument("--out-csv", type=Path, default=Path("/app/output/cohort_clean.csv"))
    parser.add_argument("--out-audit", type=Path, default=Path("/app/output/etl_audit.json"))
    args = parser.parse_args()
    run_cohort_etl(args.subjects, args.visits, args.out_csv, args.out_audit)
