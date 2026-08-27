"""Serializers for the maintenance app."""
from rest_framework import serializers

from apps.maintenance.models import MaintenanceRecord


class MaintenanceRecordSerializer(serializers.ModelSerializer):
    """Serializer for MaintenanceRecord model."""

    class Meta:
        """Meta options."""

        model = MaintenanceRecord
        fields = [
            "id",
            "equipment",
            "turbine",
            "maintenance_type",
            "title",
            "description",
            "scheduled_date",
            "completed_date",
            "active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]
