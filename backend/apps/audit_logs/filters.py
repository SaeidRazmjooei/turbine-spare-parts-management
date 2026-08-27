"""Filters for the audit_logs app."""
import django_filters

from apps.audit_logs.models import AuditLog


class AuditLogFilter(django_filters.FilterSet):
    """Filter for AuditLog model."""

    class Meta:
        """Meta options."""

        model = AuditLog
        fields = ["user", "action", "content_type"]
