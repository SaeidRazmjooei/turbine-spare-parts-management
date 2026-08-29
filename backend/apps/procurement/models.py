"""Models for the procurement app.

Procurement requests trace the reason for procurement:
turbine → equipment → spare part → shortage → request.

Status workflow:
    DRAFT → PENDING_APPROVAL → APPROVED → ORDERED → PARTIALLY_RECEIVED → COMPLETED
                                         → REJECTED
                                         → CANCELLED
"""
from django.db import models
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator

from apps.core.enums import ProcurementPriority, ProcurementStatus
from apps.core.models import BaseModel, BaseModelUUID


# Valid status transitions
VALID_TRANSITIONS: dict[str, list[str]] = {
    ProcurementStatus.DRAFT: [
        ProcurementStatus.PENDING_APPROVAL,
        ProcurementStatus.CANCELLED,
    ],
    ProcurementStatus.PENDING_APPROVAL: [
        ProcurementStatus.APPROVED,
        ProcurementStatus.REJECTED,
        ProcurementStatus.CANCELLED,
    ],
    ProcurementStatus.APPROVED: [
        ProcurementStatus.ORDERED,
        ProcurementStatus.CANCELLED,
    ],
    ProcurementStatus.REJECTED: [
        ProcurementStatus.DRAFT,  # Can resubmit as draft
        ProcurementStatus.CANCELLED,
    ],
    ProcurementStatus.ORDERED: [
        ProcurementStatus.PARTIALLY_RECEIVED,
        ProcurementStatus.COMPLETED,
        ProcurementStatus.CANCELLED,
    ],
    ProcurementStatus.PARTIALLY_RECEIVED: [
        ProcurementStatus.COMPLETED,
        ProcurementStatus.CANCELLED,
    ],
    ProcurementStatus.COMPLETED: [],  # Terminal state
    ProcurementStatus.CANCELLED: [
        ProcurementStatus.DRAFT,  # Can reopen as draft
    ],
}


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
        choices=ProcurementPriority.choices,
        default=ProcurementPriority.MEDIUM,
        help_text="Procurement priority (1 = very high, 5 = very low)",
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
            models.Index(fields=["priority"], name="idx_procurement_priority"),
            models.Index(
                fields=["status", "priority"],
                name="idx_proc_stat_prio",
            ),
        ]

    def __str__(self) -> str:
        """Return string representation."""
        return f"{self.request_number} - {self.title}"

    def clean(self) -> None:
        """Validate status transition."""
        if self.pk:
            try:
                old = ProcurementRequest.objects.get(pk=self.pk)
                allowed = VALID_TRANSITIONS.get(old.status, [])
                if self.status != old.status and self.status not in allowed:
                    raise ValidationError(
                        f"Cannot transition from '{old.status}' to '{self.status}'. "
                        f"Allowed transitions: {allowed}"
                    )
            except ProcurementRequest.DoesNotExist:
                pass

    def save(self, *args, **kwargs) -> None:
        """Run full_clean before save."""
        self.full_clean()
        super().save(*args, **kwargs)

    @property
    def total_shortage(self) -> int:
        """Total shortage across all items."""
        return sum(item.shortage for item in self.items.all())

    @property
    def total_quantity_required(self) -> int:
        """Total quantity required across all items."""
        return sum(item.quantity_required for item in self.items.all())

    @property
    def total_quantity_on_hand(self) -> int:
        """Total quantity on hand across all items."""
        return sum(item.quantity_on_hand for item in self.items.all())

    @property
    def item_count(self) -> int:
        """Number of items in this request."""
        return self.items.count()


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
    quantity_requested = models.PositiveIntegerField(
        default=0,
        help_text="Quantity to actually order (may differ from shortage)",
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
        help_text="quantity_requested × unit_price",
    )
    supplier = models.ForeignKey(
        "suppliers.Supplier",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="procurement_items",
    )
    lead_time_days = models.PositiveIntegerField(
        default=0,
        help_text="Estimated lead time in days for this item",
    )
    currency = models.CharField(max_length=3, default="USD")
    priority = models.IntegerField(
        choices=ProcurementPriority.choices,
        default=ProcurementPriority.MEDIUM,
        help_text="Item-level priority override",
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

    def clean(self) -> None:
        """Validate item constraints."""
        from django.core.exceptions import ValidationError as VE

        if self.quantity_requested > 0 and self.quantity_requested < self.shortage:
            raise VE(
                f"Requested quantity ({self.quantity_requested}) "
                f"is less than shortage ({self.shortage})."
            )
