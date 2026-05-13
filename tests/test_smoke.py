from __future__ import annotations

from django.test import TestCase
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.wallets.models import Wallet


class SmokeTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username="merchant1", password="pass12345", role="merchant")
        self.wallet = Wallet.create_from_address(
            merchant=self.user,
            coin_type="eth",
            address="0x0123456789abcdef0123456789abcdef01234567",
        )

    def test_login_and_create_payment(self):
        response = self.client.post("/api/auth/login/", {"username": "merchant1", "password": "pass12345"}, format="json")
        self.assertEqual(response.status_code, 200)
        token = response.data["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

        payment = self.client.post(
            "/api/payments/",
            {"wallet_id": self.wallet.id, "amount": "1.25", "memo": "test"},
            format="json",
        )
        self.assertEqual(payment.status_code, 201)
        self.assertIn("reference_code", payment.data)
