from __future__ import annotations

import base64
import os
from pathlib import Path

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from django.conf import settings


def _key_path() -> Path:
    return settings.BASE_DIR / "var" / "aes256.key"


def load_key() -> bytes:
    path = _key_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_bytes(os.urandom(32))
    key = path.read_bytes()
    if len(key) != 32:
        key = base64.urlsafe_b64decode(key)
    if len(key) != 32:
        raise ValueError("AES-256 key must be 32 bytes")
    return key


def encrypt_text(value: str) -> str:
    if value == "":
        return ""
    aesgcm = AESGCM(load_key())
    nonce = os.urandom(12)
    encrypted = aesgcm.encrypt(nonce, value.encode("utf-8"), None)
    return base64.urlsafe_b64encode(nonce + encrypted).decode("ascii")


def decrypt_text(token: str) -> str:
    if token == "":
        return ""
    raw = base64.urlsafe_b64decode(token.encode("ascii"))
    nonce, ciphertext = raw[:12], raw[12:]
    aesgcm = AESGCM(load_key())
    return aesgcm.decrypt(nonce, ciphertext, None).decode("utf-8")
