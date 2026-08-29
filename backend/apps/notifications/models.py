"""Models for the notifications app.

Enhanced in Phase 16 with notification categories, priorities, and links.
"""
from django.db import models
from django.utils import timezone

from apps.core.models import BaseModelUUID


class Notification(BaseModelUUID):
    """In-app notification for users."""

    CATEGORY_CHOICES = [
        ("stock", "Stock Alert"),
        ("procurement", "Procurement"),
        ("maintenance", "Maintenance"),
        ("risk", "Risk Alert"),
        ("system", "System"),
        ("inventory", "Inventory"),
    ]

    PRIORITY_CHOICES = [
        ("low", "Low"),
        ("medium", "Medium"),
        ("high", "High"),
        ("critical", "Critical"),
    ]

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
    category = models.CharField(
        max_length=20,
        choices=CATEGORY_CHOICES,
        default="system",
        db_index=True,
    )
    priority = models.CharField(
        max_length=10,
        choices=PRIORITY_CHOICES,
        default="medium",
        db_index=True,
    )
    link_url = models.CharField(max_length=500, blank=True, default="")
    related_object_type = models.CharField(max_length=100, blank=True, default="")
    related_object_id = models.CharField(max_length=100, blank=True, default="")
    is_read = models.BooleanField(default=False, db_index=True)
    read_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        """Meta options."""

        verbose_name = "Notification"
        verbose_name_plural = "Notifications"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["user", "is_read"]),
            models.Index(fields=["-created_at"]),
        ]

    def __str__(self) -> str:
        """Return string representation."""
        return f"{self.title} - {self.user}"

    def mark_read(self) -> None:
        """Mark notification as read."""
        if not self.is_read:
            self.is_read = True
            self.read_at = timezone.now()
            self.save(update_fields=["is_read", "read_at"])

    @classmethod
    def create_notification(
        cls,
        user,
        title: str,
        message: str,
        notification_type: str = "info",
        category: str = "system",
        priority: str = "medium",
        link_url: str = "",
        related_object_type: str = "",
        related_object_id: str = "",
    ) -> "Notification":
        """Create and return a new notification."""
        return cls.objects.create(
            user=user,
            title=title,
            message=message,
            notification_type=notification_type,
            category=category,
            priority=priority,
            link_url=link_url,
            related_object_type=related_object_type,
            related_object_id=related_object_id,
        )
