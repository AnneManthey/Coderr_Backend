from django.db.models import Q
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from orders_app.models import Order

from .permissions import IsCustomerOrReadOnly
from .serializers import OrderCreateSerializer, OrderSerializer


class OrderListCreateView(generics.ListCreateAPIView):
    """Lists your own orders and lets customers create new ones."""

    permission_classes = [IsAuthenticated, IsCustomerOrReadOnly]

    def get_queryset(self):
        user = self.request.user
        return Order.objects.filter(
            Q(customer_user=user) | Q(business_user=user)
        )

    def get_serializer_class(self):
        if self.request.method == "POST":
            return OrderCreateSerializer
        return OrderSerializer

    def perform_create(self, serializer):
        serializer.save(customer_user=self.request.user)
