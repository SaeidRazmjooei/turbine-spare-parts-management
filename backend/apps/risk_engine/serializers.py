"""Serializers for the risk_engine app.

Provides serializers for weight configuration, risk assessments,
and engine calculation requests.
"""
from rest_framework import serializers

from apps.risk_engine.models import CriticalityWeightConfig, RiskAssessment


class CriticalityWeightConfigSerializer(serializers.ModelSerializer):
    """Serializer for CriticalityWeightConfig model."""

    total_weight = serializers.IntegerField(read_only=True)

    class Meta:
        """Meta options."""

        model = CriticalityWeightConfig
        fields = [
            "id",
            "name",
            "description",
            "shutdown_weight",
            "safety_weight",
            "production_weight",
            "redundancy_weight",
            "lead_time_weight",
            "critical_threshold",
            "high_threshold",
            "medium_threshold",
            "active",
            "total_weight",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def validate(self, attrs: dict) -> dict:
        """Validate threshold ordering."""
        critical = attrs.get(
            "critical_threshold",
            getattr(self.instance, "critical_threshold", 75),
        )
        high = attrs.get(
            "high_threshold",
            getattr(self.instance, "high_threshold", 50),
        )
        medium = attrs.get(
            "medium_threshold",
            getattr(self.instance, "medium_threshold", 25),
        )

        if critical <= high:
            raise serializers.ValidationError(
                {"critical_threshold": "Must be greater than high threshold."}
            )
        if high <= medium:
            raise serializers.ValidationError(
                {"high_threshold": "Must be greater than medium threshold."}
            )
        return attrs


class RiskAssessmentSerializer(serializers.ModelSerializer):
    """Serializer for RiskAssessment model (read-only detail)."""

    equipment_tag = serializers.SerializerMethodField()
    spare_part_number = serializers.SerializerMethodField()
    assessed_by_name = serializers.SerializerMethodField()
    config_name = serializers.SerializerMethodField()

    class Meta:
        """Meta options."""

        model = RiskAssessment
        fields = [
            "id",
            "target_type",
            "equipment",
            "equipment_tag",
            "spare_part",
            "spare_part_number",
            "risk_type",
            "risk_level",
            "score",
            "factors",
            "config_used",
            "config_name",
            "assessed_at",
            "assessed_by",
            "assessed_by_name",
        ]
        read_only_fields = [
            "id",
            "target_type",
            "risk_type",
            "risk_level",
            "score",
            "factors",
            "assessed_at",
        ]

    def get_equipment_tag(self, obj: RiskAssessment) -> str | None:
        """Get equipment tag if linked."""
        if obj.equipment:
            return obj.equipment.equipment_tag
        return None

    def get_spare_part_number(self, obj: RiskAssessment) -> str | None:
        """Get spare part number if linked."""
        if obj.spare_part:
            return obj.spare_part.part_number
        return None

    def get_assessed_by_name(self, obj: RiskAssessment) -> str | None:
        """Get assessor's full name."""
        if obj.assessed_by:
            return obj.assessed_by.get_full_name() or obj.assessed_by.username
        return None

    def get_config_name(self, obj: RiskAssessment) -> str | None:
        """Get config name used."""
        if obj.config_used:
            return obj.config_used.name
        return None


class RedundancyResultSerializer(serializers.Serializer):
    """Serializer for RedundancyEngine output."""

    installed_quantity = serializers.IntegerField()
    required_quantity = serializers.IntegerField()
    standby_quantity = serializers.IntegerField()
    redundancy_ratio = serializers.FloatField()
    redundancy_percentage = serializers.FloatField()
    status = serializers.CharField()
    operational_risk = serializers.CharField()
    risk_score = serializers.FloatField()


class CriticalityResultSerializer(serializers.Serializer):
    """Serializer for CriticalityEngine output."""

    overall_score = serializers.FloatField()
    level = serializers.CharField()
    factors = serializers.DictField(child=serializers.FloatField())
    config_name = serializers.CharField()


class _FlexibleIdField(serializers.Field):
    """Accepts integer or UUID string, converts to the original type for DB lookup."""

    def to_internal_value(self, data):
        if data is None:
            return None
        s = str(data).strip()
        # Try integer first
        try:
            return int(s)
        except (ValueError, TypeError):
            pass
        # Try UUID
        import uuid
        try:
            return uuid.UUID(s)
        except (ValueError, AttributeError):
            pass
        raise serializers.ValidationError("Invalid ID format.")


class RiskAssessmentRequestSerializer(serializers.Serializer):
    """Input serializer for on-demand risk assessment requests."""

    equipment_id = _FlexibleIdField(required=False, allow_null=True)
    spare_part_id = _FlexibleIdField(required=False, allow_null=True)
    config_id = _FlexibleIdField(required=False, allow_null=True)

    def validate(self, attrs: dict) -> dict:
        """Ensure exactly one target is provided."""
        eq = attrs.get("equipment_id")
        sp = attrs.get("spare_part_id")
        if not eq and not sp:
            raise serializers.ValidationError(
                "Either equipment_id or spare_part_id is required."
            )
        if eq and sp:
            raise serializers.ValidationError(
                "Provide only one of equipment_id or spare_part_id."
            )
        return attrs


class CriticalityCalculationRequestSerializer(serializers.Serializer):
    """Input serializer for on-demand criticality calculation requests."""

    equipment_id = _FlexibleIdField(required=False, allow_null=True)
    spare_part_id = _FlexibleIdField(required=False, allow_null=True)
    config_id = _FlexibleIdField(required=False, allow_null=True)

    def validate(self, attrs: dict) -> dict:
        """Ensure at least one target is provided."""
        if not attrs.get("equipment_id") and not attrs.get("spare_part_id"):
            raise serializers.ValidationError(
                "Either equipment_id or spare_part_id is required."
            )
        return attrs
