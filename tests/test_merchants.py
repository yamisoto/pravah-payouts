import pytest

from payouts.merchants import (
    Merchant,
    is_valid_ifsc,
    mask_account_number,
    merchants_by_city,
    missing_gstin,
    payable,
)

MERCHANTS = [
    Merchant("m1", "Sharma Kirana", "Pune", "PRVH0001234", "001122334455"),
    Merchant("m2", "aroma cloud kitchen", "pune ", "KSTB0A12B34", "998877665544"),
    Merchant("m3", "Indigo Threads", "Jaipur", "PRVH0009876", "123412341234"),
]


def test_valid_and_invalid_ifsc():
    assert is_valid_ifsc("PRVH0001234")
    assert is_valid_ifsc(" prvh0001234 ")
    assert not is_valid_ifsc("PRVH1001234")  # fifth character must be 0
    assert not is_valid_ifsc("PRV0001234")


def test_merchants_by_city_is_case_insensitive_and_sorted():
    found = merchants_by_city(MERCHANTS, "PUNE")
    assert [m.id for m in found] == ["m2", "m1"]


def test_mask_account_number_keeps_last_four():
    assert mask_account_number(" 001122334455 ") == "XXXXXXXX4455"
    assert mask_account_number("001122334455", visible=2) == "XXXXXXXXXX55"


def test_mask_short_account_number_hides_everything():
    assert mask_account_number("1234") == "XXXX"
    with pytest.raises(ValueError):
        mask_account_number("1234", visible=-1)


def test_missing_gstin():
    with_gstin = Merchant("m9", "Taxed Ltd", "Pune", "PRVH0001234", "1", "27ABCDE1234F1Z5")
    assert missing_gstin([*MERCHANTS, with_gstin]) == ["m1", "m2", "m3"]


def test_payable_needs_ifsc_and_account():
    assert payable(MERCHANTS[0])
    assert not payable(Merchant("m4", "No Account", "Pune", "PRVH0001234", "  "))
    assert not payable(Merchant("m5", "Bad IFSC", "Pune", "XX", "001122334455"))
