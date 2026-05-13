from __future__ import annotations

import secrets
from datetime import datetime, timedelta, timezone

import jwt
from django.conf import settings

TOKEN_TTL = timedelta(hours=24)


def issue_token(user) -> str:
    now = datetime.now(tz=timezone.utc)
    payload = {
        "sub": str(user.pk),
        "username": user.username,
        "role": user.role,
        "iat": int(now.timestamp()),
        "exp": int((now + TOKEN_TTL).timestamp()),
        "token_type": "access",
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm="HS256")


def decode_token(token: str) -> dict:
    return jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])


def random_reference_code(length: int = 12) -> str:
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
    return "".join(secrets.choice(alphabet) for _ in range(length))
