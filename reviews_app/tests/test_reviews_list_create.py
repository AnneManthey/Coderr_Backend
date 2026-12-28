from django.urls import reverse
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from auth_app.models import User
from reviews_app.models import Review


class ReviewTestBase(APITestCase):
    """Creates a customer and a business user to review."""

    def setUp(self):
        self.customer = self.create_user("customer", "customer")
        self.business = self.create_user("business", "business")
        self.url = reverse("review-list")

    def create_user(self, username: str, user_type: str) -> User:
        return User.objects.create_user(
            username, f"{username}@mail.de", "pass12345", type=user_type
        )

    def login(self, user: User):
        """Sends the token of the given user with every following request."""
        token, _ = Token.objects.get_or_create(user=user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")

    def create_review(self, reviewer: User, rating: int) -> Review:
        return Review.objects.create(
            business_user=self.business,
            reviewer=reviewer,
            rating=rating,
            description="Good work",
        )


class ReviewCreateTests(ReviewTestBase):
    """Tests for POST /api/reviews/."""

    def post_review(self, business: User, rating: int = 4):
        data = {
            "business_user": business.id,
            "rating": rating,
            "description": "Good work",
        }
        return self.client.post(self.url, data, format="json")

    def test_customer_can_create_review(self):
        self.login(self.customer)
        response = self.post_review(self.business)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["reviewer"], self.customer.id)
        self.assertEqual(response.data["business_user"], self.business.id)

    def test_create_without_token_returns_401(self):
        response = self.post_review(self.business)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_second_review_returns_403(self):
        self.create_review(self.customer, 4)
        self.login(self.customer)
        response = self.post_review(self.business)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_business_cannot_review_returns_403(self):
        self.login(self.business)
        response = self.post_review(self.business)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_rating_above_five_returns_400(self):
        self.login(self.customer)
        response = self.post_review(self.business, rating=6)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_review_of_customer_returns_400(self):
        other = self.create_user("other", "customer")
        self.login(self.customer)
        response = self.post_review(other)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class ReviewListTests(ReviewTestBase):
    """Tests for GET /api/reviews/."""

    def setUp(self):
        """Creates two reviews.

        The lower rating is older, so the default order puts it last.
        """
        super().setUp()
        self.other = self.create_user("other", "customer")
        self.low = self.create_review(self.customer, 2)
        self.high = self.create_review(self.other, 5)

    def get_ids(self, query: str) -> list:
        self.login(self.customer)
        response = self.client.get(f"{self.url}?{query}")
        return [review["id"] for review in response.data]

    def test_list_without_token_returns_200(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_list_contains_reviewer_details_without_contact_data(self):
        response = self.client.get(self.url)
        details = response.data[0]["reviewer_details"]
        self.assertEqual(
            set(details), {"first_name", "last_name", "username", "file"}
        )
        self.assertEqual(details["username"], "other")
        self.assertIsNone(details["file"])

    def test_list_needs_one_query(self):
        with self.assertNumQueries(1):
            self.client.get(self.url)

    def test_filter_by_business_user(self):
        ids = self.get_ids(f"business_user_id={self.business.id}")
        self.assertEqual(len(ids), 2)
        self.assertEqual(self.get_ids(f"business_user_id={self.other.id}"), [])

    def test_filter_by_reviewer(self):
        ids = self.get_ids(f"reviewer_id={self.other.id}")
        self.assertEqual(ids, [self.high.id])

    def test_ordering_by_rating(self):
        ids = self.get_ids("ordering=rating")
        self.assertEqual(ids, [self.low.id, self.high.id])
