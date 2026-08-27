"""Tests for the suppliers app."""
import pytest

from apps.spare_parts.factories import SparePartFactory
from apps.suppliers.factories import SupplierFactory, SupplierPartFactory
from apps.suppliers.models import Supplier, SupplierPart


@pytest.mark.django_db
class TestSupplier:
    """Tests for Supplier model."""

    def test_create_supplier(self):
        """Test basic supplier creation."""
        supplier = SupplierFactory()
        assert supplier.pk is not None
        assert supplier.name
        assert supplier.code

    def test_supplier_str(self):
        """Test string representation."""
        supplier = SupplierFactory(code="SUP-001", name="SKF Inc")
        assert "SUP-001" in str(supplier)
        assert "SKF Inc" in str(supplier)

    def test_supplier_rating(self):
        """Test supplier rating."""
        supplier = SupplierFactory(rating=5)
        assert supplier.rating == 5

    def test_supplier_unique_code(self):
        """Test code uniqueness."""
        SupplierFactory(code="SUP-001")
        with pytest.raises(Exception):
            Supplier.objects.create(code="SUP-001", name="Duplicate")


@pytest.mark.django_db
class TestSupplierPart:
    """Tests for SupplierPart model."""

    def test_create_supplier_part(self):
        """Test basic supplier part creation."""
        sp = SupplierPartFactory()
        assert sp.pk is not None

    def test_supplier_part_relationships(self):
        """Test supplier and spare part relationships."""
        supplier = SupplierFactory()
        part = SparePartFactory()
        sp = SupplierPartFactory(
            supplier=supplier,
            spare_part=part,
            unit_price=1500.00,
            preferred=True,
        )
        assert sp.supplier == supplier
        assert sp.spare_part == part
        assert sp.unit_price == 1500.00
        assert sp.preferred is True

    def test_supplier_parts_count(self):
        """Test counting parts per supplier."""
        supplier = SupplierFactory()
        for _ in range(3):
            SupplierPartFactory(supplier=supplier)
        assert supplier.parts.count() == 3

    def test_supplier_part_str(self):
        """Test string representation."""
        supplier = SupplierFactory(code="SUP-001")
        part = SparePartFactory(part_number="BRG-001")
        sp = SupplierPartFactory(
            supplier=supplier, spare_part=part
        )
        assert "SUP-001" in str(sp)
        assert "BRG-001" in str(sp)
