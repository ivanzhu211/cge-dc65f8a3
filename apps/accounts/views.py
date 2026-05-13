from __future__ import annotations

from rest_framework import mixins, serializers, status, viewsets
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.common.permissions import IsAdminRole
from apps.common.security import issue_token

from .models import User
from .serializers import LoginSerializer, UserSerializer
from .services import register_login_attempt


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        username = serializer.validated_data["username"]
        password = serializer.validated_data["password"]
        user = User.objects.filter(username=username).first()
        if user is None:
            return Response({"detail": "Invalid credentials"}, status=status.HTTP_400_BAD_REQUEST)
        if user.is_locked_now and not user.is_admin_role:
            return Response({"detail": "Account locked"}, status=status.HTTP_423_LOCKED)
        if not user.check_password(password):
            register_login_attempt(user, success=False, ip_address=request.META.get("REMOTE_ADDR"))
            if user.is_locked_now and not user.is_admin_role:
                return Response({"detail": "Account locked"}, status=status.HTTP_423_LOCKED)
            return Response({"detail": "Invalid credentials"}, status=status.HTTP_400_BAD_REQUEST)
        register_login_attempt(user, success=True, ip_address=request.META.get("REMOTE_ADDR"))
        return Response(
            {
                "access": issue_token(user),
                "token_type": "Bearer",
                "expires_in": 86400,
                "user": UserSerializer(user).data,
            }
        )


class MeView(APIView):
    def get(self, request):
        return Response(UserSerializer(request.user).data)


class AdminUserViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, mixins.UpdateModelMixin, mixins.DestroyModelMixin, viewsets.GenericViewSet):
    queryset = User.objects.all().order_by("id")
    serializer_class = UserSerializer
    permission_classes = [IsAdminRole]

    def _ensure_password_confirmation(self):
        password_confirmation = self.request.data.get("password_confirmation", "")
        if not self.request.user.check_password(password_confirmation):
            raise serializers.ValidationError({"password_confirmation": "Password confirmation failed"})

    def perform_update(self, serializer):
        if "role" in serializer.validated_data and serializer.instance.role != serializer.validated_data["role"]:
            self._ensure_password_confirmation()
        serializer.save()

    def destroy(self, request, *args, **kwargs):
        try:
            self._ensure_password_confirmation()
        except serializers.ValidationError as exc:
            return Response(exc.detail, status=status.HTTP_400_BAD_REQUEST)
        return super().destroy(request, *args, **kwargs)
