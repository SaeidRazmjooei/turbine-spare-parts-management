"""
Audit Logs services.

Provides helper functions for recording audit trail entries.
"""
from typing import Any, Optional

from django.contrib.contenttypes.models import ContentType

from apps.audit_logs.models import AuditLog


def log_action(
    user=None,
    action: str = "create",
    obj=None,
    changes: Optional[dict[str, Any]] = None,
    ip_address: Optional[str] = None,
) -> AuditLog:
    """Record an audit log entry.

    Args:
        user: The user performing the action.
        action: One of create, update, delete, view, export, approve, reject.
        obj: The model instance being acted upon.
        changes: Dict with 'old' and 'new' value snapshots.
        ip_address: Client IP address.

    Returns:
        The created AuditLog entry.
    """
    content_type = None
    object_id = None
    object_repr = ""

    if obj is not None:
        content_type = ContentType.objects.get_for_model(obj)
        object_id = obj.pk
        object_repr = str(obj)[:200]

    return AuditLog.objects.create(
        user=user,
        action=action,
        content_type=content_type,
        object_id=object_id,
        object_repr=object_repr,
        changes=changes or {},
        ip_address=ip_address,
    )


def get_client_ip(request) -> Optional[str]:
    """Extract client IP from request."""
    x_forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
    if x_forwarded:
        return x_forwarded.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")
