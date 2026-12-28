from django.db.models import Min
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import generics
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.permissions import AllowAny, IsAuthenticatedOrReadOnly

from offers_app.models import Offer, OfferDetail

from .filters import OfferFilter
from .pagination import OfferPagination
from .permissions import IsBusinessOrReadOnly, IsOfferOwnerOrReadOnly
from .serializers import (
    OfferCreateSerializer,
    OfferDetailSerializer,
    OfferListSerializer,
    OfferRetrieveSerializer,
    OfferUpdateSerializer,
)


def offers_with_min_values():
    """Returns all offers with their lowest price and delivery time.

    The order is set explicitly, because Django ignores Meta.ordering
    here and pagination needs a fixed order. All packages are loaded in
    one query instead of one per offer (N+1).
    """
    return (
        Offer.objects.annotate(
            min_price=Min("details__price"),
            min_delivery_time=Min("details__delivery_time_in_days"),
        )
        .order_by("-updated_at")
        .prefetch_related("details")
    )


class OfferListCreateView(generics.ListCreateAPIView):
    """Lists all offers and lets business users create new ones."""

    queryset = offers_with_min_values().select_related("user")
    permission_classes = [IsBusinessOrReadOnly]
    pagination_class = OfferPagination
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_class = OfferFilter
    search_fields = ["title", "description"]
    ordering_fields = ["updated_at", "min_price"]

    def get_serializer_class(self):
        """Uses the create serializer for POST, else the list one."""
        if self.request.method == "POST":
            return OfferCreateSerializer
        return OfferListSerializer

    def perform_create(self, serializer):
        """Sets the logged-in user as the owner of the offer."""
        serializer.save(user=self.request.user)


class OfferDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Shows, updates or deletes a single offer.

    Reading is open so that guests can look at offers before they sign up.
    PUT is not part of the API, it returns 405.
    """

    queryset = offers_with_min_values().select_related("user")
    permission_classes = [IsAuthenticatedOrReadOnly, IsOfferOwnerOrReadOnly]
    http_method_names = ["get", "patch", "delete"]

    def get_serializer_class(self):
        """Uses the read serializer for GET, else the update one."""
        if self.request.method == "GET":
            return OfferRetrieveSerializer
        return OfferUpdateSerializer


class OfferDetailRetrieveView(generics.RetrieveAPIView):
    """Shows a single package.

    Open to guests, because the offer page shows all packages.
    """

    queryset = OfferDetail.objects.all()
    serializer_class = OfferDetailSerializer
    permission_classes = [AllowAny]
