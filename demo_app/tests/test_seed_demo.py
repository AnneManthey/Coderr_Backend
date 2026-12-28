from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase

from offers_app.models import Offer, OfferDetail
from orders_app.models import Order
from reviews_app.models import Review

User = get_user_model()

# Public demo password, the frontend relies on it.
DEMO_PASSWORD = "coderr-demo"


class SeedDemoAccountTests(TestCase):
    """Tests for the demo accounts created by seed_demo."""

    def test_creates_demo_accounts_without_admin_rights(self):
        """Both accounts can log in and are no staff or superuser."""
        call_command("seed_demo", verbosity=0)

        for username, user_type in [
            ("demo_customer", "customer"),
            ("demo_business", "business"),
        ]:
            with self.subTest(username=username):
                user = User.objects.get(username=username)
                self.assertEqual(user.type, user_type)
                self.assertTrue(user.check_password(DEMO_PASSWORD))
                self.assertFalse(user.is_staff)
                self.assertFalse(user.is_superuser)


class SeedDemoOfferTests(TestCase):
    """Tests for the demo offers created by seed_demo."""

    @classmethod
    def setUpTestData(cls):
        call_command("seed_demo", verbosity=0)
        cls.offers = Offer.objects.filter(user__username="demo_business")

    def test_creates_two_pages_of_complete_offers(self):
        """At least seven offers, each with all three packages."""
        self.assertGreaterEqual(self.offers.count(), 7)
        for offer in self.offers:
            with self.subTest(offer=offer.title):
                types = offer.details.values_list("offer_type", flat=True)
                self.assertCountEqual(
                    types, ["basic", "standard", "premium"]
                )

    def test_covers_delivery_times_of_the_filter(self):
        """The fastest packages take 1, 3, 7 and more than 7 days."""
        fastest = {
            min(p.delivery_time_in_days for p in offer.details.all())
            for offer in self.offers
        }
        self.assertLessEqual({1, 3, 7}, fastest)
        self.assertGreater(max(fastest), 7)

    def test_one_package_has_unlimited_revisions(self):
        """Unlimited revisions are stored as -1."""
        unlimited = OfferDetail.objects.filter(
            offer__in=self.offers, revisions=-1
        )
        self.assertTrue(unlimited.exists())


class SeedDemoOrderTests(TestCase):
    """Tests for the demo orders created by seed_demo."""

    def test_creates_orders_in_every_status(self):
        """Both demo accounts share orders in all three states."""
        call_command("seed_demo", verbosity=0)

        orders = Order.objects.filter(
            customer_user__username="demo_customer",
            business_user__username="demo_business",
        )
        self.assertEqual(
            set(orders.values_list("status", flat=True)),
            {"in_progress", "completed", "cancelled"},
        )


class SeedDemoReviewTests(TestCase):
    """Tests for the demo reviews created by seed_demo."""

    @classmethod
    def setUpTestData(cls):
        call_command("seed_demo", verbosity=0)
        cls.reviews = Review.objects.filter(
            business_user__username="demo_business"
        )

    def test_creates_several_reviews_with_different_ratings(self):
        """At least four reviews, not all with the same stars."""
        self.assertGreaterEqual(self.reviews.count(), 4)
        ratings = set(self.reviews.values_list("rating", flat=True))
        self.assertGreater(len(ratings), 1)

    def test_demo_customer_has_written_one_review(self):
        """The demo login can try editing and deleting a review."""
        own = self.reviews.filter(reviewer__username="demo_customer")
        self.assertEqual(own.count(), 1)

    def test_other_reviewers_cannot_log_in(self):
        """Example customers have no usable password."""
        others = self.reviews.exclude(reviewer__username="demo_customer")
        self.assertTrue(others.exists())
        for review in others:
            with self.subTest(reviewer=review.reviewer.username):
                self.assertEqual(review.reviewer.type, "customer")
                self.assertFalse(review.reviewer.has_usable_password())
