from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from offers_app.models import Offer, OfferDetail

from .permissions import IsBusinessOrReadOnly, IsOfferOwnerOrReadOnly
from .serializers import (
    OfferCreateSerializer,
    OfferDetailSerializer,
    OfferListSerializer,
    OfferRetrieveSerializer,
    OfferUpdateSerializer,
)


class OfferListCreateView(generics.ListCreateAPIView):
    """Lists all offers and lets business users create new ones."""

    # Loads all packages in one query instead of one per offer (N+1).
    queryset = Offer.objects.prefetch_related("details")
    permission_classes = [IsBusinessOrReadOnly]

    def get_serializer_class(self):
        if self.request.method == "POST":
            return OfferCreateSerializer
        return OfferListSerializer

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class OfferDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Shows, updates or deletes a single offer."""

    queryset = Offer.objects.prefetch_related("details")
    permission_classes = [IsAuthenticated, IsOfferOwnerOrReadOnly]
    # PUT is not part of the API, it returns 405.
    http_method_names = ["get", "patch", "delete"]

    def get_serializer_class(self):
        if self.request.method == "GET":
            return OfferRetrieveSerializer
        return OfferUpdateSerializer


class OfferDetailRetrieveView(generics.RetrieveAPIView):
    """Shows a single package, login required by the default permission."""

    queryset = OfferDetail.objects.all()
    serializer_class = OfferDetailSerializer
