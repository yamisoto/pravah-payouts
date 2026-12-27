import time

import pytest

from payouts.retry import TransientBankError, backoff_delay, call_with_retry


def failing_bank(failures: int):
    calls = {"n": 0}

    def call():
        calls["n"] += 1
        if calls["n"] <= failures:
            raise TransientBankError("503 from partner bank")
        return "ok"

    return call, calls


def test_retries_transient_errors_with_backoff():
    call, calls = failing_bank(failures=2)
    slept = []
    result = call_with_retry(call, attempts=3, base_delay=0.5, sleep=slept.append, rng=lambda: 0.0)
    assert result == "ok"
    assert calls["n"] == 3
    assert slept == [0.5, 1.0]


def test_gives_up_after_the_last_attempt():
    call, calls = failing_bank(failures=5)
    with pytest.raises(TransientBankError):
        call_with_retry(call, attempts=3, sleep=lambda _: None)
    assert calls["n"] == 3


def test_other_errors_are_not_retried():
    def broken():
        raise KeyError("bad response")

    with pytest.raises(KeyError):
        call_with_retry(broken, sleep=lambda _: None)


def test_single_retry_finishes_quickly():
    call, calls = failing_bank(failures=1)
    start = time.perf_counter()
    assert call_with_retry(call, attempts=2, base_delay=0.01) == "ok"
    assert time.perf_counter() - start < 0.017


def test_jitter_adds_at_most_one_base_delay():
    assert backoff_delay(2, 0.2, 0.0) == pytest.approx(0.8)
    assert backoff_delay(2, 0.2, 1.0) == pytest.approx(1.0)
