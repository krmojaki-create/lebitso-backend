from __future__ import annotations

from fastapi import Header, HTTPException
from firebase_admin import auth

from .config import ALLOW_INSECURE_AUTH
from .firebase import firebase_initialized


def get_current_user(authorization: str | None = Header(None)):
    if not firebase_initialized:
        if ALLOW_INSECURE_AUTH:
            return {"uid": "dev-user", "email": "dev@local"}
        raise HTTPException(status_code=503, detail="Authentication not configured")

    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid auth header")

    token = authorization.replace("Bearer ", "", 1)
    try:
        decoded = auth.verify_id_token(token)
        return decoded
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")
