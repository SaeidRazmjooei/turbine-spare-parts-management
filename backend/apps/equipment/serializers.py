"""Serializers for the equipment app."""
from rest_framework import serializers

from apps.equipment.models import Equipment, EquipmentComponent


class EquipmentComponentSerializer(serializers.ModelSerializer):
    """Serializer for EquipmentComponent model."""

    equipment_tag = serializers.CharField(
        source="equipment.equipment_tag", read_only=True
    )

    class Meta:
        """Meta options."""

        model = EquipmentComponent
        fields = [
            "id",
            "equipment",
            "equipment_tag",
            "component_number",
            "name",
            "component_type",
            "manufacturer",
            "model",
            "serial_number",
            "quantity_installed",
            "quantity_required",
            "criticality",
            "shutdown_impact",
            "repairable",
            "description",
            "active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class EquipmentSerializer(serializers.ModelSerializer):
    """Serializer for Equipment model."""

    components = EquipmentComponentSerializer(many=True, read_only=True)
    component_count = serializers.IntegerField(
        source="components.count", read_only=True
    )
    child_equipment_count = serializers.SerializerMethodField()
    system_name = serializers.CharField(source="system.name", read_only=True)
    standby_ratio = serializers.FloatField(
        source="total_standby_ratio", read_only=True
    )

    class Meta:
        """Meta options."""

        model = Equipment
        fields = [
            "id",
            "system",
            "system_name",
            "parent_equipment",
            "equipment_tag",
            "name",
            "equipment_type",
            "manufacturer",
            "model",
            "serial_number",
            "quantity_installed",
            "quantity_required",
            "standby_quantity",
            "redundancy_enabled",
            "criticality",
            "shutdown_impact",
            "description",
            "active",
            "components",
            "component_count",
            "child_equipment_count",
            "standby_ratio",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def get_child_equipment_count(self, obj: Equipment) -> int:
        """Get count of child equipment."""
        return obj.child_equipment.count()


class EquipmentListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for equipment list views."""

    component_count = serializers.IntegerField(
        source="components.count", read_only=True
    )

    class Meta:
        """Meta options."""

        model = Equipment
        fields = [
            "id",
            "system",
            "equipment_tag",
            "name",
            "equipment_type",
            "criticality",
            "active",
            "component_count",
            "quantity_installed",
        ]
