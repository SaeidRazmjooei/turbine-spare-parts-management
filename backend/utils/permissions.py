"""Custom permission classes for the API."""
from rest_framework.permissions import BasePermission


class IsAdminUser(BasePermission):
    """Allow access only to admin users."""

    def has_permission(self, request, view) -> bool:
        """Check if user is admin."""
        return request.user and request.user.is_staff


class IsOwnerOrReadOnly(BasePermission):
    """Allow access only to the owner of an object."""

    def has_object_permission(self, request, view, obj) -> bool:
        """Allow read-only for any request, write only for owner."""
        if request.method in ("GET", "HEAD", "OPTIONS"):
            return True
        return obj.created_by == request.user


class IsWarehouseManager(BasePermission):
    """Allow access to warehouse managers and above."""

    def has_permission(self, request, view) -> bool:
        """Check if user has warehouse management role."""
        return (
            request.user
            and request.user.is_authenticated
            and (
                request.user.is_staff
                or request.user.user_roles.filter(
                    role__name__in=["Admin", "Warehouse Manager"]
                ).exists()
            )
        )


class IsProcurementOfficer(BasePermission):
    """Allow access to procurement officers and above."""

    def has_permission(self, request, view) -> bool:
        """Check if user has procurement role."""
        return (
            request.user
            and request.user.is_authenticated
            and (
                request.user.is_staff
                or request.user.user_roles.filter(
                    role__name__in=["Admin", "Procurement Officer", "Manager"]
                ).exists()
            )
        )
