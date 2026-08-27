"""Turbines app configuration."""
from django.apps import AppConfig


class TurbinesConfig(AppConfig):
    """Configuration for the turbines app."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.turbines"
    verbose_name = "Turbines"
