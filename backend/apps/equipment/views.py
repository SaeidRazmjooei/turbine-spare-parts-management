"""Views for the equipment app."""
from rest_framework import viewsets

from apps.equipment.models import Equipment, EquipmentComponent
from apps.equipment.serializers import (
    EquipmentComponentSerializer,
    EquipmentListSerializer,
    EquipmentSerializer,
)


class EquipmentViewSet(viewsets.ModelViewSet):
    """ViewSet for managing equipment."""

    queryset = Equipment.objects.select_related("system").prefetch_related(
        "components"
    )
    serializer_class = EquipmentSerializer
    search_fields = ["equipment_tag", "name", "manufacturer", "serial_number"]
    filterset_fields = ["system", "parent_equipment", "criticality", "active"]
    ordering_fields = ["equipment_tag", "name", "criticality", "created_at"]

    def get_serializer_class(self):  # type: ignore[override]
        """Use lightweight serializer for list actions."""
        if self.action == "list":
            return EquipmentListSerializer
        return EquipmentSerializer


class EquipmentComponentViewSet(viewsets.ModelViewSet):
    """ViewSet for managing equipment components."""

    queryset = EquipmentComponent.objects.select_related("equipment").all()
    serializer_class = EquipmentComponentSerializer
    search_fields = ["component_number", "name", "manufacturer"]
    filterset_fields = ["equipment", "criticality", "active", "repairable"]
    ordering_fields = ["component_number", "name", "criticality", "created_at"]
