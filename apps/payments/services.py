from __future__ import annotations

from datetime import timedelta
from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from apps.accounts.models import User
from apps.audit.services import record_operation
from apps.common.security import random_reference_code
from apps.notifications.services import queue_notification

from .models import PaymentEvent, PaymentRequest

FSM = {
    PaymentRequest.Status.PENDING: {PaymentRequest.Status.CONFIRMED, PaymentRequest.Status.EXPIRED, PaymentRequest.Status.CANCELLED},
    PaymentRequest.Status.CONFIRMED: {PaymentRequest.Status.COMPLETED},
    PaymentRequest.Status.COMPLETED: set(),
    PaymentRequest.Status.EXPIRED: set(),
    PaymentRequest.Status.CANCELLED: set(),
}


def _unique_reference_code() -> str:
    while True:
        code = random_reference_code()
        if not PaymentRequest.objects.filter(reference_code=code).exists():
            return code


@transaction.atomic
def create_payment_request(actor: User, data: dict) -> PaymentRequest:
    from apps.wallets.models import Wallet

    if actor.role == "admin":
        wallet = Wallet.objects.get(pk=data["wallet_id"])
    else:
        wallet = actor.wallets.get(pk=data["wallet_id"])
    expires_at = timezone.now() + timedelta(hours=int(data.get("expires_in_hours", 72)))
    request = PaymentRequest.objects.create(
        merchant=actor if actor.role != "admin" else wallet.merchant,
        wallet=wallet,
        reference_code=_unique_reference_code(),
        amount=Decimal(data["amount"]),
        fiat_value_usd=data.get("fiat_value_usd"),
        memo=data.get("memo", ""),
        expires_at=expires_at,
    )
    record_operation(actor, "payment_request", request.pk, "create", {"reference_code": request.reference_code})
    return request


@transaction.atomic
def transition_payment(*, payment: PaymentRequest, actor: User | None, target_status: str) -> PaymentRequest:
    allowed = FSM.get(payment.status, set())
    if target_status not in allowed:
        raise ValueError("Invalid payment transition")
    if target_status == PaymentRequest.Status.CANCELLED and actor is not None and actor.role != "admin" and actor.pk != payment.merchant_id:
        raise ValueError("Only the originating merchant may cancel")
    previous = payment.status
    payment.status = target_status
    payment.status_changed_at = timezone.now()
    stamp_field = {
        PaymentRequest.Status.CONFIRMED: "confirmed_at",
        PaymentRequest.Status.COMPLETED: "completed_at",
        PaymentRequest.Status.EXPIRED: "expired_at",
        PaymentRequest.Status.CANCELLED: "cancelled_at",
    }.get(target_status)
    update_fields = ["status", "status_changed_at"]
    if stamp_field:
        setattr(payment, stamp_field, payment.status_changed_at)
        update_fields.append(stamp_field)
    payment.save(update_fields=update_fields)
    PaymentEvent.objects.create(payment=payment, actor=actor, previous_status=previous, new_status=target_status)
    record_operation(actor, "payment_request", payment.pk, f"transition:{previous}->{target_status}", {"reference_code": payment.reference_code})
    queue_notification(
        payment.merchant,
        event_code=f"payment.{target_status}",
        payload={
            "reference_code": payment.reference_code,
            "coin_type": payment.wallet.coin_type,
            "amount": str(payment.amount),
            "timestamp": payment.status_changed_at.isoformat(),
        },
    )
    return payment


def sweep_expired() -> int:
    expired = 0
    now = timezone.now()
    for payment in PaymentRequest.objects.filter(status=PaymentRequest.Status.PENDING, expires_at__lte=now):
        transition_payment(payment=payment, actor=None, target_status=PaymentRequest.Status.EXPIRED)
        expired += 1
    return expired
