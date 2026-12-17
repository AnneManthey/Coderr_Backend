from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import generics
from rest_framework.filters import OrderingFilter
from rest_framework.permissions import IsAuthenticated

from reviews_app.models import Review

from .filters import ReviewFilter
from .permissions import IsCustomerReviewerOrReadOnly
from .serializers import ReviewSerializer


class ReviewListCreateView(generics.ListCreateAPIView):
    """Lists all reviews and lets customers create new ones."""

    queryset = Review.objects.all()
    serializer_class = ReviewSerializer
    permission_classes = [IsAuthenticated, IsCustomerReviewerOrReadOnly]
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_class = ReviewFilter
    ordering_fields = ["updated_at", "rating"]

    def perform_create(self, serializer):
        serializer.save(reviewer=self.request.user)
