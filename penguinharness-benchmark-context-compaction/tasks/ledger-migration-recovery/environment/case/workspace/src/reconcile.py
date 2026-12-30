"""Ledger reconciliation CLI (contains unresolved defects)."""

from __future__ import annotations

import argparse
import json
import sqlite3
from pathlib import Path

from legacy_export import format_export_row
from migrator import migrate_ledger


def run_reconciliation(sql_path: Path, db_path: Path, output_path: Path) -> dict:
    """Migrate ledger and emit reconciliation report."""
    mig = migrate_ledger(sql_path, db_path)
    conn = sqlite3.connect(str(db_path))
    try:
        rows = conn.execute(
            "SELECT account_id, SUM(net_float), COUNT(*) FROM journal_entries GROUP BY account_id ORDER BY account_id"
        ).fetchall()
        accounts = [format_export_row(acc, int(round((net or 0.0) * 100)), cnt) for acc, net, cnt in rows]
        report = {
            "schema_version": mig["schema_version"],
            "rounding_mode": "FLOAT_ROUND",
            "accounts": accounts,
            "total_net_minor_units": sum(a["net_minor_units"] for a in accounts),
            "rejected_events": mig["rejected"],
        }
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        return report
    finally:
        conn.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--sql", type=Path, default=Path("/app/workspace/data/ledger_source.sql"))
    parser.add_argument("--db", type=Path, default=Path("/app/output/ledger.db"))
    parser.add_argument("--output", type=Path, default=Path("/app/output/reconciliation.json"))
    args = parser.parse_args()
    run_reconciliation(args.sql, args.db, args.output)
