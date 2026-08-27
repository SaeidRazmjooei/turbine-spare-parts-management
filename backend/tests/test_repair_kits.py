"""Tests for the repair_kits app."""
import pytest

from apps.repair_kits.factories import (
    RepairKitFactory,
    RepairKitItemFactory,
)
from apps.repair_kits.models import RepairKit, RepairKitItem
from apps.spare_parts.factories import SparePartFactory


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
