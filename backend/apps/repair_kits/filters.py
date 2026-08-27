"""Filters for the repair_kits app."""
import django_filters

from apps.repair_kits.models import RepairKit, RepairKitItem


class RepairKitFilter(django_filters.FilterSet):
    """Filter for RepairKit model."""

    class Meta:
        """Meta options."""

        model = RepairKit
        fields = ["active", "equipment", "component"]


class RepairKitItemFilter(django_filters.FilterSet):
    """Filter for RepairKitItem model."""

    class Meta:
        """Meta options."""

        model = RepairKitItem
        fields = ["repair_kit", "spare_part"]
