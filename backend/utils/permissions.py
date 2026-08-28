"""Custom permission classes for the Turbine Spare Parts Management System."""
from rest_framework import permissions


class IsAdmin(permissions.BasePermission):
    """Allow access only to admin/staff users."""

    def has_permission(self, request, view):
        """Check if user is admin."""
        return request.user and request.user.is_authenticated and request.user.is_staff


class IsSuperAdmin(permissions.BasePermission):
    """Allow access only to superusers."""

    def has_permission(self, request, view):
        """Check if user is superuser."""
        return request.user and request.user.is_authenticated and request.user.is_superuser


class HasRole(permissions.BasePermission):
    """Check if user has one of the specified roles.

    Usage in view:
        permission_classes = [HasRole.with_roles("Administrator", "Maintenance Manager")]
    """

    _required_roles: list[str] = []

    @classmethod
    def with_roles(cls, *role_names: str) -> type:
        """Create a permission class requiring specific roles."""
        klass = type(
            f"HasRole_{'_'.join(role_names)}",
            (permissions.BasePermission,),
            {
                "_required_roles": list(role_names),
                "has_permission": lambda self, request, view: (
                    request.user
                    and request.user.is_authenticated
                    and request.user.has_role(*role_names)
                ),
            },
        )
        return klass

    def has_permission(self, request, view):
        """Check if user has any of the required roles."""
        if not self._required_roles:
            return True
        return (
            request.user
            and request.user.is_authenticated
            and request.user.has_role(*self._required_roles)
        )


class HasPermission(permissions.BasePermission):
    """Check if user has a specific Django permission via their roles.

    Usage in view:
        permission_classes = [HasPermission.with_perm("view_turbine")]
    """

    _required_perm: str = ""

    @classmethod
    def with_perm(cls, perm: str) -> type:
        """Create a permission class requiring a specific permission."""
        return type(
            f"HasPerm_{perm.replace('.', '_')}",
            (permissions.BasePermission,),
            {
                "_required_perm": perm,
                "has_permission": lambda self, request, view: (
                    request.user
                    and request.user.is_authenticated
                    and (
                        request.user.is_superuser
                        or request.user.has_perm_from_role(perm)
                    )
                ),
            },
        )

    def has_permission(self, request, view):
        """Check if user has the required permission."""
        if not self._required_perm:
            return True
        return (
            request.user
            and request.user.is_authenticated
            and (
                request.user.is_superuser
                or request.user.has_perm_from_role(self._required_perm)
            )
        )


class IsOwnerOrAdmin(permissions.BasePermission):
    """Allow access to object owner or admin users."""

    def has_object_permission(self, request, view, obj):
        """Check if user is the owner or admin."""
        if request.user.is_staff:
            return True
        # Check common owner fields
        if hasattr(obj, "user"):
            return obj.user == request.user
        if hasattr(obj, "created_by"):
            return obj.created_by == request.user
        return False


class IsReadOnlyOrAdmin(permissions.BasePermission):
    """Allow read-only access to authenticated users, write access to admins."""

    def has_permission(self, request, view):
        """Check permission level."""
        if request.method in permissions.SAFE_METHODS:
            return request.user and request.user.is_authenticated
        return request.user and request.user.is_authenticated and request.user.is_staff
