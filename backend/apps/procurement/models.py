"""Models for the procurement app.

Procurement requests trace the reason for procurement:
turbine → equipment → spare part → shortage → request.
"""
from django.db import models
from django.core.validators import MinValueValidator

from apps.core.enums import ProcurementStatus
from apps.core.models import BaseModel, BaseModelUUID


class ProcurementRequest(BaseModelUUID):
    """Procurement request with approval workflow."""

    request_number = models.CharField(
        max_length=50,
        unique=True,
        db_index=True,
    )
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True, default="")
    status = models.CharField(
        max_length=20,
        choices=ProcurementStatus.choices,
        default=ProcurementStatus.DRAFT,
        db_index=True,
    )
    priority = models.IntegerField(
        default=3,
        help_text="Priority level (1 = highest)",
    )
    requested_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="procurement_requests",
    )
    approved_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="approved_procurement",
    )
    approval_date = models.DateTimeField(null=True, blank=True)
    total_estimated_cost = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
    )
    currency = models.CharField(max_length=3, default="USD")
    justification = models.TextField(
        blank=True,
        default="",
        help_text="Business justification for this procurement",
    )
    turbine = models.ForeignKey(
        "turbines.Turbine",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="procurement_requests",
    )
    needed_by_date = models.DateField(
        null=True,
        blank=True,
        help_text="Date by which the parts are needed",
    )

    class Meta:
        """Meta options."""

        verbose_name = "Procurement Request"
        verbose_name_plural = "Procurement Requests"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status"], name="idx_procurement_status"),
            models.Index(fields=["request_number"], name="idx_procurement_number"),
        ]

    def __str__(self) -> str:
        """Return string representation."""
        return f"{self.request_number} - {self.title}"


class ProcurementRequestItem(BaseModelUUID):
    """Individual line item in a procurement request."""

    procurement_request = models.ForeignKey(
        ProcurementRequest,
        on_delete=models.CASCADE,
        related_name="items",
    )
    spare_part = models.ForeignKey(
        "spare_parts.SparePart",
        on_delete=models.CASCADE,
        related_name="procurement_items",
    )
    quantity_required = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1)],
    )
    quantity_on_hand = models.PositiveIntegerField(
        default=0,
        help_text="Current stock at time of request",
    )
    unit_price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
    )
    estimated_total = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        help_text="quantity_required × unit_price",
    )
    supplier = models.ForeignKey(
        "suppliers.Supplier",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="procurement_items",
    )
    notes = models.TextField(blank=True, default="")

    class Meta:
        """Meta options."""

        verbose_name = "Procurement Request Item"
        verbose_name_plural = "Procurement Request Items"
        ordering = ["spare_part__part_number"]

    def __str__(self) -> str:
        """Return string representation."""
        return (
            f"{self.procurement_request.request_number} - "
            f"{self.spare_part.part_number} × {self.quantity_required}"
        )

    @property
    def shortage(self) -> int:
        """Calculate shortage quantity."""
        return max(0, self.quantity_required - self.quantity_on_hand)
