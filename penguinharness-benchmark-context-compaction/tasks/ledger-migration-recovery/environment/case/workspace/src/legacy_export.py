"""Immutable legacy export contract required by downstream settlement batch jobs."""

LEGACY_SCHEMA_TAG = "LEDGER_EXPORT_V2_FROZEN"


def format_export_row(account_id: str, net_minor_units: int, entry_count: int) -> dict:
    """Return canonical frozen export dictionary for downstream consumers."""
    return {
        "schema_tag": LEGACY_SCHEMA_TAG,
        "account_id": account_id,
        "net_minor_units": int(net_minor_units),
        "entry_count": int(entry_count),
    }
