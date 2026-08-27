"""Repair Kits app configuration."""
from django.apps import AppConfig


class RepairKitsConfig(AppConfig):
    """Configuration for the repair_kits app."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.repair_kits"
    verbose_name = "Repair Kits"
