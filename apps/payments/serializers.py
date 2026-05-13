from __future__ import annotations

from datetime import timedelta

from django.utils import timezone
from rest_framework import serializers

from apps.wallets.models import Wallet

from .models import PaymentRequest
from .services import create_payment_request, transition_payment


class PaymentRequestSerializer(serializers.ModelSerializer):
    wallet_id = serializers.IntegerField(read_only=True)

    class Meta:
        model = PaymentRequest
        fields = [
            "id",
            "reference_code",
            "wallet_id",
            "amount",
            "fiat_value_usd",
            "memo",
            "status",
            "expires_at",
            "created_at",
            "status_changed_at",
            "confirmed_at",
            "completed_at",
            "expired_at",
            "cancelled_at",
        ]
        read_only_fields = fields


class PaymentRequestCreateSerializer(serializers.Serializer):
    wallet_id = serializers.IntegerField()
    amount = serializers.DecimalField(max_digits=18, decimal_places=8)
    fiat_value_usd = serializers.DecimalField(max_digits=12, decimal_places=2, required=False, allow_null=True)
    memo = serializers.CharField(max_length=500, required=False, allow_blank=True)
    expires_in_hours = serializers.IntegerField(required=False, default=72, min_value=1, max_value=720)

    def validate_wallet_id(self, value):
        request = self.context["request"]
        wallet = Wallet.objects.filter(pk=value).first()
        if wallet is None:
            raise serializers.ValidationError("Wallet not found")
        if wallet.merchant_id != request.user.id and getattr(request.user, "role", "") != "admin":
            raise serializers.ValidationError("Wallet not owned by merchant")
        return value

    def create(self, validated_data):
        return create_payment_request(self.context["request"].user, validated_data)


class BatchPaymentRequestSerializer(serializers.Serializer):
    items = PaymentRequestCreateSerializer(many=True, max_length=200)


class PaymentTransitionSerializer(serializers.Serializer):
    target_status = serializers.ChoiceField(choices=["confirmed", "completed", "expired", "cancelled"])

    def save(self, **kwargs):
        return transition_payment(**kwargs, target_status=self.validated_data["target_status"])
