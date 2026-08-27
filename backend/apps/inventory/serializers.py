"""Serializers for the inventory app."""
from rest_framework import serializers

from apps.inventory.models import Inventory, InventoryTransaction


class InventoryTransactionSerializer(serializers.ModelSerializer):
    """Serializer for InventoryTransaction model."""

    created_by_name = serializers.CharField(
        source="created_by.get_full_name", read_only=True, default=None
    )
    spare_part_number = serializers.CharField(
        source="inventory.spare_part.part_number", read_only=True
    )
    warehouse_code = serializers.CharField(
        source="inventory.warehouse.code", read_only=True
    )

    class Meta:
        """Meta options."""

        model = InventoryTransaction
        fields = [
            "id",
            "inventory",
            "spare_part_number",
            "warehouse_code",
            "transaction_type",
            "quantity",
            "reference_number",
            "notes",
            "created_by",
            "created_by_name",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class InventorySerializer(serializers.ModelSerializer):
    """Serializer for Inventory model."""

    available_quantity = serializers.IntegerField(read_only=True)
    spare_part_number = serializers.CharField(
        source="spare_part.part_number", read_only=True
    )
    spare_part_description = serializers.CharField(
        source="spare_part.short_description", read_only=True, default=""
    )
    warehouse_name = serializers.CharField(
        source="warehouse.name", read_only=True
    )
    warehouse_code = serializers.CharField(
        source="warehouse.code", read_only=True
    )
    location_path = serializers.SerializerMethodField()

    class Meta:
        """Meta options."""

        model = Inventory
        fields = [
            "id",
            "spare_part",
            "spare_part_number",
            "spare_part_description",
            "warehouse",
            "warehouse_name",
            "warehouse_code",
            "location",
            "location_path",
            "quantity_on_hand",
            "reserved_quantity",
            "damaged_quantity",
            "quarantine_quantity",
            "available_quantity",
            "last_count_date",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def get_location_path(self, obj: Inventory) -> str | None:
        """Get formatted location path."""
        if obj.location:
            return obj.location.full_path
        return None


class InventoryListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for inventory list views."""

    available_quantity = serializers.IntegerField(read_only=True)
    spare_part_number = serializers.CharField(
        source="spare_part.part_number", read_only=True
    )
    warehouse_code = serializers.CharField(
        source="warehouse.code", read_only=True
    )

    class Meta:
        """Meta options."""

        model = Inventory
        fields = [
            "id",
            "spare_part",
            "spare_part_number",
            "warehouse",
            "warehouse_code",
            "quantity_on_hand",
            "reserved_quantity",
            "available_quantity",
            "last_count_date",
        ]
