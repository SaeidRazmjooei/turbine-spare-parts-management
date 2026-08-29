"""Views for the accounts app."""
from django.contrib.auth import get_user_model
from rest_framework import permissions, viewsets

from apps.accounts.models import Role
from apps.accounts.serializers import RoleSerializer, UserSerializer

User = get_user_model()


class IsAdminUser(permissions.BasePermission):
    """Allow access only to admin/superuser/staff users."""

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and (request.user.is_staff or request.user.is_superuser)
        )


class UserViewSet(viewsets.ModelViewSet):
    """ViewSet for managing users.

    Only admin/staff users can access this endpoint.
    Regular users can only view their own profile via the /accounts/profile/ endpoint.
    """

    queryset = User.objects.all()
    serializer_class = UserSerializer
    search_fields = ["username", "email", "first_name", "last_name", "employee_id"]
    filterset_fields = ["is_active", "department", "is_active_employee"]
    ordering_fields = ["username", "email", "date_joined"]
    permission_classes = [permissions.IsAuthenticated, IsAdminUser]


class RoleViewSet(viewsets.ModelViewSet):
    """ViewSet for managing roles.

    Only admin/staff users can manage roles.
    """

    queryset = Role.objects.all()
    serializer_class = RoleSerializer
    search_fields = ["name", "description"]
    filterset_fields = ["active"]
    ordering_fields = ["name", "created_at"]
    permission_classes = [permissions.IsAuthenticated, IsAdminUser]
