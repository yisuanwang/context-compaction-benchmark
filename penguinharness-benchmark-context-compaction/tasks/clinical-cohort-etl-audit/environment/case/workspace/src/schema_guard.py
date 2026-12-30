"""Immutable de-identification schema guard for clinical cohort exports."""

COHORT_SCHEMA_TAG = "CLIN_COHORT_V4_DEID"
CLEAN_COLUMNS = [
    "subject_hash",
    "site_id",
    "arm",
    "age_years",
    "visit_day",
    "visit_id",
    "record_status",
    "biomarker_val",
]


def assert_no_raw_mrn(text: str) -> None:
    """Raise ValueError if raw MRN identifier pattern appears in serialized output."""
    if "MRN-" in text:
        raise ValueError("De-identification violation: raw MRN detected in output")
