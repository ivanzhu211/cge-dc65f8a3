from __future__ import annotations

import hashlib

from django.conf import settings
from django.db import models

from apps.common.crypto import decrypt_text, encrypt_text
from .validators import validate_wallet_address


class WalletQuerySet(models.QuerySet):
    def for_user(self, user):
        if getattr(user, "role", "") == "admin":
            return self
        return self.filter(merchant=user)


class Wallet(models.Model):
    class CoinType(models.TextChoices):
        BTC = "btc", "BTC"
        ETH = "eth", "ETH"
        LTC = "ltc", "LTC"
        XMR = "xmr", "XMR"
        USDT = "usdt", "USDT"

    merchant = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="wallets", on_delete=models.CASCADE)
    coin_type = models.CharField(max_length=8, choices=CoinType.choices)
    address_hash = models.CharField(max_length=64)
    address_ciphertext = models.TextField()
    label = models.CharField(max_length=120, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    objects = WalletQuerySet.as_manager()

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["coin_type", "address_hash"], name="uniq_wallet_address_per_coin"),
        ]
        ordering = ["-created_at"]

    @property
    def address(self) -> str:
        return decrypt_text(self.address_ciphertext)

    @classmethod
    def create_from_address(cls, *, merchant, coin_type: str, address: str, label: str = "") -> "Wallet":
        validate_wallet_address(coin_type, address)
        return cls.objects.create(
            merchant=merchant,
            coin_type=coin_type,
            address_hash=hashlib.sha256(address.encode("utf-8")).hexdigest(),
            address_ciphertext=encrypt_text(address),
            label=label,
        )
