"""Factory classes for warehouses app test data."""
import factory

from apps.warehouses.models import Warehouse, WarehouseLocation


class WarehouseFactory(factory.django.DjangoModelFactory):
    """Factory for creating test warehouses."""

    class Meta:
        """Meta options."""

        model = Warehouse
        django_get_or_create = ("code",)

    name = factory.Sequence(lambda n: f"Warehouse {n}")
    code = factory.Sequence(lambda n: f"WH-{n:03d}")
    description = factory.Faker("sentence")
    address = factory.Faker("address")
    city = factory.Faker("city")
    country = "USA"
    manager_name = factory.Faker("name")
    active = True


class WarehouseLocationFactory(factory.django.DjangoModelFactory):
    """Factory for creating test warehouse locations."""

    class Meta:
        """Meta options."""

        model = WarehouseLocation

    warehouse = factory.SubFactory(WarehouseFactory)
    zone = factory.Sequence(lambda n: chr(65 + n % 26))  # A, B, C...
    rack = factory.Sequence(lambda n: f"Rack {n:02d}")
    shelf = factory.Sequence(lambda n: f"{n:02d}")
    bin = factory.Sequence(lambda n: f"{n:02d}")
    capacity = 100
    active = True
