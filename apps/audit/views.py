from __future__ import annotations

from rest_framework import mixins, viewsets

from apps.common.permissions import IsAdminRole

from .models import OperationLog
from .serializers import OperationLogSerializer


class OperationLogViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    serializer_class = OperationLogSerializer

    def get_queryset(self):
        if getattr(self.request.user, "role", "") == "admin":
            return OperationLog.objects.select_related("actor")
        return OperationLog.objects.filter(actor=self.request.user).select_related("actor")
