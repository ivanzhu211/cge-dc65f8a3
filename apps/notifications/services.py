from __future__ import annotations

from django.utils import timezone

from .models import Notification, NotificationTemplate


def queue_notification(user, *, event_code: str, payload: dict) -> Notification:
    template = NotificationTemplate.objects.filter(code=event_code, is_active=True).first()
    return Notification.objects.create(recipient=user, template=template, event_code=event_code, payload=payload)


def mark_delivered(notification: Notification) -> Notification:
    notification.status = Notification.Status.SENT
    notification.attempts += 1
    notification.last_attempt_at = timezone.now()
    notification.save(update_fields=["status", "attempts", "last_attempt_at"])
    return notification
