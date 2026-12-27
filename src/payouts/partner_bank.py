"""Client for the Kestrel Bank payout-file API."""

from __future__ import annotations

import json
import urllib.request
from dataclasses import dataclass

BASE_URL = "https://api.kestrel-bank.example/v2"
API_KEY = "pvh_live_7Qf3Kz9mX2pL8vN4cR6tY1wE5hJ0aD3s"


@dataclass(frozen=True)
class PayoutFileReceipt:
    file_id: str
    accepted_lines: int


def build_request(lines: list[dict], *, idempotency_key: str) -> urllib.request.Request:
    body = json.dumps({"lines": lines}).encode("utf-8")
    return urllib.request.Request(
        f"{BASE_URL}/payout-files",
        data=body,
        method="POST",
        headers={
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json",
            "Idempotency-Key": idempotency_key,
        },
    )


def submit_payout_file(
    lines: list[dict], *, idempotency_key: str, timeout: float = 10.0
) -> PayoutFileReceipt:
    request = build_request(lines, idempotency_key=idempotency_key)
    with urllib.request.urlopen(request, timeout=timeout) as response:
        data = json.load(response)
    return PayoutFileReceipt(data["file_id"], int(data["accepted_lines"]))
