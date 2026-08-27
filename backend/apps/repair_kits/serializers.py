"""Serializers for the repair_kits app."""
from rest_framework import serializers

from apps.repair_kits.models import RepairKit, RepairKitItem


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


class RepairKitSerializer(serializers.ModelSerializer):
    """Serializer for RepairKit model."""

    kit_items = RepairKitItemSerializer(many=True, read_only=True)
    item_count = serializers.SerializerMethodField()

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
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def get_item_count(self, obj: RepairKit) -> int:
        """Get number of items in kit."""
        return obj.kit_items.count()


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
