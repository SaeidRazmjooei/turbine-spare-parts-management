"""Models for the equipment app.

Implements the equipment hierarchy:
TurbineSystem → Equipment (hierarchical via parent_equipment) → EquipmentComponent
"""
from django.db import models

from apps.core.enums import Criticality, ShutdownImpact
from apps.core.models import BaseModel


class Equipment(BaseModel):
    """Equipment within a turbine system.

    Supports hierarchical structures via parent_equipment FK.
    Example: Lube Oil System → Main Oil Pump → Motor
    """

    system = models.ForeignKey(
        "turbines.TurbineSystem",
        on_delete=models.CASCADE,
        related_name="equipment",
    )
    parent_equipment = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="child_equipment",
        help_text="Parent equipment for hierarchical structures",
    )
    equipment_tag = models.CharField(
        max_length=50,
        db_index=True,
        help_text="Unique equipment tag (e.g., P-101)",
    )
    name = models.CharField(max_length=200)
    equipment_type = models.CharField(
        max_length=100,
        blank=True,
        default="",
        help_text="Type of equipment (e.g., Pump, Compressor, Valve)",
    )
    manufacturer = models.CharField(max_length=200, blank=True, default="")
    model = models.CharField(max_length=100, blank=True, default="")
    serial_number = models.CharField(
        max_length=100,
        blank=True,
        default="",
        db_index=True,
    )
    quantity_installed = models.PositiveIntegerField(
        default=1,
        help_text="Number of units installed",
    )
    quantity_required = models.PositiveIntegerField(
        default=1,
        help_text="Minimum required for operation",
    )
    standby_quantity = models.PositiveIntegerField(
        default=0,
        help_text="Number of standby units available",
    )
    redundancy_enabled = models.BooleanField(
        default=False,
        help_text="Whether redundancy is configured for this equipment",
    )
    criticality = models.IntegerField(
        choices=Criticality.choices,
        default=Criticality.MEDIUM,
        db_index=True,
    )
    shutdown_impact = models.CharField(
        max_length=30,
        choices=ShutdownImpact.choices,
        default=ShutdownImpact.NO_IMMEDIATE_IMPACT,
    )
    description = models.TextField(blank=True, default="")
    active = models.BooleanField(default=True)

    class Meta:
        """Meta options."""

        verbose_name = "Equipment"
        verbose_name_plural = "Equipment"
        ordering = ["equipment_tag"]
        indexes = [
            models.Index(
                fields=["equipment_tag"],
                name="idx_equipment_tag",
            ),
            models.Index(
                fields=["system", "equipment_tag"],
                name="idx_equipment_sys_tag",
            ),
            models.Index(
                fields=["criticality"],
                name="idx_equipment_criticality",
            ),
        ]

    def clean(self) -> None:
        """Validate equipment relationships."""
        from django.core.exceptions import ValidationError

        if self.parent_equipment_id:
            if self.parent_equipment_id == self.id:
                raise ValidationError("Equipment cannot be its own parent.")

            # Check for circular hierarchy (walk up the tree)
            visited = {self.id}
            current = self.parent_equipment
            while current is not None:
                if current.id in visited:
                    raise ValidationError(
                        "Circular hierarchy detected: equipment cannot be nested "
                        "under its own descendant."
                    )
                visited.add(current.id)
                current = current.parent_equipment

            # Parent must belong to the same system
            if (
                self.parent_equipment
                and self.parent_equipment.system_id != self.system_id
            ):
                raise ValidationError(
                    "Parent equipment must belong to the same system."
                )

        # Validate quantities
        if self.quantity_installed < self.quantity_required:
            raise ValidationError(
                "Installed quantity cannot be less than required quantity."
            )
        if self.standby_quantity > self.quantity_installed:
            raise ValidationError(
                "Standby quantity cannot exceed installed quantity."
            )

    def __str__(self) -> str:
        """Return string representation."""
        return f"{self.equipment_tag} - {self.name}"

    @property
    def total_standby_ratio(self) -> float:
        """Calculate standby ratio.

        Returns the ratio of standby to required quantity.
        Higher ratio = less operationally critical.
        """
        if self.quantity_required == 0:
            return 0.0
        return self.standby_quantity / self.quantity_required


class EquipmentComponent(BaseModel):
    """Component belonging to a piece of equipment.

    Example: Pump → Bearing, Mechanical Seal, Shaft, Coupling
    """

    equipment = models.ForeignKey(
        Equipment,
        on_delete=models.CASCADE,
        related_name="components",
    )
    component_number = models.CharField(max_length=50, db_index=True)
    name = models.CharField(max_length=200)
    component_type = models.CharField(
        max_length=100,
        blank=True,
        default="",
        help_text="Type of component (e.g., Bearing, Seal, Shaft)",
    )
    manufacturer = models.CharField(max_length=200, blank=True, default="")
    model = models.CharField(max_length=100, blank=True, default="")
    serial_number = models.CharField(max_length=100, blank=True, default="")
    quantity_installed = models.PositiveIntegerField(default=1)
    quantity_required = models.PositiveIntegerField(default=1)
    criticality = models.IntegerField(
        choices=Criticality.choices,
        default=Criticality.MEDIUM,
    )
    shutdown_impact = models.CharField(
        max_length=30,
        choices=ShutdownImpact.choices,
        default=ShutdownImpact.NO_IMMEDIATE_IMPACT,
    )
    repairable = models.BooleanField(
        default=True,
        help_text="Whether this component can be repaired",
    )
    description = models.TextField(blank=True, default="")
    active = models.BooleanField(default=True)

    class Meta:
        """Meta options."""

        verbose_name = "Equipment Component"
        verbose_name_plural = "Equipment Components"
        ordering = ["component_number"]
        indexes = [
            models.Index(
                fields=["component_number"],
                name="idx_component_number",
            ),
            models.Index(
                fields=["equipment", "component_number"],
                name="idx_component_equip_num",
            ),
        ]

    def __str__(self) -> str:
        """Return string representation."""
        return f"{self.equipment.equipment_tag} - {self.component_number} - {self.name}"
