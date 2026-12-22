from django.contrib import admin

from .models import Offer, OfferDetail


class OfferDetailInline(admin.TabularInline):
    """Shows the three packages directly on the offer page."""

    model = OfferDetail
    extra = 0


@admin.register(Offer)
class OfferAdmin(admin.ModelAdmin):
    """Lists offers and edits their packages on the same page."""

    list_display = ["title", "user", "updated_at"]
    inlines = [OfferDetailInline]


@admin.register(OfferDetail)
class OfferDetailAdmin(admin.ModelAdmin):
    """Lists single packages with their offer, type and price.

    __str__ reads the offer title, so the offer is loaded in one query.
    """

    list_display = ["offer", "offer_type", "price", "delivery_time_in_days"]
    list_filter = ["offer_type"]
    list_select_related = ["offer"]
