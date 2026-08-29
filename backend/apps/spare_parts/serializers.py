"""Serializers for the spare_parts app.

Provides CRUD + hierarchy navigation for spare parts, alternatives,
and criticality levels.
"""
from rest_framework import serializers

from apps.spare_parts.models import (
    CriticalityLevel,
    SparePart,
    SparePartAlternative,
)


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

    def validate_name(self, value: str) -> str:
        """Validate name is not blank."""
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Name cannot be blank.")
        return value

    def validate_code(self, value: str) -> str:
        """Validate code is not blank."""
        value = value.strip().upper()
        if not value:
            raise serializers.ValidationError("Code cannot be blank.")
        return value


class SparePartAlternativeSerializer(serializers.ModelSerializer):
    """Serializer for SparePartAlternative model."""

    original_part_number = serializers.CharField(
        source="original_part.part_number", read_only=True
    )
    alternative_part_number = serializers.CharField(
        source="alternative_part.part_number", read_only=True
    )
    approved_by_name = serializers.CharField(
        source="approved_by.get_full_name", read_only=True, default=None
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
            "approved_by_name",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def validate(self, attrs: dict) -> dict:
        """Validate alternative part relationships."""
        original = attrs.get("original_part")
        alternative = attrs.get("alternative_part")

        if original and alternative:
            # Self-reference check
            if original.id == alternative.id:
                raise serializers.ValidationError(
                    {"alternative_part": "A part cannot be an alternative to itself."}
                )

            # Duplicate check
            qs = SparePartAlternative.objects.filter(
                original_part=original, alternative_part=alternative
            )
            if self.instance:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise serializers.ValidationError(
                    {"alternative_part": "This alternative already exists for this part."}
                )

        # Approval date consistency
        approved = attrs.get("approved", getattr(self.instance, "approved", False))
        approval_date = attrs.get("approval_date", getattr(self.instance, "approval_date", None))
        approved_by = attrs.get("approved_by", getattr(self.instance, "approved_by", None))

        if approved and not approval_date:
            raise serializers.ValidationError(
                {"approval_date": "Approval date is required when marking as approved."}
            )
        if approved and not approved_by:
            raise serializers.ValidationError(
                {"approved_by": "Approver is required when marking as approved."}
            )

        return attrs


class SparePartListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for spare part list views."""

    criticality_name = serializers.CharField(
        source="criticality_level.name", read_only=True, default=None
    )
    discipline_name = serializers.CharField(
        source="discipline.name", read_only=True, default=None
    )
    component_name = serializers.CharField(
        source="component.name", read_only=True, default=None
    )
    equipment_tag = serializers.SerializerMethodField()

    class Meta:
        """Meta options."""

        model = SparePart
        fields = [
            "id",
            "part_number",
            "short_description",
            "manufacturer",
            "oem",
            "unit",
            "discipline",
            "discipline_name",
            "component_name",
            "equipment_tag",
            "criticality_level",
            "criticality_name",
            "repairable",
            "active",
            "obsolete",
            "unit_price",
            "currency",
            "lead_time_days",
            "created_at",
        ]

    def get_equipment_tag(self, obj: SparePart) -> str | None:
        """Get the equipment tag from the component relationship."""
        if obj.component and obj.component.equipment:
            return obj.component.equipment.equipment_tag
        return None


class SparePartSerializer(serializers.ModelSerializer):
    """Serializer for SparePart model (detail view)."""

    criticality_name = serializers.CharField(
        source="criticality_level.name", read_only=True, default=None
    )
    discipline_name = serializers.CharField(
        source="discipline.name", read_only=True, default=None
    )
    component_name = serializers.CharField(
        source="component.name", read_only=True, default=None
    )
    equipment_tag = serializers.SerializerMethodField()
    system_name = serializers.SerializerMethodField()
    turbine_tag = serializers.SerializerMethodField()
    alternatives = SparePartAlternativeSerializer(
        many=True, read_only=True, source="alternatives_as_original"
    )
    alternative_count = serializers.SerializerMethodField()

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
            "component_name",
            "equipment_tag",
            "system_name",
            "turbine_tag",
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
            "alternative_count",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def get_equipment_tag(self, obj: SparePart) -> str | None:
        """Get the equipment tag from the component relationship."""
        if obj.component and obj.component.equipment:
            return obj.component.equipment.equipment_tag
        return None

    def get_system_name(self, obj: SparePart) -> str | None:
        """Get the system name from the component relationship."""
        if (
            obj.component
            and obj.component.equipment
            and obj.component.equipment.system
        ):
            return obj.component.equipment.system.name
        return None

    def get_turbine_tag(self, obj: SparePart) -> str | None:
        """Get the turbine tag from the component relationship."""
        if (
            obj.component
            and obj.component.equipment
            and obj.component.equipment.system
            and obj.component.equipment.system.turbine
        ):
            return obj.component.equipment.system.turbine.tag_number
        return None

    def get_alternative_count(self, obj: SparePart) -> int:
        """Get count of alternative parts."""
        return obj.alternatives_as_original.count()

    def validate_part_number(self, value: str) -> str:
        """Validate part number format and uniqueness."""
        value = value.strip().upper()
        if not value:
            raise serializers.ValidationError("Part number cannot be blank.")
        qs = SparePart.objects.filter(part_number=value)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("A spare part with this number already exists.")
        return value

    def validate(self, attrs: dict) -> dict:
        """Cross-field validation."""
        min_stock = attrs.get(
            "minimum_stock", getattr(self.instance, "minimum_stock", 0)
        )
        max_stock = attrs.get(
            "maximum_stock", getattr(self.instance, "maximum_stock", 0)
        )
        safety = attrs.get(
            "safety_stock", getattr(self.instance, "safety_stock", 0)
        )
        reorder = attrs.get(
            "reorder_point", getattr(self.instance, "reorder_point", 0)
        )

        if max_stock > 0 and min_stock > max_stock:
            raise serializers.ValidationError(
                {"minimum_stock": "Minimum stock cannot exceed maximum stock."}
            )
        if safety > 0 and max_stock > 0 and safety > max_stock:
            raise serializers.ValidationError(
                {"safety_stock": "Safety stock cannot exceed maximum stock."}
            )
        if reorder > 0 and max_stock > 0 and reorder > max_stock:
            raise serializers.ValidationError(
                {"reorder_point": "Reorder point cannot exceed maximum stock."}
            )

        return attrs


class SparePartHierarchySerializer(serializers.Serializer):
    """Serializer for spare part hierarchy trace response."""

    part = SparePartSerializer(source='*', read_only=True)
    component = serializers.SerializerMethodField()
    equipment = serializers.SerializerMethodField()
    system = serializers.SerializerMethodField()
    turbine = serializers.SerializerMethodField()

    def get_component(self, obj: SparePart) -> dict | None:
        """Get component info."""
        if not obj.component:
            return None
        c = obj.component
        return {
            "id": c.id,
            "component_number": c.component_number,
            "name": c.name,
            "component_type": c.component_type,
            "criticality": c.criticality,
        }

    def get_equipment(self, obj: SparePart) -> dict | None:
        """Get equipment info."""
        if not obj.component or not obj.component.equipment:
            return None
        e = obj.component.equipment
        return {
            "id": e.id,
            "equipment_tag": e.equipment_tag,
            "name": e.name,
            "equipment_type": e.equipment_type,
            "criticality": e.criticality,
        }

    def get_system(self, obj: SparePart) -> dict | None:
        """Get system info."""
        if (
            not obj.component
            or not obj.component.equipment
            or not obj.component.equipment.system
        ):
            return None
        s = obj.component.equipment.system
        return {
            "id": s.id,
            "name": s.name,
            "tag_number": s.tag_number,
            "criticality": s.criticality,
        }

    def get_turbine(self, obj: SparePart) -> dict | None:
        """Get turbine info."""
        if (
            not obj.component
            or not obj.component.equipment
            or not obj.component.equipment.system
            or not obj.component.equipment.system.turbine
        ):
            return None
        t = obj.component.equipment.system.turbine
        return {
            "id": str(t.id),
            "tag_number": t.tag_number,
            "name": t.name,
            "status": t.status,
        }
