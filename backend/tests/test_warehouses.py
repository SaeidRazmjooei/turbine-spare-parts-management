"""Tests for the warehouses app."""
import pytest

from apps.warehouses.factories import WarehouseFactory, WarehouseLocationFactory
from apps.warehouses.models import Warehouse, WarehouseLocation


@pytest.mark.django_db
class TestWarehouse:
    """Tests for Warehouse model."""

    def test_create_warehouse(self):
        """Test basic warehouse creation."""
        warehouse = WarehouseFactory()
        assert warehouse.pk is not None
        assert warehouse.name
        assert warehouse.code

    def test_warehouse_str(self):
        """Test string representation."""
        warehouse = WarehouseFactory(code="WH-001", name="Central Warehouse")
        assert "WH-001" in str(warehouse)
        assert "Central Warehouse" in str(warehouse)

    def test_warehouse_unique_code(self):
        """Test code uniqueness."""
        WarehouseFactory(code="WH-001")
        with pytest.raises(Exception):
            Warehouse.objects.create(code="WH-001", name="Duplicate")

    def test_warehouse_locations(self):
        """Test locations relationship."""
        warehouse = WarehouseFactory()
        WarehouseLocationFactory(warehouse=warehouse, zone="A")
        WarehouseLocationFactory(warehouse=warehouse, zone="B")
        assert warehouse.locations.count() == 2


@pytest.mark.django_db
class TestWarehouseLocation:
    """Tests for WarehouseLocation model."""

    def test_create_location(self):
        """Test basic location creation."""
        location = WarehouseLocationFactory()
        assert location.pk is not None

    def test_location_str(self):
        """Test string representation."""
        warehouse = WarehouseFactory(code="WH-001")
        location = WarehouseLocationFactory(
            warehouse=warehouse,
            zone="A",
            rack="Rack 01",
            shelf="03",
            bin="12",
        )
        path = str(location)
        assert "WH-001" in path
        assert "A" in path
        assert "Rack 01" in path

    def test_location_full_path(self):
        """Test full_path property."""
        warehouse = WarehouseFactory(code="WH-001")
        location = WarehouseLocationFactory(
            warehouse=warehouse,
            zone="Mechanical",
            rack="Rack A",
            shelf="03",
            bin="12",
        )
        assert location.full_path == str(location)

    def test_location_unique_per_warehouse(self):
        """Test unique constraint on warehouse + zone + rack + shelf + bin."""
        warehouse = WarehouseFactory()
        WarehouseLocationFactory(
            warehouse=warehouse,
            zone="A",
            rack="Rack 01",
            shelf="01",
            bin="01",
        )
        with pytest.raises(Exception):
            WarehouseLocationFactory(
                warehouse=warehouse,
                zone="A",
                rack="Rack 01",
                shelf="01",
                bin="01",
            )
