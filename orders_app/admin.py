from django.contrib import admin

from .models import Order


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    """Lists orders with their customer, business user and status."""

    list_display = ["title", "customer_user", "business_user", "status"]
    list_filter = ["status"]
