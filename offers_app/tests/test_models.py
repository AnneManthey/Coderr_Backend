from django.test import SimpleTestCase

from offers_app.models import Offer, OfferDetail


class OfferModelTests(SimpleTestCase):
    """Tests for the text representation of offers and packages."""

    def test_offer_str_shows_title(self):
        offer = Offer(title="Logo Paket")
        self.assertEqual(str(offer), "Logo Paket")

    def test_offer_detail_str_shows_offer_and_type(self):
        offer = Offer(title="Logo Paket")
        detail = OfferDetail(offer=offer, offer_type="basic")
        self.assertEqual(str(detail), "Logo Paket (basic)")
