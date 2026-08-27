"""Views for the repair_kits app."""
from rest_framework import viewsets

from apps.repair_kits.models import RepairKit, RepairKitItem
from apps.repair_kits.serializers import (
    RepairKitItemSerializer,
    RepairKitListSerializer,
    RepairKitSerializer,
)


class RepairKitViewSet(viewsets.ModelViewSet):
    """ViewSet for managing repair kits."""

    queryset = RepairKit.objects.prefetch_related("kit_items__spare_part").all()
    serializer_class = RepairKitSerializer
    search_fields = ["name", "part_number", "description"]
    filterset_fields = ["active", "equipment", "component"]
    ordering_fields = ["name", "part_number", "created_at"]

    def get_serializer_class(self):  # type: ignore[override]
        """Use lightweight serializer for list actions."""
        if self.action == "list":
            return RepairKitListSerializer
        return RepairKitSerializer


class RepairKitItemViewSet(viewsets.ModelViewSet):
    """ViewSet for managing repair kit items."""

    queryset = RepairKitItem.objects.select_related(
        "repair_kit", "spare_part"
    ).all()
    serializer_class = RepairKitItemSerializer
    filterset_fields = ["repair_kit", "spare_part"]
    ordering_fields = ["required_quantity", "created_at"]
