from django.urls import reverse
from rest_framework import status

from orders_app.models import Order
from orders_app.tests.test_orders_list_create import OrderTestBase


class OrderCountTestBase(OrderTestBase):
    """Adds two running and one completed order, plus one of another business."""

    def setUp(self):
        super().setUp()
        other = self.create_user("other", "business")
        self.create_order(self.business, "in_progress")
        self.create_order(self.business, "in_progress")
        self.create_order(self.business, "completed")
        self.create_order(other, "in_progress")
        self.create_order(other, "completed")

    def create_order(self, business, order_status: str):
        Order.objects.create(
            customer_user=self.customer,
            business_user=business,
            title="Basic Design",
            revisions=2,
            delivery_time_in_days=5,
            price=100,
            offer_type="basic",
            status=order_status,
        )

    def get_count(self, url_name: str, user_id: int):
        url = reverse(url_name, kwargs={"business_user_id": user_id})
        return self.client.get(url)


class OrderCountTests(OrderCountTestBase):
    """Tests for GET /api/order-count/{business_user_id}/."""

    def test_counts_only_running_orders(self):
        self.login(self.customer)
        response = self.get_count("order-count", self.business.id)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, {"order_count": 2})

    def test_without_token_returns_401(self):
        response = self.get_count("order-count", self.business.id)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_customer_id_returns_404(self):
        self.login(self.customer)
        response = self.get_count("order-count", self.customer.id)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)


class CompletedOrderCountTests(OrderCountTestBase):
    """Tests for GET /api/completed-order-count/{business_user_id}/."""

    def test_counts_only_completed_orders(self):
        self.login(self.customer)
        response = self.get_count("completed-order-count", self.business.id)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, {"completed_order_count": 1})

    def test_without_token_returns_401(self):
        response = self.get_count("completed-order-count", self.business.id)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_unknown_id_returns_404(self):
        self.login(self.customer)
        response = self.get_count("completed-order-count", 9999)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
