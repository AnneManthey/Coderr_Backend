from django.test import SimpleTestCase

from auth_app.models import User


class UserModelTests(SimpleTestCase):
    """Tests for the text representation of the user."""

    def test_str_shows_username_and_type(self):
        user = User(username="anne", type="business")
        self.assertEqual(str(user), "anne (business)")
