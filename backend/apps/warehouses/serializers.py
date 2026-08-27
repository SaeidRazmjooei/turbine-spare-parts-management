"""Serializers for the warehouses app."""
from rest_framework import serializers

from apps.warehouses.models import Warehouse, WarehouseLocation


class WarehouseLocationSerializer(serializers.ModelSerializer):
    """Serializer for WarehouseLocation model."""

    full_path = serializers.CharField(read_only=True)

    class Meta:
        """Meta options."""

        model = WarehouseLocation
        fields = [
            "id",
            "warehouse",
            "zone",
            "rack",
            "shelf",
            "bin",
            "description",
            "capacity",
            "active",
            "full_path",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class WarehouseSerializer(serializers.ModelSerializer):
    """Serializer for Warehouse model."""

    locations = WarehouseLocationSerializer(many=True, read_only=True)
    location_count = serializers.IntegerField(
        source="locations.count", read_only=True
    )

    class Meta:
        """Meta options."""

        model = Warehouse
        fields = [
            "id",
            "name",
            "code",
            "description",
            "address",
            "city",
            "country",
            "manager_name",
            "phone",
            "email",
            "active",
            "locations",
            "location_count",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class WarehouseListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for warehouse list views."""

    location_count = serializers.IntegerField(
        source="locations.count", read_only=True
    )

    class Meta:
        """Meta options."""

        model = Warehouse
        fields = [
            "id",
            "name",
            "code",
            "city",
            "country",
            "active",
            "location_count",
            "created_at",
        ]
