"""Service layer for the risk engine.

Contains three engines:
- RedundancyEngine: calculates redundancy ratios and operational risk
- CriticalityEngine: weighted criticality scoring
- RiskEngine: holistic risk assessment combining redundancy, criticality, and procurement factors

All weights are configurable via CriticalityWeightConfig — nothing is hard-coded.
"""
from __future__ import annotations

from typing import Any, TypedDict

from django.db.models import Q

from apps.inventory.models import Inventory
from apps.risk_engine.models import CriticalityWeightConfig, RiskAssessment


# ---------------------------------------------------------------------------
# Helper dataclasses
# ---------------------------------------------------------------------------

class RedundancyResult(TypedDict):
    """Result of a redundancy calculation."""

    installed_quantity: int
    required_quantity: int
    standby_quantity: int
    redundancy_ratio: float
    redundancy_percentage: float
    status: str          # fully_redundant | partially_redundant | no_redundancy | over_specified
    operational_risk: str  # low | medium | high | critical
    risk_score: float    # 0–100  (100 = highest risk)


class CriticalityResult(TypedDict):
    """Result of a criticality score calculation."""

    overall_score: float
    level: str           # critical | high | medium | low
    factors: dict[str, float]
    config_name: str


class RiskAssessmentResult(TypedDict):
    """Full risk assessment combining redundancy, criticality, and procurement."""

    target_type: str
    operational_risk: RedundancyResult
    spare_risk: dict[str, Any]
    procurement_risk: dict[str, Any]
    overall_score: float
    overall_level: str
    factors: dict[str, Any]


# ---------------------------------------------------------------------------
# RedundancyEngine
# ---------------------------------------------------------------------------

class RedundancyEngine:
    """Calculate redundancy status and operational risk for equipment.

    Key rule: A turbine with high overall stock availability must still
    be considered at risk if one critical shutdown spare is unavailable.
    Redundancy is evaluated per-equipment, not per-turbine.
    """

    # Shutdown impact → base risk multiplier
    SHUTDOWN_RISK_MAP: dict[str, float] = {
        "safety_critical": 1.0,
        "immediate_shutdown": 0.9,
        "shutdown_within_hours": 0.7,
        "production_reduction": 0.4,
        "environmental_critical": 0.8,
        "no_immediate_impact": 0.1,
    }

    @classmethod
    def calculate(cls, equipment) -> RedundancyResult:
        """Calculate redundancy for an equipment instance.

        Args:
            equipment: An Equipment model instance.

        Returns:
            RedundancyResult dictionary.
        """
        installed = equipment.quantity_installed or 0
        required = equipment.quantity_required or 0
        standby = equipment.standby_quantity or 0

        # Redundancy ratio = (installed - required) / required
        #   0.0 = exactly meets requirement
        #   > 0 = surplus
        #   < 0 = deficit (shouldn't happen with valid data)
        if required > 0:
            redundancy_ratio = max((installed - required) / required, 0.0)
        else:
            redundancy_ratio = 0.0

        redundancy_percentage = round(redundancy_ratio * 100, 1)

        # Classify redundancy status
        if required == 0 and installed == 0:
            status = "not_applicable"
        elif standby >= required and required > 0:
            status = "fully_redundant"
        elif standby > 0:
            status = "partially_redundant"
        elif installed > required:
            status = "no_redundancy"  # surplus installed but no designated standby
        elif installed == required:
            status = "over_specified"  # exactly meets requirement, no surplus
        else:
            status = "deficit"

        # --- Operational risk score (0 = no risk, 100 = highest risk) ---
        # Base risk inversely proportional to redundancy
        if redundancy_ratio >= 1.0:
            base_risk = 5.0
        elif redundancy_ratio >= 0.5:
            base_risk = 15.0
        elif redundancy_ratio > 0:
            base_risk = 30.0
        elif standby > 0:
            base_risk = 25.0
        else:
            base_risk = 50.0  # no surplus, no standby

        # Adjust by shutdown impact
        shutdown_factor = cls.SHUTDOWN_RISK_MAP.get(
            getattr(equipment, "shutdown_impact", "no_immediate_impact"), 0.1
        )
        risk_score = min(base_risk + (shutdown_factor * 50), 100.0)
        risk_score = round(risk_score, 2)

        # Map risk score → level
        if risk_score >= 75:
            operational_risk = "critical"
        elif risk_score >= 50:
            operational_risk = "high"
        elif risk_score >= 25:
            operational_risk = "medium"
        else:
            operational_risk = "low"

        return RedundancyResult(
            installed_quantity=installed,
            required_quantity=required,
            standby_quantity=standby,
            redundancy_ratio=redundancy_ratio,
            redundancy_percentage=redundancy_percentage,
            status=status,
            operational_risk=operational_risk,
            risk_score=risk_score,
        )


# ---------------------------------------------------------------------------
# CriticalityEngine
# ---------------------------------------------------------------------------

class CriticalityEngine:
    """Weighted criticality scoring engine.

    All weights come from a CriticalityWeightConfig instance.
    Individual factor scores are normalised to 0–100 before weighting.
    """

    # Default config (used only when no config is active)
    DEFAULT_WEIGHTS = {
        "shutdown": 30,
        "safety": 25,
        "production": 20,
        "redundancy": 10,
        "lead_time": 15,
    }

    # Shutdown impact → score (0–100)
    SHUTDOWN_SCORES: dict[str, float] = {
        "safety_critical": 100.0,
        "immediate_shutdown": 90.0,
        "environmental_critical": 85.0,
        "shutdown_within_hours": 70.0,
        "production_reduction": 40.0,
        "no_immediate_impact": 5.0,
    }

    @classmethod
    def get_active_config(cls) -> CriticalityWeightConfig:
        """Return the active weight configuration, or create a default."""
        config = CriticalityWeightConfig.objects.filter(active=True).first()
        if config is None:
            config = CriticalityWeightConfig.objects.create(
                name="System Default",
                description="Auto-created default criticality weights",
                **{f"{k}_weight": v for k, v in cls.DEFAULT_WEIGHTS.items()},
            )
        return config

    @classmethod
    def _score_shutdown(cls, shutdown_impact: str) -> float:
        """Score shutdown impact factor (0–100)."""
        return cls.SHUTDOWN_SCORES.get(shutdown_impact, 5.0)

    @classmethod
    def _score_safety(cls, safety_impact: bool) -> float:
        """Score safety impact factor (0–100)."""
        return 100.0 if safety_impact else 0.0

    @classmethod
    def _score_production(cls, production_impact: bool) -> float:
        """Score production impact factor (0–100)."""
        return 100.0 if production_impact else 0.0

    @classmethod
    def _score_redundancy(cls, redundancy_result: RedundancyResult) -> float:
        """Score redundancy factor (0–100, higher = less redundancy = more risk).

        Invert so that 0% redundancy → score 100 (high risk).
        """
        return max(100.0 - redundancy_result["redundancy_percentage"], 0.0)

    @classmethod
    def _score_lead_time(cls, lead_time_days: int, max_lead_time: int = 180) -> float:
        """Score lead-time factor (0–100).

        Longer lead time → higher score (more critical to have in stock).
        """
        if max_lead_time <= 0:
            return 0.0
        return min((lead_time_days / max_lead_time) * 100.0, 100.0)

    @classmethod
    def calculate_for_spare_part(cls, spare_part, config=None) -> CriticalityResult:
        """Calculate weighted criticality score for a spare part.

        Args:
            spare_part: A SparePart instance.
            config: Optional CriticalityWeightConfig. Uses active config if None.

        Returns:
            CriticalityResult dictionary.
        """
        if config is None:
            config = cls.get_active_config()

        # Get equipment redundancy if available
        redundancy = {"redundancy_percentage": 0.0, "redundancy_ratio": 0.0}
        equipment = None
        if (
            hasattr(spare_part, "component")
            and spare_part.component
            and hasattr(spare_part.component, "equipment")
            and spare_part.component.equipment
        ):
            equipment = spare_part.component.equipment
            redundancy = RedundancyEngine.calculate(equipment)

        # Individual factor scores (0–100)
        factors: dict[str, float] = {
            "shutdown": cls._score_shutdown(
                getattr(spare_part, "shutdown_impact", "no_immediate_impact")
            ),
            "safety": cls._score_safety(
                getattr(spare_part, "safety_impact", False)
            ),
            "production": cls._score_production(
                getattr(spare_part, "production_impact", False)
            ),
            "redundancy": cls._score_redundancy(
                RedundancyResult(
                    installed_quantity=getattr(equipment, "quantity_installed", 0) if equipment else 0,
                    required_quantity=getattr(equipment, "quantity_required", 1) if equipment else 1,
                    standby_quantity=getattr(equipment, "standby_quantity", 0) if equipment else 0,
                    redundancy_ratio=redundancy.get("redundancy_ratio", 0.0),
                    redundancy_percentage=redundancy.get("redundancy_percentage", 0.0),
                    status="unknown",
                    operational_risk="unknown",
                    risk_score=0.0,
                )
            ),
            "lead_time": cls._score_lead_time(
                getattr(spare_part, "lead_time_days", 0)
            ),
        }

        # Weighted sum
        total_weight = config.total_weight
        if total_weight == 0:
            overall_score = 0.0
        else:
            overall_score = (
                factors["shutdown"] * config.shutdown_weight
                + factors["safety"] * config.safety_weight
                + factors["production"] * config.production_weight
                + factors["redundancy"] * config.redundancy_weight
                + factors["lead_time"] * config.lead_time_weight
            ) / total_weight

        overall_score = round(min(overall_score, 100.0), 2)
        level = config.score_to_level(overall_score)

        return CriticalityResult(
            overall_score=overall_score,
            level=level,
            factors=factors,
            config_name=config.name,
        )

    @classmethod
    def calculate_for_equipment(cls, equipment, config=None) -> CriticalityResult:
        """Calculate weighted criticality score for a piece of equipment.

        Equipment criticality uses the equipment's own attributes
        plus its redundancy status.
        """
        if config is None:
            config = cls.get_active_config()

        redundancy = RedundancyEngine.calculate(equipment)

        factors: dict[str, float] = {
            "shutdown": cls._score_shutdown(
                getattr(equipment, "shutdown_impact", "no_immediate_impact")
            ),
            "safety": 50.0,  # Equipment-level safety is moderate by default
            "production": 50.0,  # Equipment-level production is moderate
            "redundancy": cls._score_redundancy(redundancy),
            "lead_time": 30.0,  # Equipment lead time is a moderate default
        }

        total_weight = config.total_weight
        if total_weight == 0:
            overall_score = 0.0
        else:
            overall_score = (
                factors["shutdown"] * config.shutdown_weight
                + factors["safety"] * config.safety_weight
                + factors["production"] * config.production_weight
                + factors["redundancy"] * config.redundancy_weight
                + factors["lead_time"] * config.lead_time_weight
            ) / total_weight

        overall_score = round(min(overall_score, 100.0), 2)
        level = config.score_to_level(overall_score)

        return CriticalityResult(
            overall_score=overall_score,
            level=level,
            factors=factors,
            config_name=config.name,
        )


# ---------------------------------------------------------------------------
# RiskEngine
# ---------------------------------------------------------------------------

class RiskEngine:
    """Holistic risk assessment combining redundancy, criticality, and procurement.

    Produces three sub-risks:
    - Operational risk: from equipment redundancy
    - Spare risk: from spare-part availability / criticality
    - Procurement risk: from lead time and stock coverage

    The overall risk is the worst of the three sub-risks.
    """

    @classmethod
    def _assess_spare_risk(cls, spare_part) -> dict[str, Any]:
        """Assess spare-part risk based on stock vs. requirement.

        Returns a dict with risk_level, score, and factor details.
        """
        from apps.inventory.models import Inventory

        required = getattr(spare_part, "required_quantity", 0) or 0
        available = 0
        inventory_records = Inventory.objects.filter(spare_part=spare_part)
        for inv in inventory_records:
            available += inv.available_quantity

        if required == 0:
            shortage = 0
            coverage_pct = 100.0
        else:
            shortage = max(required - available, 0)
            coverage_pct = min((available / required) * 100.0, 100.0) if required > 0 else 100.0

        # Risk score based on coverage
        if coverage_pct >= 100:
            score = 5.0
        elif coverage_pct >= 75:
            score = 25.0
        elif coverage_pct >= 50:
            score = 50.0
        elif coverage_pct >= 25:
            score = 75.0
        elif available > 0:
            score = 90.0
        else:
            score = 100.0  # completely out of stock

        # Adjust by criticality
        criticality = getattr(spare_part, "criticality_level", None)
        if criticality and hasattr(criticality, "score"):
            # Lower score = more critical → amplify risk
            multiplier = 1.0 + ((5 - criticality.score) / 5.0)
            score = min(score * multiplier, 100.0)

        # Adjust by safety/production impact
        if getattr(spare_part, "safety_impact", False):
            score = min(score * 1.2, 100.0)
        if getattr(spare_part, "production_impact", False):
            score = min(score * 1.15, 100.0)

        score = round(score, 2)

        if score >= 75:
            level = "critical"
        elif score >= 50:
            level = "high"
        elif score >= 25:
            level = "medium"
        else:
            level = "low"

        return {
            "risk_level": level,
            "score": score,
            "required_quantity": required,
            "available_quantity": available,
            "shortage": shortage,
            "coverage_percentage": round(coverage_pct, 1),
        }

    @classmethod
    def _assess_procurement_risk(cls, spare_part) -> dict[str, Any]:
        """Assess procurement risk from lead time and supplier availability.

        Returns a dict with risk_level, score, and factor details.
        """
        lead_time = getattr(spare_part, "lead_time_days", 0) or 0
        has_supplier = getattr(spare_part, "preferred_supplier", None) is not None

        # Lead-time score (longer = higher risk)
        lt_score = min((lead_time / 180) * 100, 100.0) if lead_time > 0 else 0.0

        # Supplier availability penalty
        supplier_penalty = 0.0 if has_supplier else 25.0

        score = min(lt_score + supplier_penalty, 100.0)
        score = round(score, 2)

        if score >= 75:
            level = "critical"
        elif score >= 50:
            level = "high"
        elif score >= 25:
            level = "medium"
        else:
            level = "low"

        return {
            "risk_level": level,
            "score": score,
            "lead_time_days": lead_time,
            "has_preferred_supplier": has_supplier,
        }

    @classmethod
    def _worst_level(cls, *levels: str) -> str:
        """Return the worst (highest severity) of multiple risk levels."""
        priority = {"critical": 4, "high": 3, "medium": 2, "low": 1}
        worst = "low"
        for level in levels:
            if priority.get(level, 0) > priority.get(worst, 0):
                worst = level
        return worst

    @classmethod
    def _level_to_score(cls, level: str) -> float:
        """Map a risk level to a representative score."""
        return {"critical": 90.0, "high": 65.0, "medium": 40.0, "low": 10.0}.get(level, 50.0)

    @classmethod
    def assess_spare_part(cls, spare_part, config=None, user=None) -> RiskAssessmentResult:
        """Full risk assessment for a spare part.

        Combines:
        - Operational risk (from equipment redundancy)
        - Spare risk (from stock vs requirement)
        - Procurement risk (from lead time / supplier)
        - Criticality (from configurable weighted score)
        """
        if config is None:
            config = CriticalityEngine.get_active_config()

        # --- Operational risk (via equipment) ---
        operational_risk_result: RedundancyResult | None = None
        if (
            hasattr(spare_part, "component")
            and spare_part.component
            and hasattr(spare_part.component, "equipment")
            and spare_part.component.equipment
        ):
            operational_risk_result = RedundancyEngine.calculate(
                spare_part.component.equipment
            )

        operational_risk: dict[str, Any] = (
            {
                "risk_level": operational_risk_result["operational_risk"],
                "score": operational_risk_result["risk_score"],
                **operational_risk_result,
            }
            if operational_risk_result
            else {"risk_level": "medium", "score": 50.0, "note": "No equipment linked"}
        )

        # --- Spare risk ---
        spare_risk = cls._assess_spare_risk(spare_part)

        # --- Procurement risk ---
        procurement_risk = cls._assess_procurement_risk(spare_part)

        # --- Overall = worst of the three + criticality adjustment ---
        crit_result = CriticalityEngine.calculate_for_spare_part(spare_part, config)
        worst = cls._worst_level(
            operational_risk["risk_level"],
            spare_risk["risk_level"],
            procurement_risk["risk_level"],
        )
        overall_score = round(
            max(
                cls._level_to_score(worst),
                crit_result["overall_score"],
            ),
            2,
        )
        overall_level = config.score_to_level(overall_score)

        # Build full factors dict
        factors = {
            "criticality": crit_result["factors"],
            "criticality_score": crit_result["overall_score"],
            "operational": operational_risk,
            "spare": spare_risk,
            "procurement": procurement_risk,
        }

        # --- Persist assessment ---
        assessment = RiskAssessment(
            target_type="spare_part",
            spare_part=spare_part,
            risk_type="overall",
            risk_level=overall_level,
            score=overall_score,
            factors=factors,
            config_used=config,
            assessed_by=user,
        )
        assessment.clean()
        assessment.save()

        return RiskAssessmentResult(
            target_type="spare_part",
            operational_risk=operational_risk_result or RedundancyResult(
                installed_quantity=0,
                required_quantity=0,
                standby_quantity=0,
                redundancy_ratio=0.0,
                redundancy_percentage=0.0,
                status="unknown",
                operational_risk="unknown",
                risk_score=0.0,
            ),
            spare_risk=spare_risk,
            procurement_risk=procurement_risk,
            overall_score=overall_score,
            overall_level=overall_level,
            factors=factors,
        )

    @classmethod
    def assess_equipment(cls, equipment, config=None, user=None) -> RiskAssessmentResult:
        """Full risk assessment for a piece of equipment.

        Aggregates all spare-part risks under this equipment and
        combines with redundancy and equipment-level criticality.
        """
        if config is None:
            config = CriticalityEngine.get_active_config()

        # --- Redundancy / operational risk ---
        redundancy_result = RedundancyEngine.calculate(equipment)
        operational_risk: dict[str, Any] = {
            "risk_level": redundancy_result["operational_risk"],
            "score": redundancy_result["risk_score"],
            **redundancy_result,
        }

        # --- Aggregate spare risks from all components' spare parts ---
        from apps.spare_parts.models import SparePart

        spare_parts = SparePart.objects.filter(
            component__equipment=equipment
        ).select_related("criticality_level", "preferred_supplier")

        spare_risks: list[dict[str, Any]] = []
        worst_spare_level = "low"
        for sp in spare_parts:
            sr = cls._assess_spare_risk(sp)
            spare_risks.append({"part_number": sp.part_number, **sr})
            worst_spare_level = cls._worst_level(worst_spare_level, sr["risk_level"])

        spare_risk_aggregate: dict[str, Any] = {
            "risk_level": worst_spare_level,
            "score": cls._level_to_score(worst_spare_level),
            "spare_parts_count": len(spare_risks),
            "details": spare_risks,
        }

        # --- Procurement risk (aggregate from all spare parts) ---
        worst_procurement_level = "low"
        procurement_details: list[dict[str, Any]] = []
        for sp in spare_parts:
            pr = cls._assess_procurement_risk(sp)
            procurement_details.append({"part_number": sp.part_number, **pr})
            worst_procurement_level = cls._worst_level(
                worst_procurement_level, pr["risk_level"]
            )

        procurement_risk: dict[str, Any] = {
            "risk_level": worst_procurement_level,
            "score": cls._level_to_score(worst_procurement_level),
            "details": procurement_details,
        }

        # --- Equipment-level criticality ---
        crit_result = CriticalityEngine.calculate_for_equipment(equipment, config)

        # --- Overall ---
        worst = cls._worst_level(
            operational_risk["risk_level"],
            spare_risk_aggregate["risk_level"],
            procurement_risk["risk_level"],
        )
        overall_score = round(
            max(cls._level_to_score(worst), crit_result["overall_score"]),
            2,
        )
        overall_level = config.score_to_level(overall_score)

        factors = {
            "criticality": crit_result["factors"],
            "criticality_score": crit_result["overall_score"],
            "operational": operational_risk,
            "spare": spare_risk_aggregate,
            "procurement": procurement_risk,
        }

        # --- Persist ---
        assessment = RiskAssessment(
            target_type="equipment",
            equipment=equipment,
            risk_type="overall",
            risk_level=overall_level,
            score=overall_score,
            factors=factors,
            config_used=config,
            assessed_by=user,
        )
        assessment.clean()
        assessment.save()

        return RiskAssessmentResult(
            target_type="equipment",
            operational_risk=redundancy_result,
            spare_risk=spare_risk_aggregate,
            procurement_risk=procurement_risk,
            overall_score=overall_score,
            overall_level=overall_level,
            factors=factors,
        )
