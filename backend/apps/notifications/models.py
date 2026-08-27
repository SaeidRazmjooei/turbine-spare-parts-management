"""Models for the notifications app.

Phase 2: Stub implementation. Full models in Phase 3.
"""
from django.db import models

from apps.core.models import BaseModelUUID


class Notification(BaseModelUUID):
    """In-app notification for users."""

    user = models.ForeignKey(
        "accounts.User",
        on_delete=models.CASCADE,
        related_name="notifications",
    )
    title = models.CharField(max_length=200)
    message = models.TextField()
    notification_type = models.CharField(
        max_length=20,
        choices=[
            ("info", "Info"),
            ("warning", "Warning"),
            ("error", "Error"),
            ("task", "Task"),
        ],
        default="info",
    )
    is_read = models.BooleanField(default=False, db_index=True)
    read_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        """Meta options."""

        verbose_name = "Notification"
        verbose_name_plural = "Notifications"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        """Return string representation."""
        return f"{self.title} - {self.user}"
