from collections.abc import Iterable
from datetime import timedelta
from pathlib import Path

from django.core.files import File
from django.core.files.storage import default_storage
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from auth_app.models import User
from demo_app.demo_data import (
    DEMO_OFFERS,
    DEMO_PICTURES,
    DEMO_PROFILES,
    DEMO_REVIEWS,
    demo_email,
)
from offers_app.models import Offer, OfferDetail
from orders_app.models import Order
from reviews_app.models import Review

# Public on purpose: the frontend offers a one-click login with these
# demo accounts. They have no admin rights. Never reuse this password.
DEMO_PASSWORD = "coderr-demo"

DEMO_ACCOUNTS = [
    ("demo_customer", "customer", "Kim", "Berger"),
    ("demo_business", "business", "Alex", "Winter"),
]

# Example customers who only exist to write reviews.
DEMO_REVIEWERS = [
    ("demo_lena", "customer", "Lena", "Vogt"),
    ("demo_tom", "customer", "Tom", "Reuter"),
    ("demo_mira", "customer", "Mira", "Sander"),
]

# Fields a visitor can edit in the profile, reset on every run.
EMPTY_PROFILE = {
    "location": "",
    "tel": "",
    "description": "",
    "working_hours": "",
    "uploaded_at": None,
}

IMAGE_SOURCE = Path(__file__).resolve().parents[2] / "demo_images"

PACKAGE_TYPES = ["basic", "standard", "premium"]

ORDER_STATUSES = [
    "in_progress",
    "in_progress",
    "completed",
    "completed",
    "cancelled",
]


class Command(BaseCommand):
    """Creates the demo data used by the frontend."""

    help = "Creates or resets the Coderr demo data."

    @transaction.atomic
    def handle(self, *args: object, **options: object) -> None:
        """Seeds the demo accounts, offers, orders and reviews."""
        self._abort_on_foreign_accounts()
        accounts = self._seed_accounts(DEMO_ACCOUNTS, DEMO_PASSWORD)
        accounts |= self._seed_accounts(DEMO_REVIEWERS, None)
        self._delete_demo_content(accounts.values())
        business = accounts["demo_business"]
        self._seed_offers(business)
        self._seed_orders(accounts["demo_customer"], business)
        self._seed_reviews(accounts, business)

    def _abort_on_foreign_accounts(self) -> None:
        """Stops if a real account uses a demo name or e-mail."""
        for username, *_ in DEMO_ACCOUNTS + DEMO_REVIEWERS:
            email = demo_email(username)
            clashes = User.objects.filter(
                Q(username=username) | Q(email=email)
            ).exclude(username=username, email=email)
            if clashes.exists():
                raise CommandError(
                    f"'{clashes[0].username}' is not a demo account "
                    "but uses a demo name or e-mail."
                )

    def _seed_accounts(
        self, entries: list[tuple], password: str | None
    ) -> dict[str, User]:
        """Creates or overwrites accounts, keyed by username."""
        return {
            entry[0]: self._seed_account(*entry, password)
            for entry in entries
        }

    def _seed_account(
        self,
        username: str,
        user_type: str,
        first_name: str,
        last_name: str,
        password: str | None,
    ) -> User:
        """Creates or overwrites one account, None blocks the login."""
        user, _ = User.objects.update_or_create(
            username=username,
            defaults={
                **EMPTY_PROFILE,
                **DEMO_PROFILES.get(username, {}),
                "file": self._store_image(
                    "profile_pictures", DEMO_PICTURES[username]
                ),
                "type": user_type,
                "first_name": first_name,
                "last_name": last_name,
                "email": demo_email(username),
                "is_staff": False,
                "is_superuser": False,
            },
        )
        user.set_password(password)
        user.save()
        return user

    def _delete_demo_content(self, users: Iterable[User]) -> None:
        """Removes offers, orders and reviews of the demo accounts."""
        Offer.objects.filter(user__in=users).delete()
        Order.objects.filter(
            Q(customer_user__in=users) | Q(business_user__in=users)
        ).delete()
        Review.objects.filter(
            Q(reviewer__in=users) | Q(business_user__in=users)
        ).delete()

    def _seed_offers(self, business: User) -> None:
        """Creates the demo offers of the business account."""
        for data in DEMO_OFFERS:
            offer = Offer.objects.create(
                user=business,
                title=data["title"],
                description=data["description"],
                image=self._store_image("offer_images", data["image"]),
            )
            self._seed_packages(offer, data)

    def _store_image(self, folder: str, name: str) -> str:
        """Copies a demo picture into the media storage, only once."""
        target = f"{folder}/demo/{name}"
        if not default_storage.exists(target):
            with (IMAGE_SOURCE / name).open("rb") as picture:
                default_storage.save(target, File(picture))
        return target

    def _seed_packages(self, offer: Offer, data: dict) -> None:
        """Creates the three packages of one offer."""
        for index, offer_type in enumerate(PACKAGE_TYPES):
            OfferDetail.objects.create(
                offer=offer,
                offer_type=offer_type,
                title=f"{offer.title} {offer_type.title()}",
                price=data["prices"][index],
                delivery_time_in_days=data["days"][index],
                revisions=data["revisions"][index],
                features=data["features"][: index + 1],
            )

    def _seed_orders(self, customer: User, business: User) -> None:
        """Orders one basic package per status entry."""
        packages = OfferDetail.objects.filter(
            offer__user=business, offer_type="basic"
        ).order_by("id")
        for package, status in zip(packages, ORDER_STATUSES):
            Order.objects.create(
                customer_user=customer,
                business_user=business,
                title=package.title,
                revisions=package.revisions,
                delivery_time_in_days=package.delivery_time_in_days,
                price=package.price,
                features=package.features,
                offer_type=package.offer_type,
                status=status,
            )

    def _seed_reviews(
        self, accounts: dict[str, User], business: User
    ) -> None:
        """Creates the reviews about the demo business."""
        for username, rating, age, description in DEMO_REVIEWS:
            review = Review.objects.create(
                business_user=business,
                reviewer=accounts[username],
                rating=rating,
                description=description,
            )
            self._backdate_review(review, age)

    def _backdate_review(self, review: Review, days: int) -> None:
        """Moves a review into the past.

        Saving always sets the current time, only update() skips that.
        """
        date = timezone.now() - timedelta(days=days)
        Review.objects.filter(pk=review.pk).update(
            created_at=date, updated_at=date
        )
