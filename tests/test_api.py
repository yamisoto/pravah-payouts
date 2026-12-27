from fastapi.testclient import TestClient

from payouts.api import app

client = TestClient(app)


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_fee_quote():
    resp = client.get("/fees/quote", params={"amount_paise": 13_111, "method": "credit_card"})
    assert resp.status_code == 200
    assert resp.json()["mdr_paise"] == 236
    assert resp.json()["net_paise"] == 13_111 - 236 - 42


def test_fee_quote_unknown_method():
    resp = client.get("/fees/quote", params={"amount_paise": 100, "method": "cheque"})
    assert resp.status_code == 400
