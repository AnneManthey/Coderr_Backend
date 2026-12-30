from django.utils import timezone
from rest_framework import serializers

from auth_app.models import User
from demo_app.demo_data import DEMO_LOGINS


class RegistrationSerializer(serializers.ModelSerializer):
    """Validates registration data and creates a new user."""

    repeated_password = serializers.CharField(
        write_only=True, trim_whitespace=False
    )

    class Meta:
        model = User
        fields = [
            "username",
            "email",
            "password",
            "repeated_password",
            "type",
        ]
        # The login does not trim either, so spaces have to be kept.
        extra_kwargs = {
            "password": {"write_only": True, "trim_whitespace": False}
        }

    def validate(self, attrs: dict) -> dict:
        """Ensures both passwords match."""
        if attrs["password"] != attrs["repeated_password"]:
            raise serializers.ValidationError(
                {"repeated_password": "Passwords do not match."}
            )
        return attrs

    def create(self, validated_data: dict) -> User:
        """Creates the user with a hashed password."""
        validated_data.pop("repeated_password")
        return User.objects.create_user(**validated_data)


class ProfileBaseSerializer(serializers.ModelSerializer):
    """Shared base for profile output, exposes the user id as 'user'."""

    user = serializers.IntegerField(source="id", read_only=True)


class ProfileDetailSerializer(ProfileBaseSerializer):
    """Full profile for GET and PATCH on a single user."""

    created_at = serializers.DateTimeField(
        source="date_joined", read_only=True
    )

    class Meta:
        model = User
        fields = [
            "user",
            "username",
            "first_name",
            "last_name",
            "file",
            "location",
            "tel",
            "description",
            "working_hours",
            "type",
            "email",
            "created_at",
        ]
        read_only_fields = ["username", "type"]

    def validate_email(self, value: str) -> str:
        """Keeps the e-mail of the public demo accounts unchanged."""
        is_demo = self.instance.username in DEMO_LOGINS
        if is_demo and value != self.instance.email:
            raise serializers.ValidationError(
                "The e-mail of a demo account cannot be changed."
            )
        return value

    def update(self, instance: User, validated_data: dict) -> User:
        """Updates the profile and stamps the time of a new upload."""
        if "file" in validated_data:
            validated_data["uploaded_at"] = timezone.now()
        return super().update(instance, validated_data)


class BusinessProfileSerializer(ProfileBaseSerializer):
    """Business profile for the public list, without email and dates."""

    class Meta:
        model = User
        fields = [
            "user",
            "username",
            "first_name",
            "last_name",
            "file",
            "location",
            "tel",
            "description",
            "working_hours",
            "type",
        ]


class CustomerProfileSerializer(ProfileBaseSerializer):
    """Customer profile for the list, reduced to the documented fields."""

    class Meta:
        model = User
        fields = [
            "user",
            "username",
            "first_name",
            "last_name",
            "file",
            "uploaded_at",
            "type",
        ]


class UserDetailsSerializer(serializers.ModelSerializer):
    """Public name and picture of a user, without contact data."""

    class Meta:
        model = User
        fields = ["first_name", "last_name", "username", "file"]
