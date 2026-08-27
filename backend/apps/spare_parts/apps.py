"""Spare Parts app configuration."""
from django.apps import AppConfig


class SparePartsConfig(AppConfig):
    """Configuration for the spare_parts app."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.spare_parts"
    verbose_name = "Spare Parts"
