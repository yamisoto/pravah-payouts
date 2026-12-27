"""Small internal HTTP API used by the ops dashboard."""

from __future__ import annotations

from fastapi import FastAPI, HTTPException, Query

from payouts.fees import UnknownPaymentMethod, compute_fee

app = FastAPI(title="Pravah Payouts (internal)")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/fees/quote")
def fee_quote(amount_paise: int = Query(ge=0), method: str = Query()) -> dict[str, int]:
    try:
        fee = compute_fee(amount_paise, method)
    except UnknownPaymentMethod:
        raise HTTPException(status_code=400, detail=f"unknown payment method: {method}") from None
    return {
        "amount_paise": fee.amount_paise,
        "mdr_paise": fee.mdr_paise,
        "gst_paise": fee.gst_paise,
        "net_paise": fee.net_paise,
    }
