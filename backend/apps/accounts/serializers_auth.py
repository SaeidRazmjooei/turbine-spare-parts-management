"""Auth-specific serializers for login, profile, and password management."""
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

User = get_user_model()


class UserLoginSerializer(serializers.Serializer):
    """Serializer for login request body (username + password)."""

    username = serializers.CharField()
    password = serializers.CharField(write_only=True)


class UserRoleNestedSerializer(serializers.Serializer):
    """Read-only nested role info for auth responses."""

    id = serializers.UUIDField(read_only=True)
    name = serializers.CharField(read_only=True)


class AuthUserSerializer(serializers.ModelSerializer):
    """User serializer returned inside auth responses (login, profile)."""

    roles = serializers.SerializerMethodField()
    full_name = serializers.CharField(source="get_full_name", read_only=True)
    permissions = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "full_name",
            "is_staff",
            "is_active",
            "roles",
            "permissions",
            "date_joined",
        ]
        read_only_fields = fields

    def get_roles(self, obj) -> list[dict]:
        """Return list of active role dicts."""
        return list(
            obj.user_roles.filter(role__active=True).values(
                "role__id", "role__name"
            )
        )

    def get_permissions(self, obj) -> list[str]:
        """Return flat list of permission codenames from roles."""
        return sorted(obj.get_all_permissions_flat())


class LoginResponseSerializer(serializers.Serializer):
    """Shape of the data field in login success response."""

    access = serializers.CharField()
    refresh = serializers.CharField()
    user = AuthUserSerializer()


class ProfileResponseSerializer(serializers.Serializer):
    """Shape of the data field in profile success response."""

    user = AuthUserSerializer()


class ChangePasswordSerializer(serializers.Serializer):
    """Validate old password and new password for authenticated change."""

    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, min_length=8)

    def validate_old_password(self, value: str) -> str:
        """Ensure the old password is correct."""
        user = self.context["request"].user
        if not user.check_password(value):
            raise serializers.ValidationError("Current password is incorrect.")
        return value

    def validate_new_password(self, value: str) -> str:
        """Run Django password validators."""
        validate_password(value, user=self.context["request"].user)
        return value


class PasswordResetRequestSerializer(serializers.Serializer):
    """Request a password reset (email-based). In production this sends an email."""

    email = serializers.EmailField()


class SetPasswordSerializer(serializers.Serializer):
    """Set a new password (for password reset flow)."""

    token = serializers.CharField()
    new_password = serializers.CharField(write_only=True, min_length=8)

    def validate_new_password(self, value: str) -> str:
        validate_password(value)
        return value


class UpdateProfileSerializer(serializers.ModelSerializer):
    """Allow users to update their own profile fields."""

    class Meta:
        model = User
        fields = [
            "first_name",
            "last_name",
            "email",
            "phone",
        ]
