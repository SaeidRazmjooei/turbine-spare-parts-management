"""Admin configuration for the suppliers app."""
from django.contrib import admin

from apps.suppliers.models import Supplier, SupplierPart


class SupplierPartInline(admin.TabularInline):
    """Inline for supplier parts."""

    model = SupplierPart
    extra = 0
    fields = [
        "spare_part",
        "supplier_part_number",
        "lead_time_days",
        "unit_price",
        "preferred",
        "active",
    ]


@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    """Admin for Supplier model."""

    list_display = [
        "code",
        "name",
        "contact_person",
        "city",
        "country",
        "rating",
        "lead_time_days",
        "active",
    ]
    list_filter = ["active", "country", "rating"]
    search_fields = ["name", "code", "contact_person", "email"]
    inlines = [SupplierPartInline]


@admin.register(SupplierPart)
class SupplierPartAdmin(admin.ModelAdmin):
    """Admin for SupplierPart model."""

    list_display = [
        "supplier",
        "spare_part",
        "supplier_part_number",
        "lead_time_days",
        "unit_price",
        "preferred",
        "active",
    ]
    list_filter = ["preferred", "active"]
    search_fields = ["supplier_part_number"]
    raw_id_fields = ["supplier", "spare_part"]
