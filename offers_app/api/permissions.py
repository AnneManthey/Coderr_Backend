from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsBusinessOrReadOnly(BasePermission):
    """Allows reading for everyone but creating only for business users."""

    def has_permission(self, request, view) -> bool:
        if request.method in SAFE_METHODS:
            return True
        user = request.user
        return user.is_authenticated and user.type == "business"


class IsOfferOwnerOrReadOnly(BasePermission):
    """Allows reading an offer but changing or deleting only your own."""

    def has_object_permission(self, request, view, obj) -> bool:
        if request.method in SAFE_METHODS:
            return True
        return obj.user == request.user
