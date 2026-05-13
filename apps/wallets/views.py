from __future__ import annotations

from rest_framework import mixins, viewsets

from .models import Wallet
from .serializers import WalletSerializer


class WalletViewSet(mixins.ListModelMixin, mixins.CreateModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    serializer_class = WalletSerializer

    def get_queryset(self):
        return Wallet.objects.select_related("merchant").for_user(self.request.user)
