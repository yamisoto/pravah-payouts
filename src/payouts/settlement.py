"""T+1 settlement: when merchants get paid, and how a payout is sent to the bank."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date, timedelta

from payouts.fees import compute_fee


@dataclass(frozen=True)
class Capture:
    """One successful customer payment to a merchant."""

    merchant_id: str
    amount_paise: int
    method: str


@dataclass(frozen=True)
class PayoutLine:
    merchant_id: str
    gross_paise: int
    fees_paise: int
    net_paise: int
    settle_on: date


def settlement_date(captured_on: date, holidays: Iterable[date] = ()) -> date:
    """The next business day after capture (T+1), skipping weekends and bank holidays."""
    closed = set(holidays)
    day = captured_on + timedelta(days=1)
    while day.weekday() >= 5 or day in closed:
        day += timedelta(days=1)
    return day


def split_into_tranches(amount_paise: int, max_tranche_paise: int) -> list[int]:
    """Split a payout into bank transfers no larger than the rail's per-transfer cap."""
    if amount_paise <= 0 or max_tranche_paise <= 0:
        raise ValueError("amount and cap must be positive")
    tranches: list[int] = []
    remaining = amount_paise
    while remaining > 0:
        part = min(remaining, max_tranche_paise)
        tranches.append(part)
        remaining -= part
    return tranches


def build_payout_batch(
    captures: Iterable[Capture], captured_on: date, holidays: Iterable[date] = ()
) -> list[PayoutLine]:
    """One payout line per merchant: gross captures minus MDR and GST, sorted by merchant."""
    gross: dict[str, int] = defaultdict(int)
    fees: dict[str, int] = defaultdict(int)
    for capture in captures:
        fee = compute_fee(capture.amount_paise, capture.method)
        gross[capture.merchant_id] += capture.amount_paise
        fees[capture.merchant_id] += fee.total_fee_paise
    settle_on = settlement_date(captured_on, holidays)
    return [
        PayoutLine(
            merchant_id=merchant_id,
            gross_paise=gross[merchant_id],
            fees_paise=fees[merchant_id],
            net_paise=gross[merchant_id] - fees[merchant_id],
            settle_on=settle_on,
        )
        for merchant_id in sorted(gross)
    ]
