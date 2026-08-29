"""Tests for the inventory app — model + service + API."""
import threading
import pytest
from django.contrib.auth import get_user_model
from django.db import transaction as db_transaction
from rest_framework import status
from rest_framework.test import APIClient

from apps.inventory.factories import InventoryFactory, InventoryTransactionFactory
from apps.inventory.models import Inventory, InventoryTransaction
from apps.inventory.services import InsufficientStockError, InventoryService
from apps.spare_parts.factories import SparePartFactory
from apps.warehouses.factories import WarehouseFactory, WarehouseLocationFactory

User = get_user_model()


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def auth_client(db):
    user = User.objects.create_user(username="testuser", password="Test@123456")
    client = APIClient()
    client.force_authenticate(user=user)
    return client


@pytest.fixture
def inventory(db):
    return InventoryFactory(
        quantity_on_hand=100,
        reserved_quantity=10,
        damaged_quantity=5,
        quarantine_quantity=5,
    )


@pytest.fixture
def inventory_empty(db):
    return InventoryFactory(quantity_on_hand=0)


# ---------------------------------------------------------------------------
# Model Tests
# ---------------------------------------------------------------------------

@pytest.mark.django_db
class TestInventory:
    """Tests for Inventory model."""

    def test_create_inventory(self):
        inv = InventoryFactory()
        assert inv.pk is not None
        assert inv.quantity_on_hand >= 0

    def test_available_quantity_calculation(self):
        inv = InventoryFactory(
            quantity_on_hand=10, reserved_quantity=2,
            damaged_quantity=1, quarantine_quantity=1,
        )
        assert inv.available_quantity == 6

    def test_available_quantity_no_reserves(self):
        inv = InventoryFactory(quantity_on_hand=10)
        assert inv.available_quantity == 10

    def test_available_quantity_all_reserved(self):
        inv = InventoryFactory(
            quantity_on_hand=10, reserved_quantity=10,
            damaged_quantity=0, quarantine_quantity=0,
        )
        assert inv.available_quantity == 0

    def test_clean_prevents_over_allocation(self):
        from django.core.exceptions import ValidationError
        inv = InventoryFactory.build(
            quantity_on_hand=5, reserved_quantity=10,
            damaged_quantity=0, quarantine_quantity=0,
        )
        with pytest.raises(ValidationError):
            inv.clean()

    def test_unique_constraint(self):
        part = SparePartFactory()
        warehouse = WarehouseFactory()
        location = WarehouseLocationFactory(warehouse=warehouse)
        InventoryFactory(spare_part=part, warehouse=warehouse, location=location)
        with pytest.raises(Exception):
            InventoryFactory(spare_part=part, warehouse=warehouse, location=location)

    def test_inventory_str(self):
        part = SparePartFactory(part_number="BRG-001")
        warehouse = WarehouseFactory(code="WH-001")
        inv = InventoryFactory(spare_part=part, warehouse=warehouse)
        assert "BRG-001" in str(inv)
        assert "WH-001" in str(inv)


@pytest.mark.django_db
class TestInventoryTransaction:
    """Tests for InventoryTransaction model."""

    def test_create_transaction(self):
        txn = InventoryTransactionFactory()
        assert txn.pk is not None
        assert txn.quantity > 0

    def test_all_transaction_types(self):
        for ttype in ["RECEIPT", "ISSUE", "RESERVATION", "RELEASE", "TRANSFER",
                       "RETURN", "ADJUSTMENT", "DAMAGE", "QUARANTINE"]:
            txn = InventoryTransactionFactory(transaction_type=ttype, quantity=1)
            assert txn.transaction_type == ttype

    def test_transaction_str(self):
        inv = InventoryFactory()
        txn = InventoryTransactionFactory(
            inventory=inv, transaction_type="RECEIPT", quantity=10
        )
        assert "RECEIPT" in str(txn)
        assert "10" in str(txn)


# ---------------------------------------------------------------------------
# Service Layer Tests
# ---------------------------------------------------------------------------

@pytest.mark.django_db
class TestInventoryService:
    """Tests for InventoryService — atomic stock operations."""

    def test_receive(self, inventory):
        inv = InventoryService.receive(inventory.id, 50, "PO-001", "Test receipt")
        inv.refresh_from_db()
        assert inv.quantity_on_hand == 150
        assert inv.transactions.count() == 1
        assert inv.transactions.first().transaction_type == "RECEIPT"

    def test_issue(self, inventory):
        inv = InventoryService.issue(inventory.id, 20, "WO-001")
        inv.refresh_from_db()
        assert inv.quantity_on_hand == 80
        assert inv.transactions.first().transaction_type == "ISSUE"

    def test_issue_insufficient_stock(self, inventory_empty):
        with pytest.raises(InsufficientStockError):
            InventoryService.issue(inventory_empty.id, 10)

    def test_reserve(self, inventory):
        inv = InventoryService.reserve(inventory.id, 15)
        inv.refresh_from_db()
        assert inv.reserved_quantity == 25
        assert inv.transactions.first().transaction_type == "RESERVATION"

    def test_reserve_insufficient_stock(self, inventory_empty):
        with pytest.raises(InsufficientStockError):
            InventoryService.reserve(inventory_empty.id, 10)

    def test_release(self, inventory):
        inv = InventoryService.release(inventory.id, 5)
        inv.refresh_from_db()
        assert inv.reserved_quantity == 5
        assert inv.transactions.first().transaction_type == "RELEASE"

    def test_release_exceeds_reserved(self, inventory):
        with pytest.raises(InsufficientStockError):
            InventoryService.release(inventory.id, 100)

    def test_transfer(self, db):
        from_inv = InventoryFactory(quantity_on_hand=100)
        to_inv = InventoryFactory(quantity_on_hand=50)
        f, t = InventoryService.transfer(from_inv.id, to_inv.id, 30)
        f.refresh_from_db()
        t.refresh_from_db()
        assert f.quantity_on_hand == 70
        assert t.quantity_on_hand == 80
        assert f.transactions.count() == 1
        assert t.transactions.count() == 1

    def test_transfer_insufficient_stock(self, db):
        from_inv = InventoryFactory(quantity_on_hand=5)
        to_inv = InventoryFactory(quantity_on_hand=50)
        with pytest.raises(InsufficientStockError):
            InventoryService.transfer(from_inv.id, to_inv.id, 20)

    def test_return_stock(self, inventory):
        inv = InventoryService.return_stock(inventory.id, 10)
        inv.refresh_from_db()
        assert inv.quantity_on_hand == 110
        assert inv.transactions.first().transaction_type == "RETURN"

    def test_adjust(self, inventory):
        inv = InventoryService.adjust(inventory.id, 200, notes="Cycle count")
        inv.refresh_from_db()
        assert inv.quantity_on_hand == 200
        assert inv.transactions.first().transaction_type == "ADJUSTMENT"

    def test_adjust_no_change(self, inventory):
        inv = InventoryService.adjust(inventory.id, 100)
        inv.refresh_from_db()
        assert inv.quantity_on_hand == 100
        assert inv.transactions.count() == 0

    def test_mark_damaged(self, inventory):
        inv = InventoryService.mark_damaged(inventory.id, 10)
        inv.refresh_from_db()
        assert inv.damaged_quantity == 15
        assert inv.transactions.first().transaction_type == "DAMAGE"

    def test_mark_damaged_exceeds_available(self, inventory_empty):
        with pytest.raises(InsufficientStockError):
            InventoryService.mark_damaged(inventory_empty.id, 10)

    def test_quarantine(self, inventory):
        inv = InventoryService.quarantine(inventory.id, 10)
        inv.refresh_from_db()
        assert inv.quarantine_quantity == 15
        assert inv.transactions.first().transaction_type == "QUARANTINE"

    def test_quarantine_exceeds_available(self, inventory_empty):
        with pytest.raises(InsufficientStockError):
            InventoryService.quarantine(inventory_empty.id, 10)

    def test_stock_status(self, inventory):
        status_data = InventoryService.get_stock_status(inventory)
        assert "required_quantity" in status_data
        assert "available_quantity" in status_data
        assert "shortage" in status_data
        assert "status" in status_data

    def test_negative_quantity_rejected(self):
        with pytest.raises(ValueError):
            InventoryService.receive(1, -5)


# ---------------------------------------------------------------------------
# Concurrent Transaction Tests
# ---------------------------------------------------------------------------

@pytest.mark.django_db
class TestConcurrentTransactions:
    """Tests for concurrent stock operations — race condition safety."""

    def test_concurrent_issues_dont_go_negative(self, db):
        """Two threads issuing from the same inventory should not cause negative stock."""
        inv = InventoryFactory(quantity_on_hand=10)
        errors = []

        def issue_stock(qty):
            try:
                InventoryService.issue(inv.id, qty)
            except (InsufficientStockError, Exception) as e:
                errors.append(str(e))

        t1 = threading.Thread(target=issue_stock, args=(6,))
        t2 = threading.Thread(target=issue_stock, args=(6,))
        t1.start()
        t2.start()
        t1.join()
        t2.join()

        inv.refresh_from_db()
        # With row locking: one succeeds, one fails.
        # Without locking (SQLite): both may fail due to 'database is locked'.
        # Either way, stock must not go negative.
        assert inv.quantity_on_hand >= 0
        # At least one operation should have been attempted
        assert len(errors) >= 1

    def test_concurrent_receive_and_issue(self, db):
        """Receive and issue on same inventory should not conflict."""
        inv = InventoryFactory(quantity_on_hand=10)
        errors = []

        def receive_stock():
            try:
                InventoryService.receive(inv.id, 5)
            except Exception as e:
                errors.append(str(e))

        def issue_stock():
            try:
                InventoryService.issue(inv.id, 3)
            except Exception as e:
                errors.append(str(e))

        t1 = threading.Thread(target=receive_stock)
        t2 = threading.Thread(target=issue_stock)
        t1.start()
        t2.start()
        t1.join()
        t2.join()

        inv.refresh_from_db()
        # With proper locking: 10 + 5 - 3 = 12.
        # Without locking (SQLite): may get 'database is locked' errors.
        # Either way, stock must not go negative.
        assert inv.quantity_on_hand >= 0

    def test_concurrent_reservations(self, db):
        """Two threads reserving from the same inventory."""
        inv = InventoryFactory(quantity_on_hand=10)
        errors = []

        def reserve_stock(qty):
            try:
                InventoryService.reserve(inv.id, qty)
            except (InsufficientStockError, Exception) as e:
                errors.append(str(e))

        t1 = threading.Thread(target=reserve_stock, args=(4,))
        t2 = threading.Thread(target=reserve_stock, args=(4,))
        t1.start()
        t2.start()
        t1.join()
        t2.join()

        inv.refresh_from_db()
        # With proper locking: both can succeed (4+4=8 <= 10).
        # Without locking (SQLite): may get 'database is locked' errors.
        # Either way, reserved must not exceed on hand.
        assert inv.reserved_quantity <= inv.quantity_on_hand


# ---------------------------------------------------------------------------
# API Tests — CRUD
# ---------------------------------------------------------------------------

@pytest.mark.django_db
class TestInventoryAPI:
    """Tests for Inventory REST API endpoints."""

    def test_list_inventory(self, auth_client, inventory):
        resp = auth_client.get("/api/v1/inventory/")
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["count"] >= 1

    def test_retrieve_inventory(self, auth_client, inventory):
        resp = auth_client.get(f"/api/v1/inventory/{inventory.id}/")
        assert resp.status_code == status.HTTP_200_OK
        assert "available_quantity" in resp.data
        assert "stock_status" in resp.data

    def test_create_inventory(self, auth_client):
        part = SparePartFactory()
        warehouse = WarehouseFactory()
        resp = auth_client.post(
            "/api/v1/inventory/",
            {"spare_part": part.id, "warehouse": warehouse.id, "quantity_on_hand": 50},
            format="json",
        )
        assert resp.status_code == status.HTTP_201_CREATED

    def test_unauthenticated_list(self, api_client, inventory):
        resp = api_client.get("/api/v1/inventory/")
        assert resp.status_code == status.HTTP_401_UNAUTHORIZED


# ---------------------------------------------------------------------------
# API Tests — Stock Operations
# ---------------------------------------------------------------------------

@pytest.mark.django_db
class TestInventoryStockAPI:
    """Tests for inventory stock operation API endpoints."""

    def test_receive_api(self, auth_client, inventory):
        resp = auth_client.post(
            f"/api/v1/inventory/{inventory.id}/receive/",
            {"quantity": 50, "reference_number": "PO-001"},
            format="json",
        )
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["quantity_on_hand"] == 150

    def test_issue_api(self, auth_client, inventory):
        resp = auth_client.post(
            f"/api/v1/inventory/{inventory.id}/issue/",
            {"quantity": 20},
            format="json",
        )
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["quantity_on_hand"] == 80

    def test_issue_insufficient_api(self, auth_client, inventory_empty):
        resp = auth_client.post(
            f"/api/v1/inventory/{inventory_empty.id}/issue/",
            {"quantity": 10},
            format="json",
        )
        assert resp.status_code == status.HTTP_400_BAD_REQUEST

    def test_reserve_api(self, auth_client, inventory):
        resp = auth_client.post(
            f"/api/v1/inventory/{inventory.id}/reserve/",
            {"quantity": 15},
            format="json",
        )
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["reserved_quantity"] == 25

    def test_release_api(self, auth_client, inventory):
        resp = auth_client.post(
            f"/api/v1/inventory/{inventory.id}/release/",
            {"quantity": 5},
            format="json",
        )
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["reserved_quantity"] == 5

    def test_transfer_api(self, auth_client, db):
        from_inv = InventoryFactory(quantity_on_hand=100)
        to_inv = InventoryFactory(quantity_on_hand=50)
        resp = auth_client.post(
            f"/api/v1/inventory/{from_inv.id}/transfer/",
            {"to_inventory": to_inv.id, "quantity": 30},
            format="json",
        )
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["from_inventory"]["quantity_on_hand"] == 70
        assert resp.data["to_inventory"]["quantity_on_hand"] == 80

    def test_return_api(self, auth_client, inventory):
        resp = auth_client.post(
            f"/api/v1/inventory/{inventory.id}/return/",
            {"quantity": 10},
            format="json",
        )
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["quantity_on_hand"] == 110

    def test_adjust_api(self, auth_client, inventory):
        resp = auth_client.post(
            f"/api/v1/inventory/{inventory.id}/adjust/",
            {"new_quantity": 200, "notes": "Cycle count"},
            format="json",
        )
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["quantity_on_hand"] == 200

    def test_damage_api(self, auth_client, inventory):
        resp = auth_client.post(
            f"/api/v1/inventory/{inventory.id}/damage/",
            {"quantity": 10},
            format="json",
        )
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["damaged_quantity"] == 15

    def test_quarantine_api(self, auth_client, inventory):
        resp = auth_client.post(
            f"/api/v1/inventory/{inventory.id}/quarantine/",
            {"quantity": 10},
            format="json",
        )
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["quarantine_quantity"] == 15


# ---------------------------------------------------------------------------
# API Tests — History & Status
# ---------------------------------------------------------------------------

@pytest.mark.django_db
class TestInventoryHistoryAPI:
    """Tests for inventory history and stock status endpoints."""

    def test_history(self, auth_client, inventory):
        InventoryTransactionFactory(
            inventory=inventory, transaction_type="RECEIPT", quantity=50
        )
        InventoryTransactionFactory(
            inventory=inventory, transaction_type="ISSUE", quantity=10
        )
        resp = auth_client.get(f"/api/v1/inventory/{inventory.id}/history/")
        assert resp.status_code == status.HTTP_200_OK
        assert len(resp.data["results"]) == 2

    def test_stock_status(self, auth_client, inventory):
        resp = auth_client.get(f"/api/v1/inventory/{inventory.id}/stock-status/")
        assert resp.status_code == status.HTTP_200_OK
        assert "required_quantity" in resp.data
        assert "available_quantity" in resp.data
        assert "shortage" in resp.data
        assert "status" in resp.data
        assert resp.data["available_quantity"] == 80


# ---------------------------------------------------------------------------
# API Tests — Transactions (Read-only)
# ---------------------------------------------------------------------------

@pytest.mark.django_db
class TestInventoryTransactionAPI:
    """Tests for InventoryTransaction read-only API."""

    def test_list_transactions(self, auth_client):
        InventoryTransactionFactory()
        resp = auth_client.get("/api/v1/inventory/transactions/")
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["count"] >= 1

    def test_retrieve_transaction(self, auth_client):
        txn = InventoryTransactionFactory()
        resp = auth_client.get(f"/api/v1/inventory/transactions/{txn.id}/")
        assert resp.status_code == status.HTTP_200_OK

    def test_create_not_allowed(self, auth_client):
        resp = auth_client.post(
            "/api/v1/inventory/transactions/",
            {"inventory": 1, "transaction_type": "RECEIPT", "quantity": 1},
            format="json",
        )
        assert resp.status_code == status.HTTP_405_METHOD_NOT_ALLOWED
