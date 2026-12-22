from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsCustomerReviewerOrReadOnly(BasePermission):
    """Allows only customers to write reviews."""

    message = "Only customers can write reviews."

    def has_permission(self, request, view) -> bool:
        """Lets everyone read, only customers write."""
        if request.method in SAFE_METHODS:
            return True
        return request.user.type == "customer"


class IsReviewOwner(BasePermission):
    """Allows only the author of a review to change or delete it."""

    def has_object_permission(self, request, view, obj) -> bool:
        """Checks that the user wrote this review."""
        return obj.reviewer == request.user
