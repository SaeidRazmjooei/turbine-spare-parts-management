"""Models for the spare_parts app.

The SparePart model is the central entity connecting to equipment, components,
and warehouse inventory.
"""
from django.db import models
from django.core.validators import MinValueValidator

from apps.core.enums import Criticality, ReplacementStrategy, ShutdownImpact
from apps.core.models import BaseModel, BaseModelUUID


class CriticalityLevel(BaseModelUUID):
    """Configurable criticality levels for parts and equipment.

    Not hard-coded — administrators can add/modify levels.
    """

    name = models.CharField(max_length=50, unique=True)
    code = models.CharField(max_length=20, unique=True)
    score = models.PositiveIntegerField(
        unique=True,
        help_text="Numeric score (1 = most critical)",
    )
    description = models.TextField(blank=True, default="")
    active = models.BooleanField(default=True)

    class Meta:
        """Meta options."""

        verbose_name = "Criticality Level"
        verbose_name_plural = "Criticality Levels"
        ordering = ["score"]

    def __str__(self) -> str:
        """Return string representation."""
        return f"{self.code} - {self.name}"


class SparePart(BaseModelUUID):
    """Central spare part entity.

    Traceable to component → equipment → system → turbine.
    """

    # Identification
    part_number = models.CharField(
        max_length=100,
        db_index=True,
        help_text="Unique part number (e.g., BRG-001)",
    )
    description = models.TextField(blank=True, default="")
    short_description = models.CharField(max_length=200, blank=True, default="")
    manufacturer = models.CharField(max_length=200, blank=True, default="")
    oem = models.CharField(
        max_length=200,
        blank=True,
        default="",
        verbose_name="OEM",
        help_text="Original Equipment Manufacturer",
    )
    manufacturer_part_number = models.CharField(
        max_length=100,
        blank=True,
        default="",
        db_index=True,
    )
    material = models.CharField(max_length=100, blank=True, default="")
    specification = models.TextField(blank=True, default="")
    model = models.CharField(max_length=100, blank=True, default="")
    unit = models.CharField(
        max_length=20,
        default="ea",
        help_text="Unit of measure (ea, kg, m, l, etc.)",
    )

    # Relationships — most normalized: link through component
    discipline = models.ForeignKey(
        "turbines.Discipline",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="spare_parts",
    )
    component = models.ForeignKey(
        "equipment.EquipmentComponent",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="spare_parts",
        help_text="Component this part belongs to",
    )

    # Stock requirements
    required_quantity = models.PositiveIntegerField(default=0)
    minimum_stock = models.PositiveIntegerField(default=0)
    maximum_stock = models.PositiveIntegerField(default=0)
    safety_stock = models.PositiveIntegerField(default=0)
    reorder_point = models.PositiveIntegerField(default=0)

    # Procurement
    lead_time_days = models.PositiveIntegerField(
        default=0,
        help_text="Supplier lead time in days",
    )
    preferred_supplier = models.ForeignKey(
        "suppliers.Supplier",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="preferred_parts",
    )
    unit_price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)],
    )
    currency = models.CharField(max_length=3, default="USD")

    # Criticality
    criticality_level = models.ForeignKey(
        CriticalityLevel,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="spare_parts",
    )
    shutdown_impact = models.CharField(
        max_length=30,
        choices=ShutdownImpact.choices,
        default=ShutdownImpact.NO_IMMEDIATE_IMPACT,
    )
    safety_impact = models.BooleanField(
        default=False,
        help_text="Whether failure has safety implications",
    )
    production_impact = models.BooleanField(
        default=False,
        help_text="Whether failure impacts production",
    )

    # Repair
    repairable = models.BooleanField(default=False)
    replacement_strategy = models.CharField(
        max_length=20,
        choices=ReplacementStrategy.choices,
        default=ReplacementStrategy.DIRECT,
    )

    # Status
    active = models.BooleanField(default=True, db_index=True)
    obsolete = models.BooleanField(default=False)
    discontinued = models.BooleanField(default=False)

    class Meta:
        """Meta options."""

        verbose_name = "Spare Part"
        verbose_name_plural = "Spare Parts"
        ordering = ["part_number"]
        indexes = [
            models.Index(fields=["part_number"], name="idx_spare_part_number"),
            models.Index(
                fields=["manufacturer_part_number"],
                name="idx_spare_mfr_part_num",
            ),
            models.Index(fields=["active"], name="idx_spare_active"),
        ]

    def __str__(self) -> str:
        """Return string representation."""
        return f"{self.part_number} - {self.short_description or self.description[:50]}"


class SparePartAlternative(BaseModelUUID):
    """Alternative compatible spare parts.

    Supports: original_part → alternative_part with approval workflow.
    """

    original_part = models.ForeignKey(
        SparePart,
        on_delete=models.CASCADE,
        related_name="alternatives_as_original",
    )
    alternative_part = models.ForeignKey(
        SparePart,
        on_delete=models.CASCADE,
        related_name="alternatives_as_alternative",
    )
    compatibility_notes = models.TextField(blank=True, default="")
    approved = models.BooleanField(default=False)
    approval_date = models.DateField(null=True, blank=True)
    approved_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="approved_alternatives",
    )

    class Meta:
        """Meta options."""

        verbose_name = "Spare Part Alternative"
        verbose_name_plural = "Spare Part Alternatives"
        unique_together = ["original_part", "alternative_part"]
        indexes = [
            models.Index(
                fields=["original_part"],
                name="idx_alt_original_part",
            ),
        ]

    def __str__(self) -> str:
        """Return string representation."""
        return (
            f"{self.original_part.part_number} → "
            f"{self.alternative_part.part_number}"
        )

    def clean(self) -> None:
        """Validate no circular references."""
        from django.core.exceptions import ValidationError

        if self.original_part_id == self.alternative_part_id:
            raise ValidationError("A part cannot be an alternative to itself.")
