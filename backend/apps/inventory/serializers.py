"""Serializers for the inventory app.

Provides CRUD for inventory records and transactions, plus
stock operation input validation for receive, issue, reserve, etc.
"""
from rest_framework import serializers

from apps.inventory.models import Inventory, InventoryTransaction
from apps.inventory.services import InventoryService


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
    warehouse_name = serializers.CharField(source="warehouse.name", read_only=True)
    warehouse_code = serializers.CharField(source="warehouse.code", read_only=True)
    location_path = serializers.SerializerMethodField()
    stock_status = serializers.SerializerMethodField()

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
            "stock_status",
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

    def get_stock_status(self, obj: Inventory) -> dict:
        """Get stock comparison status."""
        return InventoryService.get_stock_status(obj)


class InventoryListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for inventory list views."""

    available_quantity = serializers.IntegerField(read_only=True)
    spare_part_number = serializers.CharField(
        source="spare_part.part_number", read_only=True
    )
    warehouse_code = serializers.CharField(source="warehouse.code", read_only=True)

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
            "damaged_quantity",
            "quarantine_quantity",
            "available_quantity",
            "last_count_date",
        ]


# ---------------------------------------------------------------------------
# Stock Operation Input Serializers
# ---------------------------------------------------------------------------


class ReceiveStockSerializer(serializers.Serializer):
    """Input serializer for receiving stock."""

    quantity = serializers.IntegerField(min_value=1)
    reference_number = serializers.CharField(max_length=100, required=False, default="")
    notes = serializers.CharField(required=False, default="")


class IssueStockSerializer(serializers.Serializer):
    """Input serializer for issuing stock."""

    quantity = serializers.IntegerField(min_value=1)
    reference_number = serializers.CharField(max_length=100, required=False, default="")
    notes = serializers.CharField(required=False, default="")


class ReserveStockSerializer(serializers.Serializer):
    """Input serializer for reserving stock."""

    quantity = serializers.IntegerField(min_value=1)
    reference_number = serializers.CharField(max_length=100, required=False, default="")
    notes = serializers.CharField(required=False, default="")


class ReleaseStockSerializer(serializers.Serializer):
    """Input serializer for releasing reservations."""

    quantity = serializers.IntegerField(min_value=1)
    reference_number = serializers.CharField(max_length=100, required=False, default="")
    notes = serializers.CharField(required=False, default="")


class TransferStockSerializer(serializers.Serializer):
    """Input serializer for transferring stock between warehouses."""

    to_inventory = serializers.UUIDField()
    quantity = serializers.IntegerField(min_value=1)
    reference_number = serializers.CharField(max_length=100, required=False, default="")
    notes = serializers.CharField(required=False, default="")


class ReturnStockSerializer(serializers.Serializer):
    """Input serializer for returning stock."""

    quantity = serializers.IntegerField(min_value=1)
    reference_number = serializers.CharField(max_length=100, required=False, default="")
    notes = serializers.CharField(required=False, default="")


class AdjustStockSerializer(serializers.Serializer):
    """Input serializer for manual adjustment."""

    new_quantity = serializers.IntegerField(min_value=0)
    reference_number = serializers.CharField(max_length=100, required=False, default="")
    notes = serializers.CharField(required=False, default="")


class DamageStockSerializer(serializers.Serializer):
    """Input serializer for marking stock as damaged."""

    quantity = serializers.IntegerField(min_value=1)
    reference_number = serializers.CharField(max_length=100, required=False, default="")
    notes = serializers.CharField(required=False, default="")


class QuarantineStockSerializer(serializers.Serializer):
    """Input serializer for quarantining stock."""

    quantity = serializers.IntegerField(min_value=1)
    reference_number = serializers.CharField(max_length=100, required=False, default="")
    notes = serializers.CharField(required=False, default="")
