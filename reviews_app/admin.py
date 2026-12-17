from django.contrib import admin

from .models import Review


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    """Admin list of all reviews."""

    list_display = ["id", "business_user", "reviewer", "rating", "updated_at"]
