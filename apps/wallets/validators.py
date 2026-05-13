from __future__ import annotations

import re

from django.core.exceptions import ValidationError


PATTERNS = {
    "btc": r"^(bc1|[13])[a-zA-HJ-NP-Z0-9]{25,87}$",
    "eth": r"^0x[a-fA-F0-9]{40}$",
    "ltc": r"^(ltc1|[LM3])[a-zA-HJ-NP-Z0-9]{25,87}$",
    "xmr": r"^[48][0-9AB][1-9A-HJ-NP-Za-km-z]{93}$",
    "usdt": r"^T[a-zA-Z0-9]{33}$",
}


def validate_wallet_address(coin_type: str, address: str) -> None:
    pattern = PATTERNS.get(coin_type.lower())
    if pattern is None or re.fullmatch(pattern, address) is None:
        raise ValidationError("Invalid wallet address format")
