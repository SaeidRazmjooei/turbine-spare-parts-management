"""Serializers for the audit_logs app."""
from rest_framework import serializers

from apps.audit_logs.models import AuditLog


class AuditLogSerializer(serializers.ModelSerializer):
    """Serializer for AuditLog model."""

    user_display = serializers.CharField(
        source="user.get_full_name", read_only=True, default=None
    )

    class Meta:
        """Meta options."""

        model = AuditLog
        fields = [
            "id",
            "user",
            "user_display",
            "action",
            "content_type",
            "object_id",
            "object_repr",
            "changes",
            "ip_address",
            "timestamp",
        ]
        read_only_fields = ["id", "timestamp"]
