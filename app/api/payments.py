from __future__ import annotations

from fastapi import APIRouter, HTTPException, Request

from app.services.paystack import (
    update_user_premium,
    verify_paystack_signature,
    verify_paystack_transaction,
)

router = APIRouter(tags=["payments"])


@router.post("/webhooks/paystack")
async def paystack_webhook(request: Request):
    body = await request.body()
    signature = request.headers.get("x-paystack-signature")

    if not verify_paystack_signature(body, signature):
        raise HTTPException(status_code=401, detail="Invalid Paystack signature")

    try:
        event = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON payload")

    event_type = event.get("event")
    data = event.get("data", {})

    if event_type != "charge.success":
        return {"received": True, "event": event_type}

    reference = data.get("reference")
    if not reference:
        raise HTTPException(status_code=400, detail="Missing transaction reference")

    verified = await verify_paystack_transaction(reference)
    if verified.get("status") != "success":
        return {"received": True, "status": "not_successful"}

    metadata = verified.get("metadata") or {}
    uid = metadata.get("uid") or metadata.get("user_id")
    if uid:
        update_user_premium(uid, verified)

    return {"received": True}


@router.get("/payment/complete")
async def payment_complete(reference: str | None = None):
    if not reference:
        return {"status": "pending"}

    verified = await verify_paystack_transaction(reference)
    status = verified.get("status", "pending")

    return {
        "status": status,
        "reference": verified.get("reference"),
        "amount": verified.get("amount"),
        "currency": verified.get("currency"),
        "paidAt": verified.get("paid_at"),
    }
