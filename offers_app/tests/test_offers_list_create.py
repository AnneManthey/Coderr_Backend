from django.urls import reverse
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from auth_app.models import User
from offers_app.models import Offer, OfferDetail


class OfferTestBase(APITestCase):
    """Creates a business and a customer user plus a valid offer payload."""

    def setUp(self):
        self.business = User.objects.create_user(
            "business", "business@mail.de", "pass12345", type="business"
        )
        self.customer = User.objects.create_user(
            "customer", "customer@mail.de", "pass12345", type="customer"
        )
        self.business_token = Token.objects.create(user=self.business)
        self.customer_token = Token.objects.create(user=self.customer)
        self.url = reverse("offer-list")
        self.payload = {
            "title": "Grafikdesign-Paket",
            "image": None,
            "description": "Ein Paket für Unternehmen.",
            "details": [
                self.detail("basic", 100),
                self.detail("standard", 200),
                self.detail("premium", 500),
            ],
        }

    def detail(self, offer_type: str, price: int) -> dict:
        """Returns one valid package for the given offer type."""
        return {
            "title": f"{offer_type} Design",
            "revisions": 2,
            "delivery_time_in_days": 5,
            "price": price,
            "features": ["Logo Design"],
            "offer_type": offer_type,
        }

    def login(self, token):
        """Sends the given token with every following request."""
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")


class OfferListTests(OfferTestBase):
    """Tests for GET /api/offers/."""

    def test_list_without_token_returns_200(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_list_contains_created_offer(self):
        Offer.objects.create(user=self.business, title="Logo Paket")
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertContains(response, "Logo Paket")


class OfferCreateTests(OfferTestBase):
    """Tests for POST /api/offers/."""

    def post_offer(self):
        return self.client.post(self.url, self.payload, format="json")

    def test_business_can_create_offer(self):
        self.login(self.business_token)
        response = self.post_offer()
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_create_saves_three_details(self):
        self.login(self.business_token)
        self.post_offer()
        self.assertEqual(Offer.objects.count(), 1)
        self.assertEqual(OfferDetail.objects.count(), 3)

    def test_create_response_has_no_user_field(self):
        self.login(self.business_token)
        response = self.post_offer()
        self.assertNotIn("user", response.data)
        self.assertIn("id", response.data["details"][0])

    def test_create_without_token_returns_401(self):
        response = self.post_offer()
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_customer_cannot_create_offer(self):
        self.login(self.customer_token)
        response = self.post_offer()
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_create_with_two_details_returns_400(self):
        self.login(self.business_token)
        self.payload["details"] = self.payload["details"][:2]
        response = self.post_offer()
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_with_duplicate_offer_type_returns_400(self):
        self.login(self.business_token)
        self.payload["details"][1] = self.detail("basic", 120)
        response = self.post_offer()
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_without_title_returns_400(self):
        self.login(self.business_token)
        del self.payload["title"]
        response = self.post_offer()
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_with_revisions_below_minus_one_returns_400(self):
        self.login(self.business_token)
        self.payload["details"][0]["revisions"] = -2
        response = self.post_offer()
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
