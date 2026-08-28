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

    def validate_name(self, value: str) -> str:
        """Validate discipline name is not blank."""
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Name cannot be blank.")
        return value

    def validate_code(self, value: str) -> str:
        """Validate discipline code is not blank."""
        value = value.strip().upper()
        if not value:
            raise serializers.ValidationError("Code cannot be blank.")
        return value


class TurbineSystemSerializer(serializers.ModelSerializer):
    """Serializer for TurbineSystem model."""

    discipline_name = serializers.CharField(
        source="discipline.name", read_only=True, default=None
    )
    turbine_tag = serializers.CharField(
        source="turbine.tag_number", read_only=True
    )
    equipment_count = serializers.SerializerMethodField()

    class Meta:
        """Meta options."""

        model = TurbineSystem
        fields = [
            "id",
            "turbine",
            "turbine_tag",
            "discipline",
            "discipline_name",
            "name",
            "tag_number",
            "description",
            "criticality",
            "active",
            "equipment_count",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def get_equipment_count(self, obj: TurbineSystem) -> int:
        """Get count of equipment in this system."""
        return obj.equipment.count()

    def validate(self, attrs: dict) -> dict:
        """Validate turbine + tag_number uniqueness."""
        turbine = attrs.get("turbine", getattr(self.instance, "turbine", None))
        tag_number = attrs.get("tag_number", getattr(self.instance, "tag_number", ""))

        if turbine and tag_number:
            qs = TurbineSystem.objects.filter(turbine=turbine, tag_number=tag_number)
            if self.instance:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise serializers.ValidationError(
                    {"tag_number": "A system with this tag already exists for this turbine."}
                )
        return attrs


class TurbineSerializer(serializers.ModelSerializer):
    """Serializer for Turbine model (detail view)."""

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

    def validate_tag_number(self, value: str) -> str:
        """Validate tag number format and uniqueness."""
        value = value.strip().upper()
        if not value:
            raise serializers.ValidationError("Tag number cannot be blank.")
        return value

    def validate_serial_number(self, value: str) -> str:
        """Validate serial number."""
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Serial number cannot be blank.")
        return value

    def validate(self, attrs: dict) -> dict:
        """Cross-field validation."""
        operating_hours = attrs.get("operating_hours")
        if operating_hours is not None and operating_hours < 0:
            raise serializers.ValidationError(
                {"operating_hours": "Operating hours cannot be negative."}
            )
        operating_cycles = attrs.get("operating_cycles")
        if operating_cycles is not None and operating_cycles < 0:
            raise serializers.ValidationError(
                {"operating_cycles": "Operating cycles cannot be negative."}
            )
        return attrs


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
