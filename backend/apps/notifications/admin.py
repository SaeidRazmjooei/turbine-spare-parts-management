"""Admin configuration for the notifications app."""
from django.contrib import admin

from apps.notifications.models import Notification


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    """Admin for Notification model."""

    list_display = [
        "title",
        "user",
        "notification_type",
        "is_read",
        "created_at",
    ]
    list_filter = ["notification_type", "is_read"]
    search_fields = ["title", "message"]
    raw_id_fields = ["user"]
