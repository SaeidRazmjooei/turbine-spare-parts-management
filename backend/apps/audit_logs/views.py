"""Views for the audit_logs app."""
from rest_framework import permissions, viewsets

from apps.audit_logs.models import AuditLog
from apps.audit_logs.serializers import AuditLogSerializer


class IsAdminUser(permissions.BasePermission):
    """Allow access only to admin/superuser/staff users."""

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and (request.user.is_staff or request.user.is_superuser)
        )


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for viewing audit logs (read-only).

    Only admin users can access the audit trail.
    """

    queryset = AuditLog.objects.select_related("user").all()
    serializer_class = AuditLogSerializer
    search_fields = ["object_repr"]
    filterset_fields = ["user", "action", "content_type"]
    ordering_fields = ["timestamp", "action"]
    permission_classes = [permissions.IsAuthenticated, IsAdminUser]
