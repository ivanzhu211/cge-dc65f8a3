from __future__ import annotations

from django.conf import settings
from django.db import models

from apps.wallets.models import Wallet


class PaymentRequest(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        CONFIRMED = "confirmed", "Confirmed"
        COMPLETED = "completed", "Completed"
        EXPIRED = "expired", "Expired"
        CANCELLED = "cancelled", "Cancelled"

    merchant = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="payment_requests", on_delete=models.CASCADE)
    wallet = models.ForeignKey(Wallet, related_name="payment_requests", on_delete=models.PROTECT)
    reference_code = models.CharField(max_length=12, unique=True)
    amount = models.DecimalField(max_digits=18, decimal_places=8)
    fiat_value_usd = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    memo = models.CharField(max_length=500, blank=True, default="")
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.PENDING)
    expires_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)
    status_changed_at = models.DateTimeField(auto_now_add=True)
    confirmed_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    expired_at = models.DateTimeField(null=True, blank=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        indexes = [
            models.Index(fields=["status", "created_at"], name="payment_status_created_idx"),
        ]
        ordering = ["-created_at"]


class PaymentEvent(models.Model):
    payment = models.ForeignKey(PaymentRequest, related_name="events", on_delete=models.CASCADE)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    previous_status = models.CharField(max_length=16)
    new_status = models.CharField(max_length=16)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
