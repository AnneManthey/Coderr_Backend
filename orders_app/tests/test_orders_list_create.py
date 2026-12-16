from django.urls import reverse
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from auth_app.models import User
from offers_app.models import Offer, OfferDetail
from orders_app.models import Order


class OrderTestBase(APITestCase):
    """Creates a customer, a business user and one package to order."""

    def setUp(self):
        self.customer = self.create_user("customer", "customer")
        self.business = self.create_user("business", "business")
        offer = Offer.objects.create(user=self.business, title="Logo Paket")
        self.detail = OfferDetail.objects.create(
            offer=offer,
            title="Basic Design",
            revisions=2,
            delivery_time_in_days=5,
            price=100,
            features=["Logo"],
            offer_type="basic",
        )
        self.url = reverse("order-list")

    def create_user(self, username: str, user_type: str) -> User:
        return User.objects.create_user(
            username, f"{username}@mail.de", "pass12345", type=user_type
        )

    def login(self, user: User):
        """Sends the token of the given user with every following request."""
        token, _ = Token.objects.get_or_create(user=user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")

    def post_order(self, data: dict):
        return self.client.post(self.url, data, format="json")


class OrderCreateTests(OrderTestBase):
    """Tests for POST /api/orders/."""

    def test_customer_can_order_package(self):
        self.login(self.customer)
        response = self.post_order({"offer_detail_id": self.detail.id})
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["title"], "Basic Design")
        self.assertEqual(response.data["price"], 100)
        self.assertEqual(response.data["customer_user"], self.customer.id)
        self.assertEqual(response.data["business_user"], self.business.id)
        self.assertEqual(response.data["status"], "in_progress")

    def test_order_without_offer_detail_id_returns_400(self):
        self.login(self.customer)
        response = self.post_order({})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_order_unknown_package_returns_404(self):
        self.login(self.customer)
        response = self.post_order({"offer_detail_id": 9999})
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_business_cannot_order_returns_403(self):
        self.login(self.business)
        response = self.post_order({"offer_detail_id": self.detail.id})
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_order_without_token_returns_401(self):
        response = self.post_order({"offer_detail_id": self.detail.id})
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class OrderListTests(OrderTestBase):
    """Tests for GET /api/orders/."""

    def test_list_contains_only_own_orders(self):
        Order.objects.create(
            customer_user=self.customer,
            business_user=self.business,
            title="Basic Design",
            revisions=2,
            delivery_time_in_days=5,
            price=100,
            offer_type="basic",
        )
        stranger = self.create_user("stranger", "customer")
        for user, count in [
            (self.customer, 1),
            (self.business, 1),
            (stranger, 0),
        ]:
            self.login(user)
            response = self.client.get(self.url)
            self.assertEqual(len(response.data), count)
