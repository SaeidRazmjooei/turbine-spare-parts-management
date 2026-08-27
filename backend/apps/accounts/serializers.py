"""Serializers for the accounts app."""
from django.contrib.auth import get_user_model
from rest_framework import serializers

from apps.accounts.models import Role, UserRole

User = get_user_model()


class RoleSerializer(serializers.ModelSerializer):
    """Serializer for Role model."""

    class Meta:
        """Meta options."""

        model = Role
        fields = ["id", "name", "description", "active", "created_at", "updated_at"]
        read_only_fields = ["id", "created_at", "updated_at"]


class UserRoleSerializer(serializers.ModelSerializer):
    """Serializer for UserRole model."""

    role_name = serializers.CharField(source="role.name", read_only=True)

    class Meta:
        """Meta options."""

        model = UserRole
        fields = ["id", "role", "role_name", "assigned_at"]
        read_only_fields = ["id", "assigned_at"]


class UserSerializer(serializers.ModelSerializer):
    """Serializer for User model."""

    roles = UserRoleSerializer(many=True, read_only=True)
    full_name = serializers.CharField(source="get_full_name", read_only=True)

    class Meta:
        """Meta options."""

        model = User
        fields = [
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "full_name",
            "employee_id",
            "department",
            "phone",
            "shift",
            "is_active_employee",
            "is_active",
            "roles",
            "date_joined",
        ]
        read_only_fields = ["id", "date_joined"]


class UserCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating users."""

    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        """Meta options."""

        model = User
        fields = [
            "id",
            "username",
            "email",
            "password",
            "first_name",
            "last_name",
            "employee_id",
            "department",
            "phone",
            "shift",
        ]
        read_only_fields = ["id"]

    def create(self, validated_data: dict) -> User:
        """Create a new user with encrypted password."""
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user
