"""Factory classes for suppliers app test data."""
import factory

from apps.spare_parts.factories import SparePartFactory
from apps.suppliers.models import Supplier, SupplierPart


class SupplierFactory(factory.django.DjangoModelFactory):
    """Factory for creating test suppliers."""

    class Meta:
        """Meta options."""

        model = Supplier
        django_get_or_create = ("code",)

    name = factory.Sequence(lambda n: f"Supplier {n}")
    code = factory.Sequence(lambda n: f"SUP-{n:03d}")
    contact_person = factory.Faker("name")
    email = factory.LazyAttribute(lambda o: f"contact@{o.code.lower()}.com")
    phone = factory.Faker("phone_number")
    city = factory.Faker("city")
    country = "USA"
    rating = 4
    lead_time_days = 14
    active = True


class SupplierPartFactory(factory.django.DjangoModelFactory):
    """Factory for creating test supplier parts."""

    class Meta:
        """Meta options."""

        model = SupplierPart

    supplier = factory.SubFactory(SupplierFactory)
    spare_part = factory.SubFactory(SparePartFactory)
    supplier_part_number = factory.Sequence(lambda n: f"SP-{n:06d}")
    lead_time_days = 14
    unit_price = 1500.00
    currency = "USD"
    minimum_order_quantity = 1
    preferred = False
    active = True
