"""Views for the warehouses app."""
from rest_framework import permissions, viewsets

from apps.warehouses.models import Warehouse, WarehouseLocation
from apps.warehouses.serializers import (
    WarehouseListSerializer,
    WarehouseLocationSerializer,
    WarehouseSerializer,
)


class WarehouseViewSet(viewsets.ModelViewSet):
    """ViewSet for managing warehouses."""

    queryset = Warehouse.objects.prefetch_related("locations").all()
    serializer_class = WarehouseSerializer
    search_fields = ["name", "code", "city", "country"]
    filterset_fields = ["active"]
    ordering_fields = ["name", "code", "created_at"]
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):  # type: ignore[override]
        """Use lightweight serializer for list actions."""
        if self.action == "list":
            return WarehouseListSerializer
        return WarehouseSerializer


class WarehouseLocationViewSet(viewsets.ModelViewSet):
    """ViewSet for managing warehouse locations."""

    queryset = WarehouseLocation.objects.select_related("warehouse").all()
    serializer_class = WarehouseLocationSerializer
    search_fields = ["zone", "rack", "shelf", "bin", "description"]
    filterset_fields = ["warehouse", "active"]
    ordering_fields = ["zone", "rack", "shelf", "bin", "created_at"]
    permission_classes = [permissions.IsAuthenticated]
