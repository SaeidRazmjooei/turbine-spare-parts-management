"""Models for the inventory app.

Every inventory modification must create a transaction.
Never silently modify inventory quantities.
"""
from django.db import models
from django.core.validators import MinValueValidator

from apps.core.enums import TransactionType
from apps.core.models import BaseModel, BaseModelUUID


class Inventory(BaseModelUUID):
    """Stock record connecting a spare part to a warehouse location.

    Available quantity is always calculated:
        available = quantity_on_hand - reserved_quantity - damaged_quantity - quarantine_quantity
    """

    spare_part = models.ForeignKey(
        "spare_parts.SparePart",
        on_delete=models.CASCADE,
        related_name="inventory_records",
    )
    warehouse = models.ForeignKey(
        "warehouses.Warehouse",
        on_delete=models.CASCADE,
        related_name="inventory_records",
    )
    location = models.ForeignKey(
        "warehouses.WarehouseLocation",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="inventory_records",
    )
    quantity_on_hand = models.PositiveIntegerField(
        default=0,
        validators=[MinValueValidator(0)],
        help_text="Physical quantity in stock",
    )
    reserved_quantity = models.PositiveIntegerField(
        default=0,
        validators=[MinValueValidator(0)],
        help_text="Quantity reserved for orders/maintenance",
    )
    damaged_quantity = models.PositiveIntegerField(
        default=0,
        validators=[MinValueValidator(0)],
        help_text="Quantity identified as damaged",
    )
    quarantine_quantity = models.PositiveIntegerField(
        default=0,
        validators=[MinValueValidator(0)],
        help_text="Quantity in quarantine pending inspection",
    )
    last_count_date = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Date of last physical count",
    )

    class Meta:
        """Meta options."""

        verbose_name = "Inventory"
        verbose_name_plural = "Inventory"
        ordering = ["warehouse", "spare_part"]
        unique_together = ["spare_part", "warehouse", "location"]
        indexes = [
            models.Index(
                fields=["spare_part", "warehouse"],
                name="idx_inventory_part_warehouse",
            ),
            models.Index(
                fields=["warehouse"],
                name="idx_inventory_warehouse",
            ),
        ]

    def __str__(self) -> str:
        """Return string representation."""
        loc = f" @ {self.location}" if self.location else ""
        return f"{self.spare_part.part_number} - {self.warehouse.code}{loc}"

    @property
    def available_quantity(self) -> int:
        """Calculate available quantity.

        Available = On Hand - Reserved - Damaged - Quarantine
        """
        return (
            self.quantity_on_hand
            - self.reserved_quantity
            - self.damaged_quantity
            - self.quarantine_quantity
        )

    def clean(self) -> None:
        """Validate inventory constraints."""
        from django.core.exceptions import ValidationError

        total_used = (
            self.reserved_quantity + self.damaged_quantity + self.quarantine_quantity
        )
        if total_used > self.quantity_on_hand:
            raise ValidationError(
                "Sum of reserved, damaged, and quarantine quantities "
                "cannot exceed quantity on hand."
            )


class InventoryTransaction(BaseModelUUID):
    """Immutable log of every inventory change.

    Every inventory modification MUST create a transaction.
    """

    inventory = models.ForeignKey(
        Inventory,
        on_delete=models.CASCADE,
        related_name="transactions",
    )
    transaction_type = models.CharField(
        max_length=20,
        choices=TransactionType.choices,
        db_index=True,
    )
    quantity = models.PositiveIntegerField(
        validators=[MinValueValidator(1)],
        help_text="Absolute quantity for this transaction",
    )
    reference_number = models.CharField(
        max_length=100,
        blank=True,
        default="",
        db_index=True,
        help_text="Reference to related document/order",
    )
    notes = models.TextField(blank=True, default="")
    created_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="inventory_transactions",
    )
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        """Meta options."""

        verbose_name = "Inventory Transaction"
        verbose_name_plural = "Inventory Transactions"
        ordering = ["-created_at"]
        indexes = [
            models.Index(
                fields=["transaction_type"],
                name="idx_txn_type",
            ),
            models.Index(
                fields=["created_at"],
                name="idx_txn_date",
            ),
            models.Index(
                fields=["inventory", "transaction_type"],
                name="idx_txn_inv_type",
            ),
        ]

    def __str__(self) -> str:
        """Return string representation."""
        return (
            f"{self.transaction_type} - "
            f"{self.inventory.spare_part.part_number} - "
            f"Qty: {self.quantity}"
        )
