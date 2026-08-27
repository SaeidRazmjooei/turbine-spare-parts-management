"""Filters for the notifications app."""
import django_filters

from apps.notifications.models import Notification


class NotificationFilter(django_filters.FilterSet):
    """Filter for Notification model."""

    class Meta:
        """Meta options."""

        model = Notification
        fields = ["user", "notification_type", "is_read"]
