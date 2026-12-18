from django.test import SimpleTestCase

from orders_app.models import Order


class OrderModelTests(SimpleTestCase):
    """Tests for the text representation of the order."""

    def test_str_shows_title_and_status(self):
        order = Order(title="Logo Design", status="completed")
        self.assertEqual(str(order), "Logo Design (completed)")
