from django.urls import reverse
from rest_framework import status
from rest_framework.authtoken.models import Token

from auth_app.models import User
from offers_app.models import Offer, OfferDetail
from offers_app.tests.test_offers_list_create import OfferTestBase


class OfferDetailTestBase(OfferTestBase):
    """Adds an offer with three packages and a second business user."""

    def setUp(self):
        super().setUp()
        self.other_business = User.objects.create_user(
            "other", "other@mail.de", "pass12345", type="business"
        )
        self.other_token = Token.objects.create(user=self.other_business)
        self.offer = Offer.objects.create(
            user=self.business, title="Logo Paket"
        )
        for offer_type, price in [
            ("basic", 100),
            ("standard", 200),
            ("premium", 500),
        ]:
            OfferDetail.objects.create(
                offer=self.offer,
                title=f"{offer_type} Design",
                revisions=2,
                delivery_time_in_days=5,
                price=price,
                features=["Logo"],
                offer_type=offer_type,
            )
        self.url = reverse("offer-detail", kwargs={"pk": self.offer.id})


class OfferRetrieveTests(OfferDetailTestBase):
    """Tests for GET /api/offers/{id}/, incl. 404 for the view."""

    def test_get_offer_returns_200(self):
        self.login(self.customer_token)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        url = response.data["details"][0]["url"]
        self.assertTrue(url.startswith("http://"))
        self.assertEqual(response.data["min_price"], 100)
        self.assertEqual(response.data["min_delivery_time"], 5)

    def test_get_offer_without_token_returns_200(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_offer_contains_user_details(self):
        response = self.client.get(self.url)
        self.assertEqual(response.data["user_details"]["username"], "business")

    def test_get_unknown_offer_returns_404(self):
        self.login(self.customer_token)
        url = reverse("offer-detail", kwargs={"pk": 9999})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)


class OfferUpdateTests(OfferDetailTestBase):
    """Tests for PATCH /api/offers/{id}/."""

    def patch_basic_price(self):
        data = {"details": [{"offer_type": "basic", "price": 150}]}
        return self.client.patch(self.url, data, format="json")

    def test_owner_can_patch_detail(self):
        self.login(self.business_token)
        basic = self.offer.details.get(offer_type="basic")
        response = self.patch_basic_price()
        basic.refresh_from_db()
        standard = self.offer.details.get(offer_type="standard")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(basic.price, 150)
        self.assertEqual(standard.price, 200)
        self.assertEqual(OfferDetail.objects.count(), 3)
        self.assertIn("features", response.data["details"][0])

    def test_patch_with_unknown_offer_type_returns_400(self):
        self.login(self.business_token)
        data = {"details": [{"offer_type": "gold", "price": 150}]}
        response = self.client.patch(self.url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_patch_without_offer_type_returns_400(self):
        self.login(self.business_token)
        data = {"details": [{"price": 150}]}
        response = self.client.patch(self.url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_patch_missing_package_returns_400(self):
        self.login(self.business_token)
        self.offer.details.filter(offer_type="basic").delete()
        response = self.patch_basic_price()
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_patch_with_null_image_keeps_offer(self):
        self.login(self.business_token)
        data = {"title": "New title", "image": None}
        response = self.client.patch(self.url, data, format="json")
        self.offer.refresh_from_db()
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(self.offer.title, "New title")

    def test_patch_without_token_returns_401(self):
        data = {"title": "New title"}
        response = self.client.patch(self.url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_other_business_cannot_patch_returns_403(self):
        self.login(self.other_token)
        response = self.patch_basic_price()
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)


class OfferDeleteTests(OfferDetailTestBase):
    """Tests for DELETE /api/offers/{id}/."""

    def test_owner_can_delete_offer(self):
        self.login(self.business_token)
        response = self.client.delete(self.url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Offer.objects.count(), 0)
        self.assertEqual(OfferDetail.objects.count(), 0)

    def test_other_business_cannot_delete_returns_403(self):
        self.login(self.other_token)
        response = self.client.delete(self.url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)


class OfferDetailRetrieveTests(OfferDetailTestBase):
    """Tests for GET /api/offerdetails/{id}/."""

    def setUp(self):
        super().setUp()
        self.basic = self.offer.details.get(offer_type="basic")
        self.detail_url = reverse(
            "offerdetail-detail", kwargs={"pk": self.basic.id}
        )

    def test_get_offerdetail_returns_200(self):
        self.login(self.customer_token)
        response = self.client.get(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["offer_type"], "basic")
        self.assertIn("features", response.data)

    def test_get_offerdetail_without_token_returns_200(self):
        response = self.client.get(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
