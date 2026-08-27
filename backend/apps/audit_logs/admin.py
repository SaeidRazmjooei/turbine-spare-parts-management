"""Admin configuration for the audit_logs app."""
from django.contrib import admin

from apps.audit_logs.models import AuditLog


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    """Admin for AuditLog model."""

    list_display = [
        "action",
        "user",
        "object_repr",
        "ip_address",
        "timestamp",
    ]
    list_filter = ["action", "timestamp"]
    search_fields = ["object_repr"]
    raw_id_fields = ["user"]
    readonly_fields = [
        "id",
        "user",
        "action",
        "content_type",
        "object_id",
        "object_repr",
        "changes",
        "ip_address",
        "timestamp",
    ]

    def has_add_permission(self, request):  # type: ignore[override]
        """Audit logs cannot be created through admin."""
        return False

    def has_change_permission(self, request, obj=None):  # type: ignore[override]
        """Audit logs cannot be modified."""
        return False

    def has_delete_permission(self, request, obj=None):  # type: ignore[override]
        """Audit logs cannot be deleted."""
        return False
