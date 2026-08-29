"""Serializers for the procurement app."""
from rest_framework import serializers

from apps.core.enums import ProcurementPriority, ProcurementStatus
from apps.procurement.models import ProcurementRequest, ProcurementRequestItem
from apps.procurement.models import VALID_TRANSITIONS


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
            "quantity_requested",
            "unit_price",
            "estimated_total",
            "supplier",
            "lead_time_days",
            "currency",
            "priority",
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
    total_shortage = serializers.IntegerField(read_only=True)
    total_quantity_required = serializers.IntegerField(read_only=True)
    total_quantity_on_hand = serializers.IntegerField(read_only=True)
    item_count = serializers.IntegerField(read_only=True)
    allowed_transitions = serializers.SerializerMethodField()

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
            "total_shortage",
            "total_quantity_required",
            "total_quantity_on_hand",
            "item_count",
            "allowed_transitions",
            "items",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def get_allowed_transitions(self, obj: ProcurementRequest) -> list[str]:
        """Return list of allowed status transitions from current status."""
        return VALID_TRANSITIONS.get(obj.status, [])

    def validate_status(self, value: str) -> str:
        """Validate that status is a valid choice."""
        valid = dict(ProcurementStatus.choices)
        if value not in valid:
            raise serializers.ValidationError(
                f"Invalid status. Choose from: {list(valid.keys())}"
            )
        return value

    def validate_priority(self, value: int) -> int:
        """Validate priority is within range."""
        valid = dict(ProcurementPriority.choices)
        if value not in valid:
            raise serializers.ValidationError(
                f"Invalid priority. Choose from: {list(valid.keys())}"
            )
        return value


class ProcurementRequestListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for procurement request list views."""

    item_count = serializers.SerializerMethodField()
    total_shortage = serializers.IntegerField(read_only=True)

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
            "total_shortage",
            "needed_by_date",
            "item_count",
            "created_at",
        ]

    def get_item_count(self, obj: ProcurementRequest) -> int:
        """Get number of items in request."""
        return obj.items.count()


class StatusTransitionSerializer(serializers.Serializer):
    """Serializer for status transition requests."""

    status = serializers.ChoiceField(choices=ProcurementStatus.choices)
    notes = serializers.CharField(required=False, allow_blank=True, default="")


class ProcurementDashboardSerializer(serializers.Serializer):
    """Serializer for procurement dashboard data."""

    total_requests = serializers.IntegerField()
    draft_count = serializers.IntegerField()
    pending_count = serializers.IntegerField()
    approved_count = serializers.IntegerField()
    ordered_count = serializers.IntegerField()
    completed_count = serializers.IntegerField()
    cancelled_count = serializers.IntegerField()
    critical_procurement_count = serializers.IntegerField()
    overdue_count = serializers.IntegerField()
    long_lead_time_count = serializers.IntegerField()
    out_of_stock_critical_count = serializers.IntegerField()
    total_estimated_value = serializers.FloatField()
    items_with_shortage = serializers.IntegerField()
    total_shortage_value = serializers.FloatField()


class PriorityCalculationSerializer(serializers.Serializer):
    """Serializer for priority calculation response."""

    spare_part_id = serializers.IntegerField()
    spare_part_number = serializers.CharField()
    criticality_score = serializers.IntegerField()
    shortage = serializers.IntegerField()
    lead_time_days = serializers.IntegerField()
    has_safety_stock = serializers.BooleanField()
    redundancy_score = serializers.IntegerField()
    calculated_priority = serializers.IntegerField()
    priority_label = serializers.CharField()
    factors = serializers.DictField()


class CriticalPartSerializer(serializers.Serializer):
    """Serializer for critical parts needing procurement."""

    spare_part_id = serializers.IntegerField()
    spare_part_number = serializers.CharField()
    description = serializers.CharField()
    criticality = serializers.CharField()
    shortage = serializers.IntegerField()
    required_quantity = serializers.IntegerField()
    priority = serializers.IntegerField()
    priority_label = serializers.CharField()
    lead_time_days = serializers.IntegerField()
