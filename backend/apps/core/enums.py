"""Shared enums and constants for the Turbine Spare Parts system."""
from django.db import models


class TurbineType(models.TextChoices):
    """Types of turbines."""

    GAS = "gas", "Gas Turbine"
    STEAM = "steam", "Steam Turbine"
    HYDRO = "hydro", "Hydro Turbine"
    WIND = "wind", "Wind Turbine"
    OTHER = "other", "Other"


class TurbineStatus(models.TextChoices):
    """Operating status of turbines."""

    ACTIVE = "active", "Active"
    INACTIVE = "inactive", "Inactive"
    MAINTENANCE = "maintenance", "Under Maintenance"
    DECOMMISSIONED = "decommissioned", "Decommissioned"


class Criticality(models.IntegerChoices):
    """Criticality levels for equipment and spare parts."""

    CRITICAL = 1, "Critical"
    HIGH = 2, "High"
    MEDIUM = 3, "Medium"
    LOW = 4, "Low"


class TransactionType(models.TextChoices):
    """Types of inventory transactions."""

    RECEIPT = "RECEIPT", "Receipt"
    ISSUE = "ISSUE", "Issue"
    RESERVATION = "RESERVATION", "Reservation"
    RELEASE = "RELEASE", "Release"
    TRANSFER = "TRANSFER", "Transfer"
    RETURN = "RETURN", "Return"
    ADJUSTMENT = "ADJUSTMENT", "Adjustment"
    DAMAGE = "DAMAGE", "Damage"
    QUARANTINE = "QUARANTINE", "Quarantine"


class ProcurementStatus(models.TextChoices):
    """Status of procurement requests."""

    DRAFT = "draft", "Draft"
    PENDING_APPROVAL = "pending_approval", "Pending Approval"
    APPROVED = "approved", "Approved"
    REJECTED = "rejected", "Rejected"
    ORDERED = "ordered", "Ordered"
    PARTIALLY_RECEIVED = "partially_received", "Partially Received"
    COMPLETED = "completed", "Completed"
    CANCELLED = "cancelled", "Cancelled"


class ShutdownImpact(models.TextChoices):
    """Impact on shutdown if part fails."""

    IMMEDIATE_SHUTDOWN = "immediate_shutdown", "Immediate Shutdown"
    SHUTDOWN_WITHIN_HOURS = "shutdown_within_hours", "Shutdown Within Hours"
    PRODUCTION_REDUCTION = "production_reduction", "Production Reduction"
    NO_IMMEDIATE_IMPACT = "no_immediate_impact", "No Immediate Impact"
    SAFETY_CRITICAL = "safety_critical", "Safety Critical"
    ENVIRONMENTAL_CRITICAL = "environmental_critical", "Environmental Critical"


class KitType(models.TextChoices):
    """Types of repair/maintenance kits."""

    REPAIR = "repair", "Repair Kit"
    OVERHAUL = "overhaul", "Overhaul Kit"
    MAINTENANCE = "maintenance", "Maintenance Kit"
    CONSUMABLE = "consumable", "Consumable Kit"


class KitAvailabilityStatus(models.TextChoices):
    """Status of kit availability check."""

    FULLY_AVAILABLE = "fully_available", "Fully Available"
    PARTIALLY_AVAILABLE = "partially_available", "Partially Available"
    NOT_AVAILABLE = "not_available", "Not Available"


class ProcurementPriority(models.IntegerChoices):
    """Priority levels for procurement requests."""

    VERY_HIGH = 1, "Very High"
    HIGH = 2, "High"
    MEDIUM = 3, "Medium"
    LOW = 4, "Low"
    VERY_LOW = 5, "Very Low"


class ReplacementStrategy(models.TextChoices):
    """Replacement strategies for spare parts."""

    DIRECT = "direct", "Direct Replacement"
    REFURBISH = "refurbish", "Refurbishment"
    REPAIR = "repair", "Repair"
    MODIFY = "modify", "Modification Required"
    SCRAP = "scrap", "Scrap & Replace"
