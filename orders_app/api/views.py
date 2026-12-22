from django.contrib.auth import get_user_model
from django.db.models import Q
from django.shortcuts import get_object_or_404
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from orders_app.models import Order

from .permissions import IsCustomerOrReadOnly, IsOrderBusinessUser
from .serializers import (
    OrderCreateSerializer,
    OrderSerializer,
    OrderStatusSerializer,
)


class OrderListCreateView(generics.ListCreateAPIView):
    """Lists your own orders and lets customers create new ones."""

    permission_classes = [IsAuthenticated, IsCustomerOrReadOnly]

    def get_queryset(self):
        """Returns only orders where the user is customer or business."""
        user = self.request.user
        return Order.objects.filter(
            Q(customer_user=user) | Q(business_user=user)
        )

    def get_serializer_class(self):
        """Uses the create serializer for POST, else the full one."""
        if self.request.method == "POST":
            return OrderCreateSerializer
        return OrderSerializer

    def perform_create(self, serializer):
        """Sets the logged-in user as the customer of the order."""
        serializer.save(customer_user=self.request.user)


class OrderStatusUpdateView(generics.UpdateAPIView):
    """Lets the business user change the status of an order.

    PUT is not part of the API, it returns 405.
    """

    queryset = Order.objects.all()
    serializer_class = OrderStatusSerializer
    permission_classes = [IsAuthenticated, IsOrderBusinessUser]
    http_method_names = ["patch"]


class OrderCountView(APIView):
    """Counts the running orders of a business user."""

    permission_classes = [IsAuthenticated]
    order_status = "in_progress"
    response_key = "order_count"

    def get(self, request, business_user_id: int):
        """Returns the order count, 404 if the user is no business."""
        business = get_object_or_404(
            get_user_model(), pk=business_user_id, type="business"
        )
        orders = business.business_orders.filter(status=self.order_status)
        return Response({self.response_key: orders.count()})


class CompletedOrderCountView(OrderCountView):
    """Counts the completed orders of a business user."""

    order_status = "completed"
    response_key = "completed_order_count"
