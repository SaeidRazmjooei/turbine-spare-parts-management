"""Admin configuration for the documents app."""
from django.contrib import admin

from apps.documents.models import Document


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    """Admin for Document model."""

    list_display = ["title", "document_type", "uploaded_by", "created_at"]
    list_filter = ["document_type"]
    search_fields = ["title", "description"]
    raw_id_fields = ["uploaded_by"]
