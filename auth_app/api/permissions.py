from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsProfileOwnerOrReadOnly(BasePermission):
    """Allows reading any profile but changing only your own."""

    def has_object_permission(self, request, view, obj) -> bool:
        """Lets everyone read, but only the profile owner change it."""
        if request.method in SAFE_METHODS:
            return True
        return obj == request.user
