from django.contrib.auth import get_user_model
from django.db.models import Avg
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from offers_app.models import Offer
from reviews_app.models import Review


def average_rating() -> float:
    """Returns the average of all ratings, 0 without reviews."""
    average = Review.objects.aggregate(average=Avg("rating"))["average"]
    return round(average or 0, 1)


class BaseInfoView(APIView):
    """Shows the platform figures for the start page.

    Open on purpose: the start page is visible without login.
    """

    permission_classes = [AllowAny]

    def get(self, request):
        """Returns review, rating, business and offer figures."""
        business_users = get_user_model().objects.filter(type="business")
        return Response(
            {
                "review_count": Review.objects.count(),
                "average_rating": average_rating(),
                "business_profile_count": business_users.count(),
                "offer_count": Offer.objects.count(),
            }
        )
