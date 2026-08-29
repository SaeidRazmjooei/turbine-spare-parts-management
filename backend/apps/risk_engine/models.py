"""Models for the risk_engine app.

Provides configurable criticality scoring and risk assessment
for equipment and spare parts across the turbine hierarchy.

Key design: weights are stored in the database, NOT hard-coded,
so administrators can tune the scoring system without code changes.
"""
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from apps.core.enums import Criticality
from apps.core.models import BaseModel, BaseModelUUID


class CriticalityWeightConfig(BaseModelUUID):
    """Configurable weighting for criticality score calculation.

    Each weight is an integer from 0 to 100 representing the relative
    importance of that factor.  The system normalizes weights automatically
    so they don't need to sum to 100.

    Example (typical gas turbine plant):
        shutdown_weight   = 30
        safety_weight     = 25
        production_weight = 20
        redundancy_weight = 10
        lead_time_weight  = 15
    """

    name = models.CharField(
        max_length=100,
        unique=True,
        help_text="Descriptive name (e.g., 'Gas Turbine Plant Defaults')",
    )
    description = models.TextField(blank=True, default="")

    # --- Factor weights (0–100) ---
    shutdown_weight = models.PositiveIntegerField(
        default=30,
        validators=[MaxValueValidator(100)],
        help_text="Weight for shutdown impact severity",
    )
    safety_weight = models.PositiveIntegerField(
        default=25,
        validators=[MaxValueValidator(100)],
        help_text="Weight for safety impact",
    )
    production_weight = models.PositiveIntegerField(
        default=20,
        validators=[MaxValueValidator(100)],
        help_text="Weight for production impact",
    )
    redundancy_weight = models.PositiveIntegerField(
        default=10,
        validators=[MaxValueValidator(100)],
        help_text="Weight for redundancy / installed-quantity factor",
    )
    lead_time_weight = models.PositiveIntegerField(
        default=15,
        validators=[MaxValueValidator(100)],
        help_text="Weight for procurement lead-time factor",
    )

    # --- Score thresholds for level classification ---
    critical_threshold = models.PositiveIntegerField(
        default=75,
        help_text="Score at or above which the item is classified as Critical",
    )
    high_threshold = models.PositiveIntegerField(
        default=50,
        help_text="Score at or above which the item is classified as High",
    )
    medium_threshold = models.PositiveIntegerField(
        default=25,
        help_text="Score at or above which the item is classified as Medium",
    )
    # Below medium_threshold → Low

    active = models.BooleanField(default=True)

    class Meta:
        """Meta options."""

        verbose_name = "Criticality Weight Configuration"
        verbose_name_plural = "Criticality Weight Configurations"
        ordering = ["-active", "name"]

    def __str__(self) -> str:
        """Return string representation."""
        status = " (active)" if self.active else ""
        return f"{self.name}{status}"

    def clean(self) -> None:
        """Validate threshold ordering: critical > high > medium."""
        from django.core.exceptions import ValidationError

        if self.critical_threshold <= self.high_threshold:
            raise ValidationError(
                {"critical_threshold": "Must be greater than high threshold."}
            )
        if self.high_threshold <= self.medium_threshold:
            raise ValidationError(
                {"high_threshold": "Must be greater than medium threshold."}
            )

    @property
    def total_weight(self) -> int:
        """Sum of all factor weights."""
        return (
            self.shutdown_weight
            + self.safety_weight
            + self.production_weight
            + self.redundancy_weight
            + self.lead_time_weight
        )

    def score_to_level(self, score: float) -> str:
        """Map a numeric score to a risk level label.

        Returns one of: 'critical', 'high', "medium", 'low'.
        """
        if score >= self.critical_threshold:
            return "critical"
        if score >= self.high_threshold:
            return "high"
        if score >= self.medium_threshold:
            return "medium"
        return "low"


class RiskAssessment(BaseModelUUID):
    """Stores a computed risk assessment for an equipment or spare part.

    Assessments are created by the engine and read by the API.
    Each assessment captures the score, factors breakdown, and the
    config version used so results are reproducible.
    """

    ASSESSMENT_TARGET_CHOICES = [
        ("equipment", "Equipment"),
        ("spare_part", "Spare Part"),
    ]
    RISK_LEVEL_CHOICES = [
        ("critical", "Critical"),
        ("high", "High"),
        ("medium", "Medium"),
        ("low", "Low"),
    ]
    RISK_TYPE_CHOICES = [
        ("operational", "Operational Risk"),
        ("spare", "Spare Risk"),
        ("procurement", "Procurement Risk"),
        ("overall", "Overall Risk"),
    ]

    # --- Target (exactly one FK must be set) ---
    target_type = models.CharField(
        max_length=20,
        choices=ASSESSMENT_TARGET_CHOICES,
        db_index=True,
    )
    equipment = models.ForeignKey(
        "equipment.Equipment",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="risk_assessments",
    )
    spare_part = models.ForeignKey(
        "spare_parts.SparePart",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="risk_assessments",
    )

    # --- Risk result ---
    risk_type = models.CharField(
        max_length=20,
        choices=RISK_TYPE_CHOICES,
        db_index=True,
    )
    risk_level = models.CharField(
        max_length=20,
        choices=RISK_LEVEL_CHOICES,
        db_index=True,
    )
    score = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        help_text="Computed risk score (0–100)",
    )

    # --- Factor breakdown (stored for audit / drill-down) ---
    factors = models.JSONField(
        default=dict,
        help_text="JSON breakdown of individual factor scores",
    )

    # --- Config snapshot ---
    config_used = models.ForeignKey(
        CriticalityWeightConfig,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assessments",
        help_text="Weight config used for this assessment",
    )

    # --- Audit ---
    assessed_at = models.DateTimeField(auto_now_add=True, db_index=True)
    assessed_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="risk_assessments",
    )

    class Meta:
        """Meta options."""

        verbose_name = "Risk Assessment"
        verbose_name_plural = "Risk Assessments"
        ordering = ["-assessed_at"]
        indexes = [
            models.Index(
                fields=["target_type", "risk_type"],
                name="idx_risk_target_type",
            ),
            models.Index(
                fields=["risk_level"],
                name="idx_risk_level",
            ),
        ]

    def __str__(self) -> str:
        """Return string representation."""
        target = self.equipment or self.spare_part or "N/A"
        return (
            f"{self.risk_type} risk for {target}: "
            f"{self.risk_level} (score={self.score})"
        )

    def clean(self) -> None:
        """Validate that exactly one target FK is set."""
        from django.core.exceptions import ValidationError

        has_equipment = self.equipment_id is not None
        has_spare_part = self.spare_part_id is not None

        if has_equipment == has_spare_part:
            raise ValidationError(
                "Exactly one of 'equipment' or 'spare_part' must be set."
            )

        if self.target_type == "equipment" and not has_equipment:
            raise ValidationError(
                "target_type is 'equipment' but no equipment FK set."
            )
        if self.target_type == "spare_part" and not has_spare_part:
            raise ValidationError(
                "target_type is 'spare_part' but no spare_part FK set."
            )
