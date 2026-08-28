"""User model for the accounts app."""
import uuid

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.functional import cached_property

from apps.core.models import BaseModelUUID


class User(AbstractUser):
    """Extended User model with employee-specific fields."""

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )
    employee_id = models.CharField(
        max_length=50,
        unique=True,
        null=True,
        blank=True,
        db_index=True,
        help_text="Unique employee identifier",
    )
    department = models.CharField(
        max_length=100,
        blank=True,
        default="",
        db_index=True,
    )
    phone = models.CharField(max_length=20, blank=True, default="")
    shift = models.CharField(max_length=50, blank=True, default="")
    is_active_employee = models.BooleanField(default=True)
    avatar = models.ImageField(upload_to="avatars/", blank=True, null=True)

    class Meta:
        """Meta options for User model."""

        verbose_name = "User"
        verbose_name_plural = "Users"
        ordering = ["username"]
        indexes = [
            models.Index(fields=["employee_id"], name="idx_user_employee_id"),
            models.Index(fields=["department"], name="idx_user_department"),
        ]

    @cached_property
    def role_names(self) -> list[str]:
        """Return a list of role names assigned to this user."""
        return list(
            self.user_roles.filter(role__active=True).values_list(
                "role__name", flat=True
            )
        )

    def has_role(self, *role_names: str) -> bool:
        """Check if user has any of the given roles."""
        return bool(
            self.user_roles.filter(role__name__in=role_names, role__active=True).exists()
        )

    def get_all_permissions_flat(self) -> set[str]:
        """Return the union of all permission codenames from all assigned roles."""
        return set(
            self.user_roles.filter(role__active=True)
            .values_list("role__permissions__codename", flat=True)
            .distinct()
        )

    def has_perm_from_role(self, perm: str) -> bool:
        """Check if user has a specific permission via any assigned role."""
        if self.is_superuser:
            return True
        return (
            self.user_roles.filter(
                role__active=True, role__permissions__codename=perm
            ).exists()
        )

    def __str__(self) -> str:
        """Return string representation."""
        return self.get_full_name() or self.username


class Role(BaseModelUUID):
    """User roles for RBAC."""

    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, default="")
    permissions = models.ManyToManyField(
        "auth.Permission",
        blank=True,
        related_name="roles",
        help_text="Django permissions assigned to this role",
    )
    active = models.BooleanField(default=True)

    class Meta:
        """Meta options for Role model."""

        verbose_name = "Role"
        verbose_name_plural = "Roles"
        ordering = ["name"]

    def has_permission(self, codename: str) -> bool:
        """Check if this role has a specific permission."""
        return self.permissions.filter(codename=codename).exists()

    def __str__(self) -> str:
        """Return string representation."""
        return self.name


class UserRole(BaseModelUUID):
    """Maps users to roles."""

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="user_roles",
    )
    role = models.ForeignKey(
        Role,
        on_delete=models.CASCADE,
        related_name="user_roles",
    )
    assigned_at = models.DateTimeField(auto_now_add=True)
    assigned_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_roles",
    )

    class Meta:
        """Meta options for UserRole model."""

        verbose_name = "User Role"
        verbose_name_plural = "User Roles"
        unique_together = ["user", "role"]

    def __str__(self) -> str:
        """Return string representation."""
        return f"{self.user} - {self.role}"
