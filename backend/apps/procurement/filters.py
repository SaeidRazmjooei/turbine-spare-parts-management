"""Filters for the procurement app."""
import django_filters

from apps.procurement.models import ProcurementRequest, ProcurementRequestItem


class ProcurementRequestFilter(django_filters.FilterSet):
    """Filter for ProcurementRequest model."""

    class Meta:
        """Meta options."""

        model = ProcurementRequest
        fields = ["status", "priority", "turbine", "requested_by"]


class ProcurementRequestItemFilter(django_filters.FilterSet):
    """Filter for ProcurementRequestItem model."""

    class Meta:
        """Meta options."""

        model = ProcurementRequestItem
        fields = ["procurement_request", "spare_part", "supplier"]
