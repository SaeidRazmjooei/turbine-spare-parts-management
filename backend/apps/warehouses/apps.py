"""Warehouses app configuration."""
from django.apps import AppConfig


class WarehousesConfig(AppConfig):
    """Configuration for the warehouses app."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.warehouses"
    verbose_name = "Warehouses"
