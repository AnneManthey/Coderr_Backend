from django.urls import path

from .views import OrderListCreateView, OrderStatusUpdateView

urlpatterns = [
    path("orders/", OrderListCreateView.as_view(), name="order-list"),
    path(
        "orders/<int:pk>/",
        OrderStatusUpdateView.as_view(),
        name="order-detail",
    ),
]
