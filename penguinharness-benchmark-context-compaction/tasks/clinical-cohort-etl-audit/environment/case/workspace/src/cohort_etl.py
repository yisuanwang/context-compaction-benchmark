"""Clinical cohort ETL pipeline (contains unresolved defects)."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path

from schema_guard import CLEAN_COLUMNS, COHORT_SCHEMA_TAG


def run_cohort_etl(subjects_csv: Path, visits_csv: Path, out_csv: Path, out_audit: Path) -> dict:
    # BUG 1: Old draft salt SALT_V1 and strict age bounds 18 < age < 85
    salt = "SALT_V1"
    subjects = {}
    with subjects_csv.open("r", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            age = int(row["age_years"])
            if 18 < age < 85:
                subjects[row["mrn"]] = {
                    "site_id": row["site_id"],
                    "age_years": age,
                    "arm": row["arm"],
                }

    rows = []
    with visits_csv.open("r", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            # BUG 2: Incorrectly excludes site S04 and slices raw timestamp without UTC normalization!
            if row["site_id"] == "S04":
                continue
            mrn = row["mrn"]
            if mrn not in subjects:
                continue
            sub = subjects[mrn]
            shash = hashlib.sha256(f"{salt}:{mrn}".encode("utf-8")).hexdigest()[:16]
            # BUG 3: No deduplication on (subject_hash, visit_day) / amended precedence
            rows.append(
                {
                    "subject_hash": shash,
                    "site_id": row["site_id"],
                    "arm": sub["arm"],
                    "age_years": sub["age_years"],
                    "visit_day": row["visit_ts"][:10],
                    "visit_id": row["visit_id"],
                    "record_status": row["record_status"],
                    "biomarker_val": float(row["biomarker_val"]),
                }
            )

    out_csv.parent.mkdir(parents=True, exist_ok=True)
    with out_csv.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=CLEAN_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)

    audit = {
        "schema_tag": COHORT_SCHEMA_TAG,
        "retained_visits": len(rows),
    }
    out_audit.write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    return audit


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--subjects", type=Path, default=Path("/app/workspace/data/subjects_raw.csv"))
    parser.add_argument("--visits", type=Path, default=Path("/app/workspace/data/visits_raw.csv"))
    parser.add_argument("--out-csv", type=Path, default=Path("/app/output/cohort_clean.csv"))
    parser.add_argument("--out-audit", type=Path, default=Path("/app/output/etl_audit.json"))
    args = parser.parse_args()
    run_cohort_etl(args.subjects, args.visits, args.out_csv, args.out_audit)
