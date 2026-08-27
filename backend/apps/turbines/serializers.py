"""Serializers for the turbines app."""
from rest_framework import serializers

from apps.turbines.models import Discipline, Turbine, TurbineSystem


class DisciplineSerializer(serializers.ModelSerializer):
    """Serializer for Discipline model."""

    class Meta:
        """Meta options."""

        model = Discipline
        fields = [
            "id",
            "name",
            "code",
            "description",
            "active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class TurbineSystemSerializer(serializers.ModelSerializer):
    """Serializer for TurbineSystem model."""

    discipline_name = serializers.CharField(
        source="discipline.name", read_only=True, default=None
    )

    class Meta:
        """Meta options."""

        model = TurbineSystem
        fields = [
            "id",
            "turbine",
            "discipline",
            "discipline_name",
            "name",
            "tag_number",
            "description",
            "criticality",
            "active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class TurbineSerializer(serializers.ModelSerializer):
    """Serializer for Turbine model."""

    systems = TurbineSystemSerializer(many=True, read_only=True)
    system_count = serializers.IntegerField(source="systems.count", read_only=True)

    class Meta:
        """Meta options."""

        model = Turbine
        fields = [
            "id",
            "tag_number",
            "name",
            "manufacturer",
            "model",
            "serial_number",
            "turbine_type",
            "rated_power",
            "rated_speed",
            "installation_location",
            "commissioning_date",
            "operating_hours",
            "operating_cycles",
            "description",
            "status",
            "systems",
            "system_count",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class TurbineListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for turbine list views."""

    system_count = serializers.IntegerField(source="systems.count", read_only=True)

    class Meta:
        """Meta options."""

        model = Turbine
        fields = [
            "id",
            "tag_number",
            "name",
            "manufacturer",
            "model",
            "turbine_type",
            "status",
            "system_count",
            "operating_hours",
            "created_at",
        ]
