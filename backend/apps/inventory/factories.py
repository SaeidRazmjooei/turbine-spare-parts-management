"""Factory classes for inventory app test data."""
import factory

from apps.inventory.models import Inventory, InventoryTransaction
from apps.spare_parts.factories import SparePartFactory
from apps.warehouses.factories import WarehouseFactory, WarehouseLocationFactory


class InventoryFactory(factory.django.DjangoModelFactory):
    """Factory for creating test inventory records."""

    class Meta:
        """Meta options."""

        model = Inventory

    spare_part = factory.SubFactory(SparePartFactory)
    warehouse = factory.SubFactory(WarehouseFactory)
    location = factory.SubFactory(WarehouseLocationFactory)
    quantity_on_hand = 10
    reserved_quantity = 0
    damaged_quantity = 0
    quarantine_quantity = 0


class InventoryTransactionFactory(factory.django.DjangoModelFactory):
    """Factory for creating test inventory transactions."""

    class Meta:
        """Meta options."""

        model = InventoryTransaction

    inventory = factory.SubFactory(InventoryFactory)
    transaction_type = "RECEIPT"
    quantity = 5
    reference_number = factory.Sequence(lambda n: f"REF-{n:06d}")
    notes = factory.Faker("sentence")
