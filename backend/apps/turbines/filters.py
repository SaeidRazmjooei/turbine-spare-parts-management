"""Filters for the turbines app."""
import django_filters

from apps.turbines.models import Discipline, Turbine, TurbineSystem


class DisciplineFilter(django_filters.FilterSet):
    """Filter for Discipline model."""

    class Meta:
        """Meta options."""

        model = Discipline
        fields = ["active"]


class TurbineFilter(django_filters.FilterSet):
    """Filter for Turbine model."""

    commissioning_date_after = django_filters.DateFilter(
        field_name="commissioning_date",
        lookup_expr="gte",
    )
    commissioning_date_before = django_filters.DateFilter(
        field_name="commissioning_date",
        lookup_expr="lte",
    )

    class Meta:
        """Meta options."""

        model = Turbine
        fields = ["status", "turbine_type", "manufacturer"]


class TurbineSystemFilter(django_filters.FilterSet):
    """Filter for TurbineSystem model."""

    class Meta:
        """Meta options."""

        model = TurbineSystem
        fields = ["turbine", "discipline", "criticality", "active"]
