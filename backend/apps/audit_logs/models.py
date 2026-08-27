"""Models for the audit_logs app.

Phase 2: Stub implementation. Audit logs are append-only and immutable.
Full implementation in Phase 3.
"""
from django.db import models

from apps.core.models import UUIDModel


class AuditLog(UUIDModel):
    """Immutable audit log entry.

    Append-only: cannot be edited or deleted.
    """

    user = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="audit_logs",
    )
    action = models.CharField(
        max_length=20,
        choices=[
            ("create", "Create"),
            ("update", "Update"),
            ("delete", "Delete"),
            ("view", "View"),
            ("export", "Export"),
            ("approve", "Approve"),
            ("reject", "Reject"),
        ],
        db_index=True,
    )
    content_type = models.ForeignKey(
        "contenttypes.ContentType",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
    )
    object_id = models.PositiveIntegerField(null=True, blank=True)
    object_repr = models.CharField(max_length=200, blank=True, default="")
    changes = models.JSONField(default=dict, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        """Meta options."""

        verbose_name = "Audit Log"
        verbose_name_plural = "Audit Logs"
        ordering = ["-timestamp"]

    def __str__(self) -> str:
        """Return string representation."""
        return f"{self.action} by {self.user} at {self.timestamp}"
