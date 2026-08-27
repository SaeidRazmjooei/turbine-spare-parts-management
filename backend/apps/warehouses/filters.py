"""Filters for the warehouses app."""
import django_filters

from apps.warehouses.models import Warehouse, WarehouseLocation


class WarehouseFilter(django_filters.FilterSet):
    """Filter for Warehouse model."""

    class Meta:
        """Meta options."""

        model = Warehouse
        fields = ["active", "country"]


class WarehouseLocationFilter(django_filters.FilterSet):
    """Filter for WarehouseLocation model."""

    class Meta:
        """Meta options."""

        model = WarehouseLocation
        fields = ["warehouse", "active", "zone"]
