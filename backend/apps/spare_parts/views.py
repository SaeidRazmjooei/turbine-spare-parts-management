"""Views for the spare_parts app."""
from rest_framework import viewsets

from apps.spare_parts.models import (
    CriticalityLevel,
    SparePart,
    SparePartAlternative,
)
from apps.spare_parts.serializers import (
    CriticalityLevelSerializer,
    SparePartAlternativeSerializer,
    SparePartListSerializer,
    SparePartSerializer,
)


class CriticalityLevelViewSet(viewsets.ModelViewSet):
    """ViewSet for managing criticality levels."""

    queryset = CriticalityLevel.objects.all()
    serializer_class = CriticalityLevelSerializer
    search_fields = ["name", "code", "description"]
    filterset_fields = ["active"]
    ordering_fields = ["score", "name", "created_at"]


class SparePartViewSet(viewsets.ModelViewSet):
    """ViewSet for managing spare parts."""

    queryset = SparePart.objects.select_related(
        "discipline", "criticality_level", "component", "preferred_supplier"
    ).all()
    serializer_class = SparePartSerializer
    search_fields = [
        "part_number",
        "description",
        "short_description",
        "manufacturer",
        "manufacturer_part_number",
    ]
    filterset_fields = [
        "discipline",
        "criticality_level",
        "active",
        "obsolete",
        "discontinued",
        "repairable",
    ]
    ordering_fields = [
        "part_number",
        "short_description",
        "unit_price",
        "lead_time_days",
        "created_at",
    ]

    def get_serializer_class(self):  # type: ignore[override]
        """Use lightweight serializer for list actions."""
        if self.action == "list":
            return SparePartListSerializer
        return SparePartSerializer


class SparePartAlternativeViewSet(viewsets.ModelViewSet):
    """ViewSet for managing spare part alternatives."""

    queryset = SparePartAlternative.objects.select_related(
        "original_part", "alternative_part"
    ).all()
    serializer_class = SparePartAlternativeSerializer
    filterset_fields = ["original_part", "alternative_part", "approved"]
    ordering_fields = ["created_at"]
