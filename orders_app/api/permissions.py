from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsCustomerOrReadOnly(BasePermission):
    """Allows only customers to create orders."""

    def has_permission(self, request, view) -> bool:
        """Lets everyone read, only customers write."""
        if request.method in SAFE_METHODS:
            return True
        return request.user.type == "customer"


class IsOrderBusinessUser(BasePermission):
    """Allows only the business user of an order to change it."""

    def has_object_permission(self, request, view, obj) -> bool:
        """Checks that the user is the business user of this order."""
        return obj.business_user == request.user
