"""Admin configuration for the turbines app."""
from django.contrib import admin

from apps.turbines.models import Discipline, Turbine, TurbineSystem


@admin.register(Discipline)
class DisciplineAdmin(admin.ModelAdmin):
    """Admin for Discipline model."""

    list_display = ["name", "code", "description", "active", "created_at"]
    list_filter = ["active"]
    search_fields = ["name", "code", "description"]


class TurbineSystemInline(admin.TabularInline):
    """Inline for turbine systems."""

    model = TurbineSystem
    extra = 0
    fields = ["name", "tag_number", "discipline", "criticality", "active"]


@admin.register(Turbine)
class TurbineAdmin(admin.ModelAdmin):
    """Admin for Turbine model."""

    list_display = [
        "tag_number",
        "name",
        "manufacturer",
        "model",
        "turbine_type",
        "status",
        "commissioning_date",
        "operating_hours",
    ]
    list_filter = ["status", "turbine_type", "manufacturer"]
    search_fields = ["tag_number", "name", "serial_number", "manufacturer"]
    readonly_fields = ["created_at", "updated_at"]
    inlines = [TurbineSystemInline]
    fieldsets = (
        (
            "Identification",
            {
                "fields": (
                    "tag_number",
                    "name",
                    "manufacturer",
                    "model",
                    "serial_number",
                    "turbine_type",
                )
            },
        ),
        (
            "Technical Specifications",
            {
                "fields": (
                    "rated_power",
                    "rated_speed",
                    "operating_hours",
                    "operating_cycles",
                )
            },
        ),
        (
            "Location & Status",
            {
                "fields": (
                    "installation_location",
                    "commissioning_date",
                    "status",
                )
            },
        ),
        (
            "Description",
            {
                "fields": ("description",),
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


@admin.register(TurbineSystem)
class TurbineSystemAdmin(admin.ModelAdmin):
    """Admin for TurbineSystem model."""

    list_display = [
        "name",
        "tag_number",
        "turbine",
        "discipline",
        "criticality",
        "active",
    ]
    list_filter = ["active", "criticality", "discipline"]
    search_fields = ["name", "tag_number", "description"]
    raw_id_fields = ["turbine", "discipline"]
