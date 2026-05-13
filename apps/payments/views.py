from __future__ import annotations

import csv
from io import StringIO

from django.http import HttpResponse
from django.db import transaction
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.common.permissions import IsAdminRole

from .models import PaymentRequest
from .serializers import BatchPaymentRequestSerializer, PaymentRequestCreateSerializer, PaymentRequestSerializer, PaymentTransitionSerializer
from .services import create_payment_request, transition_payment


class PaymentRequestViewSet(mixins.ListModelMixin, mixins.CreateModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    serializer_class = PaymentRequestSerializer

    def get_queryset(self):
        qs = PaymentRequest.objects.select_related("wallet", "merchant")
        if getattr(self.request.user, "role", "") == "admin":
            return qs
        return qs.filter(merchant=self.request.user)

    def create(self, request, *args, **kwargs):
        serializer = PaymentRequestCreateSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        payment = serializer.save()
        return Response(PaymentRequestSerializer(payment).data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=["post"], url_path="batch")
    def batch_create(self, request):
        serializer = BatchPaymentRequestSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        created = []
        with transaction.atomic():
            for item in serializer.validated_data["items"]:
                created.append(create_payment_request(request.user, item))
        return Response(PaymentRequestSerializer(created, many=True).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"], url_path="transition")
    def transition(self, request, pk=None):
        payment = self.get_object()
        serializer = PaymentTransitionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            payment = transition_payment(payment=payment, actor=request.user, target_status=serializer.validated_data["target_status"])
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(PaymentRequestSerializer(payment).data)

    @action(detail=False, methods=["get"], url_path="export")
    def export_csv(self, request):
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="payment-requests.csv"'
        buffer = StringIO()
        writer = csv.writer(buffer)
        writer.writerow(["reference_code", "coin_type", "amount", "status", "created_at"])
        qs = self.get_queryset()
        if start := request.query_params.get("start"):
            qs = qs.filter(created_at__date__gte=start)
        if end := request.query_params.get("end"):
            qs = qs.filter(created_at__date__lte=end)
        for payment in qs:
            writer.writerow([payment.reference_code, payment.wallet.coin_type, payment.amount, payment.status, payment.created_at.isoformat()])
        response.write(buffer.getvalue())
        return response
