import sqlite3
from datetime import date

import pytest

from payouts.db import (
    add_merchant,
    apply_migrations,
    connect,
    payouts_for_merchant,
    schedule_payout,
    search_merchants_by_name,
)
from payouts.merchants import Merchant


@pytest.fixture
def conn():
    connection = connect()
    apply_migrations(connection)
    yield connection
    connection.close()


def test_migrations_apply_once_in_order():
    connection = connect()
    assert apply_migrations(connection) == ["0001_create_merchants.sql", "0002_create_payouts.sql"]
    assert apply_migrations(connection) == []


def test_payouts_are_stored_per_merchant(conn):
    add_merchant(conn, Merchant("m1", "Sharma Kirana", "Pune", "PRVH0001234", "001122334455"))
    schedule_payout(conn, "m1", 62_833, date(2026, 12, 21))
    schedule_payout(conn, "m1", 10_000, date(2026, 12, 22))
    assert payouts_for_merchant(conn, "m1") == [(62_833, "2026-12-21"), (10_000, "2026-12-22")]


def test_search_merchants_by_name(conn):
    add_merchant(conn, Merchant("m1", "Sharma Kirana", "Pune", "PRVH0001234", "1"))
    add_merchant(conn, Merchant("m2", "Aroma Kitchen", "Pune", "PRVH0001234", "2"))
    assert search_merchants_by_name(conn, "Kirana") == ["m1"]


def test_payout_needs_a_known_merchant_and_positive_amount(conn):
    with pytest.raises(sqlite3.IntegrityError):
        schedule_payout(conn, "missing", 100, date(2026, 12, 21))
    add_merchant(conn, Merchant("m1", "Sharma Kirana", "Pune", "PRVH0001234", "001122334455"))
    with pytest.raises(sqlite3.IntegrityError):
        schedule_payout(conn, "m1", 0, date(2026, 12, 21))
