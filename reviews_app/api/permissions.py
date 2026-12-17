from rest_framework.exceptions import NotAuthenticated
from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsCustomerReviewerOrReadOnly(BasePermission):
    """Allows only customers to write reviews."""

    def has_permission(self, request, view) -> bool:
        if request.method in SAFE_METHODS:
            return True
        if request.user.type != "customer":
            raise NotAuthenticated("Only customers can write reviews.")
        return True
