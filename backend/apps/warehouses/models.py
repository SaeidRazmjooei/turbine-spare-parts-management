"""Models for the warehouses app.

Implements warehouse hierarchy:
Warehouse → WarehouseLocation (zone/rack/shelf/bin)
"""
from django.db import models

from apps.core.models import BaseModel, BaseModelUUID


class Warehouse(BaseModelUUID):
    """Warehouse facility.

    Supports multiple warehouses with locations tracked per warehouse.
    """

    name = models.CharField(max_length=200, unique=True)
    code = models.CharField(max_length=20, unique=True, db_index=True)
    description = models.TextField(blank=True, default="")
    address = models.TextField(blank=True, default="")
    city = models.CharField(max_length=100, blank=True, default="")
    country = models.CharField(max_length=100, blank=True, default="")
    manager_name = models.CharField(max_length=200, blank=True, default="")
    phone = models.CharField(max_length=20, blank=True, default="")
    email = models.EmailField(blank=True, default="")
    active = models.BooleanField(default=True)

    class Meta:
        """Meta options."""

        verbose_name = "Warehouse"
        verbose_name_plural = "Warehouses"
        ordering = ["name"]

    def __str__(self) -> str:
        """Return string representation."""
        return f"{self.code} - {self.name}"


class WarehouseLocation(BaseModelUUID):
    """Location within a warehouse.

    Hierarchy: Warehouse → Zone → Rack → Shelf → Bin
    """

    warehouse = models.ForeignKey(
        Warehouse,
        on_delete=models.CASCADE,
        related_name="locations",
    )
    zone = models.CharField(
        max_length=50,
        blank=True,
        default="",
        help_text="Zone identifier (e.g., A, B, Mechanical)",
    )
    rack = models.CharField(
        max_length=50,
        blank=True,
        default="",
        help_text="Rack identifier (e.g., Rack A, Rack 01)",
    )
    shelf = models.CharField(
        max_length=50,
        blank=True,
        default="",
        help_text="Shelf identifier (e.g., 01, 02, Top)",
    )
    bin = models.CharField(
        max_length=50,
        blank=True,
        default="",
        help_text="Bin identifier (e.g., 12, A1)",
    )
    description = models.TextField(blank=True, default="")
    capacity = models.PositiveIntegerField(
        default=0,
        help_text="Maximum capacity (0 = unlimited)",
    )
    active = models.BooleanField(default=True)

    class Meta:
        """Meta options."""

        verbose_name = "Warehouse Location"
        verbose_name_plural = "Warehouse Locations"
        ordering = ["warehouse", "zone", "rack", "shelf", "bin"]
        unique_together = ["warehouse", "zone", "rack", "shelf", "bin"]

    def __str__(self) -> str:
        """Return string representation."""
        parts = [self.warehouse.code]
        if self.zone:
            parts.append(self.zone)
        if self.rack:
            parts.append(self.rack)
        if self.shelf:
            parts.append(self.shelf)
        if self.bin:
            parts.append(self.bin)
        return " > ".join(parts)

    @property
    def full_path(self) -> str:
        """Return full location path."""
        return str(self)
