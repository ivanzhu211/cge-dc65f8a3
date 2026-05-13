from django.http import JsonResponse
from django.urls import include, path


def root_view(_request):
    return JsonResponse(
        {
            "service": "CryptoSettlement Gateway Engine",
            "status": "ok",
            "routes": [
                "/api/auth/login/",
                "/api/auth/me/",
                "/api/wallets/",
                "/api/payments/",
                "/api/analytics/summary/",
                "/api/audit/logs/",
                "/api/notifications/",
            ],
        }
    )


urlpatterns = [
    path("", root_view),
    path("api/auth/", include("apps.accounts.urls")),
    path("api/wallets/", include("apps.wallets.urls")),
    path("api/payments/", include("apps.payments.urls")),
    path("api/analytics/", include("apps.analytics.urls")),
    path("api/audit/", include("apps.audit.urls")),
    path("api/notifications/", include("apps.notifications.urls")),
]
