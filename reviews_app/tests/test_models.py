from django.test import SimpleTestCase

from auth_app.models import User
from reviews_app.models import Review


class ReviewModelTests(SimpleTestCase):
    """Tests for the text representation of the review."""

    def test_str_shows_rating_and_business(self):
        business = User(username="anne", type="business")
        review = Review(business_user=business, rating=4)
        self.assertEqual(str(review), "4/5 for anne (business)")
