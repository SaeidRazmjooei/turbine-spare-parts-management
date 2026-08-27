"""Factory classes for notifications app test data."""
import factory

from apps.notifications.models import Notification


class NotificationFactory(factory.django.DjangoModelFactory):
    """Factory for creating test notifications."""

    class Meta:
        """Meta options."""

        model = Notification

    title = factory.Faker("sentence")
    message = factory.Faker("paragraph")
    notification_type = "info"
    is_read = False
