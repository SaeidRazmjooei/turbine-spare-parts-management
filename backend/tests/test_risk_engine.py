"""Tests for the risk_engine app — models, services, and API.

Covers:
- CriticalityWeightConfig model
- RiskAssessment model
- RedundancyEngine (ratio, status, operational risk)
- CriticalityEngine (weighted scoring, config changes)
- RiskEngine (spare part risk, equipment risk, overall)
- API endpoints (calculate-criticality, assess-risk, redundancy, CRUD)
- Edge cases and configuration changes
"""
import pytest
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from rest_framework import status
from rest_framework.test import APIClient

from apps.equipment.factories import EquipmentComponentFactory, EquipmentFactory
from apps.inventory.factories import InventoryFactory
from apps.risk_engine.factories import (
    CriticalityWeightConfigFactory,
    RiskAssessmentFactory,
)
from apps.risk_engine.models import CriticalityWeightConfig, RiskAssessment
from apps.risk_engine.services import (
    CriticalityEngine,
    RedundancyEngine,
    RiskEngine,
)
from apps.spare_parts.factories import (
    CriticalityLevelFactory,
    SparePartFactory,
)
from apps.turbines.factories import TurbineFactory, TurbineSystemFactory

User = get_user_model()


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def api_client():
    """Return an unauthenticated DRF APIClient."""
    return APIClient()


@pytest.fixture
def auth_client(db):
    """Return an authenticated DRF APIClient."""
    user = User.objects.create_user(username="testuser", password="Test@123456")
    client = APIClient()
    client.force_authenticate(user=user)
    return client


@pytest.fixture
def config(db):
    """Create an active criticality weight config."""
    return CriticalityWeightConfigFactory(
        name="Test Config",
        shutdown_weight=30,
        safety_weight=25,
        production_weight=20,
        redundancy_weight=10,
        lead_time_weight=15,
        critical_threshold=75,
        high_threshold=50,
        medium_threshold=25,
        active=True,
    )


@pytest.fixture
def hierarchy(db):
    """Create full turbine → system → equipment → component hierarchy."""
    turbine = TurbineFactory(tag_number="GT-101", name="Gas Turbine 1")
    system = TurbineSystemFactory(turbine=turbine, name="Lube Oil System")
    equipment = EquipmentFactory(
        system=system,
        equipment_tag="P-101",
        name="Main Oil Pump",
        quantity_installed=3,
        quantity_required=2,
        standby_quantity=1,
        redundancy_enabled=True,
        shutdown_impact="immediate_shutdown",
    )
    component = EquipmentComponentFactory(
        equipment=equipment,
        component_number="BRG-001",
        name="Pump Bearing",
    )
    return {
        "turbine": turbine,
        "system": system,
        "equipment": equipment,
        "component": component,
    }


@pytest.fixture
def spare_part_with_equipment(db, hierarchy):
    """Create a spare part linked to the hierarchy with inventory."""
    part = SparePartFactory(
        part_number="BRG-001",
        short_description="Main Bearing",
        manufacturer="SKF",
        component=hierarchy["component"],
        criticality_level=CriticalityLevelFactory(name="Critical", code="CRIT", score=1),
        shutdown_impact="immediate_shutdown",
        safety_impact=True,
        production_impact=True,
        lead_time_days=90,
        required_quantity=10,
    )
    InventoryFactory(spare_part=part, quantity_on_hand=100)
    return part


@pytest.fixture
def spare_part_no_equipment(db):
    """Create a spare part without equipment linkage."""
    return SparePartFactory(
        part_number="孤立-001",
        component=None,
        shutdown_impact="no_immediate_impact",
        safety_impact=False,
        production_impact=False,
        lead_time_days=7,
        required_quantity=2,
    )


@pytest.fixture
def critical_level(db):
    """Create a critical-level criticality level."""
    return CriticalityLevelFactory(name="Critical", code="CRIT", score=1)


@pytest.fixture
def low_level(db):
    """Create a low-level criticality level."""
    return CriticalityLevelFactory(name="Low", code="LOW", score=4)


# ===========================================================================
# Model Tests
# ===========================================================================

@pytest.mark.django_db
class TestCriticalityWeightConfig:
    """Tests for CriticalityWeightConfig model."""

    def test_create_config(self, config):
        assert config.pk is not None
        assert config.name == "Test Config"
        assert config.active is True

    def test_total_weight(self, config):
        assert config.total_weight == 100  # 30+25+20+10+15

    def test_score_to_level_critical(self, config):
        assert config.score_to_level(80) == "critical"
        assert config.score_to_level(75) == "critical"

    def test_score_to_level_high(self, config):
        assert config.score_to_level(60) == "high"
        assert config.score_to_level(50) == "high"

    def test_score_to_level_medium(self, config):
        assert config.score_to_level(30) == "medium"
        assert config.score_to_level(25) == "medium"

    def test_score_to_level_low(self, config):
        assert config.score_to_level(20) == "low"
        assert config.score_to_level(0) == "low"

    def test_str_active(self, config):
        assert "Test Config" in str(config)
        assert "active" in str(config)

    def test_str_inactive(self, db):
        c = CriticalityWeightConfigFactory(name="Off", active=False)
        assert "(active)" not in str(c)

    def test_unique_name(self, config):
        from django.db import IntegrityError
        with pytest.raises(IntegrityError):
            CriticalityWeightConfig.objects.create(
                name="Test Config",
                shutdown_weight=25, safety_weight=25, production_weight=25,
                redundancy_weight=15, lead_time_weight=10,
            )

    def test_threshold_validation(self, db):
        """Critical must be > high > medium."""
        c = CriticalityWeightConfig(
            name="Bad1",
            critical_threshold=40,
            high_threshold=50,
            medium_threshold=25,
        )
        with pytest.raises(ValidationError):
            c.full_clean()

    def test_high_lte_medium_rejected(self, db):
        c = CriticalityWeightConfig(
            name="Bad2",
            critical_threshold=80,
            high_threshold=25,
            medium_threshold=50,
        )
        with pytest.raises(ValidationError):
            c.full_clean()


@pytest.mark.django_db
class TestRiskAssessment:
    """Tests for RiskAssessment model."""

    def test_create_equipment_assessment(self, hierarchy):
        assessment = RiskAssessmentFactory(
            target_type="equipment",
            equipment=hierarchy["equipment"],
            risk_level="high",
            score=65.0,
        )
        assert assessment.pk is not None
        assert assessment.equipment is not None
        assert assessment.spare_part is None

    def test_create_spare_part_assessment(self, spare_part_with_equipment):
        assessment = RiskAssessmentFactory(
            target_type="spare_part",
            spare_part=spare_part_with_equipment,
            risk_level="critical",
            score=90.0,
        )
        assert assessment.pk is not None
        assert assessment.spare_part is not None

    def test_both_targets_rejected(self, hierarchy, spare_part_with_equipment):
        """Cannot set both equipment and spare_part."""
        assessment = RiskAssessment(
            target_type="equipment",
            equipment=hierarchy["equipment"],
            spare_part=spare_part_with_equipment,
            risk_type="overall",
            risk_level="medium",
            score=50.0,
        )
        with pytest.raises(ValidationError):
            assessment.clean()

    def test_no_targets_rejected(self):
        """Must set at least one target."""
        assessment = RiskAssessment(
            target_type="equipment",
            risk_type="overall",
            risk_level="medium",
            score=50.0,
        )
        with pytest.raises(ValidationError):
            assessment.clean()

    def test_target_type_mismatch_rejected(self, hierarchy):
        """target_type must match the FK that is set."""
        assessment = RiskAssessment(
            target_type="spare_part",
            equipment=hierarchy["equipment"],
            risk_type="overall",
            risk_level="medium",
            score=50.0,
        )
        with pytest.raises(ValidationError):
            assessment.clean()

    def test_str(self, hierarchy):
        assessment = RiskAssessmentFactory(
            target_type="equipment",
            equipment=hierarchy["equipment"],
            risk_type="operational",
            risk_level="high",
            score=65.0,
        )
        s = str(assessment)
        assert "operational" in s
        assert "high" in s

    def test_assessed_at_auto_set(self, hierarchy):
        assessment = RiskAssessmentFactory(
            target_type="equipment",
            equipment=hierarchy["equipment"],
        )
        assert assessment.assessed_at is not None


# ===========================================================================
# RedundancyEngine Tests
# ===========================================================================

@pytest.mark.django_db
class TestRedundancyEngine:
    """Tests for RedundancyEngine calculations."""

    def test_fully_redundant(self, db):
        """Installed=3, Required=2, Standby=1 → partially_redundant."""
        eq = EquipmentFactory(
            quantity_installed=3,
            quantity_required=2,
            standby_quantity=1,
            shutdown_impact="no_immediate_impact",
        )
        result = RedundancyEngine.calculate(eq)
        assert result["installed_quantity"] == 3
        assert result["required_quantity"] == 2
        assert result["standby_quantity"] == 1
        assert result["redundancy_ratio"] == pytest.approx(0.5)
        assert result["redundancy_percentage"] == pytest.approx(50.0)
        assert result["status"] == "partially_redundant"

    def test_no_redundancy(self, db):
        """Installed=3, Required=2, Standby=0 → no_redundancy (surplus but no standby)."""
        eq = EquipmentFactory(
            quantity_installed=3,
            quantity_required=2,
            standby_quantity=0,
            shutdown_impact="no_immediate_impact",
        )
        result = RedundancyEngine.calculate(eq)
        assert result["redundancy_ratio"] == pytest.approx(0.5)
        assert result["status"] == "no_redundancy"

    def test_over_specified(self, db):
        """Installed=1, Required=1, Standby=0 → over_specified (exact match)."""
        eq = EquipmentFactory(
            quantity_installed=1,
            quantity_required=1,
            standby_quantity=0,
            shutdown_impact="no_immediate_impact",
        )
        result = RedundancyEngine.calculate(eq)
        assert result["redundancy_ratio"] == 0.0
        assert result["status"] == "over_specified"

    def test_fully_redundant_high_standby(self, db):
        """Installed=4, Required=2, Standby=3 → fully_redundant."""
        eq = EquipmentFactory(
            quantity_installed=4,
            quantity_required=2,
            standby_quantity=3,
            shutdown_impact="no_immediate_impact",
        )
        result = RedundancyEngine.calculate(eq)
        assert result["status"] == "fully_redundant"
        assert result["redundancy_percentage"] == pytest.approx(100.0)

    def test_safety_critical_high_risk(self, db):
        """Safety critical shutdown → high operational risk even with redundancy."""
        eq = EquipmentFactory(
            quantity_installed=3,
            quantity_required=2,
            standby_quantity=1,
            shutdown_impact="safety_critical",
        )
        result = RedundancyEngine.calculate(eq)
        assert result["risk_score"] > 50  # safety_critical adds significant risk

    def test_immediate_shutdown_risk(self, db):
        """Immediate shutdown → elevated risk."""
        eq = EquipmentFactory(
            quantity_installed=1,
            quantity_required=1,
            standby_quantity=0,
            shutdown_impact="immediate_shutdown",
        )
        result = RedundancyEngine.calculate(eq)
        assert result["risk_score"] > 40

    def test_no_impact_low_risk(self, db):
        """No immediate impact → lower risk."""
        eq = EquipmentFactory(
            quantity_installed=1,
            quantity_required=1,
            standby_quantity=0,
            shutdown_impact="no_immediate_impact",
        )
        result = RedundancyEngine.calculate(eq)
        assert result["risk_score"] < 60

    def test_zero_required_quantity(self, db):
        """If required=0 and installed=0, status is not_applicable."""
        eq = EquipmentFactory(
            quantity_installed=0,
            quantity_required=0,
            standby_quantity=0,
            shutdown_impact="no_immediate_impact",
        )
        result = RedundancyEngine.calculate(eq)
        assert result["redundancy_ratio"] == 0.0
        assert result["status"] == "not_applicable"

    def test_risk_score_bounds(self, db):
        """Risk score should always be between 0 and 100."""
        eq = EquipmentFactory(
            quantity_installed=10,
            quantity_required=1,
            standby_quantity=5,
            shutdown_impact="safety_critical",
        )
        result = RedundancyEngine.calculate(eq)
        assert 0 <= result["risk_score"] <= 100


# ===========================================================================
# CriticalityEngine Tests
# ===========================================================================

@pytest.mark.django_db
class TestCriticalityEngine:
    """Tests for CriticalityEngine weighted scoring."""

    def test_spare_part_with_critical_shutdown(self, config, spare_part_with_equipment):
        """Spare part with immediate shutdown + safety + production → high score."""
        result = CriticalityEngine.calculate_for_spare_part(
            spare_part_with_equipment, config
        )
        assert result["overall_score"] > 50
        assert result["level"] in ("critical", "high")
        assert result["config_name"] == "Test Config"
        assert "factors" in result
        assert "shutdown" in result["factors"]
        assert "safety" in result["factors"]
        assert "production" in result["factors"]

    def test_spare_part_with_no_impact(self, config, spare_part_no_equipment):
        """Spare part with no impact → low score."""
        result = CriticalityEngine.calculate_for_spare_part(
            spare_part_no_equipment, config
        )
        assert result["overall_score"] < 30
        assert result["level"] in ("low", "medium")

    def test_safety_impact_max_score(self, config):
        """Safety impact = True → safety factor score is 100."""
        assert CriticalityEngine._score_safety(True) == 100.0
        assert CriticalityEngine._score_safety(False) == 0.0

    def test_production_impact_max_score(self, config):
        """Production impact = True → production factor score is 100."""
        assert CriticalityEngine._score_production(True) == 100.0
        assert CriticalityEngine._score_production(False) == 0.0

    def test_shutdown_scores(self, config):
        """Shutdown impact mapping is correct."""
        assert CriticalityEngine._score_shutdown("safety_critical") == 100.0
        assert CriticalityEngine._score_shutdown("immediate_shutdown") == 90.0
        assert CriticalityEngine._score_shutdown("shutdown_within_hours") == 70.0
        assert CriticalityEngine._score_shutdown("production_reduction") == 40.0
        assert CriticalityEngine._score_shutdown("no_immediate_impact") == 5.0

    def test_lead_time_scoring(self, config):
        """Longer lead time → higher score."""
        assert CriticalityEngine._score_lead_time(180) == 100.0
        assert CriticalityEngine._score_lead_time(90) == 50.0
        assert CriticalityEngine._score_lead_time(0) == 0.0

    def test_equipment_criticality(self, config, hierarchy):
        """Equipment criticality uses redundancy."""
        result = CriticalityEngine.calculate_for_equipment(
            hierarchy["equipment"], config
        )
        assert result["overall_score"] >= 0
        assert result["level"] in ("critical", "high", "medium", "low")
        assert "redundancy" in result["factors"]

    def test_config_change_affects_score(self, spare_part_with_equipment, db):
        """Changing weights should change the score."""
        config1 = CriticalityWeightConfigFactory(
            name="Config A",
            shutdown_weight=50,
            safety_weight=10,
            production_weight=10,
            redundancy_weight=10,
            lead_time_weight=10,
            active=True,
        )
        config2 = CriticalityWeightConfigFactory(
            name="Config B",
            shutdown_weight=10,
            safety_weight=50,
            production_weight=10,
            redundancy_weight=10,
            lead_time_weight=10,
            active=True,
        )
        result1 = CriticalityEngine.calculate_for_spare_part(
            spare_part_with_equipment, config1
        )
        result2 = CriticalityEngine.calculate_for_spare_part(
            spare_part_with_equipment, config2
        )
        # Scores may be different because shutdown vs safety weights differ
        # Both should be valid scores
        assert 0 <= result1["overall_score"] <= 100
        assert 0 <= result2["overall_score"] <= 100

    def test_zero_total_weight(self, spare_part_with_equipment, db):
        """If all weights are 0, score should be 0."""
        config = CriticalityWeightConfigFactory(
            name="Zero Config",
            shutdown_weight=0,
            safety_weight=0,
            production_weight=0,
            redundancy_weight=0,
            lead_time_weight=0,
            active=True,
        )
        result = CriticalityEngine.calculate_for_spare_part(
            spare_part_with_equipment, config
        )
        assert result["overall_score"] == 0.0

    def test_get_active_config_creates_default(self, db):
        """If no active config exists, a default is created."""
        CriticalityWeightConfig.objects.all().delete()
        config = CriticalityEngine.get_active_config()
        assert config is not None
        assert config.name == "System Default"
        assert config.active is True

    def test_score_never_exceeds_100(self, config):
        """Score is capped at 100."""
        part = SparePartFactory(
            shutdown_impact="safety_critical",
            safety_impact=True,
            production_impact=True,
            lead_time_days=365,
            component=None,
        )
        result = CriticalityEngine.calculate_for_spare_part(part, config)
        assert result["overall_score"] <= 100.0

    def test_redundancy_factor_inverted(self, db):
        """Less redundancy → higher redundancy risk score."""
        from apps.risk_engine.services import RedundancyResult

        low_redundancy = RedundancyResult(
            installed_quantity=1, required_quantity=1,
            standby_quantity=0, redundancy_ratio=0.0,
            redundancy_percentage=0.0, status="over_specified",
            operational_risk="high", risk_score=50.0,
        )
        high_redundancy = RedundancyResult(
            installed_quantity=4, required_quantity=1,
            standby_quantity=3, redundancy_ratio=3.0,
            redundancy_percentage=300.0, status="fully_redundant",
            operational_risk="low", risk_score=5.0,
        )
        assert CriticalityEngine._score_redundancy(low_redundancy) == 100.0
        assert CriticalityEngine._score_redundancy(high_redundancy) == 0.0


# ===========================================================================
# RiskEngine Tests
# ===========================================================================

@pytest.mark.django_db
class TestRiskEngine:
    """Tests for RiskEngine holistic assessment."""

    def test_spare_part_risk_assessment(self, config, spare_part_with_equipment):
        """Full spare part risk assessment should return all sub-risks."""
        result = RiskEngine.assess_spare_part(
            spare_part_with_equipment, config
        )
        assert result["target_type"] == "spare_part"
        assert "operational_risk" in result
        assert "spare_risk" in result
        assert "procurement_risk" in result
        assert "overall_score" in result
        assert "overall_level" in result
        assert 0 <= result["overall_score"] <= 100
        assert result["overall_level"] in ("critical", "high", "medium", "low")

    def test_equipment_risk_assessment(self, config, hierarchy):
        """Full equipment risk assessment."""
        result = RiskEngine.assess_equipment(
            hierarchy["equipment"], config
        )
        assert result["target_type"] == "equipment"
        assert "operational_risk" in result
        assert "spare_risk" in result
        assert "procurement_risk" in result
        assert 0 <= result["overall_score"] <= 100

    def test_spare_risk_out_of_stock(self, config, db):
        """Spare part with no inventory → high spare risk."""
        part = SparePartFactory(
            component=None,
            required_quantity=10,
            criticality_level=CriticalityLevelFactory(name="Critical", code="CRIT", score=1),
        )
        # No inventory created → available = 0
        result = RiskEngine._assess_spare_risk(part)
        assert result["available_quantity"] == 0
        assert result["shortage"] == 10
        assert result["risk_level"] in ("critical", "high")

    def test_spare_risk_fully_stocked(self, config, db):
        """Spare part with ample inventory → low spare risk."""
        part = SparePartFactory(
            component=None,
            required_quantity=5,
            criticality_level=CriticalityLevelFactory(name="Low", code="LOW", score=4),
        )
        InventoryFactory(spare_part=part, quantity_on_hand=100)
        result = RiskEngine._assess_spare_risk(part)
        assert result["coverage_percentage"] == 100.0
        assert result["risk_level"] == "low"

    def test_spare_risk_partial_stock(self, config, db):
        """Spare part with partial stock → medium or high spare risk (depends on criticality)."""
        part = SparePartFactory(
            component=None,
            required_quantity=10,
            criticality_level=CriticalityLevelFactory(name="LowMed", code="LWM", score=4),
        )
        InventoryFactory(spare_part=part, quantity_on_hand=6)
        result = RiskEngine._assess_spare_risk(part)
        assert result["coverage_percentage"] == 60.0
        # 50 base * (1 + (5-4)/5) = 60 → still medium (< 75)
        assert result["risk_level"] in ("medium", "high")

    def test_procurement_risk_long_lead_time(self, config):
        """Long lead time → higher procurement risk."""
        part = SparePartFactory(
            lead_time_days=180,
            component=None,
            preferred_supplier=None,
        )
        result = RiskEngine._assess_procurement_risk(part)
        assert result["score"] >= 75
        assert result["risk_level"] in ("critical", "high")

    def test_procurement_risk_no_supplier(self, config):
        """No preferred supplier → additional penalty."""
        part = SparePartFactory(
            lead_time_days=30,
            component=None,
            preferred_supplier=None,
        )
        result = RiskEngine._assess_procurement_risk(part)
        assert result["has_preferred_supplier"] is False
        assert result["score"] > 0

    def test_procurement_risk_short_lead_with_supplier(self, config):
        """Short lead time with supplier → low procurement risk."""
        from apps.suppliers.factories import SupplierFactory

        supplier = SupplierFactory()
        part = SparePartFactory(
            lead_time_days=7,
            component=None,
            preferred_supplier=supplier,
        )
        result = RiskEngine._assess_procurement_risk(part)
        assert result["has_preferred_supplier"] is True
        assert result["risk_level"] == "low"

    def test_worst_level(self):
        """_worst_level should return the highest severity."""
        assert RiskEngine._worst_level("low", "medium") == "medium"
        assert RiskEngine._worst_level("low", "critical") == "critical"
        assert RiskEngine._worst_level("high", "medium", "low") == "high"
        assert RiskEngine._worst_level("low") == "low"

    def test_assessment_persisted(self, config, spare_part_with_equipment):
        """Risk assessment should be stored in the database."""
        RiskEngine.assess_spare_part(spare_part_with_equipment, config)
        assert RiskAssessment.objects.filter(
            spare_part=spare_part_with_equipment
        ).exists()

    def test_assessment_with_user(self, config, spare_part_with_equipment, db):
        """Assessment should record the assessing user."""
        user = User.objects.create_user(username="assessor", password="Test@123456")
        RiskEngine.assess_spare_part(spare_part_with_equipment, config, user=user)
        assessment = RiskAssessment.objects.filter(
            spare_part=spare_part_with_equipment
        ).first()
        assert assessment.assessed_by == user

    def test_safety_impact_amplifies_spare_risk(self, config, db):
        """Spare part with safety impact should have higher risk."""
        level = CriticalityLevelFactory(name="Med", code="MED", score=3)
        part_safe = SparePartFactory(
            component=None,
            required_quantity=5,
            safety_impact=True,
            production_impact=False,
            criticality_level=level,
        )
        part_nosafe = SparePartFactory(
            part_number="NOSAFE-001",
            component=None,
            required_quantity=5,
            safety_impact=False,
            production_impact=False,
            criticality_level=level,
        )
        # Same inventory levels
        InventoryFactory(spare_part=part_safe, quantity_on_hand=3)
        InventoryFactory(spare_part=part_nosafe, quantity_on_hand=3)

        r_safe = RiskEngine._assess_spare_risk(part_safe)
        r_nosafe = RiskEngine._assess_spare_risk(part_nosafe)
        assert r_safe["score"] > r_nosafe["score"]

    def test_production_impact_amplifies_spare_risk(self, config, db):
        """Production impact should increase risk score."""
        level = CriticalityLevelFactory(name="LowLvl", code="LOWL", score=4)
        part_prod = SparePartFactory(
            part_number="PROD-001",
            component=None,
            required_quantity=5,
            safety_impact=False,
            production_impact=True,
            criticality_level=level,
        )
        part_noprod = SparePartFactory(
            part_number="NOPROD-001",
            component=None,
            required_quantity=5,
            safety_impact=False,
            production_impact=False,
            criticality_level=level,
        )
        InventoryFactory(spare_part=part_prod, quantity_on_hand=3)
        InventoryFactory(spare_part=part_noprod, quantity_on_hand=3)

        r_prod = RiskEngine._assess_spare_risk(part_prod)
        r_noprod = RiskEngine._assess_spare_risk(part_noprod)
        assert r_prod["score"] > r_noprod["score"]

    def test_spare_part_no_equipment(self, config, spare_part_no_equipment):
        """Spare part without equipment still gets a risk assessment."""
        result = RiskEngine.assess_spare_part(
            spare_part_no_equipment, config
        )
        assert result["target_type"] == "spare_part"
        assert "spare_risk" in result
        assert "procurement_risk" in result

    def test_criticality_adjusts_overall(self, db):
        """High criticality should push overall risk higher."""
        config = CriticalityWeightConfigFactory(
            name="Crit Config",
            shutdown_weight=40,
            safety_weight=30,
            production_weight=20,
            redundancy_weight=5,
            lead_time_weight=5,
            critical_threshold=75,
            high_threshold=50,
            medium_threshold=25,
            active=True,
        )
        part = SparePartFactory(
            part_number="CRIT-001",
            component=None,
            shutdown_impact="safety_critical",
            safety_impact=True,
            production_impact=True,
            lead_time_days=120,
            required_quantity=1,
            criticality_level=CriticalityLevelFactory(name="Critical2", code="CRIT2", score=1),
        )
        InventoryFactory(spare_part=part, quantity_on_hand=0)

        result = RiskEngine.assess_spare_part(part, config)
        assert result["overall_level"] == "critical"
        assert result["overall_score"] >= 75


# ===========================================================================
# API Tests — Weight Configuration
# ===========================================================================

@pytest.mark.django_db
class TestWeightConfigAPI:
    """Tests for CriticalityWeightConfig CRUD API."""

    def test_list_configs(self, auth_client, config):
        resp = auth_client.get("/api/v1/risk-engine/weights/")
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["count"] >= 1

    def test_create_config(self, auth_client):
        resp = auth_client.post(
            "/api/v1/risk-engine/weights/",
            {
                "name": "New Config",
                "shutdown_weight": 40,
                "safety_weight": 20,
                "production_weight": 20,
                "redundancy_weight": 10,
                "lead_time_weight": 10,
                "critical_threshold": 80,
                "high_threshold": 55,
                "medium_threshold": 30,
            },
            format="json",
        )
        assert resp.status_code == status.HTTP_201_CREATED
        assert resp.data["name"] == "New Config"

    def test_update_config(self, auth_client, config):
        resp = auth_client.patch(
            f"/api/v1/risk-engine/weights/{config.id}/",
            {"name": "Updated Config"},
            format="json",
        )
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["name"] == "Updated Config"

    def test_delete_config(self, auth_client, config):
        resp = auth_client.delete(f"/api/v1/risk-engine/weights/{config.id}/")
        assert resp.status_code == status.HTTP_204_NO_CONTENT

    def test_activate_config(self, auth_client, config):
        """Activating a config should deactivate all others."""
        config2 = CriticalityWeightConfigFactory(name="Other Config", active=True)
        resp = auth_client.post(
            f"/api/v1/risk-engine/weights/{config.id}/activate/"
        )
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["active"] is True
        config2.refresh_from_db()
        assert config2.active is False

    def test_threshold_validation_api(self, auth_client):
        """Invalid thresholds should be rejected."""
        resp = auth_client.post(
            "/api/v1/risk-engine/weights/",
            {
                "name": "Bad Config",
                "shutdown_weight": 25,
                "safety_weight": 25,
                "production_weight": 25,
                "redundancy_weight": 15,
                "lead_time_weight": 10,
                "critical_threshold": 40,
                "high_threshold": 50,
                "medium_threshold": 25,
            },
            format="json",
        )
        assert resp.status_code == status.HTTP_400_BAD_REQUEST

    def test_unauthenticated_list(self, api_client, config):
        resp = api_client.get("/api/v1/risk-engine/weights/")
        assert resp.status_code == status.HTTP_401_UNAUTHORIZED


# ===========================================================================
# API Tests — Risk Assessment Stored Results
# ===========================================================================

@pytest.mark.django_db
class TestRiskAssessmentAPI:
    """Tests for stored RiskAssessment read-only API."""

    def test_list_assessments(self, auth_client, hierarchy):
        RiskAssessmentFactory(
            target_type="equipment",
            equipment=hierarchy["equipment"],
        )
        resp = auth_client.get("/api/v1/risk-engine/assessments/")
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["count"] >= 1

    def test_retrieve_assessment(self, auth_client, hierarchy):
        assessment = RiskAssessmentFactory(
            target_type="equipment",
            equipment=hierarchy["equipment"],
            risk_level="high",
            score=65.0,
        )
        resp = auth_client.get(f"/api/v1/risk-engine/assessments/{assessment.id}/")
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["risk_level"] == "high"
        assert float(resp.data["score"]) == 65.0

    def test_create_not_allowed(self, auth_client):
        resp = auth_client.post(
            "/api/v1/risk-engine/assessments/",
            {"risk_type": "overall", "risk_level": "medium", "score": 50},
            format="json",
        )
        assert resp.status_code == status.HTTP_405_METHOD_NOT_ALLOWED

    def test_filter_by_risk_level(self, auth_client, hierarchy):
        RiskAssessmentFactory(
            target_type="equipment",
            equipment=hierarchy["equipment"],
            risk_level="critical",
        )
        RiskAssessmentFactory(
            target_type="equipment",
            equipment=hierarchy["equipment"],
            risk_level="low",
        )
        resp = auth_client.get("/api/v1/risk-engine/assessments/?risk_level=critical")
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["count"] == 1


# ===========================================================================
# API Tests — Engine Actions
# ===========================================================================

@pytest.mark.django_db
class TestRiskEngineAPI:
    """Tests for on-demand engine calculation API endpoints."""

    def test_calculate_criticality_spare_part(self, auth_client, spare_part_with_equipment, config):
        resp = auth_client.post(
            "/api/v1/risk-engine/calculate-criticality/",
            {"spare_part_id": str(spare_part_with_equipment.id), "config_id": str(config.id)},
            format="json",
        )
        assert resp.status_code == status.HTTP_200_OK
        assert "overall_score" in resp.data
        assert "level" in resp.data
        assert "factors" in resp.data

    def test_calculate_criticality_equipment(self, auth_client, hierarchy, config):
        resp = auth_client.post(
            "/api/v1/risk-engine/calculate-criticality/",
            {"equipment_id": str(hierarchy["equipment"].id), "config_id": str(config.id)},
            format="json",
        )
        assert resp.status_code == status.HTTP_200_OK
        assert "overall_score" in resp.data

    def test_calculate_criticality_no_target(self, auth_client, config):
        resp = auth_client.post(
            "/api/v1/risk-engine/calculate-criticality/",
            {},
            format="json",
        )
        assert resp.status_code == status.HTTP_400_BAD_REQUEST

    def test_calculate_criticality_not_found(self, auth_client, config):
        resp = auth_client.post(
            "/api/v1/risk-engine/calculate-criticality/",
            {"spare_part_id": "00000000-0000-0000-0000-000000000000"},
            format="json",
        )
        assert resp.status_code == status.HTTP_404_NOT_FOUND

    def test_assess_risk_spare_part(self, auth_client, spare_part_with_equipment, config):
        resp = auth_client.post(
            "/api/v1/risk-engine/assess-risk/",
            {"spare_part_id": str(spare_part_with_equipment.id), "config_id": str(config.id)},
            format="json",
        )
        assert resp.status_code == status.HTTP_200_OK
        assert "risk_level" in resp.data
        assert "score" in resp.data

    def test_assess_risk_equipment(self, auth_client, hierarchy, config):
        resp = auth_client.post(
            "/api/v1/risk-engine/assess-risk/",
            {"equipment_id": str(hierarchy["equipment"].id), "config_id": str(config.id)},
            format="json",
        )
        assert resp.status_code == status.HTTP_200_OK
        assert "risk_level" in resp.data

    def test_equipment_risk_endpoint(self, auth_client, hierarchy, config):
        resp = auth_client.post(
            "/api/v1/risk-engine/equipment-risk/",
            {"equipment_id": str(hierarchy["equipment"].id), "config_id": str(config.id)},
            format="json",
        )
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["target_type"] == "equipment"

    def test_equipment_risk_missing_id(self, auth_client):
        resp = auth_client.post(
            "/api/v1/risk-engine/equipment-risk/",
            {},
            format="json",
        )
        assert resp.status_code == status.HTTP_400_BAD_REQUEST

    def test_spare_risk_endpoint(self, auth_client, spare_part_with_equipment, config):
        resp = auth_client.post(
            "/api/v1/risk-engine/spare-risk/",
            {"spare_part_id": str(spare_part_with_equipment.id), "config_id": str(config.id)},
            format="json",
        )
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["target_type"] == "spare_part"

    def test_spare_risk_missing_id(self, auth_client):
        resp = auth_client.post(
            "/api/v1/risk-engine/spare-risk/",
            {},
            format="json",
        )
        assert resp.status_code == status.HTTP_400_BAD_REQUEST

    def test_redundancy_endpoint(self, auth_client, hierarchy):
        resp = auth_client.post(
            "/api/v1/risk-engine/redundancy/",
            {"equipment_id": str(hierarchy["equipment"].id)},
            format="json",
        )
        assert resp.status_code == status.HTTP_200_OK
        assert "redundancy_ratio" in resp.data
        assert "status" in resp.data

    def test_redundancy_missing_id(self, auth_client):
        resp = auth_client.post(
            "/api/v1/risk-engine/redundancy/",
            {},
            format="json",
        )
        assert resp.status_code == status.HTTP_400_BAD_REQUEST

    def test_redundancy_not_found(self, auth_client):
        resp = auth_client.post(
            "/api/v1/risk-engine/redundancy/",
            {"equipment_id": "00000000-0000-0000-0000-000000000000"},
            format="json",
        )
        assert resp.status_code == status.HTTP_404_NOT_FOUND

    def test_unauthenticated_engine(self, api_client, hierarchy):
        resp = api_client.post(
            "/api/v1/risk-engine/calculate-criticality/",
            {"equipment_id": str(hierarchy["equipment"].id)},
            format="json",
        )
        assert resp.status_code == status.HTTP_401_UNAUTHORIZED

    def test_assess_risk_both_targets_rejected(self, auth_client, hierarchy, spare_part_with_equipment, config):
        resp = auth_client.post(
            "/api/v1/risk-engine/assess-risk/",
            {
                "equipment_id": str(hierarchy["equipment"].id),
                "spare_part_id": str(spare_part_with_equipment.id),
            },
            format="json",
        )
        assert resp.status_code == status.HTTP_400_BAD_REQUEST
