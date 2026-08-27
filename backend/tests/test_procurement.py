"""Tests for the procurement app."""
import pytest

from apps.procurement.factories import (
    ProcurementRequestFactory,
    ProcurementRequestItemFactory,
)
from apps.procurement.models import ProcurementRequest, ProcurementRequestItem


@pytest.mark.django_db
class TestProcurementRequest:
    """Tests for ProcurementRequest model."""

    def test_create_procurement_request(self):
        """Test basic procurement request creation."""
        request = ProcurementRequestFactory()
        assert request.pk is not None
        assert request.request_number
        assert request.status == "draft"

    def test_procurement_request_items(self):
        """Test items relationship."""
        request = ProcurementRequestFactory()
        ProcurementRequestItemFactory(procurement_request=request)
        ProcurementRequestItemFactory(procurement_request=request)
        assert request.items.count() == 2

    def test_procurement_request_str(self):
        """Test string representation."""
        request = ProcurementRequestFactory(
            request_number="PR-001", title="Bearing Order"
        )
        assert "PR-001" in str(request)
        assert "Bearing Order" in str(request)

    def test_procurement_status_workflow(self):
        """Test status transitions."""
        request = ProcurementRequestFactory(status="draft")
        assert request.status == "draft"
        request.status = "pending_approval"
        request.save()
        assert request.status == "pending_approval"

    def test_procurement_request_unique_number(self):
        """Test request_number uniqueness."""
        ProcurementRequestFactory(request_number="PR-001")
        with pytest.raises(Exception):
            ProcurementRequest.objects.create(
                request_number="PR-001",
                title="Duplicate",
            )


@pytest.mark.django_db
class TestProcurementRequestItem:
    """Tests for ProcurementRequestItem model."""

    def test_create_request_item(self):
        """Test basic request item creation."""
        item = ProcurementRequestItemFactory()
        assert item.pk is not None
        assert item.quantity_required > 0

    def test_shortage_calculation(self):
        """Test shortage property."""
        item = ProcurementRequestItemFactory(
            quantity_required=4,
            quantity_on_hand=1,
        )
        assert item.shortage == 3

    def test_shortage_no_shortage(self):
        """Test shortage when stock is sufficient."""
        item = ProcurementRequestItemFactory(
            quantity_required=2,
            quantity_on_hand=5,
        )
        assert item.shortage == 0

    def test_request_item_str(self):
        """Test string representation."""
        request = ProcurementRequestFactory(request_number="PR-001")
        item = ProcurementRequestItemFactory(
            procurement_request=request,
            quantity_required=4,
        )
        assert "PR-001" in str(item)
        assert "4" in str(item)
