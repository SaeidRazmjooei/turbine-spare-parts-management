"""Filters for the equipment app."""
import django_filters

from apps.equipment.models import Equipment, EquipmentComponent


class EquipmentFilter(django_filters.FilterSet):
    """Filter for Equipment model."""

    class Meta:
        """Meta options."""

        model = Equipment
        fields = ["system", "parent_equipment", "criticality", "active"]


class EquipmentComponentFilter(django_filters.FilterSet):
    """Filter for EquipmentComponent model."""

    class Meta:
        """Meta options."""

        model = EquipmentComponent
        fields = ["equipment", "criticality", "active", "repairable"]
