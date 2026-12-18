from django.shortcuts import get_object_or_404
from rest_framework import serializers

from offers_app.models import OfferDetail
from orders_app.models import Order


class OrderSerializer(serializers.ModelSerializer):
    """Full order data, read only."""

    class Meta:
        model = Order
        fields = [
            "id",
            "customer_user",
            "business_user",
            "title",
            "revisions",
            "delivery_time_in_days",
            "price",
            "features",
            "offer_type",
            "status",
            "created_at",
            "updated_at",
        ]


class OrderCreateSerializer(serializers.ModelSerializer):
    """Creates an order as a copy of the chosen package."""

    offer_detail_id = serializers.IntegerField(write_only=True)

    class Meta:
        model = Order
        fields = ["offer_detail_id"]

    def create(self, validated_data):
        """Copies the chosen package into a new order, 404 if unknown."""
        detail = get_object_or_404(
            OfferDetail.objects.select_related("offer"),
            pk=validated_data["offer_detail_id"],
        )
        return Order.objects.create(
            customer_user=validated_data["customer_user"],
            business_user_id=detail.offer.user_id,
            title=detail.title,
            revisions=detail.revisions,
            delivery_time_in_days=detail.delivery_time_in_days,
            price=detail.price,
            features=detail.features,
            offer_type=detail.offer_type,
        )

    def to_representation(self, instance):
        """Answers with the full order instead of the input field."""
        return OrderSerializer(instance).data


class OrderStatusSerializer(serializers.ModelSerializer):
    """Changes the status of an order and nothing else."""

    class Meta:
        model = Order
        fields = ["status"]

    def validate(self, attrs):
        """Rejects requests that contain any field besides status."""
        if set(self.initial_data) - {"status"}:
            raise serializers.ValidationError(
                "Only the status can be changed."
            )
        return attrs

    def to_representation(self, instance):
        """Answers with the full order."""
        return OrderSerializer(instance).data
