"""Repair kit services — availability checking and shortage calculation.

All-or-nothing: cannot issue a kit if any item is out of stock.
Supports single-warehouse and multi-warehouse checks.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from django.db.models import Sum

from apps.core.enums import KitAvailabilityStatus
from apps.inventory.models import Inventory
from apps.repair_kits.models import RepairKit, RepairKitItem


@dataclass
class KitItemAvailability:
    """Availability data for a single kit item."""

    spare_part_id: int
    spare_part_number: str
    spare_part_description: str
    required_quantity: int
    available_quantity: int  # total across checked warehouses
    shortage: int  # max(required - available, 0)
    status: str  # "available", "partial", "out_of_stock"


@dataclass
class KitAvailabilityResult:
    """Result of a kit availability check."""

    kit_id: str
    kit_part_number: str
    kit_name: str
    kit_type: str
    status: str  # KitAvailabilityStatus value
    is_available: bool
    items: list[KitItemAvailability] = field(default_factory=list)
    shortages: list[KitItemAvailability] = field(default_factory=list)
    warehouses_checked: list[str] = field(default_factory=list)
    total_parts_required: int = 0
    total_parts_available: int = 0
    total_shortage: int = 0


class RepairKitService:
    """Service for checking kit availability and shortages."""

    @classmethod
    def check_availability(
        cls,
        kit: RepairKit,
        warehouse_id: Optional[int] = None,
    ) -> KitAvailabilityResult:
        """Check if a kit is fully available in the given warehouse(es).

        Args:
            kit: The repair kit to check.
            warehouse_id: If provided, check only this warehouse.
                          If None, check across ALL warehouses.

        Returns:
            KitAvailabilityResult with availability data.
        """
        kit_items = kit.kit_items.select_related("spare_part").all()

        if not kit_items.exists():
            return KitAvailabilityResult(
                kit_id=str(kit.pk),
                kit_part_number=kit.part_number,
                kit_name=kit.name,
                kit_type=kit.kit_type,
                status=KitAvailabilityStatus.FULLY_AVAILABLE,
                is_available=True,
                items=[],
                shortages=[],
                warehouses_checked=[],
                total_parts_required=0,
                total_parts_available=0,
                total_shortage=0,
            )

        # Build inventory query
        inv_qs = Inventory.objects.filter(
            spare_part__repair_kit_items__repair_kit=kit,
        ).select_related("spare_part", "warehouse")

        if warehouse_id is not None:
            inv_qs = inv_qs.filter(warehouse_id=warehouse_id)

        # Aggregate available quantity per spare part
        # available = quantity_on_hand - reserved - damaged - quarantine
        from django.db.models import F, IntegerField
        from django.db.models.functions import Greatest

        part_availability: dict[int, int] = {}
        warehouses_checked: list[str] = []

        for inv in inv_qs:
            part_id = inv.spare_part_id
            available = inv.available_quantity
            part_availability[part_id] = part_availability.get(part_id, 0) + available
            wh_code = inv.warehouse.code
            if wh_code not in warehouses_checked:
                warehouses_checked.append(wh_code)

        # Build item results
        items: list[KitItemAvailability] = []
        shortages: list[KitItemAvailability] = []
        total_required = 0
        total_available = 0
        total_shortage = 0

        for kit_item in kit_items:
            part_id = kit_item.spare_part_id
            required = kit_item.required_quantity
            available = part_availability.get(part_id, 0)
            shortage = max(required - available, 0)

            if shortage == 0:
                status = "available"
            elif available > 0:
                status = "partial"
            else:
                status = "out_of_stock"

            item_data = KitItemAvailability(
                spare_part_id=part_id,
                spare_part_number=kit_item.spare_part.part_number,
                spare_part_description=kit_item.spare_part.description or kit_item.spare_part.name,
                required_quantity=required,
                available_quantity=available,
                shortage=shortage,
                status=status,
            )
            items.append(item_data)
            if shortage > 0:
                shortages.append(item_data)

            total_required += required
            total_available += min(available, required)
            total_shortage += shortage

        # Determine kit status
        if total_shortage == 0:
            kit_status = KitAvailabilityStatus.FULLY_AVAILABLE
        elif total_available > 0:
            kit_status = KitAvailabilityStatus.PARTIALLY_AVAILABLE
        else:
            kit_status = KitAvailabilityStatus.NOT_AVAILABLE

        return KitAvailabilityResult(
            kit_id=str(kit.pk),
            kit_part_number=kit.part_number,
            kit_name=kit.name,
            kit_type=kit.kit_type,
            status=kit_status,
            is_available=(total_shortage == 0),
            items=items,
            shortages=shortages,
            warehouses_checked=warehouses_checked,
            total_parts_required=total_required,
            total_parts_available=total_available,
            total_shortage=total_shortage,
        )

    @classmethod
    def get_shortages(
        cls,
        kit: RepairKit,
        warehouse_id: Optional[int] = None,
    ) -> list[KitItemAvailability]:
        """Get only the items with shortages for a kit.

        Args:
            kit: The repair kit to check.
            warehouse_id: Optional single warehouse filter.

        Returns:
            List of KitItemAvailability with shortage > 0.
        """
        result = cls.check_availability(kit, warehouse_id=warehouse_id)
        return result.shortages

    @classmethod
    def check_availability_multi_warehouse(
        cls,
        kit: RepairKit,
    ) -> dict[str, KitAvailabilityResult]:
        """Check kit availability across each warehouse individually.

        Args:
            kit: The repair kit to check.

        Returns:
            Dict mapping warehouse code to its availability result.
        """
        from apps.warehouses.models import Warehouse

        results: dict[str, KitAvailabilityResult] = {}

        warehouses = Warehouse.objects.filter(active=True)
        for warehouse in warehouses:
            result = cls.check_availability(kit, warehouse_id=warehouse.pk)
            results[warehouse.code] = result

        # Also add the cross-warehouse result
        combined = cls.check_availability(kit, warehouse_id=None)
        results["_all_warehouses"] = combined

        return results
