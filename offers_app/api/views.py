from rest_framework import generics

from offers_app.models import Offer

from .permissions import IsBusinessOrReadOnly
from .serializers import OfferCreateSerializer, OfferListSerializer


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
