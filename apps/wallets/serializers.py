from __future__ import annotations

from rest_framework import serializers

from .models import Wallet


class WalletSerializer(serializers.ModelSerializer):
    address = serializers.CharField(write_only=True)
    address_display = serializers.CharField(source="address", read_only=True)

    class Meta:
        model = Wallet
        fields = ["id", "coin_type", "address", "address_display", "label", "created_at"]
        read_only_fields = ["id", "address_display", "created_at"]

    def validate(self, attrs):
        request = self.context["request"]
        if request.user.wallets.count() >= 10 and self.instance is None:
            raise serializers.ValidationError("Wallet limit reached")
        return attrs

    def create(self, validated_data):
        request = self.context["request"]
        address = validated_data.pop("address")
        return Wallet.create_from_address(merchant=request.user, address=address, **validated_data)
