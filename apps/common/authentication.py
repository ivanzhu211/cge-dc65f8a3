from __future__ import annotations

from django.contrib.auth import get_user_model
from rest_framework import authentication, exceptions

from .security import decode_token


class BearerTokenAuthentication(authentication.BaseAuthentication):
    keyword = "Bearer"

    def authenticate(self, request):
        header = authentication.get_authorization_header(request).decode("utf-8").strip()
        if not header.startswith(f"{self.keyword} "):
            return None
        token = header.split(" ", 1)[1]
        try:
            payload = decode_token(token)
        except Exception as exc:  # noqa: BLE001
            raise exceptions.AuthenticationFailed("Invalid token") from exc
        user_model = get_user_model()
        user = user_model.objects.filter(pk=payload.get("sub")).first()
        if user is None or not user.is_active:
            raise exceptions.AuthenticationFailed("User not found")
        return user, payload
