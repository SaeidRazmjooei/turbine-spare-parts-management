"""Admin configuration for the inventory app."""
from django.contrib import admin

from apps.inventory.models import Inventory, InventoryTransaction


@admin.register(Inventory)
class InventoryAdmin(admin.ModelAdmin):
    """Admin for Inventory model."""

    list_display = [
        "spare_part",
        "warehouse",
        "location",
        "quantity_on_hand",
        "reserved_quantity",
        "damaged_quantity",
        "quarantine_quantity",
        "available_quantity",
        "last_count_date",
    ]
    list_filter = ["warehouse"]
    search_fields = [
        "spare_part__part_number",
        "spare_part__short_description",
    ]
    raw_id_fields = ["spare_part", "warehouse", "location"]
    readonly_fields = ["available_quantity"]


@admin.register(InventoryTransaction)
class InventoryTransactionAdmin(admin.ModelAdmin):
    """Admin for InventoryTransaction model."""

    list_display = [
        "inventory",
        "transaction_type",
        "quantity",
        "reference_number",
        "created_by",
        "created_at",
    ]
    list_filter = ["transaction_type", "created_at"]
    search_fields = [
        "reference_number",
        "notes",
        "inventory__spare_part__part_number",
    ]
    raw_id_fields = ["inventory", "created_by"]
    readonly_fields = ["created_at"]
