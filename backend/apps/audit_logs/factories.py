"""Factory classes for audit_logs app test data."""
import factory

from apps.audit_logs.models import AuditLog


class AuditLogFactory(factory.django.DjangoModelFactory):
    """Factory for creating test audit logs."""

    class Meta:
        """Meta options."""

        model = AuditLog

    action = "create"
    object_repr = factory.Faker("sentence")
    changes = factory.Dict({"field": "value"})
