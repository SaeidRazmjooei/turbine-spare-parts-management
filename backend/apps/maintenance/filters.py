"""Filters for the maintenance app."""
import django_filters

from apps.maintenance.models import MaintenanceRecord


class MaintenanceRecordFilter(django_filters.FilterSet):
    """Filter for MaintenanceRecord model."""

    class Meta:
        """Meta options."""

        model = MaintenanceRecord
        fields = ["equipment", "turbine", "maintenance_type", "active"]
