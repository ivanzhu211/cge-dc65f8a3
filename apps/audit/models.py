from __future__ import annotations

from django.conf import settings
from django.db import models


class OperationLog(models.Model):
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    resource_type = models.CharField(max_length=80)
    resource_id = models.CharField(max_length=64)
    action = models.CharField(max_length=80)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
