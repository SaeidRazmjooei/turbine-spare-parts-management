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

    def validate(self, attrs: dict) -> dict:
        """Validate component quantities."""
        qty_installed = attrs.get(
            "quantity_installed",
            getattr(self.instance, "quantity_installed", 1),
        )
        qty_required = attrs.get(
            "quantity_required",
            getattr(self.instance, "quantity_required", 1),
        )
        if qty_installed < qty_required:
            raise serializers.ValidationError(
                {"quantity_installed": "Installed quantity cannot be less than required."}
            )
        return attrs


class EquipmentListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for equipment list views."""

    component_count = serializers.IntegerField(
        source="components.count", read_only=True
    )
    system_name = serializers.CharField(source="system.name", read_only=True)
    child_count = serializers.SerializerMethodField()

    class Meta:
        """Meta options."""

        model = Equipment
        fields = [
            "id",
            "system",
            "system_name",
            "equipment_tag",
            "name",
            "equipment_type",
            "manufacturer",
            "criticality",
            "active",
            "component_count",
            "child_count",
            "quantity_installed",
        ]

    def get_child_count(self, obj: Equipment) -> int:
        """Get count of child equipment."""
        return obj.child_equipment.count()


class EquipmentSerializer(serializers.ModelSerializer):
    """Serializer for Equipment model (detail view)."""

    components = EquipmentComponentSerializer(many=True, read_only=True)
    component_count = serializers.IntegerField(
        source="components.count", read_only=True
    )
    child_equipment_count = serializers.SerializerMethodField()
    system_name = serializers.CharField(source="system.name", read_only=True)
    turbine_tag = serializers.CharField(
        source="system.turbine.tag_number", read_only=True
    )
    parent_tag = serializers.CharField(
        source="parent_equipment.equipment_tag", read_only=True, default=None
    )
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
            "turbine_tag",
            "parent_equipment",
            "parent_tag",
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

    def validate(self, attrs: dict) -> dict:
        """Validate equipment relationships and quantities."""
        parent = attrs.get("parent_equipment")
        system = attrs.get("system", getattr(self.instance, "system", None))

        # Parent must belong to the same system
        if parent and system and parent.system_id != system.id:
            raise serializers.ValidationError(
                {"parent_equipment": "Parent equipment must belong to the same system."}
            )

        # Circular hierarchy check
        if parent:
            instance_id = self.instance.id if self.instance else None
            visited = {instance_id} if instance_id else set()
            current = parent
            while current is not None:
                if current.id in visited:
                    raise serializers.ValidationError(
                        {"parent_equipment": "Circular hierarchy detected."}
                    )
                visited.add(current.id)
                current = current.parent_equipment

        # Quantity validation
        qty_installed = attrs.get(
            "quantity_installed",
            getattr(self.instance, "quantity_installed", 1),
        )
        qty_required = attrs.get(
            "quantity_required",
            getattr(self.instance, "quantity_required", 1),
        )
        standby = attrs.get(
            "standby_quantity",
            getattr(self.instance, "standby_quantity", 0),
        )

        if qty_installed < qty_required:
            raise serializers.ValidationError(
                {"quantity_installed": "Installed quantity cannot be less than required."}
            )
        if standby > qty_installed:
            raise serializers.ValidationError(
                {"standby_quantity": "Standby quantity cannot exceed installed quantity."}
            )

        return attrs


class EquipmentHierarchySerializer(serializers.ModelSerializer):
    """Lightweight serializer for hierarchy navigation."""

    children = serializers.SerializerMethodField()
    components_count = serializers.SerializerMethodField()

    class Meta:
        """Meta options."""

        model = Equipment
        fields = [
            "id",
            "equipment_tag",
            "name",
            "equipment_type",
            "criticality",
            "active",
            "components_count",
            "children",
        ]

    def get_children(self, obj: Equipment) -> list[dict]:
        """Get child equipment (one level deep)."""
        children = obj.child_equipment.filter(active=True)
        return EquipmentHierarchySerializer(children, many=True).data

    def get_components_count(self, obj: Equipment) -> int:
        """Get count of components."""
        return obj.components.count()
