import pytest

from payouts.fees import UnknownPaymentMethod, compute_fee


def test_credit_card_mdr_rounds_half_up():
    # 13,111 paise x 1.80% = 235.998 paise -> 236 paise, GST 18% of 236 = 42.48 -> 42
    fee = compute_fee(13_111, "credit_card")
    assert fee.mdr_paise == 236
    assert fee.gst_paise == 42


def test_netbanking_exact_half_rounds_up():
    # 125 paise x 1.20% = 1.5 paise -> 2 paise
    assert compute_fee(125, "netbanking").mdr_paise == 2


def test_upi_is_free():
    fee = compute_fee(250_000, "upi")
    assert fee.total_fee_paise == 0
    assert fee.net_paise == 250_000


def test_net_is_amount_minus_mdr_and_gst():
    fee = compute_fee(100_000, "debit_card")  # 0.40% -> 400 paise, GST 72 paise
    assert (fee.mdr_paise, fee.gst_paise) == (400, 72)
    assert fee.net_paise == 100_000 - 472


def test_unknown_method_is_rejected():
    with pytest.raises(UnknownPaymentMethod):
        compute_fee(1_000, "cheque")


def test_negative_amount_is_rejected():
    with pytest.raises(ValueError):
        compute_fee(-1, "upi")
