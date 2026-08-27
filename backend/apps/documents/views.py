"""Views for the documents app."""
from rest_framework import viewsets

from apps.documents.models import Document
from apps.documents.serializers import DocumentSerializer


class DocumentViewSet(viewsets.ModelViewSet):
    """ViewSet for managing documents."""

    queryset = Document.objects.select_related("uploaded_by").all()
    serializer_class = DocumentSerializer
    search_fields = ["title", "description"]
    filterset_fields = ["document_type", "content_type", "object_id"]
    ordering_fields = ["title", "created_at"]
