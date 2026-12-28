from django.contrib.auth import get_user_model
from django.db import transaction
from rest_framework import serializers

from offers_app.models import Offer, OfferDetail

OFFER_TYPES = {"basic", "standard", "premium"}


class OfferDetailSerializer(serializers.ModelSerializer):
    """Full package data, used when creating an offer."""

    class Meta:
        model = OfferDetail
        fields = [
            "id",
            "title",
            "revisions",
            "delivery_time_in_days",
            "price",
            "features",
            "offer_type",
        ]


class OfferDetailLinkSerializer(serializers.ModelSerializer):
    """Short package reference with id and url, used in the offer list."""

    url = serializers.SerializerMethodField()

    class Meta:
        model = OfferDetail
        fields = ["id", "url"]

    def get_url(self, obj) -> str:
        """Returns the short path of the package."""
        return f"/offerdetails/{obj.id}/"


class OfferDetailAbsoluteLinkSerializer(serializers.ModelSerializer):
    """Package reference with an absolute url, used in the offer detail."""

    url = serializers.HyperlinkedIdentityField(view_name="offerdetail-detail")

    class Meta:
        model = OfferDetail
        fields = ["id", "url"]


class UserDetailsSerializer(serializers.ModelSerializer):
    """Name and picture of the offer owner, without contact data."""

    class Meta:
        model = get_user_model()
        fields = ["first_name", "last_name", "username", "file"]


class OfferListSerializer(serializers.ModelSerializer):
    """Offer as shown in the list, details only as links."""

    details = OfferDetailLinkSerializer(many=True, read_only=True)
    min_price = serializers.ReadOnlyField()
    min_delivery_time = serializers.ReadOnlyField()
    user_details = UserDetailsSerializer(source="user", read_only=True)

    class Meta:
        model = Offer
        fields = [
            "id",
            "user",
            "title",
            "image",
            "description",
            "created_at",
            "updated_at",
            "details",
            "min_price",
            "min_delivery_time",
            "user_details",
        ]


class OfferRetrieveSerializer(serializers.ModelSerializer):
    """Single offer with absolute package links."""

    details = OfferDetailAbsoluteLinkSerializer(many=True, read_only=True)
    min_price = serializers.ReadOnlyField()
    min_delivery_time = serializers.ReadOnlyField()
    user_details = UserDetailsSerializer(source="user", read_only=True)

    class Meta:
        model = Offer
        fields = [
            "id",
            "user",
            "title",
            "image",
            "description",
            "created_at",
            "updated_at",
            "details",
            "min_price",
            "min_delivery_time",
            "user_details",
        ]


class OfferCreateSerializer(serializers.ModelSerializer):
    """Creates an offer together with its three packages."""

    image = serializers.FileField(required=False, allow_null=True)
    details = OfferDetailSerializer(many=True)

    class Meta:
        model = Offer
        fields = ["id", "title", "image", "description", "details"]

    def validate_details(self, value):
        """Requires exactly one basic, one standard and one premium package."""
        offer_types = [detail["offer_type"] for detail in value]
        if len(value) != 3 or set(offer_types) != OFFER_TYPES:
            raise serializers.ValidationError(
                "An offer needs exactly one basic, standard and premium "
                "package."
            )
        return value

    @transaction.atomic
    def create(self, validated_data):
        """Saves the offer and its three packages in one transaction.

        The frontend sends "image": null, but the model stores an empty
        string, so a null image is dropped.
        """
        details_data = validated_data.pop("details")
        if validated_data.get("image") is None:
            validated_data.pop("image", None)
        offer = Offer.objects.create(**validated_data)
        OfferDetail.objects.bulk_create(
            OfferDetail(offer=offer, **detail) for detail in details_data
        )
        return offer


class OfferUpdateSerializer(serializers.ModelSerializer):
    """Updates an offer and its packages, matched by offer_type."""

    image = serializers.FileField(required=False, allow_null=True)
    details = OfferDetailSerializer(many=True, required=False)

    class Meta:
        model = Offer
        fields = ["id", "title", "image", "description", "details"]

    def validate_details(self, value):
        """Every package to update must name an existing offer_type."""
        existing = {
            package.offer_type for package in self.instance.details.all()
        }
        if any(detail.get("offer_type") not in existing for detail in value):
            raise serializers.ValidationError(
                "Each package needs an existing offer_type."
            )
        return value

    @transaction.atomic
    def update(self, instance, validated_data):
        """Changes the offer, then each named package by its offer_type.

        As when creating, "image": null keeps the current image.
        """
        details_data = validated_data.pop("details", [])
        if validated_data.get("image", "") is None:
            validated_data.pop("image")
        instance = super().update(instance, validated_data)
        packages = {
            detail.offer_type: detail for detail in instance.details.all()
        }
        for detail_data in details_data:
            package = packages[detail_data["offer_type"]]
            for field, value in detail_data.items():
                setattr(package, field, value)
            package.save()
        return instance
