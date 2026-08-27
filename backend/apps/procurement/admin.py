"""Admin configuration for the procurement app."""
from django.contrib import admin

from apps.procurement.models import ProcurementRequest, ProcurementRequestItem


class ProcurementRequestItemInline(admin.TabularInline):
    """Inline for procurement request items."""

    model = ProcurementRequestItem
    extra = 0
    fields = [
        "spare_part",
        "quantity_required",
        "quantity_on_hand",
        "unit_price",
        "estimated_total",
        "supplier",
    ]


@admin.register(ProcurementRequest)
class ProcurementRequestAdmin(admin.ModelAdmin):
    """Admin for ProcurementRequest model."""

    list_display = [
        "request_number",
        "title",
        "status",
        "priority",
        "requested_by",
        "total_estimated_cost",
        "needed_by_date",
    ]
    list_filter = ["status", "priority", "currency"]
    search_fields = ["request_number", "title", "description"]
    raw_id_fields = ["requested_by", "approved_by", "turbine"]
    inlines = [ProcurementRequestItemInline]
    readonly_fields = ["approval_date"]


@admin.register(ProcurementRequestItem)
class ProcurementRequestItemAdmin(admin.ModelAdmin):
    """Admin for ProcurementRequestItem model."""

    list_display = [
        "procurement_request",
        "spare_part",
        "quantity_required",
        "quantity_on_hand",
        "unit_price",
        "estimated_total",
    ]
    raw_id_fields = ["procurement_request", "spare_part", "supplier"]
