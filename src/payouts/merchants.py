"""Merchant records and the checks we run before paying a merchant out."""

from __future__ import annotations

import csv
import re
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path

# 4 letters (bank), a literal 0, then 6 letters or digits (branch).
IFSC_PATTERN = re.compile(r"^[A-Z]{4}0[A-Z0-9]{6}$")


@dataclass(frozen=True)
class Merchant:
    id: str
    name: str
    city: str
    ifsc: str
    account_number: str
    gstin: str | None = None


def is_valid_ifsc(code: str) -> bool:
    return bool(IFSC_PATTERN.fullmatch(code.strip().upper()))


def merchants_by_city(merchants: Iterable[Merchant], city: str) -> list[Merchant]:
    """Merchants in a city (case-insensitive), sorted by name, for the ops dashboard."""
    wanted = city.strip().casefold()
    found = [m for m in merchants if m.city.strip().casefold() == wanted]
    return sorted(found, key=lambda m: m.name.casefold())


def mask_account_number(account_number: str, visible: int = 4) -> str:
    """Hide all but the last `visible` digits, e.g. XXXXXXXX4455."""
    if visible < 0:
        raise ValueError("visible must not be negative")
    digits = account_number.strip()
    if len(digits) <= visible:
        return "X" * len(digits)
    return "X" * (len(digits) - visible) + digits[-visible:]


def load_branch_directory(path: Path) -> dict[str, str]:
    """IFSC -> branch city, from a CSV with columns ifsc,bank,branch,city."""
    with path.open(newline="", encoding="utf-8") as handle:
        return {row["ifsc"].upper(): row["city"] for row in csv.DictReader(handle)}


def payable(merchant: Merchant) -> bool:
    """A merchant can be paid out only with a valid IFSC and a non-empty account number."""
    return is_valid_ifsc(merchant.ifsc) and bool(merchant.account_number.strip())
