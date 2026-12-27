"""Retry calls to partner-bank APIs with exponential backoff and jitter."""

from __future__ import annotations

import random
import time
from collections.abc import Callable
from typing import TypeVar

T = TypeVar("T")


class TransientBankError(RuntimeError):
    """A partner-bank error that is safe to retry (timeout, 503, rate limit)."""


def backoff_delay(attempt: int, base_delay: float, jitter: float) -> float:
    """Delay before retry number `attempt` (0-based): base * 2**attempt plus jitter * base."""
    return base_delay * (2**attempt) + jitter * base_delay


def call_with_retry(
    fn: Callable[[], T],
    *,
    attempts: int = 3,
    base_delay: float = 0.2,
    sleep: Callable[[float], None] = time.sleep,
    rng: Callable[[], float] = random.random,
) -> T:
    """Call fn, retrying TransientBankError up to `attempts` times in total."""
    if attempts < 1:
        raise ValueError("attempts must be at least 1")
    for attempt in range(attempts):
        try:
            return fn()
        except TransientBankError:
            if attempt == attempts - 1:
                raise
            sleep(backoff_delay(attempt, base_delay, rng()))
    raise AssertionError("unreachable")
