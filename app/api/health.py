from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter

from app.core.firebase import firebase_initialized

router = APIRouter()


@router.get("/health")
async def health():
    return {
        "status": "ok",
        "timestamp": datetime.now().isoformat(),
        "service": "Lebitso Backend API",
        "firebase_initialized": firebase_initialized,
    }
