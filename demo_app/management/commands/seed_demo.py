from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

User = get_user_model()

# Public on purpose: the frontend offers a one-click login with these
# demo accounts. They have no admin rights. Never reuse this password.
DEMO_PASSWORD = "coderr-demo"

DEMO_ACCOUNTS = [
    ("demo_customer", "customer"),
    ("demo_business", "business"),
]


class Command(BaseCommand):
    """Creates the demo data used by the frontend."""

    help = "Creates or resets the Coderr demo data."

    def handle(self, *args, **options) -> None:
        """Seeds both demo accounts."""
        for username, user_type in DEMO_ACCOUNTS:
            self._seed_account(username, user_type)

    def _seed_account(self, username: str, user_type: str) -> None:
        """Creates or overwrites one demo account."""
        user, _ = User.objects.update_or_create(
            username=username,
            defaults={
                "type": user_type,
                "email": f"{username}@example.com",
                "is_staff": False,
                "is_superuser": False,
            },
        )
        user.set_password(DEMO_PASSWORD)
        user.save()
