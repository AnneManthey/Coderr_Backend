from django.conf import settings
from django.core.validators import FileExtensionValidator, MinValueValidator
from django.db import models


class Offer(models.Model):
    """Offer of a business user, made up of three packages (details)."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="offers",
    )
    title = models.CharField(max_length=255)
    image = models.FileField(
        upload_to="offer_images/",
        blank=True,
        validators=[
            FileExtensionValidator(["jpg", "jpeg", "png", "gif", "webp"])
        ],
    )
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        # A fixed order keeps the pagination stable.
        ordering = ["-updated_at"]

    def __str__(self) -> str:
        """Returns the offer title."""
        return self.title


class OfferDetail(models.Model):
    """One package of an offer: basic, standard or premium."""

    OFFER_TYPE_CHOICES = [
        ("basic", "Basic"),
        ("standard", "Standard"),
        ("premium", "Premium"),
    ]

    offer = models.ForeignKey(
        Offer,
        on_delete=models.CASCADE,
        related_name="details",
    )
    title = models.CharField(max_length=255)
    # -1 presumably means unlimited revisions in the frontend.
    revisions = models.IntegerField(validators=[MinValueValidator(-1)])
    delivery_time_in_days = models.PositiveIntegerField()
    price = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[MinValueValidator(0)]
    )
    features = models.JSONField(default=list)
    offer_type = models.CharField(max_length=10, choices=OFFER_TYPE_CHOICES)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["offer", "offer_type"],
                name="unique_offer_type_per_offer",
            )
        ]

    def __str__(self) -> str:
        """Returns the offer title with the package type."""
        return f"{self.offer.title} ({self.offer_type})"
