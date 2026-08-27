"""Admin configuration for the maintenance app."""
from django.contrib import admin

from apps.maintenance.models import MaintenanceRecord


@admin.register(MaintenanceRecord)
class MaintenanceRecordAdmin(admin.ModelAdmin):
    """Admin for MaintenanceRecord model."""

    list_display = [
        "title",
        "maintenance_type",
        "equipment",
        "turbine",
        "scheduled_date",
        "completed_date",
        "active",
    ]
    list_filter = ["maintenance_type", "active"]
    search_fields = ["title", "description"]
    raw_id_fields = ["equipment", "turbine"]
