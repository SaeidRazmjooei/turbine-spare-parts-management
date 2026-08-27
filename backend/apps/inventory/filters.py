"""Filters for the inventory app."""
import django_filters

from apps.inventory.models import Inventory, InventoryTransaction


class InventoryFilter(django_filters.FilterSet):
    """Filter for Inventory model."""

    class Meta:
        """Meta options."""

        model = Inventory
        fields = ["spare_part", "warehouse", "location"]


class InventoryTransactionFilter(django_filters.FilterSet):
    """Filter for InventoryTransaction model."""

    created_after = django_filters.DateTimeFilter(
        field_name="created_at",
        lookup_expr="gte",
    )
    created_before = django_filters.DateTimeFilter(
        field_name="created_at",
        lookup_expr="lte",
    )

    class Meta:
        """Meta options."""

        model = InventoryTransaction
        fields = ["inventory", "transaction_type", "created_by"]
