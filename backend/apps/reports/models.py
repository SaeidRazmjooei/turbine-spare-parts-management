"""Models for the reports app.

Tracks Excel import history for audit and data quality purposes.
"""
from django.conf import settings
from django.db import models

from apps.core.models import BaseModel


class ImportHistory(BaseModel):
    """Records every Excel import attempt with validation results."""

    IMPORT_TYPES = [
        ("spare_parts", "Spare Parts"),
        ("inventory", "Inventory"),
        ("suppliers", "Suppliers"),
    ]

    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("validating", "Validating"),
        ("validated", "Validated"),
        ("importing", "Importing"),
        ("completed", "Completed"),
        ("failed", "Failed"),
        ("partial", "Partially Imported"),
    ]

    filename = models.CharField(max_length=255)
    import_type = models.CharField(max_length=50, choices=IMPORT_TYPES)
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default="pending")
    total_rows = models.PositiveIntegerField(default=0)
    valid_rows = models.PositiveIntegerField(default=0)
    invalid_rows = models.PositiveIntegerField(default=0)
    imported_rows = models.PositiveIntegerField(default=0)
    skipped_rows = models.PositiveIntegerField(default=0)
    error_log = models.JSONField(default=list, blank=True)
    validation_errors = models.JSONField(default=list, blank=True)
    imported_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="imports",
    )
    allow_partial = models.BooleanField(
        default=False,
        help_text="If True, import valid rows even when some rows have errors",
    )

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Import History"
        verbose_name_plural = "Import History"

    def __str__(self):
        return f"{self.filename} ({self.get_status_display()}) — {self.imported_rows}/{self.total_rows} rows"
