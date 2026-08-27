"""Views for the accounts app."""
from django.contrib.auth import get_user_model
from rest_framework import permissions, viewsets

from apps.accounts.models import Role
from apps.accounts.serializers import RoleSerializer, UserSerializer

User = get_user_model()


class UserViewSet(viewsets.ModelViewSet):
    """ViewSet for managing users."""

    queryset = User.objects.all()
    serializer_class = UserSerializer
    search_fields = ["username", "email", "first_name", "last_name", "employee_id"]
    filterset_fields = ["is_active", "department", "is_active_employee"]
    ordering_fields = ["username", "email", "date_joined"]


class RoleViewSet(viewsets.ModelViewSet):
    """ViewSet for managing roles."""

    queryset = Role.objects.all()
    serializer_class = RoleSerializer
    search_fields = ["name", "description"]
    filterset_fields = ["active"]
    ordering_fields = ["name", "created_at"]
