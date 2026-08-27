"""Shared base models for all domain apps.

Provides consistent timestamp, soft delete, UUID, and audit trail behavior
that all domain models inherit from.
"""
from django.conf import settings
from django.db import models


class TimeStampedModel(models.Model):
    """Abstract model with created_at and updated_at timestamps."""

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True
        ordering = ["-created_at"]


class SoftDeleteModel(models.Model):
    """Abstract model supporting soft deletion."""

    is_deleted = models.BooleanField(default=False, db_index=True)
    deleted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        abstract = True

    def soft_delete(self) -> None:
        """Mark this record as deleted."""
        from django.utils import timezone

        self.is_deleted = True
        self.deleted_at = timezone.now()
        self.save(update_fields=["is_deleted", "deleted_at", "updated_at"])

    def restore(self) -> None:
        """Restore a soft-deleted record."""
        self.is_deleted = False
        self.deleted_at = None
        self.save(update_fields=["is_deleted", "deleted_at", "updated_at"])


class SoftDeleteManager(models.Manager):
    """Manager that excludes soft-deleted records by default."""

    def get_queryset(self) -> models.QuerySet:
        """Return only non-deleted records."""
        return super().get_queryset().filter(is_deleted=False)


class AuditableModel(TimeStampedModel):
    """Abstract model with audit trail fields."""

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="%(class)s_created",
    )
    last_modified_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="%(class)s_modified",
    )

    class Meta(TimeStampedModel.Meta):
        abstract = True


class BaseModel(AuditableModel, SoftDeleteModel):
    """Standard base model with timestamps, audit trail, and soft delete.

    Use this for most domain entities.
    """

    objects = SoftDeleteManager()

    class Meta(AuditableModel.Meta):
        abstract = True


class UUIDModel(models.Model):
    """Abstract model with UUID primary key."""

    id = models.UUIDField(primary_key=True, default=None, editable=False)

    class Meta:
        abstract = True

    def save(self, *args, **kwargs) -> None:
        """Generate UUID if not set."""
        import uuid

        if not self.id:
            self.id = uuid.uuid4()
        super().save(*args, **kwargs)


class BaseModelUUID(UUIDModel, AuditableModel, SoftDeleteModel):
    """UUID-based base model with timestamps, audit trail, and soft delete.

    Use this for entities with external-facing identifiers.
    """

    objects = SoftDeleteManager()

    class Meta(AuditableModel.Meta):
        abstract = True


class ActiveManager(models.Manager):
    """Manager that only returns active records."""

    def get_queryset(self) -> models.QuerySet:
        """Return only active records."""
        return super().get_queryset().filter(active=True)
