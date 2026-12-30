"""Ledger v2 -> v3 migration script (contains unresolved defects from incident session)."""

from __future__ import annotations

import sqlite3
from pathlib import Path


def migrate_ledger(sql_path: Path, db_path: Path) -> dict:
    """Build SQLite ledger database from raw SQL dump and migrate to v3."""
    if db_path.exists():
        db_path.unlink()
    conn = sqlite3.connect(str(db_path))
    try:
        conn.executescript(sql_path.read_text(encoding="utf-8"))
        # BUG 1: Missing schema_version='v3', missing UNIQUE constraint on idempotency_key,
        # and uses FLOAT instead of integer currency_minor_units.
        conn.execute(
            """
            CREATE TABLE journal_entries (
                entry_id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_id TEXT NOT NULL,
                idempotency_key TEXT NOT NULL,
                account_id TEXT NOT NULL,
                event_type TEXT NOT NULL,
                gross_float REAL NOT NULL,
                fee_float REAL NOT NULL,
                net_float REAL NOT NULL
            )
            """
        )
        rows = conn.execute(
            "SELECT event_id, idempotency_key, account_id, event_type, gross_amount_str, fee_rate_str "
            "FROM raw_events ORDER BY created_at ASC, event_id ASC"
        ).fetchall()
        inserted = 0
        for event_id, ik, acc, etype, gross_s, rate_s in rows:
            # BUG 2: Uses naive binary float arithmetic, does not reject negative reversals or duplicates!
            gross = float(gross_s)
            fee = round(gross * float(rate_s), 2)
            net = gross - fee if etype == "CREDIT" else -gross
            conn.execute(
                "INSERT INTO journal_entries "
                "(event_id, idempotency_key, account_id, event_type, gross_float, fee_float, net_float) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                (event_id, ik, acc, etype, gross, fee, net),
            )
            inserted += 1
        conn.commit()
        return {"schema_version": "v2", "inserted": inserted, "rejected": []}
    finally:
        conn.close()
