"""Factory classes for spare_parts app test data."""
import factory

from apps.spare_parts.models import (
    CriticalityLevel,
    SparePart,
    SparePartAlternative,
)


class CriticalityLevelFactory(factory.django.DjangoModelFactory):
    """Factory for creating test criticality levels."""

    class Meta:
        """Meta options."""

        model = CriticalityLevel
        django_get_or_create = ("name",)

    name = factory.Sequence(lambda n: f"Level {n}")
    code = factory.Sequence(lambda n: f"LVL{n:02d}")
    score = factory.Sequence(lambda n: n)
    description = factory.Faker("sentence")
    active = True


class SparePartFactory(factory.django.DjangoModelFactory):
    """Factory for creating test spare parts."""

    class Meta:
        """Meta options."""

        model = SparePart
        django_get_or_create = ("part_number",)

    part_number = factory.Sequence(lambda n: f"BRG-{n:03d}")
    description = factory.Faker("sentence")
    short_description = factory.LazyAttribute(lambda o: f"Part {o.part_number}")
    manufacturer = "SKF"
    oem = "SKF"
    manufacturer_part_number = factory.Sequence(lambda n: f"SKF-{n:06d}")
    material = "Steel"
    unit = "ea"
    required_quantity = 4
    minimum_stock = 2
    maximum_stock = 10
    safety_stock = 2
    reorder_point = 3
    lead_time_days = 14
    unit_price = 1500.00
    currency = "USD"
    active = True


class SparePartAlternativeFactory(factory.django.DjangoModelFactory):
    """Factory for creating test spare part alternatives."""

    class Meta:
        """Meta options."""

        model = SparePartAlternative

    original_part = factory.SubFactory(SparePartFactory)
    alternative_part = factory.SubFactory(SparePartFactory)
    compatibility_notes = "Direct replacement, fully compatible"
    approved = False
