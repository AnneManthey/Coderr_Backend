from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from auth_app.models import User
from offers_app.models import Offer
from reviews_app.models import Review


class BaseInfoTests(APITestCase):
    """Tests for GET /api/base-info/."""

    def setUp(self):
        self.url = reverse("base-info")

    def create_user(self, username: str, user_type: str) -> User:
        return User.objects.create_user(
            username, f"{username}@mail.de", "pass12345", type=user_type
        )

    def create_data(self):
        """Creates one business user, one offer and three reviews."""
        business = self.create_user("business", "business")
        Offer.objects.create(user=business, title="Logo Paket")
        for number, rating in enumerate([5, 4, 4]):
            Review.objects.create(
                business_user=business,
                reviewer=self.create_user(f"customer{number}", "customer"),
                rating=rating,
                description="Good work",
            )

    def test_counts_and_rounded_average(self):
        self.create_data()
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response.data,
            {
                "review_count": 3,
                "average_rating": 4.3,
                "business_profile_count": 1,
                "offer_count": 1,
            },
        )

    def test_empty_database_returns_zeros(self):
        response = self.client.get(self.url)
        self.assertEqual(response.data["average_rating"], 0)
        self.assertEqual(response.data["review_count"], 0)
