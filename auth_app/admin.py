from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    """Admin for the custom user including its profile fields."""

    list_display = ("username", "email", "type", "is_staff")
    list_filter = ("type", "is_staff", "is_active")
    fieldsets = UserAdmin.fieldsets + (
        (
            "Profile",
            {
                "fields": (
                    "type",
                    "file",
                    "location",
                    "tel",
                    "description",
                    "working_hours",
                    "uploaded_at",
                )
            },
        ),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Profile", {"fields": ("email", "type")}),
    )
