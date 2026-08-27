"""Serializers for the suppliers app."""
from rest_framework import serializers

from apps.suppliers.models import Supplier, SupplierPart


class SupplierPartSerializer(serializers.ModelSerializer):
    """Serializer for SupplierPart model."""

    spare_part_number = serializers.CharField(
        source="spare_part.part_number", read_only=True
    )
    supplier_code = serializers.CharField(
        source="supplier.code", read_only=True
    )

    class Meta:
        """Meta options."""

        model = SupplierPart
        fields = [
            "id",
            "supplier",
            "supplier_code",
            "spare_part",
            "spare_part_number",
            "supplier_part_number",
            "lead_time_days",
            "unit_price",
            "currency",
            "minimum_order_quantity",
            "preferred",
            "active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class SupplierSerializer(serializers.ModelSerializer):
    """Serializer for Supplier model."""

    parts = SupplierPartSerializer(many=True, read_only=True)
    parts_count = serializers.SerializerMethodField()

    class Meta:
        """Meta options."""

        model = Supplier
        fields = [
            "id",
            "name",
            "code",
            "contact_person",
            "email",
            "phone",
            "address",
            "city",
            "country",
            "website",
            "rating",
            "lead_time_days",
            "payment_terms",
            "notes",
            "active",
            "parts",
            "parts_count",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def get_parts_count(self, obj: Supplier) -> int:
        """Get number of parts supplied."""
        return obj.parts.count()


class SupplierListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for supplier list views."""

    parts_count = serializers.SerializerMethodField()

    class Meta:
        """Meta options."""

        model = Supplier
        fields = [
            "id",
            "name",
            "code",
            "city",
            "country",
            "rating",
            "lead_time_days",
            "active",
            "parts_count",
            "created_at",
        ]

    def get_parts_count(self, obj: Supplier) -> int:
        """Get number of parts supplied."""
        return obj.parts.count()
