from django.contrib.auth.models import AbstractUser
from django.core.validators import FileExtensionValidator
from django.db import models


class User(AbstractUser):
    """Platform user with profile data, either customer or business."""

    TYPE_CHOICES = [
        ("customer", "Customer"),
        ("business", "Business"),
    ]

    email = models.EmailField(unique=True)
    type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    file = models.FileField(
        upload_to="profile_pictures/",
        blank=True,
        validators=[
            FileExtensionValidator(["jpg", "jpeg", "png", "gif", "webp"])
        ],
    )
    location = models.CharField(max_length=100, blank=True)
    tel = models.CharField(max_length=30, blank=True)
    description = models.TextField(blank=True)
    working_hours = models.CharField(max_length=50, blank=True)
    # Set when a profile picture is uploaded, empty until then.
    uploaded_at = models.DateTimeField(null=True, blank=True)

    def __str__(self) -> str:
        """Returns the username with the user type."""
        return f"{self.username} ({self.type})"
