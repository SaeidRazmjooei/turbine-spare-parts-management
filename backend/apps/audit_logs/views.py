"""Views for the audit_logs app."""
from rest_framework import viewsets

from apps.audit_logs.models import AuditLog
from apps.audit_logs.serializers import AuditLogSerializer


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for viewing audit logs (read-only)."""

    queryset = AuditLog.objects.select_related("user").all()
    serializer_class = AuditLogSerializer
    search_fields = ["object_repr"]
    filterset_fields = ["user", "action", "content_type"]
    ordering_fields = ["timestamp", "action"]
