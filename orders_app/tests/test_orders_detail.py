from django.urls import reverse
from rest_framework import status

from orders_app.models import Order
from orders_app.tests.test_orders_list_create import OrderTestBase


class OrderStatusTests(OrderTestBase):
    """Tests for PATCH /api/orders/{id}/."""

    def setUp(self):
        super().setUp()
        self.order = Order.objects.create(
            customer_user=self.customer,
            business_user=self.business,
            title="Basic Design",
            revisions=2,
            delivery_time_in_days=5,
            price=100,
            offer_type="basic",
        )
        self.detail_url = reverse("order-detail", kwargs={"pk": self.order.id})

    def patch_order(self, data: dict):
        return self.client.patch(self.detail_url, data, format="json")

    def test_business_can_change_status(self):
        self.login(self.business)
        response = self.patch_order({"status": "completed"})
        self.order.refresh_from_db()
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(self.order.status, "completed")
        self.assertEqual(response.data["title"], "Basic Design")

    def test_invalid_status_returns_400(self):
        self.login(self.business)
        response = self.patch_order({"status": "done"})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_other_field_returns_400(self):
        self.login(self.business)
        response = self.patch_order({"status": "completed", "price": 1})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_only_business_of_order_may_patch_returns_403(self):
        other = self.create_user("other", "business")
        for user in [self.customer, other]:
            self.login(user)
            response = self.patch_order({"status": "completed"})
            self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_patch_without_token_returns_401(self):
        response = self.patch_order({"status": "completed"})
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_patch_unknown_order_returns_404(self):
        self.login(self.business)
        url = reverse("order-detail", kwargs={"pk": 9999})
        response = self.client.patch(url, {"status": "completed"})
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
