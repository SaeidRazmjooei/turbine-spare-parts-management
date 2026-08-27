"""Views for the inventory app."""
from rest_framework import viewsets

from apps.inventory.models import Inventory, InventoryTransaction
from apps.inventory.serializers import (
    InventoryListSerializer,
    InventorySerializer,
    InventoryTransactionSerializer,
)


class InventoryViewSet(viewsets.ModelViewSet):
    """ViewSet for managing inventory records."""

    queryset = Inventory.objects.select_related(
        "spare_part", "warehouse", "location"
    ).all()
    serializer_class = InventorySerializer
    search_fields = [
        "spare_part__part_number",
        "spare_part__short_description",
        "warehouse__name",
    ]
    filterset_fields = ["spare_part", "warehouse", "location"]
    ordering_fields = ["quantity_on_hand", "last_count_date", "created_at"]

    def get_serializer_class(self):  # type: ignore[override]
        """Use lightweight serializer for list actions."""
        if self.action == "list":
            return InventoryListSerializer
        return InventorySerializer


class InventoryTransactionViewSet(viewsets.ModelViewSet):
    """ViewSet for managing inventory transactions."""

    queryset = InventoryTransaction.objects.select_related(
        "inventory__spare_part", "inventory__warehouse", "created_by"
    ).all()
    serializer_class = InventoryTransactionSerializer
    search_fields = [
        "reference_number",
        "notes",
        "inventory__spare_part__part_number",
    ]
    filterset_fields = ["inventory", "transaction_type", "created_by"]
    ordering_fields = ["created_at", "transaction_type", "quantity"]
