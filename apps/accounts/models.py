from __future__ import annotations

from datetime import timedelta

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


class User(AbstractUser):
    class Role(models.TextChoices):
        MERCHANT = "merchant", "Merchant"
        ADMIN = "admin", "Admin"

    role = models.CharField(max_length=16, choices=Role.choices, default=Role.MERCHANT)
    locked_until = models.DateTimeField(null=True, blank=True)
    failed_login_count = models.PositiveIntegerField(default=0)
    last_failed_login_at = models.DateTimeField(null=True, blank=True)
    dnd_enabled = models.BooleanField(default=False)
    notify_internal = models.BooleanField(default=True)
    subscription_preferences = models.JSONField(default=dict, blank=True)
    password_confirmed_at = models.DateTimeField(null=True, blank=True)

    @property
    def is_admin_role(self) -> bool:
        return self.role == self.Role.ADMIN

    @property
    def is_locked_now(self) -> bool:
        return bool(self.locked_until and self.locked_until > timezone.now())


class LoginAttempt(models.Model):
    user = models.ForeignKey(User, related_name="login_attempts", on_delete=models.CASCADE)
    success = models.BooleanField(default=False)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]


def lock_user_for_window(user: User) -> None:
    user.locked_until = timezone.now() + timedelta(minutes=30)
    user.save(update_fields=["locked_until", "failed_login_count", "last_failed_login_at"])
