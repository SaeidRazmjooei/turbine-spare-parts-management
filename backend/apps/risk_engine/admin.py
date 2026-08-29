"""Django admin configuration for the risk_engine app.

RiskAssessment is read-only in admin.
CriticalityWeightConfig is fully editable.
"""
from django.contrib import admin

from apps.risk_engine.models import CriticalityWeightConfig, RiskAssessment


@admin.register(CriticalityWeightConfig)
class CriticalityWeightConfigAdmin(admin.ModelAdmin):
    """Admin for CriticalityWeightConfig."""

    list_display = [
        "name",
        "shutdown_weight",
        "safety_weight",
        "production_weight",
        "redundancy_weight",
        "lead_time_weight",
        "critical_threshold",
        "high_threshold",
        "medium_threshold",
        "active",
    ]
    list_filter = ["active"]
    search_fields = ["name", "description"]
    readonly_fields = ["created_at", "updated_at"]


@admin.register(RiskAssessment)
class RiskAssessmentAdmin(admin.ModelAdmin):
    """Admin for RiskAssessment — read-only (no add/change/delete)."""

    list_display = [
        "target_type",
        "risk_type",
        "risk_level",
        "score",
        "assessed_at",
        "assessed_by",
    ]
    list_filter = ["target_type", "risk_type", "risk_level"]
    search_fields = [
        "equipment__equipment_tag",
        "spare_part__part_number",
    ]
    readonly_fields = [
        "target_type",
        "equipment",
        "spare_part",
        "risk_type",
        "risk_level",
        "score",
        "factors",
        "config_used",
        "assessed_at",
        "assessed_by",
    ]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
