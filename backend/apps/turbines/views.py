"""Views for the turbines app."""
from rest_framework import viewsets

from apps.turbines.models import Discipline, Turbine, TurbineSystem
from apps.turbines.serializers import (
    DisciplineSerializer,
    TurbineListSerializer,
    TurbineSerializer,
    TurbineSystemSerializer,
)


class DisciplineViewSet(viewsets.ModelViewSet):
    """ViewSet for managing engineering disciplines."""

    queryset = Discipline.objects.all()
    serializer_class = DisciplineSerializer
    search_fields = ["name", "code", "description"]
    filterset_fields = ["active"]
    ordering_fields = ["name", "code", "created_at"]


class TurbineViewSet(viewsets.ModelViewSet):
    """ViewSet for managing turbines."""

    queryset = Turbine.objects.all()
    serializer_class = TurbineSerializer
    search_fields = ["tag_number", "name", "manufacturer", "serial_number"]
    filterset_fields = ["status", "turbine_type", "manufacturer"]
    ordering_fields = ["tag_number", "name", "status", "created_at"]

    def get_serializer_class(self):  # type: ignore[override]
        """Use lightweight serializer for list actions."""
        if self.action == "list":
            return TurbineListSerializer
        return TurbineSerializer


class TurbineSystemViewSet(viewsets.ModelViewSet):
    """ViewSet for managing turbine systems."""

    queryset = TurbineSystem.objects.select_related("turbine", "discipline").all()
    serializer_class = TurbineSystemSerializer
    search_fields = ["name", "tag_number", "description"]
    filterset_fields = ["turbine", "discipline", "criticality", "active"]
    ordering_fields = ["name", "criticality", "created_at"]
