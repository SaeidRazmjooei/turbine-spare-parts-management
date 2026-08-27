"""Views for the procurement app."""
from rest_framework import viewsets

from apps.procurement.models import ProcurementRequest, ProcurementRequestItem
from apps.procurement.serializers import (
    ProcurementRequestItemSerializer,
    ProcurementRequestListSerializer,
    ProcurementRequestSerializer,
)


class ProcurementRequestViewSet(viewsets.ModelViewSet):
    """ViewSet for managing procurement requests."""

    queryset = ProcurementRequest.objects.select_related(
        "requested_by", "approved_by", "turbine"
    ).prefetch_related("items__spare_part")
    serializer_class = ProcurementRequestSerializer
    search_fields = ["request_number", "title", "description"]
    filterset_fields = ["status", "priority", "turbine", "requested_by"]
    ordering_fields = ["request_number", "status", "priority", "created_at"]

    def get_serializer_class(self):  # type: ignore[override]
        """Use lightweight serializer for list actions."""
        if self.action == "list":
            return ProcurementRequestListSerializer
        return ProcurementRequestSerializer


class ProcurementRequestItemViewSet(viewsets.ModelViewSet):
    """ViewSet for managing procurement request items."""

    queryset = ProcurementRequestItem.objects.select_related(
        "procurement_request", "spare_part", "supplier"
    ).all()
    serializer_class = ProcurementRequestItemSerializer
    filterset_fields = ["procurement_request", "spare_part", "supplier"]
    ordering_fields = ["quantity_required", "unit_price", "created_at"]
