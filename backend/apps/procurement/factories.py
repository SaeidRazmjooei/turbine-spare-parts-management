"""Factory classes for procurement app test data."""
import factory

from apps.core.enums import ProcurementPriority, ProcurementStatus
from apps.procurement.models import ProcurementRequest, ProcurementRequestItem
from apps.spare_parts.factories import SparePartFactory
from apps.suppliers.factories import SupplierFactory


class ProcurementRequestFactory(factory.django.DjangoModelFactory):
    """Factory for creating test procurement requests."""

    class Meta:
        """Meta options."""

        model = ProcurementRequest
        django_get_or_create = ("request_number",)

    request_number = factory.Sequence(lambda n: f"PR-{n:06d}")
    title = factory.Faker("sentence")
    description = factory.Faker("paragraph")
    status = ProcurementStatus.DRAFT
    priority = ProcurementPriority.MEDIUM
    total_estimated_cost = 5000.00
    currency = "USD"
    justification = factory.Faker("paragraph")


class ProcurementRequestItemFactory(factory.django.DjangoModelFactory):
    """Factory for creating test procurement request items."""

    class Meta:
        """Meta options."""

        model = ProcurementRequestItem

    procurement_request = factory.SubFactory(ProcurementRequestFactory)
    spare_part = factory.SubFactory(SparePartFactory)
    quantity_required = 4
    quantity_on_hand = 1
    quantity_requested = 5
    unit_price = 1500.00
    estimated_total = 7500.00
    lead_time_days = 14
    currency = "USD"
    priority = ProcurementPriority.MEDIUM
