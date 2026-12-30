import unittest
from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.files.storage import default_storage
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APITestCase

from demo_app.demo_data import DEMO_OFFERS
from demo_app.management.commands.seed_demo import Command
from offers_app.models import Offer, OfferDetail
from orders_app.models import Order
from reviews_app.models import Review

User = get_user_model()

# Public demo password, the frontend relies on it.
DEMO_PASSWORD = "coderr-demo"


def setUpModule():
    """Keeps the seeded pictures out of the real media folder."""
    folder = TemporaryDirectory()
    settings = override_settings(MEDIA_ROOT=folder.name)
    settings.enable()
    unittest.addModuleCleanup(folder.cleanup)
    unittest.addModuleCleanup(settings.disable)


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

    def test_reviews_are_from_different_months(self):
        """The dates look natural and none lies in the future."""
        dates = [review.updated_at for review in self.reviews]
        months = {(date.year, date.month) for date in dates}
        self.assertEqual(len(months), len(dates))
        self.assertLess(max(dates), timezone.now())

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


class SeedDemoResetTests(TestCase):
    """Tests for running seed_demo again."""

    def setUp(self):
        call_command("seed_demo", verbosity=0)

    def _snapshot(self):
        """Returns the demo data without the ids of recreated rows."""
        return [
            sorted(User.objects.values_list("id", "username", "location")),
            sorted(Offer.objects.values_list("title", "description")),
            sorted(OfferDetail.objects.values_list("title", "price")),
            sorted(Order.objects.values_list("title", "status")),
            sorted(Review.objects.values_list("reviewer_id", "rating")),
        ]

    def test_second_run_leaves_the_same_data(self):
        """No duplicates, and the account ids stay the same."""
        before = self._snapshot()

        call_command("seed_demo", verbosity=0)

        self.assertEqual(self._snapshot(), before)

    def test_second_run_undoes_changes_of_visitors(self):
        """Edited, added and deleted demo data is restored."""
        before = self._snapshot()
        business = User.objects.get(username="demo_business")
        business.location = "Nirgendwo"
        business.save()
        Offer.objects.create(user=business, title="Extra")
        Order.objects.update(status="cancelled")
        Review.objects.filter(reviewer__username="demo_customer").delete()

        call_command("seed_demo", verbosity=0)

        self.assertEqual(self._snapshot(), before)


class SeedDemoForeignDataTests(TestCase):
    """Tests that seed_demo leaves other accounts alone."""

    def test_keeps_accounts_and_data_of_others(self):
        """Offer, order and review between real users survive."""
        seller = User.objects.create_user(
            username="real_seller",
            email="seller@test.de",
            type="business",
            location="Köln",
        )
        buyer = User.objects.create_user(
            username="real_buyer", email="buyer@test.de", type="customer"
        )
        offer = Offer.objects.create(user=seller, title="Real offer")
        order = Order.objects.create(
            customer_user=buyer,
            business_user=seller,
            title="Real order",
            revisions=1,
            delivery_time_in_days=2,
            price=10,
            offer_type="basic",
        )
        review = Review.objects.create(
            business_user=seller,
            reviewer=buyer,
            rating=2,
            description="Real review",
        )

        call_command("seed_demo", verbosity=0)

        seller.refresh_from_db()
        self.assertEqual(seller.location, "Köln")
        self.assertTrue(Offer.objects.filter(pk=offer.pk).exists())
        self.assertTrue(Order.objects.filter(pk=order.pk).exists())
        self.assertTrue(Review.objects.filter(pk=review.pk).exists())


class SeedDemoTransactionTests(TestCase):
    """Tests for a run of seed_demo that fails halfway."""

    def test_failed_run_keeps_the_previous_data(self):
        """Nothing is deleted or changed if a later step fails."""
        call_command("seed_demo", verbosity=0)
        User.objects.filter(username="demo_business").update(
            location="Edited"
        )

        with patch.object(
            Command, "_seed_reviews", side_effect=RuntimeError
        ):
            with self.assertRaises(RuntimeError):
                call_command("seed_demo", verbosity=0)

        business = User.objects.get(username="demo_business")
        self.assertEqual(business.location, "Edited")
        self.assertEqual(Review.objects.count(), 4)


class DemoLoginEmailTests(APITestCase):
    """Tests that visitors cannot change a demo e-mail."""

    def test_demo_account_cannot_change_its_email(self):
        """The profile update is rejected and nothing is saved."""
        call_command("seed_demo", verbosity=0)
        user = User.objects.get(username="demo_business")
        self.client.force_authenticate(user)

        response = self.client.patch(
            reverse("profile-detail", args=[user.pk]),
            {"email": "other@test.de"},
        )

        self.assertEqual(response.status_code, 400)
        user.refresh_from_db()
        self.assertEqual(user.email, "demo_business@example.com")


class SeedDemoClashTests(TestCase):
    """Tests for real accounts that use a demo name."""

    def test_aborts_instead_of_taking_over_a_real_account(self):
        """The command stops and leaves the account as it was."""
        User.objects.create_user(
            username="demo_tom", email="tom@test.de", type="business"
        )

        with self.assertRaises(CommandError):
            call_command("seed_demo", verbosity=0)

        user = User.objects.get(username="demo_tom")
        self.assertEqual(user.email, "tom@test.de")


class SeedDemoImageTests(TestCase):
    """Tests for the pictures of the demo offers."""

    def test_every_offer_has_a_picture_even_after_a_second_run(self):
        """The files exist, and seeding again creates no copies."""
        call_command("seed_demo", verbosity=0)
        first = sorted(Offer.objects.values_list("image", flat=True))

        call_command("seed_demo", verbosity=0)

        second = sorted(Offer.objects.values_list("image", flat=True))
        self.assertEqual(second, first)
        for name in second:
            self.assertTrue(name)
            self.assertTrue(default_storage.exists(name))
        _, files = default_storage.listdir("offer_images/demo")
        self.assertCountEqual(files, {o["image"] for o in DEMO_OFFERS})


class SeedDemoProfilePictureTests(TestCase):
    """Tests for the profile pictures of the demo accounts."""

    def test_every_account_gets_its_picture_back(self):
        """All files exist, a picture of a visitor is replaced."""
        call_command("seed_demo", verbosity=0)
        accounts = User.objects.filter(username__startswith="demo_")
        before = dict(accounts.values_list("username", "file"))
        accounts.filter(username="demo_business").update(file="other.png")

        call_command("seed_demo", verbosity=0)

        after = dict(accounts.values_list("username", "file"))
        self.assertEqual(after, before)
        self.assertEqual(len(set(after.values())), 5)
        for name in after.values():
            self.assertTrue(name)
            self.assertTrue(default_storage.exists(name))
