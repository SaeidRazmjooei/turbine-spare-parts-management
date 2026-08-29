"""Factory classes for repair_kits app test data."""
import factory

from apps.core.enums import KitType
from apps.repair_kits.models import RepairKit, RepairKitItem
from apps.spare_parts.factories import SparePartFactory


class RepairKitFactory(factory.django.DjangoModelFactory):
    """Factory for creating test repair kits."""

    class Meta:
        """Meta options."""

        model = RepairKit
        django_get_or_create = ("part_number",)

    name = factory.Sequence(lambda n: f"Repair Kit {n}")
    part_number = factory.Sequence(lambda n: f"RK-{n:03d}")
    description = factory.Faker("sentence")
    kit_type = KitType.OVERHAUL
    active = True


class RepairKitItemFactory(factory.django.DjangoModelFactory):
    """Factory for creating test repair kit items."""

    class Meta:
        """Meta options."""

        model = RepairKitItem

    repair_kit = factory.SubFactory(RepairKitFactory)
    spare_part = factory.SubFactory(SparePartFactory)
    required_quantity = 1
