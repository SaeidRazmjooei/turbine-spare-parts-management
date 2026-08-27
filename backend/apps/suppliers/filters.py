"""Filters for the suppliers app."""
import django_filters

from apps.suppliers.models import Supplier, SupplierPart


class SupplierFilter(django_filters.FilterSet):
    """Filter for Supplier model."""

    class Meta:
        """Meta options."""

        model = Supplier
        fields = ["active", "country", "rating"]


class SupplierPartFilter(django_filters.FilterSet):
    """Filter for SupplierPart model."""

    class Meta:
        """Meta options."""

        model = SupplierPart
        fields = ["supplier", "spare_part", "preferred", "active"]
