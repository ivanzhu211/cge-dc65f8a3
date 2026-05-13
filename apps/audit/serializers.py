from __future__ import annotations

from rest_framework import serializers

from .models import OperationLog


class OperationLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = OperationLog
        fields = ["id", "actor", "resource_type", "resource_id", "action", "metadata", "created_at"]
        read_only_fields = fields
