"""Views for the maintenance app."""
from rest_framework import viewsets

from apps.maintenance.models import MaintenanceRecord
from apps.maintenance.serializers import MaintenanceRecordSerializer


class MaintenanceRecordViewSet(viewsets.ModelViewSet):
    """ViewSet for managing maintenance records."""

    queryset = MaintenanceRecord.objects.select_related(
        "equipment", "turbine"
    ).all()
    serializer_class = MaintenanceRecordSerializer
    search_fields = ["title", "description"]
    filterset_fields = ["equipment", "turbine", "maintenance_type", "active"]
    ordering_fields = ["scheduled_date", "completed_date", "created_at"]
