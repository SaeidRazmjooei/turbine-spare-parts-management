"""Filters for the spare_parts app."""
import django_filters

from apps.spare_parts.models import (
    CriticalityLevel,
    SparePart,
    SparePartAlternative,
)


class CriticalityLevelFilter(django_filters.FilterSet):
    """Filter for CriticalityLevel model."""

    class Meta:
        """Meta options."""

        model = CriticalityLevel
        fields = ["active"]


class SparePartFilter(django_filters.FilterSet):
    """Filter for SparePart model."""

    min_price = django_filters.NumberFilter(field_name="unit_price", lookup_expr="gte")
    max_price = django_filters.NumberFilter(field_name="unit_price", lookup_expr="lte")
    lead_time_max = django_filters.NumberFilter(
        field_name="lead_time_days", lookup_expr="lte"
    )

    class Meta:
        """Meta options."""

        model = SparePart
        fields = [
            "discipline",
            "criticality_level",
            "active",
            "obsolete",
            "discontinued",
            "repairable",
        ]


class SparePartAlternativeFilter(django_filters.FilterSet):
    """Filter for SparePartAlternative model."""

    class Meta:
        """Meta options."""

        model = SparePartAlternative
        fields = ["original_part", "alternative_part", "approved"]
