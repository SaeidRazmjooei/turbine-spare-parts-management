"""Models for the documents app.

Phase 2: Stub implementation. Full models in Phase 3.
"""
from django.db import models

from apps.core.models import BaseModelUUID


class Document(BaseModelUUID):
    """Document attached to any entity via generic relations."""

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True, default="")
    file = models.FileField(upload_to="documents/%Y/%m/")
    document_type = models.CharField(
        max_length=20,
        choices=[
            ("drawing", "Drawing"),
            ("manual", "Manual"),
            ("specification", "Specification"),
            ("certificate", "Certificate"),
            ("photo", "Photo"),
            ("report", "Report"),
        ],
        default="drawing",
    )
    uploaded_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="documents",
    )
    # Generic relation fields for attaching to any model
    content_type = models.ForeignKey(
        "contenttypes.ContentType",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
    )
    object_id = models.PositiveIntegerField(null=True, blank=True)

    class Meta:
        """Meta options."""

        verbose_name = "Document"
        verbose_name_plural = "Documents"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        """Return string representation."""
        return self.title
