"""Tests for the inventory app."""
import pytest
from django.core.exceptions import ValidationError

from apps.inventory.factories import (
    InventoryFactory,
    InventoryTransactionFactory,
)
from apps.inventory.models import Inventory, InventoryTransaction
from apps.spare_parts.factories import SparePartFactory
from apps.warehouses.factories import WarehouseFactory, WarehouseLocationFactory


@pytest.mark.django_db
class TestInventory:
    """Tests for Inventory model."""

    def test_create_inventory(self):
        """Test basic inventory creation."""
        inventory = InventoryFactory()
        assert inventory.pk is not None
        assert inventory.quantity_on_hand >= 0

    def test_inventory_relationships(self):
        """Test spare part, warehouse, and location relationships."""
        part = SparePartFactory()
        warehouse = WarehouseFactory()
        location = WarehouseLocationFactory(warehouse=warehouse)
        inventory = InventoryFactory(
            spare_part=part,
            warehouse=warehouse,
            location=location,
        )
        assert inventory.spare_part == part
        assert inventory.warehouse == warehouse
        assert inventory.location == location

    def test_available_quantity_calculation(self):
        """Test available quantity calculation."""
        inventory = InventoryFactory(
            quantity_on_hand=10,
            reserved_quantity=2,
            damaged_quantity=1,
            quarantine_quantity=1,
        )
        # Available = 10 - 2 - 1 - 1 = 6
        assert inventory.available_quantity == 6

    def test_available_quantity_no_reserves(self):
        """Test available quantity when no reserves."""
        inventory = InventoryFactory(
            quantity_on_hand=10,
            reserved_quantity=0,
            damaged_quantity=0,
            quarantine_quantity=0,
        )
        assert inventory.available_quantity == 10

    def test_available_quantity_all_reserved(self):
        """Test available quantity when fully reserved."""
        inventory = InventoryFactory(
            quantity_on_hand=10,
            reserved_quantity=10,
            damaged_quantity=0,
            quarantine_quantity=0,
        )
        assert inventory.available_quantity == 0

    def test_negative_inventory_prevention(self):
        """Test that negative quantity_on_hand is prevented."""
        with pytest.raises(ValidationError):
            inventory = InventoryFactory.build(
                quantity_on_hand=-1,
                reserved_quantity=0,
                damaged_quantity=0,
                quarantine_quantity=0,
            )
            inventory.clean()

    def test_reserved_exceeds_on_hand_prevention(self):
        """Test that reserved cannot exceed on hand."""
        with pytest.raises(ValidationError):
            inventory = InventoryFactory.build(
                quantity_on_hand=5,
                reserved_quantity=10,
                damaged_quantity=0,
                quarantine_quantity=0,
            )
            inventory.clean()

    def test_unique_constraint(self):
        """Test unique constraint on spare_part + warehouse + location."""
        part = SparePartFactory()
        warehouse = WarehouseFactory()
        location = WarehouseLocationFactory(warehouse=warehouse)
        InventoryFactory(
            spare_part=part,
            warehouse=warehouse,
            location=location,
        )
        with pytest.raises(Exception):
            InventoryFactory(
                spare_part=part,
                warehouse=warehouse,
                location=location,
            )

    def test_inventory_str(self):
        """Test string representation."""
        part = SparePartFactory(part_number="BRG-001")
        warehouse = WarehouseFactory(code="WH-001")
        inventory = InventoryFactory(
            spare_part=part, warehouse=warehouse
        )
        assert "BRG-001" in str(inventory)
        assert "WH-001" in str(inventory)


@pytest.mark.django_db
class TestInventoryTransaction:
    """Tests for InventoryTransaction model."""

    def test_create_transaction(self):
        """Test basic transaction creation."""
        transaction = InventoryTransactionFactory()
        assert transaction.pk is not None
        assert transaction.quantity > 0

    def test_receipt_transaction(self):
        """Test receipt transaction type."""
        inventory = InventoryFactory(quantity_on_hand=0)
        transaction = InventoryTransactionFactory(
            inventory=inventory,
            transaction_type="RECEIPT",
            quantity=50,
        )
        assert transaction.transaction_type == "RECEIPT"
        assert transaction.quantity == 50

    def test_issue_transaction(self):
        """Test issue transaction type."""
        inventory = InventoryFactory(quantity_on_hand=50)
        transaction = InventoryTransactionFactory(
            inventory=inventory,
            transaction_type="ISSUE",
            quantity=10,
        )
        assert transaction.transaction_type == "ISSUE"
        assert transaction.quantity == 10

    def test_transfer_transaction(self):
        """Test transfer transaction type."""
        transaction = InventoryTransactionFactory(
            transaction_type="TRANSFER",
            quantity=5,
            reference_number="TRF-001",
        )
        assert transaction.transaction_type == "TRANSFER"

    def test_transaction_str(self):
        """Test string representation."""
        inventory = InventoryFactory()
        transaction = InventoryTransactionFactory(
            inventory=inventory,
            transaction_type="RECEIPT",
            quantity=10,
        )
        assert "RECEIPT" in str(transaction)
        assert "10" in str(transaction)

    def test_transaction_types(self):
        """Test all transaction types are valid."""
        valid_types = [
            "RECEIPT", "ISSUE", "RESERVATION", "RELEASE",
            "TRANSFER", "RETURN", "ADJUSTMENT", "DAMAGE", "QUARANTINE",
        ]
        for ttype in valid_types:
            transaction = InventoryTransactionFactory(
                transaction_type=ttype,
                quantity=1,
            )
            assert transaction.transaction_type == ttype
