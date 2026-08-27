"""Serializers for the notifications app."""
from rest_framework import serializers

from apps.notifications.models import Notification


class NotificationSerializer(serializers.ModelSerializer):
    """Serializer for Notification model."""

    class Meta:
        """Meta options."""

        model = Notification
        fields = [
            "id",
            "user",
            "title",
            "message",
            "notification_type",
            "is_read",
            "read_at",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]
