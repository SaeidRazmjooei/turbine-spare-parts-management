"""Factory classes for documents app test data."""
import factory

from apps.documents.models import Document


class DocumentFactory(factory.django.DjangoModelFactory):
    """Factory for creating test documents."""

    class Meta:
        """Meta options."""

        model = Document

    title = factory.Faker("sentence")
    description = factory.Faker("paragraph")
    document_type = "drawing"
