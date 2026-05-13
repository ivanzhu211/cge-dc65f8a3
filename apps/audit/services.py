from __future__ import annotations

from .models import OperationLog


def record_operation(actor, resource_type: str, resource_id, action: str, metadata: dict | None = None) -> OperationLog:
    return OperationLog.objects.create(
        actor=actor if getattr(actor, "is_authenticated", False) else None,
        resource_type=resource_type,
        resource_id=str(resource_id),
        action=action,
        metadata=metadata or {},
    )
