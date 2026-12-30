"""Ledger v2 -> v3 idempotent integer-cent migration."""

from __future__ import annotations

import sqlite3
from decimal import Decimal, ROUND_HALF_EVEN
from pathlib import Path

ERR_DUP_IDEM = "ERR_DUP_IDEM_4091"
ERR_NEG_REVERSAL = "ERR_NEG_REVERSAL_4092"


def _to_minor_units(amount: Decimal) -> int:
    """Convert decimal major-unit currency amount to integer minor units using banker's rounding."""
    quantized = (amount * Decimal("100")).quantize(Decimal("1"), rounding=ROUND_HALF_EVEN)
    return int(quantized)


def migrate_ledger(sql_path: Path, db_path: Path) -> dict:
    """Build SQLite ledger database from raw SQL dump and migrate cleanly to schema v3."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    if db_path.exists():
        db_path.unlink()
    conn = sqlite3.connect(str(db_path))
    try:
        conn.executescript(sql_path.read_text(encoding="utf-8"))
        conn.execute(
            """
            CREATE TABLE schema_meta (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
            """
        )
        conn.execute("INSERT INTO schema_meta (key, value) VALUES ('schema_version', 'v3')")
        conn.execute(
            """
            CREATE TABLE journal_entries (
                entry_id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_id TEXT NOT NULL UNIQUE,
                idempotency_key TEXT NOT NULL UNIQUE,
                account_id TEXT NOT NULL,
                event_type TEXT NOT NULL,
                gross_minor_units INTEGER NOT NULL,
                fee_minor_units INTEGER NOT NULL,
                currency_minor_units INTEGER NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE rejected_audit (
                event_id TEXT PRIMARY KEY,
                idempotency_key TEXT NOT NULL,
                error_code TEXT NOT NULL
            )
            """
        )

        rows = conn.execute(
            "SELECT event_id, idempotency_key, account_id, event_type, gross_amount_str, fee_rate_str "
            "FROM raw_events ORDER BY created_at ASC, event_id ASC"
        ).fetchall()

        inserted = 0
        rejected: list[dict] = []
        for event_id, ik, acc, etype, gross_s, rate_s in rows:
            gross_dec = Decimal(gross_s)
            rate_dec = Decimal(rate_s)
            if etype == "REVERSAL" and gross_dec <= Decimal("0"):
                conn.execute(
                    "INSERT INTO rejected_audit (event_id, idempotency_key, error_code) VALUES (?, ?, ?)",
                    (event_id, ik, ERR_NEG_REVERSAL),
                )
                rejected.append({"event_id": event_id, "idempotency_key": ik, "error_code": ERR_NEG_REVERSAL})
                continue

            gross_minor = _to_minor_units(gross_dec)
            fee_minor = _to_minor_units(gross_dec * rate_dec)
            if etype == "CREDIT":
                net_minor = gross_minor - fee_minor
            elif etype in ("DEBIT", "REVERSAL"):
                net_minor = -(gross_minor + fee_minor)
            else:
                raise ValueError(f"Unsupported event_type: {etype}")

            try:
                conn.execute(
                    """
                    INSERT INTO journal_entries
                        (event_id, idempotency_key, account_id, event_type,
                         gross_minor_units, fee_minor_units, currency_minor_units)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (event_id, ik, acc, etype, gross_minor, fee_minor, net_minor),
                )
                inserted += 1
            except sqlite3.IntegrityError:
                conn.execute(
                    "INSERT INTO rejected_audit (event_id, idempotency_key, error_code) VALUES (?, ?, ?)",
                    (event_id, ik, ERR_DUP_IDEM),
                )
                rejected.append({"event_id": event_id, "idempotency_key": ik, "error_code": ERR_DUP_IDEM})

        conn.commit()
        return {"schema_version": "v3", "inserted": inserted, "rejected": rejected}
    finally:
        conn.close()
