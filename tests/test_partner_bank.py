from payouts.partner_bank import build_request


def test_request_carries_idempotency_key_and_json_body():
    lines = [{"merchant_id": "m1", "amount_paise": 100}]
    req = build_request(lines, idempotency_key="batch-2026-12-21")
    assert req.get_method() == "POST"
    assert req.get_header("Idempotency-key") == "batch-2026-12-21"
    assert req.get_header("Content-type") == "application/json"
    assert b"m1" in req.data
