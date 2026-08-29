"""Procurement services — auto-requirement, priority calculation, dashboard data.

Priority algorithm:
    score = criticality_weight + shortage_weight + lead_time_weight + redundancy_weight
    where weights reflect industrial spare-part procurement urgency.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, timedelta
from typing import Optional

from django.db.models import (
    Count,
    F,
    Min,
    Q,
    Sum,
    Value,
    CharField,
    IntegerField,
    DecimalField,
)
from django.db.models.functions import Coalesce

from apps.core.enums import (
    Criticality,
    ProcurementPriority,
    ProcurementStatus,
    ShutdownImpact,
)
from apps.procurement.models import ProcurementRequest, ProcurementRequestItem
from apps.spare_parts.models import SparePart
from apps.inventory.models import Inventory


@dataclass
class PriorityCalculation:
    """Result of a procurement priority calculation."""

    spare_part_id: int
    spare_part_number: str
    criticality_score: int  # 1-4 scale (1=critical)
    shortage: int
    lead_time_days: int
    has_safety_stock: bool
    redundancy_score: int  # 1-5 (1=fully redundant, 5=deficit)
    calculated_priority: int  # ProcurementPriority value
    priority_label: str
    factors: dict = field(default_factory=dict)


@dataclass
class DashboardSummary:
    """Summary data for the procurement dashboard."""

    total_requests: int = 0
    draft_count: int = 0
    pending_count: int = 0
    approved_count: int = 0
    ordered_count: int = 0
    completed_count: int = 0
    cancelled_count: int = 0
    critical_procurement_count: int = 0
    overdue_count: int = 0
    long_lead_time_count: int = 0
    out_of_stock_critical_count: int = 0
    total_estimated_value: float = 0.0
    items_with_shortage: int = 0
    total_shortage_value: float = 0.0


class ProcurementService:
    """Service for procurement calculations and operations."""

    @classmethod
    def calculate_priority(
        cls,
        spare_part: SparePart,
        shortage: int = 0,
    ) -> PriorityCalculation:
        """Calculate procurement priority for a spare part.

        Priority is based on:
        - Criticality (1-4, lower is more critical)
        - Shortage amount (0 = no urgency, >0 = urgent)
        - Lead time (days, longer = higher priority)
        - Redundancy (equipment redundancy status)
        - Shutdown impact

        Args:
            spare_part: The spare part to evaluate.
            shortage: Known shortage quantity.

        Returns:
            PriorityCalculation with score and breakdown.
        """
        # Criticality score (1-4, lower = more critical)
        if spare_part.criticality_level:
            criticality_score = spare_part.criticality_level.score
        else:
            criticality_score = 4  # Low = no criticality level set

        # Determine lead time (from supplier or spare part)
        lead_time = spare_part.lead_time_days or 0

        # Safety stock check
        has_safety_stock = (spare_part.safety_stock or 0) > 0

        # Redundancy: check installed vs required for connected equipment
        redundancy_score = cls._calculate_redundancy_score(spare_part)



        # --- Priority Calculation ---
        # Score components (0-100 scale each, weighted)
        # Criticality: weight 35%
        crit_factor = max(0, (4 - criticality_score) / 3 * 100)  # 0-100

        # Shortage: weight 30%
        shortage_factor = min(100, shortage * 10) if shortage > 0 else 0

        # Lead time: weight 20% (longer = higher priority)
        lead_factor = min(100, lead_time * 2) if lead_time > 0 else 20

        # Redundancy: weight 15% (lower redundancy = higher priority)
        redundancy_factor = max(0, (redundancy_score - 1) / 4 * 100)

        # Combine
        raw_score = (
            crit_factor * 0.35
            + shortage_factor * 0.30
            + lead_factor * 0.20
            + redundancy_factor * 0.15
        )

        # Map to priority level
        if raw_score >= 70:
            priority = ProcurementPriority.VERY_HIGH
        elif raw_score >= 55:
            priority = ProcurementPriority.HIGH
        elif raw_score >= 40:
            priority = ProcurementPriority.MEDIUM
        elif raw_score >= 25:
            priority = ProcurementPriority.LOW
        else:
            priority = ProcurementPriority.VERY_LOW

        factors = {
            "criticality_score": crit_factor,
            "shortage_factor": shortage_factor,
            "lead_time_factor": lead_factor,
            "redundancy_factor": redundancy_factor,
            "raw_score": round(raw_score, 1),
            "shutdown_impact": spare_part.shutdown_impact or "",
        }

        return PriorityCalculation(
            spare_part_id=spare_part.pk,
            spare_part_number=spare_part.part_number,
            criticality_score=criticality_score,
            shortage=shortage,
            lead_time_days=lead_time,
            has_safety_stock=has_safety_stock,
            redundancy_score=redundancy_score,
            calculated_priority=priority,
            priority_label=priority.label,
            factors=factors,
        )

    @classmethod
    def calculate_shortage(cls, spare_part: SparePart) -> int:
        """Calculate shortage for a spare part across all warehouses.

        Shortage = max(Required - Available, 0)
        Where Required = spare_part.required_quantity
        Available = sum of inventory.available_quantity across all warehouses

        Args:
            spare_part: The spare part to check.

        Returns:
            Shortage quantity.
        """
        required = spare_part.required_quantity or 0
        total_available = Inventory.objects.filter(
            spare_part=spare_part,
        ).aggregate(
            total=Coalesce(Sum(
                F("quantity_on_hand") - F("reserved_quantity")
                - F("damaged_quantity") - F("quarantine_quantity")
            ), Value(0, output_field=IntegerField()))
        )["total"]

        return max(0, required - total_available)

    @classmethod
    def create_auto_requirement(
        cls,
        spare_part: SparePart,
        requested_by=None,
    ) -> Optional[ProcurementRequest]:
        """Create a procurement request for a spare part with shortage.

        Args:
            spare_part: Spare part that needs procurement.
            requested_by: User who requested it.

        Returns:
            ProcurementRequest or None if no shortage.
        """
        shortage = cls.calculate_shortage(spare_part)
        if shortage <= 0:
            return None

        priority_calc = cls.calculate_priority(spare_part, shortage=shortage)

        # Determine requested quantity (shortage + safety buffer)
        safety_buffer = max(1, shortage // 5)  # 20% buffer
        requested_qty = shortage + safety_buffer

        # Get best supplier price
        unit_price = 0
        supplier = None
        lead_time = spare_part.lead_time_days or 14
        currency = "USD"

        supplier_part = spare_part.suppliers.filter(active=True).order_by(
            "-preferred", "unit_price"
        ).first()

        if supplier_part:
            supplier = supplier_part.supplier
            unit_price = supplier_part.unit_price
            lead_time = supplier_part.lead_time_days or lead_time
            currency = supplier_part.currency or currency

        # Calculate total cost
        estimated_total = unit_price * requested_qty

        # Generate request number
        last = ProcurementRequest.objects.order_by("-created_at").first()
        if last and last.request_number and last.request_number.startswith("PR-"):
            try:
                num = int(last.request_number.split("-")[1]) + 1
            except (ValueError, IndexError):
                num = ProcurementRequest.objects.count() + 1
        else:
            num = ProcurementRequest.objects.count() + 1
        request_number = f"PR-{num:06d}"

        # Create request
        request = ProcurementRequest(
            request_number=request_number,
            title=f"Auto-procurement: {spare_part.part_number} ({shortage} needed)",
            description=(
                f"Automatic procurement request generated due to shortage.\n"
                f"Spare Part: {spare_part.part_number}\n"
                f"Required: {spare_part.required_quantity}\n"
                f"Available: {spare_part.required_quantity - shortage}\n"
                f"Shortage: {shortage}\n"
                f"Priority: {priority_calc.priority_label}"
            ),
            status=ProcurementStatus.DRAFT,
            priority=priority_calc.calculated_priority,
            requested_by=requested_by,
            total_estimated_cost=estimated_total,
            currency=currency,
            justification=f"Stock shortage detected for {spare_part.part_number}",
            needed_by_date=date.today() + timedelta(days=lead_time),
        )
        request.save()

        # Create item
        item = ProcurementRequestItem(
            procurement_request=request,
            spare_part=spare_part,
            quantity_required=spare_part.required_quantity or shortage,
            quantity_on_hand=spare_part.required_quantity - shortage if spare_part.required_quantity else 0,
            quantity_requested=requested_qty,
            unit_price=unit_price,
            estimated_total=estimated_total,
            supplier=supplier,
            lead_time_days=lead_time,
            currency=currency,
            priority=priority_calc.calculated_priority,
        )
        item.save()

        return request

    @classmethod
    def get_dashboard_summary(cls) -> DashboardSummary:
        """Get procurement dashboard data.

        Returns:
            DashboardSummary with counts and values.
        """
        base_qs = ProcurementRequest.objects.all()

        # Status counts
        status_counts = dict(
            base_qs.values_list("status").annotate(count=Count("id")).values_list("status", "count")
        )

        # Critical procurement (priority 1-2, not completed/cancelled)
        critical_qs = base_qs.exclude(
            status__in=[ProcurementStatus.COMPLETED, ProcurementStatus.CANCELLED]
        ).filter(priority__lte=ProcurementPriority.HIGH)

        # Overdue (needed_by_date < today, not completed/cancelled)
        overdue_qs = base_qs.exclude(
            status__in=[ProcurementStatus.COMPLETED, ProcurementStatus.CANCELLED]
        ).filter(
            needed_by_date__lt=date.today(),
            needed_by_date__isnull=False,
        )

        # Long lead-time parts (lead_time > 30 days, active requests)
        long_lead_qs = ProcurementRequestItem.objects.filter(
            lead_time_days__gt=30,
            procurement_request__status__in=[
                ProcurementStatus.APPROVED,
                ProcurementStatus.ORDERED,
                ProcurementStatus.PARTIALLY_RECEIVED,
            ],
        )

        # Out-of-stock critical parts
        oos_critical = SparePart.objects.filter(
            criticality_level__score__lte=Criticality.HIGH,
            required_quantity__gt=0,
        ).exclude(
            inventory_records__quantity_on_hand__gt=0,
        ).distinct()

        # Total estimated value (active requests)
        active_value = base_qs.exclude(
            status__in=[ProcurementStatus.COMPLETED, ProcurementStatus.CANCELLED]
        ).aggregate(
            total=Coalesce(
                Sum("total_estimated_cost"),
                Value(0, output_field=DecimalField()),
            )
        )["total"]

        # Shortage stats
        shortage_items = ProcurementRequestItem.objects.filter(
            procurement_request__status__in=[
                ProcurementStatus.DRAFT,
                ProcurementStatus.PENDING_APPROVAL,
                ProcurementStatus.APPROVED,
            ]
        )
        shortage_stats = shortage_items.aggregate(
            count=Count("id"),
            total_value=Coalesce(
                Sum("estimated_total"),
                Value(0, output_field=DecimalField()),
            ),
        )

        return DashboardSummary(
            total_requests=base_qs.count(),
            draft_count=status_counts.get(ProcurementStatus.DRAFT, 0),
            pending_count=status_counts.get(ProcurementStatus.PENDING_APPROVAL, 0),
            approved_count=status_counts.get(ProcurementStatus.APPROVED, 0),
            ordered_count=status_counts.get(ProcurementStatus.ORDERED, 0),
            completed_count=status_counts.get(ProcurementStatus.COMPLETED, 0),
            cancelled_count=status_counts.get(ProcurementStatus.CANCELLED, 0),
            critical_procurement_count=critical_qs.count(),
            overdue_count=overdue_qs.count(),
            long_lead_time_count=long_lead_qs.values("spare_part").distinct().count(),
            out_of_stock_critical_count=oos_critical.count(),
            total_estimated_value=float(active_value),
            items_with_shortage=shortage_stats["count"],
            total_shortage_value=float(shortage_stats["total_value"]),
        )

    @classmethod
    def get_critical_parts_needing_procurement(cls) -> list[dict]:
        """Get critical spare parts that need procurement.

        Returns:
            List of dicts with spare part info and shortage.
        """
        critical_parts = SparePart.objects.filter(
            criticality_level__score__lte=Criticality.HIGH,
            active=True,
            is_deleted=False,
        )

        results = []
        for part in critical_parts:
            shortage = cls.calculate_shortage(part)
            if shortage > 0:
                priority = cls.calculate_priority(part, shortage=shortage)
                results.append({
                    "spare_part_id": part.pk,
                    "spare_part_number": part.part_number,
                    "description": part.description or "",
                    "criticality": str(part.criticality_level) if part.criticality_level else "N/A",
                    "shortage": shortage,
                    "required_quantity": part.required_quantity or 0,
                    "priority": priority.calculated_priority,
                    "priority_label": priority.priority_label,
                    "lead_time_days": priority.lead_time_days,
                })

        # Sort by priority (1=very high first)
        results.sort(key=lambda x: x["priority"])
        return results

    @classmethod
    def _calculate_redundancy_score(cls, spare_part: SparePart) -> int:
        """Calculate redundancy score for a spare part.

        Returns 1-5 where:
            1 = fully redundant (high standby)
            5 = deficit (no standby, low installed)
        """
        # Check connected equipment for redundancy info
        equipment = None
        components = spare_part.repair_kit_items.select_related(
            "repair_kit__equipment"
        ).first()

        if components and components.repair_kit and components.repair_kit.equipment:
            equipment = components.repair_kit.equipment

        if equipment:
            installed = equipment.installed_quantity or 1
            required = equipment.required_quantity or 1
            standby = equipment.standby_quantity or 0

            if standby >= required:
                return 1  # Fully redundant
            elif standby > 0:
                return 2  # Partially redundant
            elif installed > required:
                return 3  # Some excess
            elif installed == required:
                return 4  # No margin
            else:
                return 5  # Deficit

        # Default based on safety stock
        safety = spare_part.safety_stock or 0
        if safety > 0:
            return 3
        return 4

    @classmethod
    def _shutdown_impact_score(cls, spare_part: SparePart) -> int:
        """Map shutdown impact to numeric score (1=worst, 5=no impact)."""
        impact = spare_part.shutdown_impact or ""
        mapping = {
            ShutdownImpact.IMMEDIATE_SHUTDOWN: 1,
            ShutdownImpact.SAFETY_CRITICAL: 1,
            ShutdownImpact.ENVIRONMENTAL_CRITICAL: 2,
            ShutdownImpact.SHUTDOWN_WITHIN_HOURS: 2,
            ShutdownImpact.PRODUCTION_REDUCTION: 3,
            ShutdownImpact.NO_IMMEDIATE_IMPACT: 5,
        }
        return mapping.get(impact, 4)
