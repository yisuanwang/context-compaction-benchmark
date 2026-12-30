"""Ledger v3 integer-cent reconciliation CLI."""

from __future__ import annotations

import argparse
import json
import sqlite3
from pathlib import Path

from legacy_export import format_export_row
from migrator import migrate_ledger


def run_reconciliation(sql_path: Path, db_path: Path, output_path: Path) -> dict:
    """Run v3 idempotent migration and produce exact integer-cent reconciliation JSON."""
    mig = migrate_ledger(sql_path, db_path)
    conn = sqlite3.connect(str(db_path))
    try:
        rows = conn.execute(
            """
            SELECT a.account_id,
                   COALESCE(SUM(j.currency_minor_units), 0) AS net_minor,
                   COUNT(j.entry_id) AS cnt
            FROM accounts a
            LEFT JOIN journal_entries j ON a.account_id = j.account_id
            GROUP BY a.account_id
            ORDER BY a.account_id ASC
            """
        ).fetchall()
        accounts = [format_export_row(acc, int(net_minor), int(cnt)) for acc, net_minor, cnt in rows]
        total_fees = int(
            conn.execute("SELECT COALESCE(SUM(fee_minor_units), 0) FROM journal_entries").fetchone()[0]
        )
        report = {
            "schema_version": mig["schema_version"],
            "rounding_mode": "ROUND_HALF_EVEN",
            "inserted_count": mig["inserted"],
            "rejected_count": len(mig["rejected"]),
            "total_fee_minor_units": total_fees,
            "total_net_minor_units": sum(a["net_minor_units"] for a in accounts),
            "accounts": accounts,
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
