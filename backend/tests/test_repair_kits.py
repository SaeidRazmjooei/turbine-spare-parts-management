"""Comprehensive tests for repair_kits app — Phase 8.

Covers:
- Kit types
- Kit items
- Availability calculations (fully available, partial, not available)
- Multi-warehouse availability
- Shortage calculations
- Add/remove item API
- Availability API
- Shortage API
- Edge cases (empty kits, zero stock, exact stock)
"""
import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from apps.core.enums import KitAvailabilityStatus, KitType
from apps.inventory.factories import InventoryFactory
from apps.repair_kits.factories import RepairKitFactory, RepairKitItemFactory
from apps.repair_kits.models import RepairKit, RepairKitItem
from apps.repair_kits.services import (
    KitAvailabilityResult,
    RepairKitService,
)
from apps.spare_parts.factories import SparePartFactory
from apps.warehouses.factories import WarehouseFactory, WarehouseLocationFactory

User = get_user_model()


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def auth_client():
    """Authenticated API client."""
    user = User.objects.create_user(
        username="kituser", password="testpass123"
    )
    client = APIClient()
    client.force_authenticate(user=user)
    return client


@pytest.fixture
def admin_user():
    """Admin user."""
    return User.objects.create_superuser(
        username="kitadmin", password="testpass123"
    )


@pytest.fixture
def admin_client(admin_user):
    """Authenticated API client with admin user."""
    client = APIClient()
    client.force_authenticate(user=admin_user)
    return client


# ===========================================================================
# Model Tests
# ===========================================================================


@pytest.mark.django_db
class TestRepairKit:
    """Tests for RepairKit model."""

    def test_create_repair_kit(self):
        """Test basic repair kit creation."""
        kit = RepairKitFactory()
        assert kit.pk is not None
        assert kit.name
        assert kit.part_number

    def test_repair_kit_items(self):
        """Test kit items relationship."""
        kit = RepairKitFactory()
        part1 = SparePartFactory(part_number="BRG-001")
        part2 = SparePartFactory(part_number="SEL-001")
        RepairKitItemFactory(repair_kit=kit, spare_part=part1, required_quantity=2)
        RepairKitItemFactory(repair_kit=kit, spare_part=part2, required_quantity=1)
        assert kit.kit_items.count() == 2

    def test_repair_kit_item_count(self):
        """Test item count property."""
        kit = RepairKitFactory()
        for _ in range(3):
            RepairKitItemFactory(repair_kit=kit)
        assert kit.item_count == 3

    def test_repair_kit_total_parts_required(self):
        """Test total_parts_required property."""
        kit = RepairKitFactory()
        part1 = SparePartFactory(part_number="BRG-001")
        part2 = SparePartFactory(part_number="SEL-001")
        RepairKitItemFactory(repair_kit=kit, spare_part=part1, required_quantity=2)
        RepairKitItemFactory(repair_kit=kit, spare_part=part2, required_quantity=3)
        assert kit.total_parts_required == 5

    def test_repair_kit_total_parts_required_empty_kit(self):
        """Test total_parts_required with no items."""
        kit = RepairKitFactory()
        assert kit.total_parts_required == 0

    def test_repair_kit_str(self):
        """Test string representation."""
        kit = RepairKitFactory(
            part_number="RK-001", name="Pump Overhaul Kit"
        )
        assert "RK-001" in str(kit)
        assert "Pump Overhaul Kit" in str(kit)

    def test_repair_kit_unique_part_number(self):
        """Test part_number uniqueness."""
        RepairKitFactory(part_number="RK-001")
        with pytest.raises(Exception):
            RepairKit.objects.create(
                part_number="RK-001",
                name="Duplicate",
            )

    def test_kit_type_choices(self):
        """Test all kit type choices work."""
        for kit_type in KitType.values:
            kit = RepairKitFactory(
                part_number=f"RK-{kit_type.upper()}",
                kit_type=kit_type,
            )
            assert kit.kit_type == kit_type

    def test_kit_type_default(self):
        """Test kit type defaults to REPAIR."""
        kit = RepairKit.objects.create(
            name="Test Kit", part_number="RK-DEFAULT"
        )
        assert kit.kit_type == KitType.REPAIR

    def test_kit_active_default(self):
        """Test kit active defaults to True."""
        kit = RepairKit.objects.create(
            name="Test Kit", part_number="RK-ACTIVE"
        )
        assert kit.active is True


@pytest.mark.django_db
class TestRepairKitItem:
    """Tests for RepairKitItem model."""

    def test_create_kit_item(self):
        """Test basic kit item creation."""
        item = RepairKitItemFactory()
        assert item.pk is not None
        assert item.required_quantity >= 1

    def test_kit_item_relationships(self):
        """Test kit and spare part relationships."""
        kit = RepairKitFactory()
        part = SparePartFactory()
        item = RepairKitItemFactory(
            repair_kit=kit, spare_part=part, required_quantity=2
        )
        assert item.repair_kit == kit
        assert item.spare_part == part
        assert item.required_quantity == 2

    def test_kit_item_str(self):
        """Test string representation."""
        kit = RepairKitFactory(part_number="RK-001")
        part = SparePartFactory(part_number="BRG-001")
        item = RepairKitItemFactory(
            repair_kit=kit, spare_part=part, required_quantity=2
        )
        assert "RK-001" in str(item)
        assert "BRG-001" in str(item)
        assert "2" in str(item)

    def test_kit_item_unique_per_kit(self):
        """Test unique constraint on kit + spare_part."""
        kit = RepairKitFactory()
        part = SparePartFactory()
        RepairKitItemFactory(repair_kit=kit, spare_part=part)
        with pytest.raises(Exception):
            RepairKitItemFactory(repair_kit=kit, spare_part=part)

    def test_kit_item_same_part_different_kits(self):
        """Test same spare part can be in different kits."""
        part = SparePartFactory()
        kit1 = RepairKitFactory(part_number="RK-001")
        kit2 = RepairKitFactory(part_number="RK-002")
        item1 = RepairKitItemFactory(repair_kit=kit1, spare_part=part)
        item2 = RepairKitItemFactory(repair_kit=kit2, spare_part=part)
        assert item1.pk != item2.pk


# ===========================================================================
# Service Tests — Availability
# ===========================================================================


@pytest.mark.django_db
class TestRepairKitAvailability:
    """Tests for kit availability calculations."""

    def test_empty_kit_is_available(self):
        """An empty kit should always be available."""
        kit = RepairKitFactory()
        result = RepairKitService.check_availability(kit)
        assert result.is_available is True
        assert result.status == KitAvailabilityStatus.FULLY_AVAILABLE
        assert result.total_parts_required == 0
        assert len(result.items) == 0

    def test_fully_available_single_warehouse(self):
        """Kit is fully available when warehouse has enough of each part."""
        kit = RepairKitFactory()
        part1 = SparePartFactory(part_number="BRG-001")
        part2 = SparePartFactory(part_number="SEL-001")
        RepairKitItemFactory(repair_kit=kit, spare_part=part1, required_quantity=2)
        RepairKitItemFactory(repair_kit=kit, spare_part=part2, required_quantity=1)

        warehouse = WarehouseFactory(code="WH1")
        InventoryFactory(spare_part=part1, warehouse=warehouse, quantity_on_hand=5)
        InventoryFactory(spare_part=part2, warehouse=warehouse, quantity_on_hand=3)

        result = RepairKitService.check_availability(kit, warehouse_id=warehouse.pk)
        assert result.is_available is True
        assert result.status == KitAvailabilityStatus.FULLY_AVAILABLE
        assert len(result.shortages) == 0
        assert result.total_shortage == 0

    def test_not_available_out_of_stock(self):
        """Kit is not available when stock is zero for a required part."""
        kit = RepairKitFactory()
        part1 = SparePartFactory(part_number="BRG-001")
        part2 = SparePartFactory(part_number="SEL-001")
        RepairKitItemFactory(repair_kit=kit, spare_part=part1, required_quantity=2)
        RepairKitItemFactory(repair_kit=kit, spare_part=part2, required_quantity=1)

        warehouse = WarehouseFactory(code="WH1")
        InventoryFactory(spare_part=part1, warehouse=warehouse, quantity_on_hand=5)
        # No inventory for part2

        result = RepairKitService.check_availability(kit, warehouse_id=warehouse.pk)
        assert result.is_available is False
        # One part has stock (partially), one doesn't → PARTIALLY_AVAILABLE
        assert result.status == KitAvailabilityStatus.PARTIALLY_AVAILABLE
        assert len(result.shortages) == 1
        assert result.shortages[0].spare_part_number == "SEL-001"
        assert result.shortages[0].shortage == 1

    def test_partially_available(self):
        """Kit is partially available when some stock exists but not enough."""
        kit = RepairKitFactory()
        part1 = SparePartFactory(part_number="BRG-001")
        part2 = SparePartFactory(part_number="SEL-001")
        RepairKitItemFactory(repair_kit=kit, spare_part=part1, required_quantity=5)
        RepairKitItemFactory(repair_kit=kit, spare_part=part2, required_quantity=1)

        warehouse = WarehouseFactory(code="WH1")
        InventoryFactory(spare_part=part1, warehouse=warehouse, quantity_on_hand=3)
        InventoryFactory(spare_part=part2, warehouse=warehouse, quantity_on_hand=1)

        result = RepairKitService.check_availability(kit, warehouse_id=warehouse.pk)
        assert result.is_available is False
        assert result.status == KitAvailabilityStatus.PARTIALLY_AVAILABLE
        assert len(result.shortages) == 1
        assert result.shortages[0].spare_part_number == "BRG-001"
        assert result.shortages[0].shortage == 2

    def test_exact_stock_is_available(self):
        """Kit is available when stock exactly matches requirement."""
        kit = RepairKitFactory()
        part = SparePartFactory(part_number="GSK-001")
        RepairKitItemFactory(repair_kit=kit, spare_part=part, required_quantity=4)

        warehouse = WarehouseFactory(code="WH1")
        InventoryFactory(spare_part=part, warehouse=warehouse, quantity_on_hand=4)

        result = RepairKitService.check_availability(kit, warehouse_id=warehouse.pk)
        assert result.is_available is True
        assert result.status == KitAvailabilityStatus.FULLY_AVAILABLE

    def test_multiple_shortages(self):
        """Multiple items can have shortages."""
        kit = RepairKitFactory()
        part1 = SparePartFactory(part_number="BRG-001")
        part2 = SparePartFactory(part_number="SEL-001")
        part3 = SparePartFactory(part_number="GSK-001")
        RepairKitItemFactory(repair_kit=kit, spare_part=part1, required_quantity=5)
        RepairKitItemFactory(repair_kit=kit, spare_part=part2, required_quantity=3)
        RepairKitItemFactory(repair_kit=kit, spare_part=part3, required_quantity=4)

        warehouse = WarehouseFactory(code="WH1")
        InventoryFactory(spare_part=part1, warehouse=warehouse, quantity_on_hand=1)
        # No stock for part2 or part3

        result = RepairKitService.check_availability(kit, warehouse_id=warehouse.pk)
        assert result.is_available is False
        assert len(result.shortages) == 3
        assert result.total_shortage == (5 - 1) + 3 + 4  # 4 + 3 + 4 = 11

    def test_available_quantity_accounts_for_reserves(self):
        """Available quantity considers reserved, damaged, quarantine."""
        kit = RepairKitFactory()
        part = SparePartFactory(part_number="BRG-001")
        RepairKitItemFactory(repair_kit=kit, spare_part=part, required_quantity=5)

        warehouse = WarehouseFactory(code="WH1")
        # 10 on hand, 6 reserved → only 4 available
        InventoryFactory(
            spare_part=part,
            warehouse=warehouse,
            quantity_on_hand=10,
            reserved_quantity=6,
        )

        result = RepairKitService.check_availability(kit, warehouse_id=warehouse.pk)
        assert result.is_available is False
        assert result.shortages[0].available_quantity == 4
        assert result.shortages[0].shortage == 1


# ===========================================================================
# Service Tests — Multi-Warehouse
# ===========================================================================


@pytest.mark.django_db
class TestRepairKitMultiWarehouse:
    """Tests for multi-warehouse availability."""

    def test_available_across_warehouses(self):
        """Kit is available when total stock across warehouses meets requirement."""
        kit = RepairKitFactory()
        part = SparePartFactory(part_number="BRG-001")
        RepairKitItemFactory(repair_kit=kit, spare_part=part, required_quantity=5)

        wh1 = WarehouseFactory(code="WH1")
        wh2 = WarehouseFactory(code="WH2")
        InventoryFactory(spare_part=part, warehouse=wh1, quantity_on_hand=2)
        InventoryFactory(spare_part=part, warehouse=wh2, quantity_on_hand=3)

        # Without warehouse filter → checks all warehouses
        result = RepairKitService.check_availability(kit)
        assert result.is_available is True
        assert len(result.warehouses_checked) == 2

    def test_single_warehouse_not_available_but_combined_is(self):
        """Individual warehouses may not have enough, but combined do."""
        kit = RepairKitFactory()
        part = SparePartFactory(part_number="BRG-001")
        RepairKitItemFactory(repair_kit=kit, spare_part=part, required_quantity=5)

        wh1 = WarehouseFactory(code="WH1")
        wh2 = WarehouseFactory(code="WH2")
        InventoryFactory(spare_part=part, warehouse=wh1, quantity_on_hand=2)
        InventoryFactory(spare_part=part, warehouse=wh2, quantity_on_hand=3)

        # WH1 alone doesn't have enough
        result_wh1 = RepairKitService.check_availability(kit, warehouse_id=wh1.pk)
        assert result_wh1.is_available is False

        # WH2 alone doesn't have enough
        result_wh2 = RepairKitService.check_availability(kit, warehouse_id=wh2.pk)
        assert result_wh2.is_available is False

        # Combined they do
        result_combined = RepairKitService.check_availability(kit)
        assert result_combined.is_available is True

    def test_multi_warehouse_check(self):
        """Multi-warehouse check returns per-warehouse results."""
        kit = RepairKitFactory()
        part = SparePartFactory(part_number="BRG-001")
        RepairKitItemFactory(repair_kit=kit, spare_part=part, required_quantity=5)

        wh1 = WarehouseFactory(code="WH1")
        wh2 = WarehouseFactory(code="WH2")
        InventoryFactory(spare_part=part, warehouse=wh1, quantity_on_hand=2)
        InventoryFactory(spare_part=part, warehouse=wh2, quantity_on_hand=8)

        results = RepairKitService.check_availability_multi_warehouse(kit)
        assert "WH1" in results
        assert "WH2" in results
        assert "_all_warehouses" in results
        assert results["WH1"].is_available is False
        assert results["WH2"].is_available is True

    def test_not_available_all_parts_out_of_stock(self):
        """Kit is NOT_AVAILABLE when no part has stock at all."""
        kit = RepairKitFactory()
        part = SparePartFactory(part_number="BRG-001")
        RepairKitItemFactory(repair_kit=kit, spare_part=part, required_quantity=5)

        warehouse = WarehouseFactory(code="WH1")
        # No inventory at all for this part

        result = RepairKitService.check_availability(kit, warehouse_id=warehouse.pk)
        assert result.is_available is False
        assert result.status == KitAvailabilityStatus.NOT_AVAILABLE

    def test_no_warehouses_available(self):
        """Kit is not available when no warehouses exist."""
        kit = RepairKitFactory()
        part = SparePartFactory(part_number="BRG-001")
        RepairKitItemFactory(repair_kit=kit, spare_part=part, required_quantity=5)

        result = RepairKitService.check_availability(kit)
        assert result.is_available is False
        assert result.status == KitAvailabilityStatus.NOT_AVAILABLE
        assert len(result.warehouses_checked) == 0


# ===========================================================================
# Service Tests — Shortages
# ===========================================================================


@pytest.mark.django_db
class TestRepairKitShortages:
    """Tests for shortage calculations."""

    def test_no_shortages(self):
        """No shortages when fully stocked."""
        kit = RepairKitFactory()
        part = SparePartFactory(part_number="BRG-001")
        RepairKitItemFactory(repair_kit=kit, spare_part=part, required_quantity=2)

        warehouse = WarehouseFactory(code="WH1")
        InventoryFactory(spare_part=part, warehouse=warehouse, quantity_on_hand=10)

        shortages = RepairKitService.get_shortages(kit, warehouse_id=warehouse.pk)
        assert len(shortages) == 0

    def test_shortage_list(self):
        """Shortage list contains only items with shortages."""
        kit = RepairKitFactory()
        part_ok = SparePartFactory(part_number="BRG-001")
        part_bad = SparePartFactory(part_number="SEL-001")
        RepairKitItemFactory(repair_kit=kit, spare_part=part_ok, required_quantity=2)
        RepairKitItemFactory(repair_kit=kit, spare_part=part_bad, required_quantity=5)

        warehouse = WarehouseFactory(code="WH1")
        InventoryFactory(spare_part=part_ok, warehouse=warehouse, quantity_on_hand=10)
        InventoryFactory(spare_part=part_bad, warehouse=warehouse, quantity_on_hand=1)

        shortages = RepairKitService.get_shortages(kit, warehouse_id=warehouse.pk)
        assert len(shortages) == 1
        assert shortages[0].spare_part_number == "SEL-001"
        assert shortages[0].shortage == 4

    def test_shortage_with_warehouse_filter(self):
        """Shortages respect warehouse filter."""
        kit = RepairKitFactory()
        part = SparePartFactory(part_number="BRG-001")
        RepairKitItemFactory(repair_kit=kit, spare_part=part, required_quantity=5)

        wh1 = WarehouseFactory(code="WH1")
        wh2 = WarehouseFactory(code="WH2")
        InventoryFactory(spare_part=part, warehouse=wh1, quantity_on_hand=2)
        InventoryFactory(spare_part=part, warehouse=wh2, quantity_on_hand=8)

        # WH1 has shortage
        shortages_wh1 = RepairKitService.get_shortages(kit, warehouse_id=wh1.pk)
        assert len(shortages_wh1) == 1
        assert shortages_wh1[0].shortage == 3

        # WH2 has no shortage
        shortages_wh2 = RepairKitService.get_shortages(kit, warehouse_id=wh2.pk)
        assert len(shortages_wh2) == 0


# ===========================================================================
# API Tests
# ===========================================================================


@pytest.mark.django_db
class TestRepairKitAPI:
    """Tests for Repair Kit API endpoints."""

    def test_list_kits(self, auth_client):
        """Test listing repair kits."""
        RepairKitFactory.create_batch(3)
        resp = auth_client.get("/api/v1/repair-kits/")
        assert resp.status_code == 200
        assert resp.data["count"] == 3

    def test_create_kit(self, auth_client):
        """Test creating a repair kit."""
        resp = auth_client.post(
            "/api/v1/repair-kits/",
            {
                "name": "New Kit",
                "part_number": "RK-NEW-001",
                "description": "Test kit",
                "kit_type": KitType.REPAIR,
            },
        )
        assert resp.status_code == 201
        assert resp.data["part_number"] == "RK-NEW-001"
        assert resp.data["kit_type"] == KitType.REPAIR

    def test_create_kit_invalid_type(self, auth_client):
        """Test creating a kit with invalid kit_type."""
        resp = auth_client.post(
            "/api/v1/repair-kits/",
            {
                "name": "Bad Kit",
                "part_number": "RK-BAD-001",
                "kit_type": "invalid_type",
            },
        )
        assert resp.status_code == 400

    def test_retrieve_kit(self, auth_client):
        """Test retrieving a repair kit."""
        kit = RepairKitFactory()
        resp = auth_client.get(f"/api/v1/repair-kits/{kit.pk}/")
        assert resp.status_code == 200
        assert resp.data["id"] == str(kit.pk)

    def test_update_kit(self, auth_client):
        """Test updating a repair kit."""
        kit = RepairKitFactory()
        resp = auth_client.patch(
            f"/api/v1/repair-kits/{kit.pk}/",
            {"name": "Updated Kit Name"},
        )
        assert resp.status_code == 200
        assert resp.data["name"] == "Updated Kit Name"

    def test_delete_kit(self, auth_client):
        """Test deleting a repair kit."""
        kit = RepairKitFactory()
        resp = auth_client.delete(f"/api/v1/repair-kits/{kit.pk}/")
        assert resp.status_code == 204

    def test_unauthenticated_list(self):
        """Test unauthenticated access is denied."""
        client = APIClient()
        resp = client.get("/api/v1/repair-kits/")
        assert resp.status_code == 401

    def test_filter_by_kit_type(self, auth_client):
        """Test filtering kits by type."""
        RepairKitFactory(kit_type=KitType.REPAIR, part_number="RK-R-001")
        RepairKitFactory(kit_type=KitType.OVERHAUL, part_number="RK-O-001")
        RepairKitFactory(kit_type=KitType.CONSUMABLE, part_number="RK-C-001")

        resp = auth_client.get("/api/v1/repair-kits/", {"kit_type": "repair"})
        assert resp.status_code == 200
        assert resp.data["count"] == 1
        assert resp.data["results"][0]["kit_type"] == "repair"

    def test_filter_by_active(self, auth_client):
        """Test filtering kits by active status."""
        RepairKitFactory(active=True, part_number="RK-ACT-001")
        RepairKitFactory(active=False, part_number="RK-INA-001")

        resp = auth_client.get("/api/v1/repair-kits/", {"active": "true"})
        assert resp.status_code == 200
        assert resp.data["count"] == 1

    def test_search_kits(self, auth_client):
        """Test searching kits by name or part_number."""
        RepairKitFactory(name="Pump Overhaul Kit", part_number="RK-PUMP")
        RepairKitFactory(name="Turbine Repair Kit", part_number="RK-TURB")

        resp = auth_client.get("/api/v1/repair-kits/", {"search": "pump"})
        assert resp.status_code == 200
        assert resp.data["count"] == 1


# ===========================================================================
# API Tests — Add/Remove Item
# ===========================================================================


@pytest.mark.django_db
class TestRepairKitItemAPI:
    """Tests for adding/removing items via API."""

    def test_add_item_to_kit(self, auth_client):
        """Test adding an item to a kit."""
        kit = RepairKitFactory()
        part = SparePartFactory()
        resp = auth_client.post(
            f"/api/v1/repair-kits/{kit.pk}/add-item/",
            {"spare_part": part.pk, "required_quantity": 3},
        )
        assert resp.status_code == 201
        assert resp.data["required_quantity"] == 3
        assert kit.kit_items.count() == 1

    def test_add_item_update_quantity(self, auth_client):
        """Test adding an existing item updates quantity."""
        kit = RepairKitFactory()
        part = SparePartFactory()
        RepairKitItemFactory(repair_kit=kit, spare_part=part, required_quantity=2)

        resp = auth_client.post(
            f"/api/v1/repair-kits/{kit.pk}/add-item/",
            {"spare_part": part.pk, "required_quantity": 5},
        )
        assert resp.status_code == 200
        assert resp.data["required_quantity"] == 5
        assert kit.kit_items.count() == 1

    def test_add_item_invalid_spare_part(self, auth_client):
        """Test adding non-existent spare part."""
        kit = RepairKitFactory()
        resp = auth_client.post(
            f"/api/v1/repair-kits/{kit.pk}/add-item/",
            {"spare_part": 99999, "required_quantity": 1},
        )
        assert resp.status_code == 400

    def test_remove_item_from_kit(self, auth_client):
        """Test removing an item from a kit."""
        kit = RepairKitFactory()
        part = SparePartFactory()
        RepairKitItemFactory(repair_kit=kit, spare_part=part)

        resp = auth_client.post(
            f"/api/v1/repair-kits/{kit.pk}/remove-item/",
            {"spare_part": part.pk},
        )
        assert resp.status_code == 200
        assert kit.kit_items.count() == 0

    def test_remove_item_not_found(self, auth_client):
        """Test removing non-existent item."""
        kit = RepairKitFactory()
        part = SparePartFactory()
        resp = auth_client.post(
            f"/api/v1/repair-kits/{kit.pk}/remove-item/",
            {"spare_part": part.pk},
        )
        assert resp.status_code == 404

    def test_remove_item_missing_spare_part(self, auth_client):
        """Test remove-item without spare_part field."""
        kit = RepairKitFactory()
        resp = auth_client.post(
            f"/api/v1/repair-kits/{kit.pk}/remove-item/",
            {},
        )
        assert resp.status_code == 400


# ===========================================================================
# API Tests — Availability
# ===========================================================================


@pytest.mark.django_db
class TestRepairKitAvailabilityAPI:
    """Tests for kit availability API endpoints."""

    def test_availability_fully_available(self, auth_client):
        """Test availability endpoint — fully available kit."""
        kit = RepairKitFactory()
        part = SparePartFactory(part_number="BRG-001")
        RepairKitItemFactory(repair_kit=kit, spare_part=part, required_quantity=2)

        warehouse = WarehouseFactory(code="WH1")
        InventoryFactory(spare_part=part, warehouse=warehouse, quantity_on_hand=5)

        resp = auth_client.get(f"/api/v1/repair-kits/{kit.pk}/availability/")
        assert resp.status_code == 200
        assert resp.data["is_available"] is True
        assert resp.data["status"] == "fully_available"
        assert len(resp.data["shortages"]) == 0

    def test_availability_not_available(self, auth_client):
        """Test availability endpoint — not available."""
        kit = RepairKitFactory()
        part = SparePartFactory(part_number="BRG-001")
        RepairKitItemFactory(repair_kit=kit, spare_part=part, required_quantity=5)

        warehouse = WarehouseFactory(code="WH1")
        InventoryFactory(spare_part=part, warehouse=warehouse, quantity_on_hand=1)

        resp = auth_client.get(f"/api/v1/repair-kits/{kit.pk}/availability/")
        assert resp.status_code == 200
        assert resp.data["is_available"] is False
        assert resp.data["total_shortage"] == 4

    def test_availability_specific_warehouse(self, auth_client):
        """Test availability with specific warehouse via POST."""
        kit = RepairKitFactory()
        part = SparePartFactory(part_number="BRG-001")
        RepairKitItemFactory(repair_kit=kit, spare_part=part, required_quantity=5)

        wh1 = WarehouseFactory(code="WH1")
        wh2 = WarehouseFactory(code="WH2")
        InventoryFactory(spare_part=part, warehouse=wh1, quantity_on_hand=2)
        InventoryFactory(spare_part=part, warehouse=wh2, quantity_on_hand=8)

        resp = auth_client.post(
            f"/api/v1/repair-kits/{kit.pk}/availability/",
            {"warehouse_id": wh2.pk},
        )
        assert resp.status_code == 200
        assert resp.data["is_available"] is True

    def test_availability_empty_kit(self, auth_client):
        """Test availability for kit with no items."""
        kit = RepairKitFactory()
        resp = auth_client.get(f"/api/v1/repair-kits/{kit.pk}/availability/")
        assert resp.status_code == 200
        assert resp.data["is_available"] is True
        assert resp.data["total_parts_required"] == 0

    def test_availability_unauthenticated(self):
        """Test availability endpoint requires auth."""
        kit = RepairKitFactory()
        client = APIClient()
        resp = client.get(f"/api/v1/repair-kits/{kit.pk}/availability/")
        assert resp.status_code == 401

    def test_availability_includes_all_items(self, auth_client):
        """Test availability response includes all kit items."""
        kit = RepairKitFactory()
        part1 = SparePartFactory(part_number="BRG-001")
        part2 = SparePartFactory(part_number="SEL-001")
        part3 = SparePartFactory(part_number="GSK-001")
        RepairKitItemFactory(repair_kit=kit, spare_part=part1, required_quantity=2)
        RepairKitItemFactory(repair_kit=kit, spare_part=part2, required_quantity=1)
        RepairKitItemFactory(repair_kit=kit, spare_part=part3, required_quantity=4)

        warehouse = WarehouseFactory(code="WH1")
        InventoryFactory(spare_part=part1, warehouse=warehouse, quantity_on_hand=5)

        resp = auth_client.get(f"/api/v1/repair-kits/{kit.pk}/availability/")
        assert resp.status_code == 200
        assert len(resp.data["items"]) == 3
        assert len(resp.data["shortages"]) == 2


# ===========================================================================
# API Tests — Shortages
# ===========================================================================


@pytest.mark.django_db
class TestRepairKitShortageAPI:
    """Tests for kit shortage API endpoint."""

    def test_shortages_endpoint(self, auth_client):
        """Test shortage list endpoint."""
        kit = RepairKitFactory()
        part_ok = SparePartFactory(part_number="BRG-001")
        part_short = SparePartFactory(part_number="SEL-001")
        RepairKitItemFactory(repair_kit=kit, spare_part=part_ok, required_quantity=2)
        RepairKitItemFactory(repair_kit=kit, spare_part=part_short, required_quantity=5)

        warehouse = WarehouseFactory(code="WH1")
        InventoryFactory(spare_part=part_ok, warehouse=warehouse, quantity_on_hand=10)
        InventoryFactory(spare_part=part_short, warehouse=warehouse, quantity_on_hand=1)

        resp = auth_client.get(f"/api/v1/repair-kits/{kit.pk}/shortages/")
        assert resp.status_code == 200
        assert resp.data["shortage_count"] == 1
        assert resp.data["shortages"][0]["spare_part_number"] == "SEL-001"
        assert resp.data["shortages"][0]["shortage"] == 4

    def test_shortages_empty_when_fully_stocked(self, auth_client):
        """Test shortages endpoint returns empty list when fully stocked."""
        kit = RepairKitFactory()
        part = SparePartFactory(part_number="BRG-001")
        RepairKitItemFactory(repair_kit=kit, spare_part=part, required_quantity=2)

        warehouse = WarehouseFactory(code="WH1")
        InventoryFactory(spare_part=part, warehouse=warehouse, quantity_on_hand=10)

        resp = auth_client.get(f"/api/v1/repair-kits/{kit.pk}/shortages/")
        assert resp.status_code == 200
        assert resp.data["shortage_count"] == 0
        assert resp.data["shortages"] == []

    def test_shortages_unauthenticated(self):
        """Test shortage endpoint requires auth."""
        kit = RepairKitFactory()
        client = APIClient()
        resp = client.get(f"/api/v1/repair-kits/{kit.pk}/shortages/")
        assert resp.status_code == 401

    def test_shortages_with_warehouse_filter(self, auth_client):
        """Test shortages endpoint respects warehouse_id query param."""
        kit = RepairKitFactory()
        part = SparePartFactory(part_number="BRG-001")
        RepairKitItemFactory(repair_kit=kit, spare_part=part, required_quantity=5)

        wh1 = WarehouseFactory(code="WH1")
        wh2 = WarehouseFactory(code="WH2")
        InventoryFactory(spare_part=part, warehouse=wh1, quantity_on_hand=2)
        InventoryFactory(spare_part=part, warehouse=wh2, quantity_on_hand=8)

        # WH1 has shortage
        resp = auth_client.get(
            f"/api/v1/repair-kits/{kit.pk}/shortages/",
            {"warehouse_id": wh1.pk},
        )
        assert resp.status_code == 200
        assert resp.data["shortage_count"] == 1

        # WH2 has no shortage
        resp = auth_client.get(
            f"/api/v1/repair-kits/{kit.pk}/shortages/",
            {"warehouse_id": wh2.pk},
        )
        assert resp.status_code == 200
        assert resp.data["shortage_count"] == 0

    def test_shortages_kit_info_in_response(self, auth_client):
        """Test shortages response includes kit metadata."""
        kit = RepairKitFactory(
            part_number="RK-001", name="Test Kit"
        )
        resp = auth_client.get(f"/api/v1/repair-kits/{kit.pk}/shortages/")
        assert resp.status_code == 200
        assert resp.data["kit_id"] == str(kit.pk)
        assert resp.data["kit_part_number"] == "RK-001"
