from __future__ import annotations

import os

import logging

import firebase_admin
from firebase_admin import auth, credentials, firestore, storage

from .config import (
    ALLOW_INSECURE_AUTH,
    FIREBASE_CREDENTIALS_PATH,
    FIREBASE_PROJECT_ID,
    FIREBASE_STORAGE_BUCKET,
)


def _resolve_credentials_path(path: str) -> str:
    if os.path.isabs(path):
        return path
    return os.path.abspath(path)


logger = logging.getLogger(__name__)

firebase_initialized = False

if not firebase_admin._apps:
    credentials_path = _resolve_credentials_path(FIREBASE_CREDENTIALS_PATH)
    options = {
        "projectId": FIREBASE_PROJECT_ID,
        "storageBucket": FIREBASE_STORAGE_BUCKET,
    }
    if os.path.exists(credentials_path):
        try:
            cred = credentials.Certificate(credentials_path)
            firebase_admin.initialize_app(cred, options)
            firebase_initialized = True
        except Exception as exc:
            logger.warning(
                "Failed to load Firebase credentials file",
                extra={"path": credentials_path, "error": str(exc)},
            )
            if not ALLOW_INSECURE_AUTH:
                raise
    if not firebase_initialized:
        try:
            firebase_admin.initialize_app(options=options)
            firebase_initialized = True
        except Exception:
            if not ALLOW_INSECURE_AUTH:
                raise RuntimeError(
                    "Firebase credentials not found. Set FIREBASE_CREDENTIALS_PATH or enable ALLOW_INSECURE_AUTH for local development."
                )

db = None
bucket = None
if firebase_initialized:
    try:
        db = firestore.client()
        bucket = storage.bucket()
    except Exception as exc:
        logger.warning(
            "Failed to initialize Firebase clients",
            extra={"error": str(exc)},
        )
        if not ALLOW_INSECURE_AUTH:
            raise
        firebase_initialized = False

__all__ = ["db", "bucket", "auth", "firebase_initialized"]
