"""Admin configuration for the accounts app."""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth import get_user_model

from apps.accounts.models import Role, UserRole

User = get_user_model()


class UserRoleInline(admin.TabularInline):
    """Inline for user roles."""

    model = UserRole
    fk_name = "user"
    extra = 0
    readonly_fields = ["assigned_at"]


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Custom admin for User model."""

    list_display = [
        "username",
        "email",
        "first_name",
        "last_name",
        "employee_id",
        "department",
        "is_active_employee",
        "is_active",
    ]
    list_filter = ["is_active", "is_active_employee", "department"]
    search_fields = ["username", "email", "first_name", "last_name", "employee_id"]
    ordering = ["username"]
    inlines = [UserRoleInline]

    fieldsets = BaseUserAdmin.fieldsets + (
        (
            "Employee Information",
            {
                "fields": (
                    "employee_id",
                    "department",
                    "phone",
                    "shift",
                    "is_active_employee",
                    "avatar",
                )
            },
        ),
    )


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    """Admin for Role model."""

    list_display = ["name", "description", "active", "created_at"]
    list_filter = ["active"]
    search_fields = ["name", "description"]
    filter_horizontal = ["permissions"]
