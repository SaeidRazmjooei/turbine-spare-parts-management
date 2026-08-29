"""Models for the repair_kits app.

Repair kits group spare parts needed for a specific repair procedure.
All-or-nothing: cannot issue a kit if any item is out of stock.
"""
from django.db import models
from django.core.validators import MinValueValidator

from apps.core.enums import KitType
from apps.core.models import BaseModel, BaseModelUUID


class RepairKit(BaseModelUUID):
    """Repair kit grouping spare parts for a specific repair procedure."""

    name = models.CharField(max_length=200)
    part_number = models.CharField(
        max_length=100,
        unique=True,
        db_index=True,
    )
    description = models.TextField(blank=True, default="")
    kit_type = models.CharField(
        max_length=50,
        choices=KitType.choices,
        default=KitType.REPAIR,
        help_text="Type of kit",
    )
    equipment = models.ForeignKey(
        "equipment.Equipment",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="repair_kits",
    )
    component = models.ForeignKey(
        "equipment.EquipmentComponent",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="repair_kits",
    )
    active = models.BooleanField(default=True)

    class Meta:
        """Meta options."""

        verbose_name = "Repair Kit"
        verbose_name_plural = "Repair Kits"
        ordering = ["name"]
        indexes = [
            models.Index(fields=["kit_type"], name="idx_rk_kit_type"),
            models.Index(fields=["active"], name="idx_rk_active"),
        ]

    def __str__(self) -> str:
        """Return string representation."""
        return f"{self.part_number} - {self.name}"

    @property
    def items(self) -> models.QuerySet:
        """Return kit items."""
        return self.kit_items.all()

    @property
    def item_count(self) -> int:
        """Return number of items in kit."""
        return self.kit_items.count()

    @property
    def total_parts_required(self) -> int:
        """Return total number of parts needed for the kit."""
        return sum(
            item.required_quantity for item in self.kit_items.all()
        )


class RepairKitItem(BaseModelUUID):
    """Individual item within a repair kit."""

    repair_kit = models.ForeignKey(
        RepairKit,
        on_delete=models.CASCADE,
        related_name="kit_items",
    )
    spare_part = models.ForeignKey(
        "spare_parts.SparePart",
        on_delete=models.CASCADE,
        related_name="repair_kit_items",
    )
    required_quantity = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1)],
        help_text="Quantity of this part required in the kit",
    )

    class Meta:
        """Meta options."""

        verbose_name = "Repair Kit Item"
        verbose_name_plural = "Repair Kit Items"
        unique_together = ["repair_kit", "spare_part"]
        ordering = ["spare_part__part_number"]

    def __str__(self) -> str:
        """Return string representation."""
        return (
            f"{self.repair_kit.part_number} - "
            f"{self.spare_part.part_number} × {self.required_quantity}"
        )
