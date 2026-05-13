from __future__ import annotations

from datetime import timedelta

from django.db.models import Count
from django.db.models.functions import TruncDate
from django.utils import timezone
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.payments.models import PaymentRequest


class SummaryView(APIView):
    def get(self, request):
        qs = PaymentRequest.objects.all()
        if getattr(request.user, "role", "") != "admin":
            qs = qs.filter(merchant=request.user)
        totals_by_status = {row["status"]: row["total"] for row in qs.values("status").annotate(total=Count("id"))}
        volume_by_coin = {row["wallet__coin_type"]: row["total"] for row in qs.values("wallet__coin_type").annotate(total=Count("id"))}
        confirm_durations = []
        for payment in qs.filter(confirmed_at__isnull=False):
            delta = payment.confirmed_at - payment.created_at
            confirm_durations.append(delta.total_seconds() / 60)
        mean_confirm_minutes = (sum(confirm_durations) / len(confirm_durations)) if confirm_durations else None
        daily = (
            qs.filter(created_at__gte=timezone.now() - timedelta(days=90))
            .annotate(day=TruncDate("created_at"))
            .values("day")
            .annotate(total=Count("id"))
            .order_by("day")
        )
        return Response(
            {
                "scope": "system" if getattr(request.user, "role", "") == "admin" else "merchant",
                "totals_by_status": totals_by_status,
                "volume_by_coin": volume_by_coin,
                "mean_confirm_minutes": mean_confirm_minutes,
                "daily_summary": list(daily),
            }
        )
