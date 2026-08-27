"""Serializers for the spare_parts app."""
from rest_framework import serializers

from apps.spare_parts.models import CriticalityLevel, SparePart, SparePartAlternative


class CriticalityLevelSerializer(serializers.ModelSerializer):
    """Serializer for CriticalityLevel model."""

    class Meta:
        """Meta options."""

        model = CriticalityLevel
        fields = [
            "id",
            "name",
            "code",
            "score",
            "description",
            "active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class SparePartAlternativeSerializer(serializers.ModelSerializer):
    """Serializer for SparePartAlternative model."""

    original_part_number = serializers.CharField(
        source="original_part.part_number", read_only=True
    )
    alternative_part_number = serializers.CharField(
        source="alternative_part.part_number", read_only=True
    )

    class Meta:
        """Meta options."""

        model = SparePartAlternative
        fields = [
            "id",
            "original_part",
            "original_part_number",
            "alternative_part",
            "alternative_part_number",
            "compatibility_notes",
            "approved",
            "approval_date",
            "approved_by",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class SparePartSerializer(serializers.ModelSerializer):
    """Serializer for SparePart model."""

    criticality_name = serializers.CharField(
        source="criticality_level.name", read_only=True, default=None
    )
    discipline_name = serializers.CharField(
        source="discipline.name", read_only=True, default=None
    )
    alternatives = SparePartAlternativeSerializer(
        many=True, read_only=True, source="alternatives_as_original"
    )

    class Meta:
        """Meta options."""

        model = SparePart
        fields = [
            "id",
            "part_number",
            "description",
            "short_description",
            "manufacturer",
            "oem",
            "manufacturer_part_number",
            "material",
            "specification",
            "model",
            "unit",
            "discipline",
            "discipline_name",
            "component",
            "required_quantity",
            "minimum_stock",
            "maximum_stock",
            "safety_stock",
            "reorder_point",
            "lead_time_days",
            "preferred_supplier",
            "unit_price",
            "currency",
            "criticality_level",
            "criticality_name",
            "shutdown_impact",
            "safety_impact",
            "production_impact",
            "repairable",
            "replacement_strategy",
            "active",
            "obsolete",
            "discontinued",
            "alternatives",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class SparePartListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for spare part list views."""

    criticality_name = serializers.CharField(
        source="criticality_level.name", read_only=True, default=None
    )

    class Meta:
        """Meta options."""

        model = SparePart
        fields = [
            "id",
            "part_number",
            "short_description",
            "manufacturer",
            "unit",
            "criticality_level",
            "criticality_name",
            "active",
            "obsolete",
            "unit_price",
            "currency",
            "created_at",
        ]
