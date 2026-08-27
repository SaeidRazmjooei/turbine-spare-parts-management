"""Admin configuration for the equipment app."""
from django.contrib import admin

from apps.equipment.models import Equipment, EquipmentComponent


class EquipmentComponentInline(admin.TabularInline):
    """Inline for equipment components."""

    model = EquipmentComponent
    extra = 0
    fields = [
        "component_number",
        "name",
        "component_type",
        "criticality",
        "quantity_installed",
        "active",
    ]


@admin.register(Equipment)
class EquipmentAdmin(admin.ModelAdmin):
    """Admin for Equipment model."""

    list_display = [
        "equipment_tag",
        "name",
        "equipment_type",
        "system",
        "criticality",
        "quantity_installed",
        "active",
    ]
    list_filter = ["active", "criticality", "equipment_type", "redundancy_enabled"]
    search_fields = ["equipment_tag", "name", "serial_number"]
    raw_id_fields = ["system", "parent_equipment"]
    inlines = [EquipmentComponentInline]
    fieldsets = (
        (
            "Identification",
            {
                "fields": (
                    "system",
                    "parent_equipment",
                    "equipment_tag",
                    "name",
                    "equipment_type",
                )
            },
        ),
        (
            "Technical Details",
            {
                "fields": (
                    "manufacturer",
                    "model",
                    "serial_number",
                )
            },
        ),
        (
            "Quantities & Redundancy",
            {
                "fields": (
                    "quantity_installed",
                    "quantity_required",
                    "standby_quantity",
                    "redundancy_enabled",
                )
            },
        ),
        (
            "Risk Assessment",
            {
                "fields": (
                    "criticality",
                    "shutdown_impact",
                )
            },
        ),
        (
            "Description",
            {
                "fields": ("description",),
            },
        ),
    )


@admin.register(EquipmentComponent)
class EquipmentComponentAdmin(admin.ModelAdmin):
    """Admin for EquipmentComponent model."""

    list_display = [
        "component_number",
        "name",
        "component_type",
        "equipment",
        "criticality",
        "quantity_installed",
        "repairable",
        "active",
    ]
    list_filter = ["active", "criticality", "repairable"]
    search_fields = ["component_number", "name", "serial_number"]
    raw_id_fields = ["equipment"]
