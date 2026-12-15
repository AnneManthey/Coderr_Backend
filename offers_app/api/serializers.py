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
        return f"/offerdetails/{obj.id}/"


class OfferListSerializer(serializers.ModelSerializer):
    """Offer as shown in the list, details only as links."""

    details = OfferDetailLinkSerializer(many=True, read_only=True)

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
                "An offer needs exactly one basic, standard and premium package."
            )
        return value

    @transaction.atomic
    def create(self, validated_data):
        details_data = validated_data.pop("details")
        # The frontend sends "image": null, the model stores an empty string.
        if validated_data.get("image") is None:
            validated_data.pop("image", None)
        offer = Offer.objects.create(**validated_data)
        OfferDetail.objects.bulk_create(
            OfferDetail(offer=offer, **detail) for detail in details_data
        )
        return offer
