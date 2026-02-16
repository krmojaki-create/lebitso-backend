from __future__ import annotations

from fastapi import APIRouter

from app.core.config import PUBLIC_API_URL

router = APIRouter()


@router.get("/")
async def root():
    return {
        "name": "Lebitso Backend API",
        "version": "1.0.0",
        "base_url": PUBLIC_API_URL,
        "endpoints": {
            "health": "GET /health",
            "generate_names": "POST /ai/name-generate",
            "describe_name": "POST /ai/name-describe",
            "generate_story": "POST /ai/story-generate",
            "paystack_webhook": "POST /webhooks/paystack",
            "payment_complete": "GET /payment/complete?reference=...",
        },
        "documentation": f"{PUBLIC_API_URL}/docs",
    }
