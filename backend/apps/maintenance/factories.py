"""Factory classes for maintenance app test data."""
import factory

from apps.maintenance.models import MaintenanceRecord


class MaintenanceRecordFactory(factory.django.DjangoModelFactory):
    """Factory for creating test maintenance records."""

    class Meta:
        """Meta options."""

        model = MaintenanceRecord

    title = factory.Faker("sentence")
    description = factory.Faker("paragraph")
    maintenance_type = "preventive"
    active = True
