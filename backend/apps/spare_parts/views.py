"""Views for the spare_parts app.

Provides CRUD, hierarchy navigation, search, filtering, and ordering
for spare parts, alternatives, and criticality levels.
"""
from django.db.models import Q
from rest_framework import permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.spare_parts.models import (
    CriticalityLevel,
    SparePart,
    SparePartAlternative,
)
from apps.spare_parts.serializers import (
    CriticalityLevelSerializer,
    SparePartAlternativeSerializer,
    SparePartHierarchySerializer,
    SparePartListSerializer,
    SparePartSerializer,
)


class CriticalityLevelViewSet(viewsets.ModelViewSet):
    """ViewSet for managing criticality levels.

    Criticality levels are configurable lookup entities that categorize
    spare parts by operational importance.
    """

    queryset = CriticalityLevel.objects.all()
    serializer_class = CriticalityLevelSerializer
    search_fields = ["name", "code", "description"]
    filterset_fields = ["active"]
    ordering_fields = ["score", "name", "created_at"]
    permission_classes = [permissions.IsAuthenticated]


class SparePartViewSet(viewsets.ModelViewSet):
    """ViewSet for managing spare parts.

    Provides full CRUD plus:
    - GET /spare-parts/{id}/hierarchy/ — trace through component→equipment→system→turbine
    - GET /spare-parts/{id}/alternatives/ — list alternatives for a part
    - Search across part_number, description, manufacturer, OEM
    - Filter by discipline, criticality, manufacturer, OEM, repairable, active, obsolete
    """

    queryset = SparePart.objects.select_related(
        "discipline",
        "criticality_level",
        "component",
        "component__equipment",
        "component__equipment__system",
        "component__equipment__system__turbine",
        "preferred_supplier",
    ).prefetch_related("alternatives_as_original", "alternatives_as_alternative")
    serializer_class = SparePartSerializer
    search_fields = [
        "part_number",
        "description",
        "short_description",
        "manufacturer",
        "oem",
        "manufacturer_part_number",
        "material",
        "model",
    ]
    filterset_fields = [
        "discipline",
        "criticality_level",
        "component",
        "active",
        "obsolete",
        "discontinued",
        "repairable",
        "replacement_strategy",
        "preferred_supplier",
    ]
    ordering_fields = [
        "part_number",
        "short_description",
        "manufacturer",
        "unit_price",
        "lead_time_days",
        "criticality_level",
        "created_at",
    ]
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):  # type: ignore[override]
        """Use lightweight serializer for list actions."""
        if self.action == "list":
            return SparePartListSerializer
        return SparePartSerializer

    def get_queryset(self):  # type: ignore[override]
        """Add extra filtering support for manufacturer, OEM via query params."""
        qs = super().get_queryset()
        request = self.request

        # Additional filters not in filterset_fields
        manufacturer = request.query_params.get("manufacturer")
        if manufacturer:
            qs = qs.filter(manufacturer__icontains=manufacturer)

        oem = request.query_params.get("oem")
        if oem:
            qs = qs.filter(oem__icontains=oem)

        # Hierarchy filters
        turbine_id = request.query_params.get("turbine")
        if turbine_id:
            qs = qs.filter(
                component__equipment__system__turbine_id=turbine_id
            )

        system_id = request.query_params.get("system")
        if system_id:
            qs = qs.filter(
                component__equipment__system_id=system_id
            )

        equipment_id = request.query_params.get("equipment")
        if equipment_id:
            qs = qs.filter(component__equipment_id=equipment_id)

        return qs.distinct()

    @action(detail=True, methods=["get"], url_path="hierarchy")
    def hierarchy(self, request, pk=None):
        """Trace spare part through the full asset hierarchy.

        GET /api/v1/spare-parts/{id}/hierarchy/

        Returns: SparePart → Component → Equipment → System → Turbine
        """
        spare_part = self.get_object()
        serializer = SparePartHierarchySerializer(spare_part)
        return Response(serializer.data)

    @action(detail=True, methods=["get"], url_path="alternatives")
    def alternatives(self, request, pk=None):
        """List all alternative parts for a specific spare part.

        GET /api/v1/spare-parts/{id}/alternatives/
        """
        spare_part = self.get_object()
        alternatives = SparePartAlternative.objects.filter(
            original_part=spare_part
        ).select_related("alternative_part", "approved_by")
        serializer = SparePartAlternativeSerializer(alternatives, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=["post"], url_path="deactivate")
    def deactivate(self, request, pk=None):
        """Deactivate a spare part (soft deactivation).

        POST /api/v1/spare-parts/{id}/deactivate/
        """
        spare_part = self.get_object()
        spare_part.active = False
        spare_part.save(update_fields=["active", "updated_at"])
        serializer = SparePartSerializer(spare_part)
        return Response(serializer.data)

    @action(detail=True, methods=["post"], url_path="mark-obsolete")
    def mark_obsolete(self, request, pk=None):
        """Mark a spare part as obsolete.

        POST /api/v1/spare-parts/{id}/mark-obsolete/
        """
        spare_part = self.get_object()
        spare_part.obsolete = True
        spare_part.active = False
        spare_part.save(update_fields=["obsolete", "active", "updated_at"])
        serializer = SparePartSerializer(spare_part)
        return Response(serializer.data)


class SparePartAlternativeViewSet(viewsets.ModelViewSet):
    """ViewSet for managing spare part alternatives.

    Alternatives represent compatible replacement parts with an approval workflow.
    An alternative must NOT automatically become an approved substitute.
    """

    queryset = SparePartAlternative.objects.select_related(
        "original_part", "alternative_part", "approved_by"
    ).all()
    serializer_class = SparePartAlternativeSerializer
    search_fields = [
        "original_part__part_number",
        "alternative_part__part_number",
        "compatibility_notes",
    ]
    filterset_fields = ["original_part", "alternative_part", "approved"]
    ordering_fields = ["created_at", "approval_date"]
    permission_classes = [permissions.IsAuthenticated]
