"""Models for the turbines app.

Implements the turbine asset hierarchy:
Turbine → TurbineSystem → Equipment → Component → SparePart
"""
from django.db import models

from apps.core.enums import (
    Criticality,
    ShutdownImpact,
    TurbineStatus,
    TurbineType,
)
from apps.core.models import BaseModel, BaseModelUUID


class Discipline(BaseModelUUID):
    """Engineering discipline (Mechanical, Electrical, I&C, etc.).

    These are configurable lookup entities, not hard-coded values.
    """

    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=20, unique=True)
    description = models.TextField(blank=True, default="")
    active = models.BooleanField(default=True)

    class Meta:
        """Meta options."""

        verbose_name = "Discipline"
        verbose_name_plural = "Disciplines"
        ordering = ["name"]

    def __str__(self) -> str:
        """Return string representation."""
        return f"{self.code} - {self.name}"


class Turbine(BaseModelUUID):
    """Core turbine asset.

    The top-level entity in the asset hierarchy.
    """

    tag_number = models.CharField(
        max_length=50,
        unique=True,
        db_index=True,
        help_text="Unique turbine tag identifier (e.g., GT-101)",
    )
    name = models.CharField(max_length=200)
    manufacturer = models.CharField(max_length=200, blank=True, default="")
    model = models.CharField(max_length=100, blank=True, default="")
    serial_number = models.CharField(
        max_length=100,
        unique=True,
        db_index=True,
    )
    turbine_type = models.CharField(
        max_length=20,
        choices=TurbineType.choices,
        default=TurbineType.GAS,
    )
    rated_power = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Rated power in MW",
    )
    rated_speed = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Rated speed in RPM",
    )
    installation_location = models.CharField(max_length=300, blank=True, default="")
    commissioning_date = models.DateField(null=True, blank=True)
    operating_hours = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        help_text="Total operating hours",
    )
    operating_cycles = models.PositiveIntegerField(
        default=0,
        help_text="Total operating cycles",
    )
    description = models.TextField(blank=True, default="")
    status = models.CharField(
        max_length=20,
        choices=TurbineStatus.choices,
        default=TurbineStatus.ACTIVE,
        db_index=True,
    )

    class Meta:
        """Meta options."""

        verbose_name = "Turbine"
        verbose_name_plural = "Turbines"
        ordering = ["tag_number"]
        indexes = [
            models.Index(fields=["serial_number"], name="idx_turbine_serial"),
            models.Index(fields=["status"], name="idx_turbine_status"),
            models.Index(fields=["turbine_type"], name="idx_turbine_type"),
        ]

    def __str__(self) -> str:
        """Return string representation."""
        return f"{self.tag_number} - {self.name}"


class TurbineSystem(BaseModel):
    """System within a turbine (e.g., Compressor, Lube Oil System).

    A turbine can have many systems, each belonging to a discipline.
    """

    turbine = models.ForeignKey(
        Turbine,
        on_delete=models.CASCADE,
        related_name="systems",
    )
    discipline = models.ForeignKey(
        Discipline,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="turbine_systems",
    )
    name = models.CharField(max_length=200)
    tag_number = models.CharField(max_length=50, blank=True, default="", db_index=True)
    description = models.TextField(blank=True, default="")
    criticality = models.IntegerField(
        choices=Criticality.choices,
        default=Criticality.MEDIUM,
    )
    active = models.BooleanField(default=True)

    class Meta:
        """Meta options."""

        verbose_name = "Turbine System"
        verbose_name_plural = "Turbine Systems"
        ordering = ["name"]
        unique_together = ["turbine", "tag_number"]
        indexes = [
            models.Index(fields=["turbine", "name"], name="idx_system_turbine_name"),
            models.Index(fields=["criticality"], name="idx_system_criticality"),
        ]

    def __str__(self) -> str:
        """Return string representation."""
        return f"{self.turbine.tag_number} - {self.name}"
