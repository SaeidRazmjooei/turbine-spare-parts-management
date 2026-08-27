"""Admin configuration for the repair_kits app."""
from django.contrib import admin

from apps.repair_kits.models import RepairKit, RepairKitItem


class RepairKitItemInline(admin.TabularInline):
    """Inline for repair kit items."""

    model = RepairKitItem
    extra = 0
    fields = ["spare_part", "required_quantity"]


@admin.register(RepairKit)
class RepairKitAdmin(admin.ModelAdmin):
    """Admin for RepairKit model."""

    list_display = [
        "part_number",
        "name",
        "kit_type",
        "equipment",
        "active",
    ]
    list_filter = ["active", "kit_type"]
    search_fields = ["name", "part_number", "description"]
    raw_id_fields = ["equipment", "component"]
    inlines = [RepairKitItemInline]


@admin.register(RepairKitItem)
class RepairKitItemAdmin(admin.ModelAdmin):
    """Admin for RepairKitItem model."""

    list_display = [
        "repair_kit",
        "spare_part",
        "required_quantity",
    ]
    raw_id_fields = ["repair_kit", "spare_part"]
