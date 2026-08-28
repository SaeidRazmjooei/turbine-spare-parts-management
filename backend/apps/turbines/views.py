"""Views for the turbines app."""
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.turbines.models import Discipline, Turbine, TurbineSystem
from apps.turbines.serializers import (
    DisciplineSerializer,
    TurbineListSerializer,
    TurbineSerializer,
    TurbineSystemSerializer,
)


class DisciplineViewSet(viewsets.ModelViewSet):
    """ViewSet for managing engineering disciplines.

    Disciplines are configurable lookup entities that categorize
    turbine systems and equipment (Mechanical, Electrical, I&C, etc.).
    """

    queryset = Discipline.objects.all()
    serializer_class = DisciplineSerializer
    search_fields = ["name", "code", "description"]
    filterset_fields = ["active"]
    ordering_fields = ["name", "code", "created_at"]
    permission_classes = [permissions.IsAuthenticated]


class TurbineViewSet(viewsets.ModelViewSet):
    """ViewSet for managing turbines.

    Provides full CRUD plus hierarchy navigation:
    - GET /turbines/{id}/systems/ — list systems for a turbine
    - GET /turbines/{id}/hierarchy/ — full hierarchy tree
    """

    queryset = Turbine.objects.prefetch_related("systems", "systems__equipment")
    serializer_class = TurbineSerializer
    search_fields = ["tag_number", "name", "manufacturer", "serial_number", "model"]
    filterset_fields = ["status", "turbine_type", "manufacturer"]
    ordering_fields = ["tag_number", "name", "status", "created_at", "operating_hours"]
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):  # type: ignore[override]
        """Use lightweight serializer for list actions."""
        if self.action == "list":
            return TurbineListSerializer
        return TurbineSerializer

    @action(detail=True, methods=["get"], url_path="systems")
    def systems(self, request, pk=None):
        """List all systems for a specific turbine.

        GET /api/v1/turbines/{id}/systems/
        """
        turbine = self.get_object()
        systems = turbine.systems.filter(active=True)
        serializer = TurbineSystemSerializer(systems, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=["get"], url_path="hierarchy")
    def hierarchy(self, request, pk=None):
        """Return the full asset hierarchy for a turbine.

        GET /api/v1/turbines/{id}/hierarchy/

        Returns a tree structure: Turbine → Systems → Equipment → Components
        """
        from apps.equipment.serializers import EquipmentHierarchySerializer

        turbine = self.get_object()
        systems = turbine.systems.filter(active=True).prefetch_related("equipment")

        hierarchy_data = {
            "turbine": {
                "id": str(turbine.id),
                "tag_number": turbine.tag_number,
                "name": turbine.name,
                "status": turbine.status,
            },
            "systems": [],
        }

        for system in systems:
            system_data = {
                "id": system.id,
                "name": system.name,
                "tag_number": system.tag_number,
                "discipline": system.discipline.name if system.discipline else None,
                "criticality": system.criticality,
                "equipment": [],
            }

            # Get root-level equipment (no parent)
            root_equipment = system.equipment.filter(
                parent_equipment__isnull=True, active=True
            )
            system_data["equipment"] = EquipmentHierarchySerializer(
                root_equipment, many=True
            ).data

            hierarchy_data["systems"].append(system_data)

        return Response(hierarchy_data)


class TurbineSystemViewSet(viewsets.ModelViewSet):
    """ViewSet for managing turbine systems.

    Provides CRUD plus navigation to equipment:
    - GET /systems/{id}/equipment/ — list equipment in a system
    """

    queryset = TurbineSystem.objects.select_related(
        "turbine", "discipline"
    ).prefetch_related("equipment")
    serializer_class = TurbineSystemSerializer
    search_fields = ["name", "tag_number", "description"]
    filterset_fields = ["turbine", "discipline", "criticality", "active"]
    ordering_fields = ["name", "criticality", "created_at"]
    permission_classes = [permissions.IsAuthenticated]

    @action(detail=True, methods=["get"], url_path="equipment")
    def equipment(self, request, pk=None):
        """List all equipment for a specific system.

        GET /api/v1/turbines/systems/{id}/equipment/
        """
        from apps.equipment.serializers import EquipmentListSerializer

        system = self.get_object()
        equipment = system.equipment.filter(active=True)
        serializer = EquipmentListSerializer(equipment, many=True)
        return Response(serializer.data)
