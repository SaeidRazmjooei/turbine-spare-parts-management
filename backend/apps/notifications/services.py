"""
Notification services.

Generates notifications for critical business events.
"""
from apps.accounts.models import User
from apps.notifications.models import Notification


def notify_critical_stock_shortage(user: User, spare_part, shortage: int) -> None:
    """Notify about critical stock shortage."""
    Notification.create_notification(
        user=user,
        title=f"Critical Shortage: {spare_part.part_number}",
        message=(
            f"Critical spare part {spare_part.part_number} ({spare_part.description}) "
            f"has a shortage of {shortage} units. Immediate procurement required."
        ),
        notification_type="error",
        category="stock",
        priority="critical",
        link_url=f"/spare-parts?critical_shortage=true",
        related_object_type="spare_parts.SparePart",
        related_object_id=str(spare_part.id),
    )


def notify_low_stock(user: User, spare_part, available: int) -> None:
    """Notify about low stock level."""
    Notification.create_notification(
        user=user,
        title=f"Low Stock: {spare_part.part_number}",
        message=(
            f"Spare part {spare_part.part_number} ({spare_part.description}) "
            f"is running low. Available: {available} units."
        ),
        notification_type="warning",
        category="stock",
        priority="medium",
        link_url=f"/inventory?low_stock=true",
        related_object_type="spare_parts.SparePart",
        related_object_id=str(spare_part.id),
    )


def notify_procurement_requirement(user: User, spare_part, shortage: int, priority: str) -> None:
    """Notify about a new procurement requirement."""
    Notification.create_notification(
        user=user,
        title=f"Procurement Required: {spare_part.part_number}",
        message=(
            f"Spare part {spare_part.part_number} requires procurement. "
            f"Shortage: {shortage} units. Priority: {priority}."
        ),
        notification_type="task",
        category="procurement",
        priority="high" if priority in ("critical", "very_high") else "medium",
        link_url="/procurement",
        related_object_type="spare_parts.SparePart",
        related_object_id=str(spare_part.id),
    )


def notify_long_lead_time(user: User, spare_part, lead_time_days: int) -> None:
    """Notify about long lead-time item."""
    Notification.create_notification(
        user=user,
        title=f"Long Lead Time: {spare_part.part_number}",
        message=(
            f"Spare part {spare_part.part_number} has a lead time of {lead_time_days} days. "
            f"Consider early procurement."
        ),
        notification_type="warning",
        category="procurement",
        priority="medium",
        link_url="/spare-parts",
        related_object_type="spare_parts.SparePart",
        related_object_id=str(spare_part.id),
    )


def notify_procurement_approved(user: User, request) -> None:
    """Notify about procurement request approval."""
    Notification.create_notification(
        user=user,
        title=f"Procurement Approved: #{request.request_number}",
        message=(
            f"Procurement request #{request.request_number} ({request.title}) "
            f"has been approved."
        ),
        notification_type="info",
        category="procurement",
        priority="high",
        link_url=f"/procurement/{request.id}",
        related_object_type="procurement.ProcurementRequest",
        related_object_id=str(request.id),
    )


def notify_procurement_rejected(user: User, request, reason: str = "") -> None:
    """Notify about procurement request rejection."""
    Notification.create_notification(
        user=user,
        title=f"Procurement Rejected: #{request.request_number}",
        message=(
            f"Procurement request #{request.request_number} ({request.title}) "
            f"has been rejected.{f' Reason: {reason}' if reason else ''}"
        ),
        notification_type="error",
        category="procurement",
        priority="high",
        link_url=f"/procurement/{request.id}",
        related_object_type="procurement.ProcurementRequest",
        related_object_id=str(request.id),
    )


def notify_inventory_adjustment(
    user: User, inventory, adjustment_type: str, quantity: int, reason: str = ""
) -> None:
    """Notify about inventory adjustment."""
    Notification.create_notification(
        user=user,
        title=f"Inventory {adjustment_type}: {inventory.spare_part.part_number}",
        message=(
            f"Inventory adjustment ({adjustment_type}) for "
            f"{inventory.spare_part.part_number} at {inventory.warehouse.name}: "
            f"quantity changed by {quantity}."
            f"{f' Reason: {reason}' if reason else ''}"
        ),
        notification_type="warning",
        category="inventory",
        priority="medium",
        link_url="/inventory",
        related_object_type="inventory.Inventory",
        related_object_id=str(inventory.id),
    )


def notify_critical_turbine_risk(user: User, turbine, critical_shortages: int) -> None:
    """Notify about critical turbine risk."""
    Notification.create_notification(
        user=user,
        title=f"TURBINE AT RISK: {turbine.tag}",
        message=(
            f"Turbine {turbine.tag} ({turbine.name}) has {critical_shortages} "
            f"critical spare shortages. Immediate attention required."
        ),
        notification_type="error",
        category="risk",
        priority="critical",
        link_url=f"/turbines/{turbine.id}",
        related_object_type="turbines.Turbine",
        related_object_id=str(turbine.id),
    )
