from rest_framework import serializers
from rest_framework.exceptions import PermissionDenied

from auth_app.api.serializers import UserDetailsSerializer
from reviews_app.models import Review


class ReviewSerializer(serializers.ModelSerializer):
    """Reads and creates reviews."""

    reviewer_details = UserDetailsSerializer(source="reviewer", read_only=True)

    class Meta:
        model = Review
        fields = [
            "id",
            "business_user",
            "reviewer",
            "rating",
            "description",
            "created_at",
            "updated_at",
            "reviewer_details",
        ]
        read_only_fields = ["reviewer"]

    def validate_business_user(self, value):
        """Only business users can be reviewed."""
        if value.type != "business":
            raise serializers.ValidationError("Not a business user.")
        return value

    def validate(self, attrs):
        """Allows one review per customer and business user, else 403."""
        reviewer = self.context["request"].user
        if reviewer.written_reviews.filter(
            business_user=attrs["business_user"]
        ).exists():
            raise PermissionDenied("You already reviewed this business.")
        return attrs


class ReviewUpdateSerializer(serializers.ModelSerializer):
    """Changes rating and description of a review and nothing else."""

    class Meta:
        model = Review
        fields = ["rating", "description"]

    def validate(self, attrs):
        """Rejects requests that contain any other field."""
        if set(self.initial_data) - set(self.fields):
            raise serializers.ValidationError(
                "Only rating and description can be changed."
            )
        return attrs

    def to_representation(self, instance):
        """Answers with the full review."""
        return ReviewSerializer(instance, context=self.context).data
