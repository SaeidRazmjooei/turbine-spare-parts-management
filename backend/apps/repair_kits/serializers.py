"""Serializers for the repair_kits app."""
from rest_framework import serializers

from apps.core.enums import KitType
from apps.repair_kits.models import RepairKit, RepairKitItem
from apps.repair_kits.services import (
    KitAvailabilityResult,
    KitItemAvailability,
)


class RepairKitItemSerializer(serializers.ModelSerializer):
    """Serializer for RepairKitItem model."""

    spare_part_number = serializers.CharField(
        source="spare_part.part_number", read_only=True
    )

    class Meta:
        """Meta options."""

        model = RepairKitItem
        fields = [
            "id",
            "repair_kit",
            "spare_part",
            "spare_part_number",
            "required_quantity",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class RepairKitItemCreateSerializer(serializers.Serializer):
    """Serializer for adding a single item to a kit via action endpoint."""

    spare_part = serializers.UUIDField()
    required_quantity = serializers.IntegerField(min_value=1, default=1)


class RepairKitSerializer(serializers.ModelSerializer):
    """Serializer for RepairKit model."""

    kit_items = RepairKitItemSerializer(many=True, read_only=True)
    item_count = serializers.SerializerMethodField()
    total_parts_required = serializers.IntegerField(read_only=True)

    class Meta:
        """Meta options."""

        model = RepairKit
        fields = [
            "id",
            "name",
            "part_number",
            "description",
            "kit_type",
            "equipment",
            "component",
            "active",
            "kit_items",
            "item_count",
            "total_parts_required",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def get_item_count(self, obj: RepairKit) -> int:
        """Get number of items in kit."""
        return obj.kit_items.count()

    def validate_kit_type(self, value: str) -> str:
        """Validate kit_type against allowed choices."""
        if value and value not in dict(KitType.choices):
            valid = ", ".join(dict(KitType.choices).values())
            raise serializers.ValidationError(
                f"Invalid kit type. Choose from: {valid}"
            )
        return value


class RepairKitListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for repair kit list views."""

    item_count = serializers.SerializerMethodField()

    class Meta:
        """Meta options."""

        model = RepairKit
        fields = [
            "id",
            "name",
            "part_number",
            "kit_type",
            "active",
            "item_count",
            "created_at",
        ]

    def get_item_count(self, obj: RepairKit) -> int:
        """Get number of items in kit."""
        return obj.kit_items.count()


class KitItemAvailabilitySerializer(serializers.Serializer):
    """Serializer for a single item's availability in a kit check."""

    spare_part_id = serializers.IntegerField()
    spare_part_number = serializers.CharField()
    spare_part_description = serializers.CharField()
    required_quantity = serializers.IntegerField()
    available_quantity = serializers.IntegerField()
    shortage = serializers.IntegerField()
    status = serializers.CharField()


class KitAvailabilitySerializer(serializers.Serializer):
    """Serializer for full kit availability check result."""

    kit_id = serializers.CharField()
    kit_part_number = serializers.CharField()
    kit_name = serializers.CharField()
    kit_type = serializers.CharField()
    status = serializers.CharField()
    is_available = serializers.BooleanField()
    items = KitItemAvailabilitySerializer(many=True)
    shortages = KitItemAvailabilitySerializer(many=True)
    warehouses_checked = serializers.ListField(child=serializers.CharField())
    total_parts_required = serializers.IntegerField()
    total_parts_available = serializers.IntegerField()
    total_shortage = serializers.IntegerField()


class WarehouseAvailabilitySerializer(serializers.Serializer):
    """Serializer for per-warehouse availability check result."""

    warehouse_code = serializers.CharField()
    result = KitAvailabilitySerializer()
