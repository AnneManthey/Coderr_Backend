from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase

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
