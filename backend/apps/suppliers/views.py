"""Views for the suppliers app."""
from rest_framework import viewsets

from apps.suppliers.models import Supplier, SupplierPart
from apps.suppliers.serializers import (
    SupplierListSerializer,
    SupplierPartSerializer,
    SupplierSerializer,
)


class SupplierViewSet(viewsets.ModelViewSet):
    """ViewSet for managing suppliers."""

    queryset = Supplier.objects.prefetch_related("parts").all()
    serializer_class = SupplierSerializer
    search_fields = ["name", "code", "contact_person", "email"]
    filterset_fields = ["active", "country", "rating"]
    ordering_fields = ["name", "code", "rating", "lead_time_days", "created_at"]

    def get_serializer_class(self):  # type: ignore[override]
        """Use lightweight serializer for list actions."""
        if self.action == "list":
            return SupplierListSerializer
        return SupplierSerializer


class SupplierPartViewSet(viewsets.ModelViewSet):
    """ViewSet for managing supplier parts."""

    queryset = SupplierPart.objects.select_related(
        "supplier", "spare_part"
    ).all()
    serializer_class = SupplierPartSerializer
    filterset_fields = ["supplier", "spare_part", "preferred", "active"]
    ordering_fields = ["unit_price", "lead_time_days", "created_at"]
