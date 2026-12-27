"""SQLite storage for merchants and payouts. The schema lives in migrations/*.sql."""

from __future__ import annotations

import sqlite3
from datetime import date
from pathlib import Path

from payouts.merchants import Merchant

MIGRATIONS_DIR = Path(__file__).resolve().parents[2] / "migrations"


def connect(path: str = ":memory:") -> sqlite3.Connection:
    conn = sqlite3.connect(path)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def apply_migrations(conn: sqlite3.Connection, directory: Path = MIGRATIONS_DIR) -> list[str]:
    """Apply every not-yet-applied NNNN_*.sql file in name order. Returns the names applied."""
    conn.execute("CREATE TABLE IF NOT EXISTS schema_migrations (name TEXT PRIMARY KEY)")
    done = {row[0] for row in conn.execute("SELECT name FROM schema_migrations")}
    applied = []
    for path in sorted(directory.glob("[0-9][0-9][0-9][0-9]_*.sql")):
        if path.name in done:
            continue
        with conn:
            conn.executescript(path.read_text(encoding="utf-8"))
            conn.execute("INSERT INTO schema_migrations (name) VALUES (?)", (path.name,))
        applied.append(path.name)
    return applied


def add_merchant(conn: sqlite3.Connection, merchant: Merchant) -> None:
    with conn:
        conn.execute(
            "INSERT INTO merchants (id, name, city, ifsc, account_number, gstin)"
            " VALUES (?, ?, ?, ?, ?, ?)",
            (
                merchant.id,
                merchant.name,
                merchant.city,
                merchant.ifsc,
                merchant.account_number,
                merchant.gstin,
            ),
        )


def schedule_payout(
    conn: sqlite3.Connection, merchant_id: str, amount_paise: int, settle_on: date
) -> int:
    with conn:
        cursor = conn.execute(
            "INSERT INTO payouts (merchant_id, amount_paise, settle_on) VALUES (?, ?, ?)",
            (merchant_id, amount_paise, settle_on.isoformat()),
        )
    return int(cursor.lastrowid)


def search_merchants_by_name(conn: sqlite3.Connection, fragment: str) -> list[str]:
    """IDs of merchants whose name contains the fragment, for the ops search box."""
    query = f"SELECT id FROM merchants WHERE name LIKE '%{fragment}%' ORDER BY name"
    return [row[0] for row in conn.execute(query)]


def payouts_for_merchant(conn: sqlite3.Connection, merchant_id: str) -> list[tuple[int, str]]:
    """(amount_paise, settle_on) for one merchant, oldest first."""
    rows = conn.execute(
        "SELECT amount_paise, settle_on FROM payouts WHERE merchant_id = ? ORDER BY id",
        (merchant_id,),
    )
    return [(int(amount), settle_on) for amount, settle_on in rows]
