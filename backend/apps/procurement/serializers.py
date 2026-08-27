"""Serializers for the procurement app."""
from rest_framework import serializers

from apps.procurement.models import ProcurementRequest, ProcurementRequestItem


class ProcurementRequestItemSerializer(serializers.ModelSerializer):
    """Serializer for ProcurementRequestItem model."""

    spare_part_number = serializers.CharField(
        source="spare_part.part_number", read_only=True
    )
    shortage = serializers.IntegerField(read_only=True)

    class Meta:
        """Meta options."""

        model = ProcurementRequestItem
        fields = [
            "id",
            "procurement_request",
            "spare_part",
            "spare_part_number",
            "quantity_required",
            "quantity_on_hand",
            "unit_price",
            "estimated_total",
            "supplier",
            "shortage",
            "notes",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class ProcurementRequestSerializer(serializers.ModelSerializer):
    """Serializer for ProcurementRequest model."""

    items = ProcurementRequestItemSerializer(many=True, read_only=True)
    requested_by_name = serializers.CharField(
        source="requested_by.get_full_name", read_only=True, default=None
    )

    class Meta:
        """Meta options."""

        model = ProcurementRequest
        fields = [
            "id",
            "request_number",
            "title",
            "description",
            "status",
            "priority",
            "requested_by",
            "requested_by_name",
            "approved_by",
            "approval_date",
            "total_estimated_cost",
            "currency",
            "justification",
            "turbine",
            "needed_by_date",
            "items",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class ProcurementRequestListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for procurement request list views."""

    item_count = serializers.SerializerMethodField()

    class Meta:
        """Meta options."""

        model = ProcurementRequest
        fields = [
            "id",
            "request_number",
            "title",
            "status",
            "priority",
            "total_estimated_cost",
            "currency",
            "needed_by_date",
            "item_count",
            "created_at",
        ]

    def get_item_count(self, obj: ProcurementRequest) -> int:
        """Get number of items in request."""
        return obj.items.count()
