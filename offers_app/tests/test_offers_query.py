from rest_framework import status

from auth_app.models import User
from offers_app.models import Offer, OfferDetail
from offers_app.tests.test_offers_list_create import OfferTestBase


class OfferQueryTestBase(OfferTestBase):
    """Adds two offers with different owners, prices and delivery times."""

    def setUp(self):
        super().setUp()
        self.other_business = User.objects.create_user(
            "other", "other@mail.de", "pass12345", type="business"
        )
        self.create_offer(self.business, "Logo Paket", 100, 5)
        self.create_offer(self.other_business, "Webseite", 300, 2)

    def create_offer(self, user, title: str, price: int, days: int):
        """Creates an offer whose packages start at the given values."""
        offer = Offer.objects.create(user=user, title=title)
        for step, offer_type in enumerate(["basic", "standard", "premium"]):
            OfferDetail.objects.create(
                offer=offer,
                title=offer_type,
                revisions=1,
                delivery_time_in_days=days + step,
                price=price + step * 100,
                offer_type=offer_type,
            )

    def get_titles(self, query: str) -> list:
        """Returns the offer titles of the list for the given query string."""
        response = self.client.get(f"{self.url}?{query}")
        return [offer["title"] for offer in response.data["results"]]


class OfferQueryTests(OfferQueryTestBase):
    """Tests for the query parameters of GET /api/offers/."""

    def test_user_details_contain_file_but_no_contact_data(self):
        response = self.client.get(self.url)
        user_details = response.data["results"][0]["user_details"]
        self.assertEqual(
            set(user_details), {"first_name", "last_name", "username", "file"}
        )
        self.assertIsNone(user_details["file"])

    def test_list_needs_three_queries(self):
        with self.assertNumQueries(3):
            self.client.get(self.url)

    def test_list_contains_min_values_and_user_details(self):
        response = self.client.get(f"{self.url}?ordering=min_price")
        logo = response.data["results"][0]
        self.assertEqual(logo["min_price"], 100)
        self.assertEqual(logo["min_delivery_time"], 5)
        self.assertEqual(logo["user_details"]["username"], "business")

    def test_filter_by_creator_id(self):
        titles = self.get_titles(f"creator_id={self.other_business.id}")
        self.assertEqual(titles, ["Webseite"])

    def test_filter_by_min_price(self):
        self.assertEqual(self.get_titles("min_price=200"), ["Webseite"])

    def test_filter_by_max_delivery_time(self):
        self.assertEqual(self.get_titles("max_delivery_time=3"), ["Webseite"])

    def test_invalid_min_price_returns_400(self):
        response = self.client.get(f"{self.url}?min_price=abc")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_search_finds_title(self):
        self.assertEqual(self.get_titles("search=logo"), ["Logo Paket"])

    def test_ordering_by_min_price(self):
        titles = self.get_titles("ordering=min_price")
        self.assertEqual(titles, ["Logo Paket", "Webseite"])

    def test_page_size_limits_results(self):
        response = self.client.get(f"{self.url}?page_size=1")
        self.assertEqual(response.data["count"], 2)
        self.assertEqual(len(response.data["results"]), 1)
