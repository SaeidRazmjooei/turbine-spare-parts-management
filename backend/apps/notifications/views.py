"""Views for the notifications app."""
from rest_framework import viewsets

from apps.notifications.models import Notification
from apps.notifications.serializers import NotificationSerializer


class NotificationViewSet(viewsets.ModelViewSet):
    """ViewSet for managing notifications."""

    queryset = Notification.objects.select_related("user").all()
    serializer_class = NotificationSerializer
    search_fields = ["title", "message"]
    filterset_fields = ["user", "notification_type", "is_read"]
    ordering_fields = ["created_at", "notification_type"]
