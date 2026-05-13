from __future__ import annotations

from datetime import timedelta

from django.utils import timezone

from .models import LoginAttempt, User, lock_user_for_window

FAILURE_WINDOW = timedelta(minutes=15)
FAILURE_LIMIT = 5


def register_login_attempt(user: User, success: bool, ip_address: str | None = None) -> None:
    LoginAttempt.objects.create(user=user, success=success, ip_address=ip_address)
    if success:
        user.failed_login_count = 0
        user.last_failed_login_at = None
        user.locked_until = None
        user.save(update_fields=["failed_login_count", "last_failed_login_at", "locked_until"])
        return
    cutoff = timezone.now() - FAILURE_WINDOW
    failures = LoginAttempt.objects.filter(user=user, success=False, created_at__gte=cutoff).count()
    user.failed_login_count = failures
    user.last_failed_login_at = timezone.now()
    if failures >= FAILURE_LIMIT:
        user.save(update_fields=["failed_login_count", "last_failed_login_at"])
        lock_user_for_window(user)
    else:
        user.save(update_fields=["failed_login_count", "last_failed_login_at"])
