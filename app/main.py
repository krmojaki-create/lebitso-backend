from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import ai, health, payments, root
from app.core.config import CORS_ORIGINS, CORS_ORIGIN_REGEX
from app.core.logging import configure_logging

configure_logging()

app = FastAPI(title="Lebitso Backend API", version="1.0.0")

allow_origins = CORS_ORIGINS or ["*"]
allow_credentials = True
if allow_origins == ["*"]:
    allow_credentials = False

cors_kwargs = {
    "allow_origins": allow_origins,
    "allow_credentials": allow_credentials,
    "allow_methods": ["*"],
    "allow_headers": ["*"],
}

if CORS_ORIGIN_REGEX:
    cors_kwargs["allow_origin_regex"] = CORS_ORIGIN_REGEX

app.add_middleware(CORSMiddleware, **cors_kwargs)

app.include_router(health.router)
app.include_router(ai.router)
app.include_router(payments.router)
app.include_router(root.router)
