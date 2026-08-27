"""Filters for the documents app."""
import django_filters

from apps.documents.models import Document


class DocumentFilter(django_filters.FilterSet):
    """Filter for Document model."""

    class Meta:
        """Meta options."""

        model = Document
        fields = ["document_type", "content_type", "object_id"]
