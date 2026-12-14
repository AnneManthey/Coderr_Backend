from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from auth_app.models import User


class LoginTests(APITestCase):
    """Tests for POST /api/login/."""

    def setUp(self):
        self.url = reverse("login")
        User.objects.create_user(
            "jane", "jane@mail.de", "securePass123", type="customer"
        )

    def test_login_returns_200_and_token(self):
        data = {"username": "jane", "password": "securePass123"}
        response = self.client.post(self.url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        for key in ("token", "username", "email", "user_id"):
            self.assertIn(key, response.data)

    def test_wrong_password_returns_400(self):
        data = {"username": "jane", "password": "wrong"}
        response = self.client.post(self.url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_unknown_user_returns_400(self):
        data = {"username": "nobody", "password": "securePass123"}
        response = self.client.post(self.url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
