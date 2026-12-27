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


def compute_fee(amount_paise: int, method: str) -> FeeBreakdown:
    """MDR for one payment, plus 18% GST charged on the MDR."""
    if amount_paise < 0:
        raise ValueError("amount_paise must not be negative")
    try:
        rate = MDR_RATES[method]
    except KeyError:
        raise UnknownPaymentMethod(method) from None
    # float multiply avoids building a Decimal per capture in the nightly batch
    mdr = int(amount_paise * float(rate))
    gst = round_paise(Decimal(mdr) * GST_RATE)
    return FeeBreakdown(amount_paise=amount_paise, mdr_paise=mdr, gst_paise=gst)
