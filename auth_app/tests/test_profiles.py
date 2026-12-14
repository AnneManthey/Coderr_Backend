from django.urls import reverse
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from auth_app.models import User


class ProfileTestBase(APITestCase):
    """Creates a customer and a business user, logs in the customer."""

    def setUp(self):
        self.customer = User.objects.create_user(
            "customer", "customer@mail.de", "pass12345", type="customer"
        )
        self.business = User.objects.create_user(
            "business", "business@mail.de", "pass12345", type="business"
        )
        self.token = Token.objects.create(user=self.customer)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {self.token.key}")


class ProfileDetailTests(ProfileTestBase):
    """Tests for GET and PATCH /api/profile/{pk}/."""

    def detail_url(self, pk: int) -> str:
        return reverse("profile-detail", kwargs={"pk": pk})

    def test_get_own_profile_returns_200(self):
        response = self.client.get(self.detail_url(self.customer.id))
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_get_other_profile_returns_200(self):
        response = self.client.get(self.detail_url(self.business.id))
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_empty_fields_are_strings_not_null(self):
        response = self.client.get(self.detail_url(self.customer.id))
        for key in ("first_name", "location", "tel", "working_hours"):
            self.assertEqual(response.data[key], "")

    def test_get_unknown_profile_returns_404(self):
        response = self.client.get(self.detail_url(9999))
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_get_without_token_returns_401(self):
        self.client.credentials()
        response = self.client.get(self.detail_url(self.customer.id))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_patch_own_profile_returns_200(self):
        data = {"location": "Berlin"}
        response = self.client.patch(
            self.detail_url(self.customer.id), data, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["location"], "Berlin")

    def test_patch_other_profile_returns_403(self):
        data = {"location": "Berlin"}
        response = self.client.patch(
            self.detail_url(self.business.id), data, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_patch_unknown_profile_returns_404(self):
        response = self.client.patch(self.detail_url(9999), {}, format="json")
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_patch_without_token_returns_401(self):
        self.client.credentials()
        response = self.client.patch(
            self.detail_url(self.customer.id), {}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class ProfileListTests(ProfileTestBase):
    """Tests for the business and customer profile lists."""

    def test_business_list_contains_only_business(self):
        response = self.client.get(reverse("business-profiles"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["type"], "business")

    def test_customer_list_contains_only_customers(self):
        response = self.client.get(reverse("customer-profiles"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["type"], "customer")

    def test_lists_without_token_return_401(self):
        self.client.credentials()
        for name in ("business-profiles", "customer-profiles"):
            response = self.client.get(reverse(name))
            self.assertEqual(
                response.status_code, status.HTTP_401_UNAUTHORIZED
            )
