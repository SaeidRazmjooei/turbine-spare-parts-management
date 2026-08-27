"""Models for the suppliers app.

A supplier may provide multiple spare parts.
A spare part may have multiple suppliers.
"""
from django.db import models
from django.core.validators import MinValueValidator

from apps.core.models import BaseModel, BaseModelUUID


class Supplier(BaseModelUUID):
    """Supplier directory entry."""

    name = models.CharField(max_length=200)
    code = models.CharField(max_length=20, unique=True, db_index=True)
    contact_person = models.CharField(max_length=200, blank=True, default="")
    email = models.EmailField(blank=True, default="")
    phone = models.CharField(max_length=20, blank=True, default="")
    address = models.TextField(blank=True, default="")
    city = models.CharField(max_length=100, blank=True, default="")
    country = models.CharField(max_length=100, blank=True, default="")
    website = models.URLField(blank=True, default="")
    rating = models.PositiveIntegerField(
        default=3,
        choices=[(i, str(i)) for i in range(1, 6)],
        help_text="Supplier rating (1-5)",
    )
    lead_time_days = models.PositiveIntegerField(
        default=14,
        help_text="Average lead time in days",
    )
    payment_terms = models.CharField(max_length=100, blank=True, default="")
    notes = models.TextField(blank=True, default="")
    active = models.BooleanField(default=True)

    class Meta:
        """Meta options."""

        verbose_name = "Supplier"
        verbose_name_plural = "Suppliers"
        ordering = ["name"]

    def __str__(self) -> str:
        """Return string representation."""
        return f"{self.code} - {self.name}"


class SupplierPart(BaseModelUUID):
    """Link between supplier and spare part with supplier-specific data."""

    supplier = models.ForeignKey(
        Supplier,
        on_delete=models.CASCADE,
        related_name="parts",
    )
    spare_part = models.ForeignKey(
        "spare_parts.SparePart",
        on_delete=models.CASCADE,
        related_name="suppliers",
    )
    supplier_part_number = models.CharField(
        max_length=100,
        blank=True,
        default="",
        help_text="Supplier's own part number",
    )
    lead_time_days = models.PositiveIntegerField(
        default=14,
        help_text="Lead time from this supplier in days",
    )
    unit_price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)],
    )
    currency = models.CharField(max_length=3, default="USD")
    minimum_order_quantity = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1)],
    )
    preferred = models.BooleanField(
        default=False,
        help_text="Whether this is the preferred supplier for this part",
    )
    active = models.BooleanField(default=True)

    class Meta:
        """Meta options."""

        verbose_name = "Supplier Part"
        verbose_name_plural = "Supplier Parts"
        unique_together = ["supplier", "spare_part"]
        indexes = [
            models.Index(fields=["supplier"], name="idx_supplier_part_supplier"),
            models.Index(fields=["spare_part"], name="idx_supplier_part_spare"),
        ]

    def __str__(self) -> str:
        """Return string representation."""
        return (
            f"{self.supplier.code} - {self.spare_part.part_number}"
        )
