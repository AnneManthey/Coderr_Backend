from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from auth_app.models import User


class RegistrationTests(APITestCase):
    """Tests for POST /api/registration/."""

    def setUp(self):
        self.url = reverse("registration")
        self.data = {
            "username": "jane",
            "email": "jane@mail.de",
            "password": "securePass123",
            "repeated_password": "securePass123",
            "type": "customer",
        }

    def test_register_returns_201_and_token(self):
        response = self.client.post(self.url, self.data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        for key in ("token", "username", "email", "user_id"):
            self.assertIn(key, response.data)

    def test_register_saves_type(self):
        self.client.post(self.url, self.data, format="json")
        self.assertEqual(User.objects.get(username="jane").type, "customer")

    def test_password_mismatch_returns_400(self):
        self.data["repeated_password"] = "other"
        response = self.client.post(self.url, self.data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_duplicate_email_returns_400(self):
        User.objects.create_user("other", "jane@mail.de", "pass12345")
        response = self.client.post(self.url, self.data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_invalid_type_returns_400(self):
        self.data["type"] = "admin"
        response = self.client.post(self.url, self.data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_missing_field_returns_400(self):
        del self.data["email"]
        response = self.client.post(self.url, self.data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
