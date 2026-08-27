"""Admin configuration for the warehouses app."""
from django.contrib import admin

from apps.warehouses.models import Warehouse, WarehouseLocation


class WarehouseLocationInline(admin.TabularInline):
    """Inline for warehouse locations."""

    model = WarehouseLocation
    extra = 0
    fields = ["zone", "rack", "shelf", "bin", "capacity", "active"]


@admin.register(Warehouse)
class WarehouseAdmin(admin.ModelAdmin):
    """Admin for Warehouse model."""

    list_display = [
        "code",
        "name",
        "city",
        "country",
        "manager_name",
        "active",
    ]
    list_filter = ["active", "country"]
    search_fields = ["name", "code", "city", "manager_name"]
    inlines = [WarehouseLocationInline]


@admin.register(WarehouseLocation)
class WarehouseLocationAdmin(admin.ModelAdmin):
    """Admin for WarehouseLocation model."""

    list_display = [
        "warehouse",
        "zone",
        "rack",
        "shelf",
        "bin",
        "capacity",
        "active",
    ]
    list_filter = ["active", "warehouse"]
    raw_id_fields = ["warehouse"]
