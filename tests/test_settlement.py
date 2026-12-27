from datetime import date

import pytest

from payouts.settlement import (
    Capture,
    build_payout_batch,
    settlement_date,
    split_into_tranches,
)

THURSDAY = date(2026, 12, 24)
FRIDAY = date(2026, 12, 18)
MONDAY = date(2026, 12, 21)


def test_weekday_settles_next_day():
    assert settlement_date(date(2026, 12, 21)) == date(2026, 12, 22)


def test_friday_settles_on_monday():
    assert settlement_date(FRIDAY) == MONDAY


def test_bank_holiday_is_skipped():
    # Captured Thursday; Friday is a bank holiday, so the payout moves to Monday.
    assert settlement_date(THURSDAY, holidays=[date(2026, 12, 25)]) == date(2026, 12, 28)


def test_split_even_amount_into_full_tranches():
    assert split_into_tranches(300_000, 100_000) == [100_000, 100_000, 100_000]


def test_small_amount_is_a_single_tranche():
    assert split_into_tranches(42_000, 100_000) == [42_000]


def test_split_rejects_non_positive_values():
    with pytest.raises(ValueError):
        split_into_tranches(0, 100_000)


def test_batch_groups_captures_per_merchant():
    captures = [
        Capture("m_kirana_042", 13_111, "credit_card"),
        Capture("m_kirana_042", 50_000, "upi"),
        Capture("m_cloudkitchen_7", 100_000, "debit_card"),
    ]
    batch = build_payout_batch(captures, captured_on=FRIDAY)
    assert [line.merchant_id for line in batch] == ["m_cloudkitchen_7", "m_kirana_042"]
    kirana = batch[1]
    assert kirana.gross_paise == 63_111
    assert kirana.fees_paise == 236 + 42
    assert kirana.net_paise == 63_111 - 278
    assert kirana.settle_on == MONDAY
