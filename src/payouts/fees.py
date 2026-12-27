"""Merchant discount rate (MDR) and GST on the MDR, in integer paise.

Every amount in this module is an integer number of paise (1 rupee = 100 paise).
Rates are Decimals so that 1.80% is exactly 1.80%, and every rounding step is
half-up, as agreed with the partner banks.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

MDR_RATES: dict[str, Decimal] = {
    "upi": Decimal("0"),
    "debit_card": Decimal("0.0040"),
    "netbanking": Decimal("0.0120"),
    "credit_card": Decimal("0.0180"),
}
GST_RATE = Decimal("0.18")


class UnknownPaymentMethod(ValueError):
    """The payment method has no MDR rate configured."""


@dataclass(frozen=True)
class FeeBreakdown:
    amount_paise: int
    mdr_paise: int
    gst_paise: int

    @property
    def total_fee_paise(self) -> int:
        return self.mdr_paise + self.gst_paise

    @property
    def net_paise(self) -> int:
        """What the merchant receives for this payment."""
        return self.amount_paise - self.total_fee_paise


def round_paise(value: Decimal) -> int:
    """Round a fractional paise amount half-up to whole paise."""
    return int(value.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def late_payout_compensation(amount_paise: int, days_late: int) -> int:
    """Compensation owed for a payout that settled `days_late` business days late.

    The first late day is a grace day. From the second day we owe 0.05% of the
    amount per day, capped at 1% of the amount, and at least 100 paise once
    compensation applies.
    """
    if days_late <= 1 or amount_paise <= 0:
        return 0
    owed = round_paise(Decimal(amount_paise) * Decimal("0.0005") * (days_late - 1))
    cap = round_paise(Decimal(amount_paise) * Decimal("0.01"))
    return max(min(owed, cap), 100)


def compute_fee(amount_paise: int, method: str) -> FeeBreakdown:
    """MDR for one payment, plus 18% GST charged on the MDR."""
    if amount_paise < 0:
        raise ValueError("amount_paise must not be negative")
    try:
        rate = MDR_RATES[method]
    except KeyError:
        raise UnknownPaymentMethod(method) from None
    mdr = round_paise(Decimal(amount_paise) * rate)
    gst = round_paise(Decimal(mdr) * GST_RATE)
    return FeeBreakdown(amount_paise=amount_paise, mdr_paise=mdr, gst_paise=gst)
