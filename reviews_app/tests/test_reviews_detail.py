from django.urls import reverse
from rest_framework import status

from reviews_app.models import Review

from .test_reviews_list_create import ReviewTestBase


class ReviewDetailTestBase(ReviewTestBase):
    """Adds one review and a second customer."""

    def setUp(self):
        super().setUp()
        self.other = self.create_user("other", "customer")
        self.review = self.create_review(self.customer, 3)
        self.detail_url = reverse("review-detail", args=[self.review.id])


class ReviewUpdateTests(ReviewDetailTestBase):
    """Tests for PATCH /api/reviews/{id}/."""

    def patch_review(self, data: dict):
        return self.client.patch(self.detail_url, data, format="json")

    def test_owner_can_change_rating_and_description(self):
        self.login(self.customer)
        response = self.patch_review({"rating": 5, "description": "Great"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["rating"], 5)
        self.assertEqual(response.data["description"], "Great")

    def test_change_answers_with_full_picture_url(self):
        self.customer.file = "profile_pictures/me.png"
        self.customer.save()
        self.login(self.customer)
        response = self.patch_review({"rating": 5})
        self.assertEqual(
            response.data["reviewer_details"]["file"],
            "http://testserver/media/profile_pictures/me.png",
        )

    def test_changing_other_field_returns_400(self):
        self.login(self.customer)
        response = self.patch_review({"business_user": self.other.id})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_other_user_cannot_change_returns_403(self):
        self.login(self.other)
        response = self.patch_review({"rating": 1})
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_change_without_token_returns_401(self):
        response = self.patch_review({"rating": 1})
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class ReviewDeleteTests(ReviewDetailTestBase):
    """Tests for DELETE /api/reviews/{id}/."""

    def test_owner_can_delete_review(self):
        self.login(self.customer)
        response = self.client.delete(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Review.objects.exists())

    def test_other_user_cannot_delete_returns_403(self):
        self.login(self.other)
        response = self.client.delete(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
