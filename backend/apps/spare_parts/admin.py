"""Admin configuration for the spare_parts app."""
from django.contrib import admin

from apps.spare_parts.models import (
    CriticalityLevel,
    SparePart,
    SparePartAlternative,
)


@admin.register(CriticalityLevel)
class CriticalityLevelAdmin(admin.ModelAdmin):
    """Admin for CriticalityLevel model."""

    list_display = ["name", "code", "score", "description", "active"]
    list_filter = ["active"]
    search_fields = ["name", "code", "description"]
    ordering = ["score"]


@admin.register(SparePart)
class SparePartAdmin(admin.ModelAdmin):
    """Admin for SparePart model."""

    list_display = [
        "part_number",
        "short_description",
        "manufacturer",
        "unit",
        "criticality_level",
        "lead_time_days",
        "unit_price",
        "active",
        "obsolete",
    ]
    list_filter = [
        "active",
        "obsolete",
        "discontinued",
        "repairable",
        "criticality_level",
        "discipline",
        "currency",
    ]
    search_fields = [
        "part_number",
        "description",
        "short_description",
        "manufacturer",
        "manufacturer_part_number",
    ]
    readonly_fields = ["created_at", "updated_at"]
    fieldsets = (
        (
            "Identification",
            {
                "fields": (
                    "part_number",
                    "description",
                    "short_description",
                    "manufacturer",
                    "oem",
                    "manufacturer_part_number",
                    "material",
                    "specification",
                    "model",
                    "unit",
                )
            },
        ),
        (
            "Relationships",
            {
                "fields": (
                    "discipline",
                    "component",
                )
            },
        ),
        (
            "Stock Requirements",
            {
                "fields": (
                    "required_quantity",
                    "minimum_stock",
                    "maximum_stock",
                    "safety_stock",
                    "reorder_point",
                )
            },
        ),
        (
            "Procurement",
            {
                "fields": (
                    "lead_time_days",
                    "preferred_supplier",
                    "unit_price",
                    "currency",
                )
            },
        ),
        (
            "Criticality & Risk",
            {
                "fields": (
                    "criticality_level",
                    "shutdown_impact",
                    "safety_impact",
                    "production_impact",
                )
            },
        ),
        (
            "Repair & Replacement",
            {
                "fields": (
                    "repairable",
                    "replacement_strategy",
                )
            },
        ),
        (
            "Status",
            {
                "fields": (
                    "active",
                    "obsolete",
                    "discontinued",
                )
            },
        ),
        (
            "Audit",
            {
                "fields": ("created_at", "updated_at"),
                "classes": ("collapse",),
            },
        ),
    )


@admin.register(SparePartAlternative)
class SparePartAlternativeAdmin(admin.ModelAdmin):
    """Admin for SparePartAlternative model."""

    list_display = [
        "original_part",
        "alternative_part",
        "approved",
        "approval_date",
    ]
    list_filter = ["approved"]
    search_fields = [
        "original_part__part_number",
        "alternative_part__part_number",
    ]
    raw_id_fields = ["original_part", "alternative_part", "approved_by"]
