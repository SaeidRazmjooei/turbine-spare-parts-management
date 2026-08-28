"""Views for the equipment app."""
from rest_framework import permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.equipment.models import Equipment, EquipmentComponent
from apps.equipment.serializers import (
    EquipmentComponentSerializer,
    EquipmentHierarchySerializer,
    EquipmentListSerializer,
    EquipmentSerializer,
)


class EquipmentViewSet(viewsets.ModelViewSet):
    """ViewSet for managing equipment.

    Provides full CRUD plus hierarchy navigation:
    - GET /equipment/{id}/components/ — list components
    - GET /equipment/{id}/children/ — list child equipment
    - GET /equipment/{id}/hierarchy/ — full subtree
    """

    queryset = Equipment.objects.select_related(
        "system", "system__turbine", "parent_equipment"
    ).prefetch_related("components", "child_equipment")
    serializer_class = EquipmentSerializer
    search_fields = [
        "equipment_tag",
        "name",
        "manufacturer",
        "serial_number",
        "model",
        "equipment_type",
    ]
    filterset_fields = ["system", "parent_equipment", "criticality", "active", "redundancy_enabled"]
    ordering_fields = [
        "equipment_tag",
        "name",
        "criticality",
        "quantity_installed",
        "created_at",
    ]
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):  # type: ignore[override]
        """Use lightweight serializer for list actions."""
        if self.action == "list":
            return EquipmentListSerializer
        return EquipmentSerializer

    @action(detail=True, methods=["get"], url_path="components")
    def components(self, request, pk=None):
        """List all components for a specific equipment.

        GET /api/v1/equipment/{id}/components/
        """
        equipment = self.get_object()
        components = equipment.components.filter(active=True)
        serializer = EquipmentComponentSerializer(components, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=["get"], url_path="children")
    def children(self, request, pk=None):
        """List child equipment (direct descendants).

        GET /api/v1/equipment/{id}/children/
        """
        equipment = self.get_object()
        children = equipment.child_equipment.filter(active=True)
        serializer = EquipmentListSerializer(children, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=["get"], url_path="hierarchy")
    def hierarchy(self, request, pk=None):
        """Return the full subtree for this equipment.

        GET /api/v1/equipment/{id}/hierarchy/

        Recursively returns children and their components.
        """
        equipment = self.get_object()
        serializer = EquipmentHierarchySerializer(equipment)
        return Response(serializer.data)


class EquipmentComponentViewSet(viewsets.ModelViewSet):
    """ViewSet for managing equipment components."""

    queryset = EquipmentComponent.objects.select_related("equipment").all()
    serializer_class = EquipmentComponentSerializer
    search_fields = ["component_number", "name", "manufacturer", "component_type"]
    filterset_fields = ["equipment", "criticality", "active", "repairable"]
    ordering_fields = ["component_number", "name", "criticality", "created_at"]
    permission_classes = [permissions.IsAuthenticated]
