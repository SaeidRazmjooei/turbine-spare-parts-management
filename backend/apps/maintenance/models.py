"""Models for the maintenance app.

Phase 2: Stub implementation. Full models in Phase 3.
"""
from django.db import models

from apps.core.models import BaseModelUUID


class MaintenanceRecord(BaseModelUUID):
    """Maintenance record for equipment.

    Phase 3 will add full workflow and part consumption tracking.
    """

    equipment = models.ForeignKey(
        "equipment.Equipment",
        on_delete=models.CASCADE,
        related_name="maintenance_records",
        null=True,
        blank=True,
    )
    turbine = models.ForeignKey(
        "turbines.Turbine",
        on_delete=models.CASCADE,
        related_name="maintenance_records",
        null=True,
        blank=True,
    )
    maintenance_type = models.CharField(
        max_length=20,
        choices=[
            ("preventive", "Preventive"),
            ("corrective", "Corrective"),
            ("predictive", "Predictive"),
        ],
        default="preventive",
    )
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True, default="")
    scheduled_date = models.DateField(null=True, blank=True)
    completed_date = models.DateField(null=True, blank=True)
    active = models.BooleanField(default=True)

    class Meta:
        """Meta options."""

        verbose_name = "Maintenance Record"
        verbose_name_plural = "Maintenance Records"
        ordering = ["-scheduled_date"]

    def __str__(self) -> str:
        """Return string representation."""
        return f"{self.title}"
