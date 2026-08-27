"""Serializers for the documents app."""
from rest_framework import serializers

from apps.documents.models import Document


class DocumentSerializer(serializers.ModelSerializer):
    """Serializer for Document model."""

    class Meta:
        """Meta options."""

        model = Document
        fields = [
            "id",
            "title",
            "description",
            "file",
            "document_type",
            "uploaded_by",
            "content_type",
            "object_id",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]
