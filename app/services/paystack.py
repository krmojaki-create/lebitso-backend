from __future__ import annotations

from datetime import datetime

import hmac
import hashlib
import httpx
import logging
from fastapi import HTTPException

from app.core.config import PAYSTACK_BASE_URL, PAYSTACK_SECRET_KEY
from app.core.firebase import firebase_initialized, db

logger = logging.getLogger(__name__)


def verify_paystack_signature(body: bytes, signature: str | None) -> bool:
    if not signature or not PAYSTACK_SECRET_KEY:
        return False
    computed = hmac.new(
        PAYSTACK_SECRET_KEY.encode("utf-8"),
        body,
        hashlib.sha512,
    ).hexdigest()
    return hmac.compare_digest(computed, signature)


async def verify_paystack_transaction(reference: str) -> dict:
    if not PAYSTACK_SECRET_KEY:
        raise HTTPException(status_code=500, detail="Paystack secret key not configured")

    url = f"{PAYSTACK_BASE_URL}/transaction/verify/{reference}"
    headers = {"Authorization": f"Bearer {PAYSTACK_SECRET_KEY}"}

    async with httpx.AsyncClient(timeout=15.0) as client_http:
        response = await client_http.get(url, headers=headers)

    if response.status_code != 200:
        raise HTTPException(status_code=502, detail="Failed to verify Paystack transaction")

    payload = response.json()
    if not payload.get("status"):
        raise HTTPException(status_code=400, detail=payload.get("message", "Verification failed"))

    return payload.get("data", {})


def update_user_premium(uid: str, payment_data: dict) -> None:
    if not firebase_initialized:
        return

    try:
        db.collection("users").document(uid).set(
            {
                "premium": True,
                "payment": {
                    "provider": "paystack",
                    "reference": payment_data.get("reference"),
                    "status": payment_data.get("status"),
                    "amount": payment_data.get("amount"),
                    "currency": payment_data.get("currency"),
                    "paidAt": payment_data.get("paid_at"),
                    "channel": payment_data.get("channel"),
                },
                "updatedAt": datetime.now().isoformat(),
            },
            merge=True,
        )
    except Exception as exc:
        logger.warning(
            "Failed to update premium user",
            extra={"uid": uid, "error": str(exc)},
        )
