from __future__ import annotations

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]

APP_ENV = os.getenv("APP_ENV", "development").lower()
ENV = os.getenv("ENV", APP_ENV)
ALLOW_INSECURE_AUTH = os.getenv("ALLOW_INSECURE_AUTH", "").lower() in {
    "1",
    "true",
    "yes",
}

FIREBASE_CREDENTIALS_PATH = os.getenv(
    "FIREBASE_CREDENTIALS_PATH",
    str(BASE_DIR / "firebase-service-account.json"),
)
FIREBASE_PROJECT_ID = os.getenv("FIREBASE_PROJECT_ID", "bitso-c8894")
FIREBASE_STORAGE_BUCKET = os.getenv(
    "FIREBASE_STORAGE_BUCKET",
    "bitso-c8894.appspot.com",
)

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4")

PAYSTACK_SECRET_KEY = os.getenv("PAYSTACK_SECRET_KEY")
PAYSTACK_PUBLIC_KEY = os.getenv("PAYSTACK_PUBLIC_KEY")
PAYSTACK_BASE_URL = os.getenv("PAYSTACK_BASE_URL", "https://api.paystack.co")

PUBLIC_API_URL = os.getenv("PUBLIC_API_URL", "https://api.lebitso.app")

_cors_origins = os.getenv(
    "CORS_ORIGINS",
    "*",  # Allow all origins for development
)
CORS_ORIGIN_REGEX = os.getenv("CORS_ORIGIN_REGEX", "")

# Allow wildcard for development, parse list for production
if _cors_origins == "*":
    CORS_ORIGINS = ["*"]
else:
    CORS_ORIGINS = [origin.strip() for origin in _cors_origins.split(",") if origin.strip()]


class Settings:
    OPENAI_API_KEY = OPENAI_API_KEY
    PAYSTACK_SECRET_KEY = PAYSTACK_SECRET_KEY
    ENV = ENV
    PUBLIC_API_URL = PUBLIC_API_URL
    CORS_ORIGINS = CORS_ORIGINS
    CORS_ORIGIN_REGEX = CORS_ORIGIN_REGEX


settings = Settings()
